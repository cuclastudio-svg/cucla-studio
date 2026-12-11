import argparse, hashlib, json, os, pathlib, re, wave
from google import genai
from google.genai import types

ROOT = pathlib.Path(__file__).resolve().parents[1]
def generate(script, output):
    cfg = json.loads((ROOT / "config/voice.json").read_text())
    prompt = "## Voice Direction:\n" + cfg["style"] + "\n## Transcript:\n" + script
    key = hashlib.sha256(json.dumps([cfg, script], sort_keys=True).encode()).hexdigest()
    output = pathlib.Path(output)
    stamp = output.with_suffix(".sha256")
    if output.exists() and stamp.exists() and stamp.read_text() == key:
        return
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"], http_options=types.HttpOptions(api_version=cfg["api_version"]))
    data = bytearray()
    mime = None
    for chunk in client.models.generate_content_stream(model=cfg["model"], contents=prompt, config=types.GenerateContentConfig(temperature=cfg["temperature"], response_modalities=["AUDIO"], speech_config=types.SpeechConfig(voice_config=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=cfg["voice"]))))):
        for part in chunk.parts or []:
            inline = part.inline_data
            if inline and inline.data:
                if mime and mime != inline.mime_type:
                    raise RuntimeError("Audio format changed")
                mime = inline.mime_type
                data.extend(inline.data)
    if not data or not mime:
        raise RuntimeError("No audio returned")
    output.parent.mkdir(parents=True, exist_ok=True)
    tmp = output.with_suffix(".tmp")
    if data[:4] == b"RIFF":
        tmp.write_bytes(data)
    elif mime.lower().startswith(("audio/l16", "audio/pcm")):
        rate = re.search(r"rate=(\d+)", mime)
        with wave.open(str(tmp), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(int(rate.group(1)) if rate else 24000)
            w.writeframes(data)
    else:
        raise RuntimeError("Unsupported audio format: " + mime)
    tmp.replace(output)
    stamp.write_text(key)
if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("script")
    p.add_argument("output")
    a = p.parse_args()
    generate(pathlib.Path(a.script).read_text(encoding="utf-8"), a.output)
