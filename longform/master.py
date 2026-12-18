"""Private archive, resumable from a local or Actions checkpoint."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time
import urllib.request

from .archive import PART, need, restore, sha, validate


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class Telegram:
    def __init__(self):
        token = os.environ["TELEGRAM_BOT_TOKEN"]
        owner = int(os.environ["TELEGRAM_OWNER_USER_ID"])
        self.channel = os.environ["TELEGRAM_LONGFORM_ARCHIVE_CHAT_ID"]
        need(re.fullmatch(r"-100\d+", self.channel), "channel")
        need(re.fullmatch(r"\d+:[\w-]{24,}", token), "token")
        self.client = urllib.request.build_opener(NoRedirect)
        self.base = "https://api.telegram.org/bot" + token + "/"
        self.files = "https://api.telegram.org/file/bot" + token + "/"
        bot = self.api("getMe")
        self.bot = bot["id"]
        need(bot["username"].lower() == "cuclastudio_review_bot", "bot")
        self.check(owner)
        self.owner = owner

    def api(self, method, **fields):
        req = urllib.request.Request(self.base + method, json.dumps(fields).encode(),
                                     {"Content-Type": "application/json"})
        return self.request(req)

    def request(self, req):
        with self.client.open(req, timeout=120) as response:
            obj = json.load(response)
        need(obj["ok"], "Telegram API")
        return obj["result"]

    def check(self, owner):
        target = dict(chat_id=self.channel)
        chat = self.api("getChat", **target)
        me = self.api("getChatMember", user_id=self.bot, **target)
        user = self.api("getChatMember", user_id=owner, **target)
        need(str(chat["id"]) == self.channel and chat["type"] == "channel"
             and not chat.get("username") and not chat.get("active_usernames")
             and user["status"] == "creator" and me["status"] == "administrator"
             and me.get("can_post_messages")
             and self.api("getChatMemberCount", **target) == 2, "private archive")

    def put(self, name, data):
        self.check(self.owner)
        boundary = os.urandom(20).hex()
        body = bytearray()
        for key, value in (("chat_id", self.channel), ("disable_notification", "true"),
                           ("caption", "Cục Lạ Longform • " + name)):
            body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'.encode())
        body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="document"; filename="{name}"\r\nContent-Type: application/octet-stream\r\n\r\n'.encode())
        body.extend(data)
        body.extend(f'\r\n--{boundary}--\r\n'.encode())
        req = urllib.request.Request(self.base + "sendDocument", bytes(body),
                                     {"Content-Type": "multipart/form-data; boundary=" + boundary})
        msg = self.request(req)
        need(str(msg["chat"]["id"]) == self.channel and
             msg["document"]["file_size"] == len(data), "receipt")
        return msg["document"]["file_id"]

    def get(self, fid, size):
        path = self.api("getFile", file_id=fid)["file_path"]
        need(re.fullmatch(r"[\w-]+/[\w.-]+", path) and ".." not in path, "path")
        with self.client.open(self.files + path, timeout=120) as response:
            return response.read(size + 1)


def describe(src):
    parts, total, digest = [], 0, hashlib.sha256()
    with src.open("rb") as f:
        while data := f.read(PART):
            i = len(parts)
            parts.append(dict(index=i, name=f"part-{i:05d}.bin", offset=total,
                              size=len(data), sha256=sha(data)))
            total += len(data)
            digest.update(data)
    m = dict(schema=1, size=total, sha256=digest.hexdigest(), part_bytes=PART, parts=parts)
    validate(m)
    return m


def save(path, state):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, sort_keys=True))
    tmp.replace(path)


def load(path):
    state = json.loads(path.read_text())
    validate(state["manifest"])
    ids = state["ids"]
    need(isinstance(ids, list) and len(ids) <= len(state["manifest"]["parts"])
         and all(isinstance(x, str) and x for x in ids), "receipts")
    return state


def upload(src, path, remote):
    m = describe(src)
    state = load(path) if path.exists() else dict(manifest=m, ids=[])
    need(state["manifest"] == m, "different source")
    ids = state["ids"]
    with src.open("rb") as f:
        for p in m["parts"][len(ids):]:
            f.seek(p["offset"])
            data = f.read(p["size"])
            need(sha(data) == p["sha256"], "source changed")
            fid = remote.put(m["sha256"][:16] + "-" + p["name"], data)
            ids.append(fid)
            save(path, state)
            print("Saved", len(ids), "/", len(m["parts"]), flush=True)
            if isinstance(remote, Telegram):
                time.sleep(1)


def recover(path, dest, remote):
    state = load(path)
    m, ids = state["manifest"], state["ids"]
    need(len(ids) == len(m["parts"]), "incomplete")
    restore(m, lambda p: remote.get(ids[p["index"]], p["size"]), dest)
    print("SHA-256 OK", m["sha256"], m["size"], "bytes", flush=True)


def archive(src, path, dest, remote):
    upload(src, path, remote)
    recover(path, dest, remote)
    state = load(path)
    if "receipt" not in state:
        data = path.read_bytes()
        need(len(data) <= PART, "index size")
        state["receipt"] = remote.put(state["manifest"]["sha256"][:16] + "-index.json", data)
        save(path, state)
    data = json.dumps({k:state[k] for k in ("manifest", "ids")}, sort_keys=True).encode()
    need(remote.get(state["receipt"], len(data)) == data, "index mismatch")
    print("Verified archive and index", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("index", type=Path)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    try:
        remote = Telegram()
        if args.source:
            archive(args.source, args.index, args.dest, remote)
        else:
            recover(args.index, args.dest, remote)
    except Exception as exc:
        print("HOLD", type(exc).__name__, "Check permissions, checkpoint and last Telegram receipt before retry.", file=sys.stderr)
        sys.exit(1)
