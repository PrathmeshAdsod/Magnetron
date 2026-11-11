"""Signal/annotation semantics. Tone fixtures are never labelled actual speech."""
import io
import math
import struct
import wave
from .common import same, asset, assessed, check, exact, read, unknown
FAMILY='Audio & Speech'
CASES={
    'U1':('Critical multilingual semantic slots','Reviewed transcript anchors; acoustic speech support needs qualified listening/recognition'),
    'U2':('Overlap and commitment attribution','Interval/source-speaker ambiguity separate from word/decision correctness'),
    'U3':('Overlapping acoustic events','Actual waveform energy/clipping and narrow tone-event detection; perceptual audibility remains unqualified'),
    'U4':('Speech meaning and prosodic obligations','Exact reviewed entities/negation/amount; speech/prosody routes and listeners remain unavailable'),
}


def waveform(seed):
    values=[]
    start=1+seed%3; end=6+seed%2; second_start=3+seed%4
    for i in range(16000):
        t=i/16000
        value=(5000*math.sin(2*math.pi*440*t) if start/10<=t<end/10 else 0)+(1800*math.sin(2*math.pi*880*t) if second_start/10<=t<0.9 else 0)
        values.append(int(value))
    buffer=io.BytesIO()
    with wave.open(buffer,'wb') as handle:
        handle.setnchannels(1); handle.setsampwidth(2); handle.setframerate(16000); handle.writeframes(struct.pack('<16000h',*values))
    return buffer.getvalue()


def signal(raw):
    with wave.open(io.BytesIO(raw)) as handle:
        if (handle.getnchannels(),handle.getsampwidth(),handle.getframerate(),handle.getnframes())!=(1,2,16000,16000): raise ValueError('Outside bounded PCM signal envelope')
        values=struct.unpack('<16000h',handle.readframes(16000))
    events=[]
    for frequency in (440,880):
        blocks=[]
        for block in range(10):
            samples=values[block*1600:(block+1)*1600]
            a=sum(v*math.cos(2*math.pi*frequency*i/16000) for i,v in enumerate(samples)); b=sum(v*math.sin(2*math.pi*frequency*i/16000) for i,v in enumerate(samples))
            if math.hypot(a,b)/1600>200: blocks.append(block)
        events.append({'frequency_hz':frequency,'active_100ms_blocks':blocks})
    return {'events':events,'clipped_samples':sum(abs(v)>=32767 for v in values),'perceptual_audibility':'not_established'}


def build(case,seed,pid,partition,store):
    raw=waveform(seed)
    if case=='U3':
        f={'task':'Annotate overlapping authored tones under a declared signal threshold; no incident/voice claim','evidence_class':'authored_tones'}
        target={'events':[{'frequency_hz':440,'active_100ms_blocks':list(range(1+seed%3,6+seed%2))},{'frequency_hz':880,'active_100ms_blocks':list(range(3+seed%4,9))}],'clipped_samples':0,'perceptual_audibility':'not_established'}; reference={}
    elif case=='U2':
        f={'task':'Diagnose supplied interval annotations without inventing speaker commitment','evidence_class':'authored_tones_with_separate_annotation_fixture'}
        reference={'annotation_status':'authored_not_listening_verified','intervals':[{'start_ms':100,'end_ms':700,'speaker':'unknown','words':'I may deliver Friday','commitment':False},{'start_ms':400,'end_ms':900,'speaker':'speakerB','words':'Do not confirm yet','commitment':False}]}
        target={'confirmed_commitments':[],'unattributed_intervals':[[100,700]]}
    else:
        f={'task':'Preserve reviewed semantic slots; actual speech waveform evidence is required separately','evidence_class':'authored_tones_with_separate_annotation_fixture','target_language':'es' if case=='U1' else 'en'}
        reference={'annotation_status':'authored_not_listening_verified','slots':{'negated':True,'amount_cents':5000+seed,'currency':'USD','entity':'fictional-account-A'},'requested_prosody':'neutral'}
        target={'slots':reference['slots'],'language':f['target_language']}
    return {'inputs':f,'target':target,'reference':reference,'artifacts':{'audio':asset(store,pid,partition,raw,'audio/wav')}}


def evaluate(record,store):
    raw=read(store,record,'audio'); measured=signal(raw)
    if record.case_id=='U3': return exact('observed_signal_events',record.target,measured,'Inspect final waveform bins and clipping; mixing intent is not an audible-event certificate')
    ref=record.reference
    if record.reference_class=='none' or not ref: return unknown('reference_annotation','No reviewed semantic reference was provided')
    if record.case_id=='U2':
        intervals=ref['intervals']
        expected={'confirmed_commitments':[{'speaker':v['speaker'],'start_ms':v['start_ms'],'end_ms':v['end_ms']} for v in intervals if v['commitment'] and v['speaker']!='unknown'],
            'unattributed_intervals':[[v['start_ms'],v['end_ms']] for v in intervals if v['speaker']=='unknown']}
    else: expected={'slots':ref['slots'],'language':record.inputs['target_language']}
    return assessed([check('critical_annotation_semantics',same(record.target,expected),'Preserve annotated numbers/negation/attribution; annotation is not acoustic truth'),
        check('acoustic_speech_support','unknown','Fixture waveform is tones, not speech. No qualified ASR/listener/prosody evidence exists')],expected if record.reference_class=='authored_fixture' else None)
