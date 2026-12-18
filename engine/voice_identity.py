"""Versioned short voice identity; preserve historic WAV keys, never call TTS here."""
def choose_style(data, base, tones, cached_legacy=lambda style: False):
    tone = data.get("voice_tone") or ("long_serious" if data.get("format") == "longform" else None)
    if tone and (tone.startswith("_") or tone not in tones):
        raise ValueError("HOLD voice: unknown voice_tone")
    note = str(data.get("voice_style_note") or "").strip()
    if len(note) > 240:
        raise ValueError("HOLD voice: voice_style_note longer than 240 characters")
    legacy = data.get("voice_style") or (base if not tone else base.rstrip()+" "+tones[tone]+(" Script attitude: "+note if note else ""))
    if data.get("format") == "longform":
        return legacy
    lock = tones["_identity_lock"]
    prior = lock["legacy_short_versions"].get(data.get("slug"))
    if prior is not None and (int(data.get("version",1)) <= prior or cached_legacy(legacy)):
        return legacy
    return base.rstrip()+" "+tones["short_comedy"]+" "+lock["instruction"]
