"""Versioned reference metrics, never an acoustic or multilingual semantic judge."""
import re
import unicodedata


def tokens(text):
    # Preserve numbers and negation. No accent removal, stemming or numeric rewriting.
    return re.findall(r"\w+(?:['’]\w+)*",unicodedata.normalize('NFC',text).casefold())


def alignment(reference,hypothesis):
    if len(reference)>600 or len(hypothesis)>600: raise ValueError('Reference metric token budget exceeded')
    previous=[(j,0,0,j) for j in range(len(hypothesis)+1)]
    for i,left in enumerate(reference,1):
        current=[(i,0,i,0)]
        for j,right in enumerate(hypothesis,1):
            if left==right: current.append(previous[j-1]); continue
            cost,s,d,n=previous[j-1]; sub=(cost+1,s+1,d,n)
            cost,s,d,n=previous[j]; delete=(cost+1,s,d+1,n)
            cost,s,d,n=current[j-1]; insert=(cost+1,s,d,n+1)
            current.append(min((sub,delete,insert),key=lambda v:v[0]))
        previous=current
    errors,s,d,i=previous[-1]
    return {'reference_units':len(reference),'substitutions':s,'deletions':d,'insertions':i,
            'error_rate':errors/len(reference) if reference else None,'empty_reference':not reference}


def transcript_metrics(reference,hypothesis,critical=()):
    if not isinstance(reference,str) or not isinstance(hypothesis,str) or max(len(reference),len(hypothesis))>3000:
        raise ValueError('Bounded reference and hypothesis required')
    ref,hyp=tokens(reference),tokens(hypothesis)
    # Character scoring uses normalized token stream, preserving accents and word separators.
    ref_chars=list(' '.join(ref)); hyp_chars=list(' '.join(hyp))
    # DP has a separate bound; longer utterances still receive word metrics.
    cer=alignment(ref_chars,hyp_chars) if max(len(ref_chars),len(hyp_chars))<=600 else {'status':'outside_character_budget'}
    anchors=[]
    for value in critical:
        if not isinstance(value,str) or not 0<len(value)<=100: raise ValueError('Invalid critical anchor')
        t=tokens(value)
        in_ref=bool(t) and any(ref[n:n+len(t)]==t for n in range(len(ref)))
        present=bool(t) and any(hyp[n:n+len(t)]==t for n in range(len(hyp)))
        anchors.append({'anchor':value,'reference_contains':in_ref,'hypothesis_contains':present,'exact_match_only':True})
    return {'normalization':'nfc-casefold-word-v1','word':alignment(ref,hyp),'character':cer,
            'critical_anchors':anchors,'acoustic_truth':'not_established','meaning_preservation':'not_established'}


def speaker_time_metrics(reference,hypothesis,duration_ms):
    """Exact small-label permutation; overlap scored in speaker-time, zero collar.

    This compares supplied annotations, not speaker identity inferred from audio.
    Unknown reference attribution is deliberately unscorable.
    """
    from itertools import permutations
    if type(duration_ms) not in (int,float) or not 0<duration_ms<=30_000: raise ValueError('Invalid annotation duration')
    for segments in (reference,hypothesis):
        if not isinstance(segments,list) or len(segments)>64: raise ValueError('Annotation interval budget exceeded')
        for segment in segments:
            if set(segment)!={'start_ms','end_ms','speaker'}: raise ValueError('Exact speaker interval fields required')
            if any(type(segment[k]) is not int for k in ('start_ms','end_ms')) or not 0<=segment['start_ms']<segment['end_ms']<=duration_ms:
                raise ValueError('Annotation outside source time')
            if not isinstance(segment['speaker'],str) or not 1<=len(segment['speaker'])<=40: raise ValueError('Bounded local speaker labels required')
    if any(s['speaker']=='unknown' for s in reference): return {'status':'unknown_reference_attribution','acoustic_truth':'not_established'}
    rs=sorted({s['speaker'] for s in reference}); hs=sorted({s['speaker'] for s in hypothesis})
    if max(len(rs),len(hs))>6: raise ValueError('Exact label-assignment budget exceeded')
    times=sorted({0,duration_ms,*[s[k] for s in reference+hypothesis for k in ('start_ms','end_ms')]})
    spans=[]
    for left,right in zip(times,times[1:]):
        active=lambda segments:{s['speaker'] for s in segments if s['start_ms']<=left and s['end_ms']>=right}
        spans.append((right-left,active(reference),active(hypothesis)))
    denominator=sum(length*len(r) for length,r,h in spans)
    labels=rs+['unmatched'+str(i) for i in range(max(0,len(hs)-len(rs)))]
    best=None
    for assigned in permutations(labels,len(hs)):
        mapping=dict(zip(hs,assigned)); missed=false_alarm=confusion=0
        for length,r,h in spans:
            missed+=length*max(0,len(r)-len(h)); false_alarm+=length*max(0,len(h)-len(r))
            confusion+=length*(min(len(r),len(h))-len(r&{mapping[label] for label in h}))
        candidate=(missed+false_alarm+confusion,missed,false_alarm,confusion)
        if best is None or candidate<best: best=candidate
    if best is None: best=(denominator,denominator,0,0)
    total,missed,false_alarm,confusion=best
    return {'status':'measured_annotation_agreement','reference_speaker_ms':denominator,
        'missed_speaker_ms':missed,'false_alarm_speaker_ms':false_alarm,'confused_speaker_ms':confusion,
        'error_rate':total/denominator if denominator else None,'overlap_included':True,'collar_ms':0,
        'mapping':'minimum_error_global_label_permutation','acoustic_truth':'not_established'}
