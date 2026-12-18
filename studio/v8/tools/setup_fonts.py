"""Initialize the V8 local type kit from the owner's archive. No system installation."""

from pathlib import Path
import sys, hashlib, zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ink import PATH, FONTS, cmap


def install(path):
    with zipfile.ZipFile(path) as archive:
        data = {}
        for name, expected in FONTS.values():
            member = archive.getinfo("STAGWARH_Fonts/" + name)
            if member.file_size > 900000:
                raise ValueError(name)
            data[name] = archive.read(member)
            if hashlib.sha256(data[name]).hexdigest() != expected:
                raise ValueError("Font hash mismatch " + name)
            if (PATH / name).exists() and (PATH / name).read_bytes() != data[name]:
                raise ValueError("Choose a clean directory for CUCLA_FONTS")
        PATH.mkdir(exist_ok=True, parents=True)
        for name, content in data.items():
            if not (PATH / name).exists():
                (PATH / name).write_bytes(content)
    for role, (name, _) in FONTS.items():
        codes = cmap(role)
        if not all(
            ch in codes
            for ch in list(range(0x1EA0, 0x1EFA)) + list(map(ord, "ĐđĂăÂâÊêƯưƠơ₂"))
        ):
            raise ValueError("Vietnamese character coverage: " + name)
        print(name, "verified")


if __name__ == "__main__":
    install(sys.argv[1])
