"""Bounded operator CLI. The web process never imports this worker or Docker adapter."""
import argparse
import base64
import json
import time
from pathlib import Path
from sqlalchemy import select
from .artifacts import LocalArtifacts, canonical, digest
from .db import database, uid
from .local_sandbox import POLICY, ROOT, Sandbox, host_lock
from .local_eval_programs import cases, oracle
from .scope import DomainError
from .speech_metrics import transcript_metrics,speaker_time_metrics


def step(service,actor,pid,jid,sandbox):
    with host_lock():
        with service.sessions.begin() as session:
            job=service._job(session,actor,pid,jid,owner=True)
            if job.state!='queued': raise DomainError(409,'Job is not queued; inspect or explicitly recover an expired lease')
            row,spec,binding=service._row(session,actor,pid,job.checkpoint_id,job.row_id,owner=True)
            if binding!=job.binding_digest: raise DomainError(409,'Evaluation binding changed')
            if job.requester!=actor: raise DomainError(403,'Only the authorized requester may run this local job')
            if job.job['attempts']>=job.job['total']*POLICY['max_attempts']: raise DomainError(409,'Finite local attempt budget exhausted')
            token=uid(); cursor=job.job['cursor']
            attempt_counts={**job.job.get('attempts_by_step',{})}
            if attempt_counts.get(str(cursor),0)>=POLICY['max_attempts']: raise DomainError(409,'This step exhausted its finite local attempt budget')
            attempt_counts[str(cursor)]=attempt_counts.get(str(cursor),0)+1
            job.state='running'; job.revision+=1
            job.job={**job.job,'attempts':job.job['attempts']+1,'attempts_by_step':attempt_counts,'lease_token':token,'lease_until':time.time()+120}
        # No DB transaction is open while candidate or native decoders run.
        try:
            if spec.kind=='code':
                value=cases(spec.contract)[cursor]
                output,receipt=sandbox.run(jid,cursor,{k:v.encode() for k,v in spec.files.items()},canonical(value),language=spec.language)
                actual=None; parse_error=False
                try:
                    # Reject nonfinite JSON and duplicate keys rather than hiding inconsistent outputs.
                    def pairs(values):
                        result={}
                        for key,v in values:
                            if key in result: raise ValueError('Duplicate key')
                            result[key]=v
                        return result
                    actual=json.loads(output,object_pairs_hook=pairs,parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
                except (ValueError,UnicodeError,RecursionError): parse_error=True
                expected=oracle(spec.contract,value)
                passed=not receipt['reason'] and not parse_error and canonical(actual)==canonical(expected)
                item={'kind':'code','index':cursor,'receipt':receipt,'input_digest':digest(value),'oracle_digest':digest(expected),
                    'output':actual if not parse_error else None,'outcome':'pass' if passed else 'fail',
                    'reason':receipt['reason'] or ('output_contract' if parse_error else 'behavior_matches' if passed else 'behavior_mismatch')}
            else:
                ref=row.artifacts[spec.asset_name]
                raw=service.artifacts.read_bytes(pid,ref.key,ref.digest)
                if len(raw)!=ref.byte_size or len(raw)>4_000_000: raise ValueError('Media byte budget/integrity mismatch')
                output,receipt=sandbox.run(jid,cursor,{'media.bin':raw},media_kind=spec.kind)
                parsed=json.loads(output) if not receipt['reason'] else {'ok':False}
                item={'kind':spec.kind,'receipt':receipt,'asset_digest':ref.digest,'criteria':list(spec.criteria),
                    'outcome':'pass' if parsed.get('ok') else 'fail','scope':'file_integrity_only'}
                if parsed.get('ok'):
                    inspection=parsed['inspection']; data=base64.b64decode(inspection.pop('derivative'),validate=True)
                    key,sha=service.artifacts.put_bytes(pid,data,inspection['derivative_type'])
                    inspection['preview']={'key':key,'digest':sha,'media_type':inspection.pop('derivative_type'),'byte_size':len(data),
                        'source_digest':ref.digest,'parser_digest':service_module_parser()}
                    item['inspection']=inspection
                    if spec.kind=='speech' and row.reference.get('transcript') is not None:
                        item['transcript_metrics']=transcript_metrics(row.reference['transcript'],row.target.get('transcript',''),row.reference.get('critical_anchors',[]))
                    if spec.kind=='speech' and 'speaker_segments' in row.reference:
                        item['speaker_time_metrics']=speaker_time_metrics(row.reference['speaker_segments'],row.target.get('speaker_segments',[]),inspection['duration_ms'])
            item['record_digest']=row.fingerprint
            key,sha=service.artifacts.put(pid,item)
            error=False
        except (RuntimeError,OSError,ValueError,KeyError,TimeoutError) as exc:
            item={'outcome':'error','reason':'Local worker/environment or evidence contract failed; no pass is claimed','error_type':type(exc).__name__}
            key,sha=service.artifacts.put(pid,item); error=True
        with service.sessions.begin() as session:
            job=service._job(session,actor,pid,jid,owner=True)
            if job.state!='running' or job.job.get('lease_token')!=token or job.job['lease_until']<time.time():
                return service._public(session,job)  # Late/canceled work never applies.
            try: _,_,current=service._row(session,actor,pid,job.checkpoint_id,job.row_id,owner=True)
            except DomainError: current=None
            if current!=binding:
                job.state='superseded'; job.revision+=1; job.job={**job.job,'lease_token':None,'lease_until':0}
                return service._public(session,job)
            receipts=job.job['receipts'] if error else [*job.job['receipts'],{'key':key,'digest':sha}]
            errors=[*job.job.get('environment_errors',[]),{'key':key,'digest':sha}] if error else job.job.get('environment_errors',[])
            if error:
                job.state='held'; progress=cursor
            else:
                progress=cursor+1; job.state='completed' if progress==job.job['total'] else 'queued'
            job.job={**job.job,'cursor':progress,'receipts':receipts,'environment_errors':errors,'lease_token':None,'lease_until':0}; job.revision+=1
            if job.state in {'completed','held'}:
                items=[service.artifacts.read(pid,r['key'],r['digest']) for r in receipts]
                if spec.kind=='code':
                    all_pass=job.state=='completed' and all(v['outcome']=='pass' for v in items)
                    result={'kind':'code','contract':spec.contract,'language':spec.language,'cases':items,
                        'checks':[{'key':'isolated_execution','outcome':'pass' if all_pass else 'error' if error else 'fail',
                        'mandatory':True,'reason':'Host-side behavioral oracle over bounded authored cases; no general coding qualification'}]}
                else: result={**item,'checks':[{'key':'media_integrity','outcome':'error' if error else item['outcome'],'mandatory':True,'reason':'Isolated bounded native decode only'}]}
                result.update({'record_digest':row.fingerprint,'binding_digest':binding,'environment_errors':errors,'capability_qualified':False,'live_calls':False})
                job.result_key,job.result_digest=service.artifacts.put(pid,result)
                service.workbench._event(session,pid,'LocalEvaluationFinished',{'job_id':jid,'result_digest':job.result_digest,'state':job.state})
            return service._public(session,job)


def service_module_parser():
    from .local_evaluation import PARSER_DIGEST
    return PARSER_DIGEST


def main():
    parser=argparse.ArgumentParser(description='Run one bounded local code/media job; no provider calls')
    parser.add_argument('--project',required=True); parser.add_argument('--job',required=True)
    parser.add_argument('--actor',required=True); parser.add_argument('--drain',action='store_true')
    args=parser.parse_args()
    engine,sessions=database()
    if engine.dialect.name!='sqlite': raise RuntimeError('This operator composition refuses cloud/nonlocal databases')
    from .workbench import WorkbenchService
    # Use the existing context composition rather than inventing source authorization.
    from .execution import CreationService
    from .config import ExecutionPolicy
    store=LocalArtifacts(ROOT/'.local/artifacts')
    creation=CreationService(sessions,store,ExecutionPolicy())
    workbench=WorkbenchService(sessions,store,creation.context)
    sandbox=Sandbox()
    for _ in range(4 if args.drain else 1):
        result=step(workbench.local_evaluation,args.actor,args.project,args.job,sandbox)
        if result['state']!='queued': break
    print(json.dumps({'id':result['id'],'state':result['state'],'cursor':result['progress']['cursor'],
        'total':result['progress']['total'],'result_digest':result['result_digest'],'live_calls':False},indent=2))


if __name__=='__main__': main()
