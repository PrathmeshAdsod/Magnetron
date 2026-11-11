"""Snapshot-bound row retrieval and explicit owner claim/source annotations."""
import json
from sqlalchemy import select
from .advanced.common import check
from .artifacts import digest
from .context_models import ContextPlan,ContextSnapshot
from .platform_models import ResearchRecord
from .scope import DomainError,project_scope
from .db import Membership


def evidence_subject(row):
    return digest({'id':row.id,'project_id':row.project_id,'inputs':row.inputs,'assets':{k:v.model_dump(mode='json') for k,v in row.artifacts.items()},
        'needs':[n.model_dump(mode='json') for n in row.evidence_needs],'reference':row.reference,'reference_class':row.reference_class})


class SemanticEvidence:
    def __init__(self,sessions,context): self.sessions,self.context=sessions,context

    def retrieve(self,actor,pid,row,context):
        with self.sessions() as session:
            project_scope(session,actor,pid,edit=True)
            ready,reason=self.context.readiness(session,pid,context['snapshot_id'])
            if not ready: raise DomainError(409,reason)
            if not row.evidence_needs: return {'chunks':[],'need_chunk_ids':{},'covered_needs':[],'gaps':[],'serialized_chars':0,'semantic_support':'self_contained_explicit_contract'}
            snapshot=self.context.latest(session,ContextSnapshot,pid)
            plan=session.get(ContextPlan,snapshot.plan_id)
            return self.context.retrieve_many_in(session,pid,context['snapshot_id'],[(need.key,need.query) for need in row.evidence_needs])

    def assess(self,actor,pid,row,context):
        pack=self.retrieve(actor,pid,row,context)
        findings=[]; reviews=[]
        with self.sessions() as session:
            project_scope(session,actor,pid,edit=True)
            entries=session.scalars(select(ResearchRecord).where(ResearchRecord.project_id==pid,ResearchRecord.kind=='SemanticSourceAnnotation').order_by(ResearchRecord.sequence.desc())).all()
            for need in row.evidence_needs:
                review=next((e for e in entries if e.payload.get('claim_subject_digest')==evidence_subject(row) and e.payload['snapshot_id']==context['snapshot_id'] and e.payload['need_key']==need.key),None)
                if need.key in pack['gaps']: findings.append(check('source_'+need.key,'unknown','No bounded evidence covers this row obligation; research and review before repair')); continue
                if review is None: findings.append(check('source_'+need.key,'unknown','Retrieved text needs an explicit version-bound owner support/conflict annotation')); continue
                payload=review.payload
                reviewer=session.get(Membership,(pid,payload['owner_id']))
                if reviewer is None or reviewer.role!='owner': findings.append(check('source_'+need.key,'unknown','Annotation owner no longer has project authority')); continue
                eligible=set(pack.get('need_chunk_ids',{}).get(need.key,[]))
                chunk=next((c for c in pack['chunks'] if c['chunk_id'] in eligible and c['chunk_id']==payload['chunk_id'] and c['source_id']==payload['source_id'] and c['source_digest']==payload['source_digest']),None)
                valid=chunk is not None and payload['exact_quote'] in chunk['text']
                outcome='pass' if valid and payload['relation']=='supports' else 'fail' if valid and payload['relation']=='contradicts' else 'unknown'
                result=check('source_'+need.key,outcome,'Owner-asserted claim/source relationship; not independent factual or domain qualification')
                result['annotation_digest']=review.digest; findings.append(result); reviews.append(review.digest)
        return findings,{'snapshot_id':context['snapshot_id'],'pack_digest':digest(pack),'selected_chunk_ids':[c['chunk_id'] for c in pack['chunks']],
            'serialized_chars':pack['serialized_chars'],'gaps':pack['gaps'],'annotation_digests':reviews,'qualification':'owner_assertion_only'}
