import base64
import pytest
from magnetron.advanced.common import WorkRecord,EvidenceNeed
from magnetron.advanced.registry import construct
from magnetron.context_contracts import PlanInput,DocumentInput,FreezeContext,SourceReview
from magnetron.workbench_contracts import ImportDataset,GroundingReview,LocalAssetUpload
from magnetron.scope import DomainError
from test_execution import setup


def grounded(app,pid):
    context=app.state.context
    plan=context.save_plan('demoowner',pid,PlanInput(expected_sequence=0,mode='grounded',rationale='Check supplied fictional rules against an explicitly reviewed private source.',needs=[{'key':'returns','question':'What does the fictional restricted-return rule require?'}],jurisdiction='Fictional A',as_of='2026-11-07',max_age_hours=24,top_k=1,context_chars=1000))
    source=context.add_document('demoowner',pid,DocumentInput(plan_id=plan['id'],title='Authored restricted return policy',text='Fictional rule: restricted returns require escalation. This is an authored testing rule, not a real legal policy.',need_keys=['returns'],jurisdiction='Fictional A',effective_from='2026-01-01',rights_confirmed=True))
    context.review('demoowner',pid,source['id'],SourceReview(decision='approve',reason='Owner-reviewed authored source for local fixture evidence.'))
    snapshot=context.freeze('demoowner',pid,FreezeContext(plan_id=plan['id'],expected_snapshot_sequence=0))
    original=construct('L1',44,pid,'development',app.state.artifacts)
    row=WorkRecord.model_validate({**original.model_dump(mode='json'),'origin':'owner_supplied','reference_class':'owner_annotation',
        'evidence_needs':[{'key':'returns','query':'fictional restricted returns require escalation','claim':'Restricted fictional returns require escalation under the supplied rule.'}]})
    cp=app.state.workbench.import_dataset('demoowner',pid,ImportDataset(records=(row,),origin='owner_supplied',rights_confirmed=True))
    return row,cp,source,snapshot


def test_bounded_retrieval_does_not_become_semantic_support_without_exact_owner_annotation(setup):
    app,_,_,pid=setup
    row,cp,source,snapshot=grounded(app,pid)
    service=app.state.workbench
    assert service.records('demoowner',pid,cp['id'])['records'][0]['assessment']['gate']=='hold'
    program=service.input_program('demoowner',pid,cp['id'],row.id)
    assert program['target_included'] is False and program['reference_included'] is False
    assert program['context']['serialized_chars']<=1000 and len(program['context']['chunks'])<=1
    chunk=program['context']['chunks'][0]
    body=GroundingReview(checkpoint_id=cp['id'],row_id=row.id,record_digest=row.fingerprint,snapshot_id=snapshot['id'],need_key='returns',source_id=source['id'],source_digest=source['digest'],chunk_id=chunk['chunk_id'],exact_quote='restricted returns require escalation',relation='supports',rationale='Owner assertion matches the explicit fictional rule and scope.',confirm_owner_annotation=True)
    with pytest.raises(DomainError): service.source_review('demoowner',pid,body.model_copy(update={'exact_quote':'This sentence is not present in the source'}))
    result=service.source_review('demoowner',pid,body)
    assert result['evidence_status']=='owner_assertion_not_independent_qualification'
    assessed=service.records('demoowner',pid,cp['id'])['records'][0]['assessment']
    assert assessed['gate']=='pass' and not assessed['capability_qualified']
    service.source_review('demoowner',pid,body.model_copy(update={'relation':'contradicts'}))
    assert service.records('demoowner',pid,cp['id'])['records'][0]['assessment']['gate']=='fail'
    app.state.context.review('demoowner',pid,source['id'],SourceReview(decision='revoke',reason='Source eligibility revoked in an authored negative test.'))
    with pytest.raises(DomainError): service.input_program('demoowner',pid,cp['id'],row.id)


def test_local_asset_preservation_has_no_fetch_or_semantic_truth_claim(setup):
    app,_,_,pid=setup
    raw=b'Authored opaque source bytes, not a verified image'
    body=LocalAssetUpload(data_base64=base64.b64encode(raw).decode(),media_type='image/png',partition='development',rights_confirmed=True)
    result=app.state.workbench.upload_asset('demoowner',pid,body)
    assert result['inspection']=='not_performed' and not result['external_transmission']
    ref=result['artifact']; assert app.state.artifacts.read_bytes(pid,ref['key'],ref['digest'])==raw
    with pytest.raises(DomainError): app.state.workbench.upload_asset('demoowner',pid,body.model_copy(update={'data_base64':'https://private.internal/document'}))
