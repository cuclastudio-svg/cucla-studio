"""Verify an audition package. Never trigger a publish action."""
from pathlib import Path
import sys, json, math
from adaptive10 import sha, STEMS

AXES = ('identity', 'groove', 'orchestration', 'development', 'sync', 'intelligibility')
CHECKS = ('music', 'sound', 'visual', 'factual', 'voice', 'rights', 'phone',
          'headphones', 'mono', 'no_clicks', 'neutrality', 'no_obvious_loop')


def evaluate(root, master, review):
    root, master = Path(root), Path(master)
    load = lambda k: json.loads((root / (k + '.json')).read_text())
    evidence = load('license_manifest')
    plan = load('music_plan')['music_director']
    mix = load('mix_report')
    cues = load('cue_sheet')['cues']
    errors = []
    if mix.get('fallback') or not plan['sidechain']['active'] or not cues:
        errors.append('voice, score or alignment absent')
    if not evidence['source'] or not evidence['license'] or evidence['third_party_music']:
        errors.append('verify first-party rights')
    if any(sha(root / (k+'.wav')) != evidence['stems'][k]['sha256'] for k in STEMS):
        errors.append('stems changed')
    if sha(root/'music.wav') != evidence['audio_sha256']:
        errors.append('score changed')
    if any(abs(x['frame']-x['onset_frame']) > 2 for x in plan['sync_events']):
        errors.append('sync')
    if review.get('sha256') != sha(master) or not str(review.get('reviewer') or '').strip():
        errors.append('unsigned or different master')
    if not review.get('technical_pass') is True:
        errors.append('technical audit')
    for k in CHECKS:
        if review.get(k) is not True:
            errors.append(k)
    scores = [review.get('scores', {}).get(k) for k in AXES]
    if not all(type(v) in (int, float) and math.isfinite(v) and 3 <= v <= 5 for v in scores) or sum(scores) < 24:
        errors.append('incomplete or below listening threshold')
    if not (-16 <= float(review.get('lufs', 0)) <= -14 and
            -100 <= float(review.get('dbtp', 0)) <= -1):
        errors.append('final loudness')
    return errors


if __name__ == '__main__':
    try:
        problems = evaluate(sys.argv[1], sys.argv[2], json.loads(Path(sys.argv[3]).read_text()))
    except (ValueError, TypeError, KeyError, OSError, IndexError) as exc:
        problems = [str(exc)]
    print(json.dumps(dict(status='HOLD' if problems else 'READY', reasons=problems)))
    sys.exit(int(bool(problems)))
