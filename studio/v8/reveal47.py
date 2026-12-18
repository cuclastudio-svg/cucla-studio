"""Protected terminal phrases: align reveal conservatively using measured speech.
This is acoustic estimation, not word-level ASR or human listening.
"""
import math
import autoalign
from ink import mask

def validate(data):
    """Validate editorial reveal metadata before TTS or acoustic estimation."""
    errors=[]
    for i,b in enumerate(data["beats"],1):
        phrase=b.get("protected_reveal")
        if phrase is None or phrase is False:
            continue
        if not isinstance(phrase,str) or not phrase.strip():
            errors.append(f"b{i:02}: protected_reveal phải là cụm từ, không phải boolean")
            continue
        spoken=b.get("spoken","")
        if not spoken.endswith(phrase) or len(spoken.split())<=len(phrase.split()) or not spoken[:-len(phrase)].endswith(" "):
            errors.append(f"b{i:02}: protected_reveal phải là hậu tố nguyên văn (kể cả dấu câu), có phần dẫn")
        if b.get("reveal_phrase") not in (None,phrase):
            errors.append(f"b{i:02}: reveal_phrase không khớp protected_reveal")
        copy=b.get("reveal_copy")
        if not isinstance(copy,list) or len(copy)!=2 or not all(isinstance(v,str) and v.strip() for v in copy):
            errors.append(f"b{i:02}: cần reveal_copy gồm hai dòng")
        elif b.get("copy")==copy:
            errors.append(f"b{i:02}: copy trước hé lộ phải khác reveal_copy")
    if errors:
        raise ValueError("HOLD reveal metadata: "+"; ".join(errors))
    return True

def apply(plan,wav):
    validate(plan)
    x,sr=autoalign._read(wav);peaks=autoalign.syllables(x,sr)
    reports=[]
    for b in plan['beats']:
        phrase=b.get('protected_reveal')
        if not phrase:continue
        if not b['spoken'].endswith(phrase):raise ValueError('HOLD reveal suffix')
        a,z=b['start_frame'],b['end_exclusive']
        words=b['spoken'].split();tail=phrase.split();prefix=len(words)-len(tail)
        if prefix<1:raise ValueError('HOLD reveal prefix')
        p=peaks[(peaks>=a/30)&(peaks<z/30)]
        if len(p)<3:raise ValueError('HOLD reveal acoustic evidence')
        # Delay until a measured peak near the beginning of the phrase; never
        # show the entire phrase in a preceding caption. Conservative extra peak.
        j=min(len(p)-1,max(1,math.ceil(prefix*len(p)/len(words))))
        f=min(z-15,max(a+15,math.ceil(float(p[j])*30)))
        if f<=a or f>=z:raise ValueError('HOLD reveal timing')
        # Split at the protected boundary, retain all words and minimum cue lengths.
        groups=[]
        for group in (words[:prefix],words[prefix:]):
            chunks=autoalign._chunks(group,lambda t:mask(t,53,'inter',808)[3]>=46)
            groups.append(chunks)
        out=[]
        for lo,hi,chunks in ((a,f,groups[0]),(f,z,groups[1])):
            if hi-lo<15*len(chunks):
                # Merge only within the same side of the protected boundary.
                flat=' '.join(w for ch in chunks for w in ch)
                if mask(flat,53,'inter',808)[3]<46 or hi-lo<15:raise ValueError('HOLD reveal caption duration')
                chunks=[flat.split()]
            n=sum(map(len,chunks));used=0;start=lo
            for k,ch in enumerate(chunks):
                used+=len(ch)
                end=hi if k==len(chunks)-1 else max(start+15,min(hi-15*(len(chunks)-k-1),lo+round((hi-lo)*used/n)))
                out.append([start,end,' '.join(ch)]);start=end
        if ' '.join(t for _,_,t in out)!=b['spoken']:raise ValueError('HOLD reveal transcript')
        b['subtitles']=out;b['reveal_frame']=f;b['reveal_phrase']=phrase
        reports.append(dict(beat_id=b['beat_id'],frame=f,phrase=phrase,method='measured syllable peaks, estimated boundary; human listening pending'))
    return reports
