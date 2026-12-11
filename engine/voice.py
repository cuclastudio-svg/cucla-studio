import argparse, hashlib, json, os, pathlib, re, wave, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def wav_info(path):
    with wave.open(str(path), "rb") as w:
        n = w.getnframes()
        if (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getcomptype()) != (1,2,24000,"NONE") or n < 2400:
            raise ValueError("Expected nonempty mono PCM16 24kHz WAV")
        pcm = w.readframes(n)
        if len(pcm) != n*2 or not any(pcm):
            raise ValueError("Truncated or silent WAV")
        return n/24000

def cache_hit(output, key):
    try:
        meta = json.loads(output.with_suffix(".sha256").read_text())
        return (meta["key"] == key and meta["wav_sha256"] == digest(output)
                and wav_info(output) > 0)
    except (OSError, ValueError, KeyError, TypeError, wave.Error, EOFError):
        return False

def generate(script, output):
    cfg = json.loads((ROOT / "config/voice.json").read_text(encoding="utf-8"))
    script = script.strip()
    if not script:
        raise ValueError("Empty transcript")
    prompt = "## Voice Direction:\n" + cfg["style"] + "\n## Transcript:\n" + script
    key = hashlib.sha256(json.dumps([cfg, script], sort_keys=True).encode()).hexdigest()
    output = pathlib.Path(output)
    stamp = output.with_suffix(".sha256")
    if cache_hit(output, key):
        print("Verified voice cache:", output)
        return
    # Lazy import allows offline tests and rendering without the SDK or secret.
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"], http_options=types.HttpOptions(api_version=cfg["api_version"]))
    models = [cfg["model"]]
    # Fallback only when explicitly enabled after checking its free entitlement.
    if os.environ.get("CUCLA_ENABLE_FALLBACK") == "1":
        models.append("gemini-3.8-flash-lite-tts")
    output.parent.mkdir(parents=True, exist_ok=True)
    for index, model in enumerate(models):
        data = bytearray()
        mime = None
        try:
            for chunk in client.models.generate_content_stream(model=model, contents=prompt, config=types.GenerateContentConfig(temperature=cfg["temperature"], response_modalities=["AUDIO"], speech_config=types.SpeechConfig(voice_config=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=cfg["voice"]))))):
                for part in chunk.parts or []:
                    inline = part.inline_data
                    if inline and inline.data:
                        if mime and mime != inline.mime_type:
                            raise RuntimeError("Audio format changed")
                        mime = inline.mime_type
                        data.extend(inline.data)
        except Exception as exc:
            code = getattr(exc, "code", None)
            if index+1 < len(models) and code in (404,429) and not data:
                print("Primary unavailable; trying explicitly enabled fallback once")
                continue
            raise
        if not data or not mime:
            raise RuntimeError("No audio returned")
        with tempfile.NamedTemporaryFile(dir=output.parent, suffix=".wav", delete=False) as f:
            tmp = pathlib.Path(f.name)
        try:
            if data[:4] == b"RIFF":
                tmp.write_bytes(data)
            elif mime.lower().startswith(("audio/l16","audio/pcm")):
                rate = re.search(r"rate=(\d+)", mime, re.I)
                with wave.open(str(tmp), "wb") as w:
                    w.setnchannels(1); w.setsampwidth(2)
                    w.setframerate(int(rate.group(1)) if rate else 24000)
                    w.writeframes(data)
            else:
                raise RuntimeError("Unsupported audio format: " + mime)
            duration = wav_info(tmp)
            meta = dict(key=key, wav_sha256=digest(tmp), model=model, voice=cfg["voice"], duration=duration)
            tmp.replace(output)
            pending = stamp.with_suffix(".tmp")
            pending.write_text(json.dumps(meta), encoding="utf-8")
            pending.replace(stamp)
            print("Validated audio:", model, cfg["voice"], duration)
            return
        finally:
            tmp.unlink(missing_ok=True)
    raise RuntimeError("No eligible voice model succeeded")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("script"); p.add_argument("output")
    a = p.parse_args()
    generate(pathlib.Path(a.script).read_text(encoding="utf-8"), a.output)
