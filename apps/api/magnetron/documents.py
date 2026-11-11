"""Binary upload ledger. No binary parser, Docker invocation or network in the API."""
import base64
from copy import deepcopy
import time
from sqlalchemy import select
from .artifacts import digest
from .context_models import ContextPlan,ContextSource
from .db import Membership
from .document_models import DocumentJob
from .document_policy import POLICY,environment,engine
from .scope import DomainError


class DocumentService:
    def __init__(self,context):self.context=context;self.sessions=context.sessions;self.artifacts=context.artifacts

    def _job(self,s,actor,pid,jid,revision=None,current=False):
        self.context.scope(s,actor,pid,True)
        job=s.scalar(select(DocumentJob).where(DocumentJob.id==jid,DocumentJob.project_id==pid).with_for_update())
        if job is None:raise DomainError(404,'Document ingestion not found')
        if revision is not None and job.revision!=revision:raise DomainError(409,'Document job changed; refresh')
        if current:
            plan=self.context.plan(s,pid,job.plan_id);owner=s.get(Membership,(pid,job.requester))
            if not owner or owner.role!='owner' or job.binding_digest!=digest({'plan':plan.digest,'engine':engine(),'requester':job.requester}):
                raise DomainError(409,'Document plan, parser or requester authority changed; queue a renewed ingestion')
        return job

    def _public(self,job):
        data=job.data
        return {'id':job.id,'revision':job.revision,'state':job.state,'plan_id':job.plan_id,'filename':data['filename'],'format':data['format'],
            'original_digest':data['original']['digest'],'original_bytes':data['original']['byte_size'],'source_id':job.source_id,
            'attempts':data.get('attempts',0),'lease_until':data.get('lease_until',0),'missing_pages':data.get('document',{}).get('missing_pages',[]),
            'warnings':data.get('document',{}).get('warnings',[]),'last_error':data.get('last_error'),
            'extracted_chars':len(data.get('document',{}).get('text','')),'receipt':data.get('receipt'),
            'parser_ready':environment() is not None,'live_calls':False,'scope':'local extraction; original and source eligibility require owner review'}

    def overview(self,actor,pid):
        with self.sessions() as s:
            self.context.scope(s,actor,pid,True)
            jobs=s.scalars(select(DocumentJob).where(DocumentJob.project_id==pid).order_by(DocumentJob.created_at.desc()).limit(80)).all()
            return {'jobs':[self._public(j) for j in jobs],'policy':POLICY,'parser_ready':environment() is not None,'environment':environment()}

    def get(self,actor,pid,jid):
        with self.sessions() as s:return self._public(self._job(s,actor,pid,jid))

    def queue(self,actor,pid,body):
        if environment() is None:raise DomainError(409,'Build and pin the reviewed local document parser before admission')
        try:raw=base64.b64decode(body.data_base64,validate=True)
        except (ValueError,TypeError):raise DomainError(422,'Invalid original document encoding') from None
        if not 1<=len(raw)<=POLICY['max_bytes']:raise DomainError(422,'Original document exceeds the 4 MB envelope')
        with self.sessions.begin() as s:
            self.context.scope(s,actor,pid,True);plan=self.context.plan(s,pid,body.plan_id);self.context.validate_keys(plan,body.need_keys)
            original_key,original_sha=self.artifacts.put_bytes(pid,raw)
            metadata=body.model_dump(exclude={'text','data_base64','plan_id'})
            request=digest({'metadata':metadata,'original':original_sha,'plan':plan.digest,'engine':engine(),'requester':actor})
            old=s.scalar(select(DocumentJob).where(DocumentJob.project_id==pid,DocumentJob.request_digest==request))
            if old:return self._public(old)
            if len(s.scalars(select(DocumentJob.id).where(DocumentJob.project_id==pid,DocumentJob.plan_id==plan.id)).all())>=POLICY['max_jobs_per_plan']:raise DomainError(422,'Document plan job ceiling reached')
            binding=digest({'plan':plan.digest,'engine':engine(),'requester':actor})
            data={**metadata,'original':{'key':original_key,'digest':original_sha,'byte_size':len(raw)},'attempts':0,'uploaded_at':self.context.clock().isoformat(),
                'environment':environment(),'engine':engine(),'lease_token':None,'lease_until':0}
            job=DocumentJob(project_id=pid,plan_id=plan.id,requester=actor,binding_digest=binding,request_digest=request,data=data)
            s.add(job);s.flush();self.context.event(s,pid,'DocumentIngestionQueued',job_id=job.id,original_digest=original_sha,live_calls=False)
            return self._public(job)

    def control(self,actor,pid,jid,body,action):
        with self.sessions.begin() as s:
            job=self._job(s,actor,pid,jid,body.expected_revision,current=action=='recover');data=deepcopy(job.data)
            if action=='cancel':
                if job.state in {'review_ready','canceled'}:raise DomainError(409,'Completed/canceled job cannot be changed; review the source separately')
                job.state='canceled'
            else:
                if not (job.state=='held' or (job.state=='running' and data['lease_until']<time.time())):raise DomainError(409,'Only held errors or expired leases can be recovered')
                if data['attempts']>=POLICY['attempts']:raise DomainError(409,'Finite document attempt ceiling exhausted')
                job.state='queued'
            data.update(lease_token=None,lease_until=0);job.data=data;job.revision+=1
            self.context.event(s,pid,'DocumentIngestion'+action.title(),job_id=jid,state=job.state)
            return self._public(job)

    def complete_source(self,s,pid,job,document,transcript=None):
        if document['missing_pages'] or not 20<=len(document['text'])<=POLICY['max_chars']:raise ValueError('Incomplete extracted source cannot be admitted')
        attrs={k:job.data[k] for k in ('need_keys','jurisdiction','effective_from','effective_to','rights_confirmed')}
        attrs.update(original_artifact_key=job.data['original']['key'],original_artifact_digest=job.data['original']['digest'],original_kind=job.data['format'],
            acquisition='owner_supplied_local_parser',source_identity='owner_asserted_not_independently_verified',parser_environment=job.data['environment'],
            ingestion_id=job.id,extraction_fidelity='unqualified_original_review_required',warnings=document['warnings'])
        if transcript:attrs['transcript']=transcript
        source=self.context._source(s,pid,job.plan_id,job.data['title'],document['text'],'ingested_document',attrs,document['sections'])
        record=s.get(ContextSource,source['id']);record.attributes={**record.attributes,'captured_at':job.data['uploaded_at']}
        job.source_id=record.id;job.state='review_ready'

    def transcript(self,actor,pid,jid,body):
        with self.sessions.begin() as s:
            job=self._job(s,actor,pid,jid,body.expected_revision,current=True)
            if job.state!='needs_transcript' or body.original_digest!=job.data['original']['digest']:raise DomainError(409,'Use the exact original awaiting transcript')
            document=deepcopy(job.data['document']);replacements={p.page:p.text for p in body.pages};dispositions={p.page:p.disposition for p in body.pages}
            if set(replacements)!=set(document['missing_pages']):raise DomainError(422,'Transcribe every missing page exactly once; native text pages cannot be replaced')
            text='';sections=[]
            for section in document['sections']:
                part=replacements.get(section.get('page'),document['text'][section['start']:section['end']])
                if '\x00' in part:raise DomainError(422,'Transcript contains unsupported control bytes')
                if text and part:text+='\n'
                start=len(text);text+=part;sections.append({**section,'start':start,'end':len(text),'text_origin':('owner_reviewed_blank' if dispositions[section['page']]=='blank' else 'owner_transcript') if section.get('page') in replacements else 'native_extraction'})
            if not 20<=len(text)<=POLICY['max_chars']:raise DomainError(422,'Transcript exceeds normalized source envelope')
            key,sha=self.artifacts.put(pid,body.model_dump(mode='json'))
            document.update(text=text,sections=sections,missing_pages=[],status='extracted')
            self.complete_source(s,pid,job,document,{'key':key,'digest':sha,'method':body.method,'qualification':'owner_assertion_not_ocr_accuracy'})
            job.data={**job.data,'document':document};job.revision+=1
            self.context.event(s,pid,'DocumentTranscriptBound',job_id=jid,source_id=job.source_id,original_digest=body.original_digest)
            return self._public(job)

    def original(self,actor,pid,jid):
        with self.sessions() as s:
            job=self._job(s,actor,pid,jid);ref=job.data['original']
            try:return self.artifacts.read_bytes(pid,ref['key'],ref['digest'])
            except (ValueError,OSError):raise DomainError(409,'Original document missing or corrupt') from None
