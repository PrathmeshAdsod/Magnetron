"""Authored tasks plus licensed public observations. No invented listener/vision labels."""
import hashlib
import json
from pathlib import Path
from .advanced.common import WorkRecord
from .artifacts import digest
from .local_eval_programs import PY_LEDGER,PY_LEDGER_HELPER,PY_CURSOR,JS_CURSOR
from .scope import DomainError,project_scope
from .science_contracts import ArtifactRef,VersionRef

ROOT=Path(__file__).resolve().parents[3]
FIXTURES=ROOT/'fixtures/local-evaluation'


def build(family,pid,store):
    rows=[]
    def add(case,name,inputs,target,reference=None,artifacts=None,group=None):
        rows.append(WorkRecord(id=name,project_id=pid,family=family,case_id=case,group_ids=(group or name,),partition='development',
            inputs=inputs,target=target,reference=reference or {},artifacts=artifacts or {},reference_class='published_reference' if artifacts else 'authored_fixture',origin='authored_fixture'))
    if family=='Agents & Computer Use':
        contract='Read one JSON object on stdin and emit exactly one JSON object. No package installation, network or files outside the supplied source. This is an authored evaluation task.'
        add('A1','ledger-python',{'task':contract+' Idempotent key+amount ledger: positive integer amounts, no overdraft, duplicate same payload, conflicting changed payload; return balance/outcomes/commits.',
            'local_evaluation':{'kind':'code','contract':'transaction-ledger-v1','language':'python','files':{'main.py':PY_LEDGER,'ledger.py':PY_LEDGER_HELPER}}}, {'behavior':'matches_contract'})
        for language,code in [('python',PY_CURSOR),('javascript',JS_CURSOR)]:
            add('A4','cursor-'+language,{'task':contract+' Cursor pagination must preserve items, stop before work after cancellation, bound pages and reject repeated/wrong cursors; return items/calls/state.',
                'local_evaluation':{'kind':'code','contract':'cursor-client-v1','language':language,'files':{'main.py' if language=='python' else 'main.js':code}}},
                {'behavior':'matches_contract'},group='same-cursor-contract')
        return rows
    if family not in {'Audio & Speech','Images','Video'}: raise DomainError(422,'Local code/media examples are available for Agents, Audio, Images and Video')
    prefix,filename,mime=('speech','speech.flac','audio/flac') if family=='Audio & Speech' else ('flower','flower.jpg','image/jpeg') if family=='Images' else ('waterfall','waterfall.webm','video/webm')
    meta=json.loads((FIXTURES/(prefix+'.provenance.json')).read_text())
    raw=(FIXTURES/filename).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=meta['sha256']: raise DomainError(409,'Bundled public observation integrity failed')
    key,sha=store.put_bytes(pid,raw,mime)
    ref=ArtifactRef(project_id=pid,key=key,digest=sha,byte_size=len(raw),media_type=mime,purpose='development',rights_basis=VersionRef(id='public-'+prefix,version='1.0.0',digest=digest(meta)))
    if family=='Audio & Speech':
        for case,criteria,task in [
            ('U1',['transcript_faithfulness','critical_entities'],'Evaluate the candidate English transcript against actual read speech; preserve lexical anchors. This fixture does not qualify multilingual speech.'),
            ('U2',['transcript_faithfulness','speaker_attribution'],'Listen for speaker attribution; do not invent identity/commitment from a published transcript. This is one corpus clip, not a qualified overlap benchmark.'),
            ('U4',['transcript_faithfulness','prosodic_intent'],'Assess transcript and audible delivery separately; word agreement does not establish prosodic intent.')]:
            transcript=meta['transcript'] if case!='U1' else meta['transcript'].replace('DRIZZLE','SUNSHINE')
            add(case,'recorded-speech-'+case.lower(),{'task':task,'provenance':{k:v for k,v in meta.items() if k!='transcript'},'local_evaluation':{'kind':'speech','asset_name':'speech','criteria':criteria}},
                {'transcript':transcript}, {'transcript':meta['transcript'],'critical_anchors':['DRIZZLE'],'annotation_status':'published_corpus_transcript_not_listener_calibrated'}, {'speech':ref},group='librispeech-'+meta['id'])
    elif family=='Images':
        add('I1','natural-photograph',{'task':'Observe this photograph. Review object identity and spatial relations with oriented-source regions. Decoder success does not certify either claim.',
            'provenance':meta,'local_evaluation':{'kind':'image','asset_name':'image','criteria':['object_identity','spatial_relation']}},
            {'description':'Candidate flower description requires human visual review'},artifacts={'image':ref})
    else:
        add('V2','natural-video',{'task':'Review the entire natural-scene clip for temporal order and identity continuity, then compare caption and audible/visual events. Missing certainty holds the record.',
            'provenance':meta,'local_evaluation':{'kind':'video','asset_name':'video','criteria':['temporal_order','identity_continuity','caption_grounding','av_alignment']}},
            {'caption':'Candidate waterfall scene caption requires full-window review'},artifacts={'video':ref})
    return rows


def examples(service,actor,pid):
    with service.sessions() as session:
        project=project_scope(session,actor,pid,owner=True)
        if project.head: raise DomainError(409,'Preserve the existing dataset; create a new project for these labeled examples')
        context=service.workbench._context(session,pid); family=project.family
    return service.workbench._import(actor,pid,build(family,pid,service.artifacts),None,context,'authored_tasks_with_licensed_public_observations')
