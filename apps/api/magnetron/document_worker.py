"""Explicit operator CLI; no API route starts binary parsing or a polling worker."""
import argparse
from copy import deepcopy
import json
import time
from .artifacts import LocalArtifacts
from .context import ContextService
from .db import database,uid
from .documents import DocumentService
from .document_models import DocumentJob
from .document_policy import POLICY,environment
from .local_sandbox import host_lock
from .document_sandbox import DocumentSandbox
from .scope import DomainError


def validate_document(document,kind):
    text=document['text'];sections=document['sections'];missing=document['missing_pages']
    if document['schema']!='normalized-document-v1' or not isinstance(text,str) or len(text)>POLICY['max_chars'] or '\x00' in text:raise ValueError('Parser output contract')
    if not 1<=len(sections)<=POLICY['max_sections'] or len({s['id'] for s in sections})!=len(sections):raise ValueError('Parser section identity contract')
    last=0
    for section in sections:
        a,b=section['start'],section['end']
        if type(a) is not int or type(b) is not int or not last<=a<=b<=len(text):raise ValueError('Parser section offsets')
        last=b
    if missing and (kind!='pdf' or any(type(p) is not int or p not in {s.get('page') for s in sections} for p in missing)):raise ValueError('Parser missing page contract')
    if document['status']!=('needs_transcript' if missing else 'extracted'):raise ValueError('Parser completion contract')
    if not missing and len(text)<20:raise ValueError('No sufficient extracted evidence')
    return document


def step(service,actor,pid,jid,sandbox):
    with host_lock():
        with service.sessions.begin() as s:
            job=service._job(s,actor,pid,jid,current=True)
            if job.requester!=actor or job.state!='queued':raise DomainError(409,'Only the current requester may run a queued document job')
            data=deepcopy(job.data)
            if data['attempts']>=POLICY['attempts']:raise DomainError(409,'Document attempt ceiling exhausted')
            token=uid();data.update(lease_token=token,lease_until=time.time()+POLICY['lease_seconds'],attempts=data['attempts']+1)
            job.data=data;job.state='running';job.revision+=1
        document=None;receipt=None;error=None;blocked=False
        try:
            ref=data['original'];raw=service.artifacts.read_bytes(pid,ref['key'],ref['digest'])
            if len(raw)!=ref['byte_size']:raise ValueError('Original byte length differs')
            output,receipt=sandbox.run(jid,0,{'document.bin':raw},media_kind=data['format'])
            if receipt['image_id']!=data['environment']['image_id'] or receipt['policy_digest']!=data['environment']['sandbox_policy_digest']:raise ValueError('Unpinned parser receipt')
            if receipt['reason']:raise RuntimeError('Parser resource/environment failure')
            parsed=json.loads(output)
            if parsed.get('ok') is not True:
                blocked=True;error={'reason':str(parsed.get('reason','Unsupported or malformed document'))[:200],'outcome':'rejected'}
            else:document=validate_document(parsed['document'],data['format'])
        except (ValueError,KeyError,TypeError,RuntimeError,OSError,TimeoutError):error={'reason':'Local parser, resource or immutable-evidence contract failed; no successful extraction claimed','outcome':'held'}
        result_ref=service.artifacts.put(pid,{'document':document,'receipt':receipt,'error':error})
        with service.sessions.begin() as s:
            job=service._job(s,actor,pid,jid)
            if job.state!='running' or job.data.get('lease_token')!=token or job.data['lease_until']<time.time():return service._public(job)
            try:service._job(s,actor,pid,jid,current=True)
            except DomainError:
                job.state='superseded';job.data={**job.data,'lease_token':None,'lease_until':0};job.revision+=1;return service._public(job)
            latest={**job.data,'lease_token':None,'lease_until':0,'receipt':receipt,'result_ref':{'key':result_ref[0],'digest':result_ref[1]},'last_error':error}
            if error:job.state='rejected' if blocked else 'held'
            else:
                latest['document']=document
                if document['missing_pages']:job.state='needs_transcript'
                else:
                    try:service.complete_source(s,pid,job,document)
                    except (ValueError,DomainError):job.state='held';latest['last_error']={'reason':'Source admission scope/limits changed; review or cancel before recovery','outcome':'held'}
            job.data=latest;job.revision+=1
            service.context.event(s,pid,'DocumentIngestionFinished',job_id=jid,state=job.state,source_id=job.source_id,result_digest=result_ref[1])
            return service._public(job)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('--project',required=True);cli.add_argument('--job',required=True);cli.add_argument('--actor',required=True)
    args=cli.parse_args();database_engine,sessions=database()
    if database_engine.dialect.name!='sqlite':raise SystemExit('This operator composition is local SQLite only; no cloud fallback')
    service=DocumentService(ContextService(sessions,LocalArtifacts('../../.local/artifacts')))
    print(json.dumps(step(service,args.actor,args.project,args.job,DocumentSandbox()),indent=2))
