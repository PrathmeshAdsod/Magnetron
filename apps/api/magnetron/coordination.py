"""Compiled internal roles and data-only handoffs, not customer-configured swarms.

No model, SDK, credential, arbitrary code, cross-project channel or permission
grant lives in an envelope. Future model outputs remain proposals to this policy.
"""
from typing import Literal
from pydantic import Field, model_validator
from .artifacts import digest
from .science_contracts import ScientificContract,Identifier,Sha256

Role=Literal['planner','calibrator','generator','evaluator','release_checker']
ROLE_CAPABILITIES={
    'planner':frozenset({'read_brief','read_coverage','propose_tasks'}),
    'calibrator':frozenset({'construct_authored_controls','read_control_references','evaluate_controls'}),
    'generator':frozenset({'read_task_input','read_bounded_context','construct_authored_candidate'}),
    'evaluator':frozenset({'read_candidate','read_evaluator_reference','evaluate_candidate'}),
    'release_checker':frozenset({'read_frozen_candidate','read_protected_reference','construct_authored_protected_control','evaluate_candidate','build_review_bundle'}),
}
DELEGATION={
    'planner':frozenset({'calibrator','generator','release_checker'}),
    'calibrator':frozenset(),
    'generator':frozenset({'evaluator'}),
    'evaluator':frozenset(),
    'release_checker':frozenset(),
}
POLICY={'version':'compiled-local-coordination-v1','step_records':1,'lease_seconds':90,'attempts_per_task':2,
    'max_tasks':200,'max_delegation_depth':2,'max_handoff_refs':4,'max_context_chars':6000,
    'live_tools':False,'can_grant_spend':False,'can_release_production':False,
    'roles':{k:sorted(v) for k,v in ROLE_CAPABILITIES.items()},'delegation':{k:sorted(v) for k,v in DELEGATION.items()}}


class HandoffRef(ScientificContract):
    project_id: Identifier
    key: str=Field(min_length=5,max_length=300)
    digest: Sha256
    access: Literal['task_input','candidate','evaluator_reference','protected_reference','control']
    @model_validator(mode='after')
    def scoped(self):
        if not self.key.startswith(self.project_id+'/') or '..' in self.key: raise ValueError('Handoff artifact must stay inside its project')
        return self


class AgentTask(ScientificContract):
    id: Identifier
    project_id: Identifier
    campaign_id: Identifier
    role: Role
    kind: Literal['plan','calibrate','generate','evaluate','release_recheck']
    binding_digest: Sha256
    parent_digest: Sha256 | None=None
    depth: int=Field(default=0,ge=0,le=2,strict=True)
    artifact_refs: tuple[HandoffRef,...]=Field(default=(),max_length=4,strict=False)
    # Opaque record locator; references and gold answers never enter a generator input.
    partition: Literal['development','preview','qualification','sealed']='development'
    case_id: str | None=Field(default=None,pattern=r'^[LAIVUTR][1-4]$')
    ordinal: int=Field(default=0,ge=0,le=10,strict=True)
    @model_validator(mode='after')
    def admitted(self):
        expected={'plan':'planner','calibrate':'calibrator','generate':'generator','evaluate':'evaluator','release_recheck':'release_checker'}
        if self.role!=expected[self.kind]: raise ValueError('Role cannot impersonate another stage')
        for ref in self.artifact_refs:
            if ref.project_id!=self.project_id: raise ValueError('Cross-project handoff denied')
            if self.role=='generator' and ref.access not in {'task_input'}: raise ValueError('Generators cannot receive targets, references or sealed answers')
            if ref.access=='protected_reference' and self.role!='release_checker': raise ValueError('Protected references belong to independent release checking')
        if self.role in {'generator','planner'} and self.partition in {'qualification','sealed'}:
            raise ValueError('Protected task construction/evaluation belongs to release checker')
        return self


def authorize(task,actor_role,capability):
    if actor_role!=task.role or capability not in ROLE_CAPABILITIES[actor_role]:
        raise ValueError('Compiled role/capability boundary denied this action')
    return True


def delegate(parent,child,produced_refs=()):
    if child.role not in DELEGATION[parent.role] or child.depth!=parent.depth+1:
        raise ValueError('Undeclared delegation or excessive depth')
    if (child.project_id,child.campaign_id,child.binding_digest)!=(parent.project_id,parent.campaign_id,parent.binding_digest):
        raise ValueError('Delegation cannot change the environment, project or approved binding')
    if child.parent_digest!=parent.fingerprint: raise ValueError('Handoff must pin its actual parent task')
    if parent.role=='generator':
        if child.partition!=parent.partition or child.case_id!=parent.case_id: raise ValueError('Handoff cannot relabel a purpose or task case')
        permitted={(r.key,r.digest) for r in produced_refs}
        if not child.artifact_refs or any(r.access!='candidate' or (r.key,r.digest) not in permitted for r in child.artifact_refs):
            raise ValueError('Evaluator can receive only the candidate actually produced by its parent')
    if parent.role=='planner' and child.role=='generator':
        permitted={(r.key,r.digest) for r in parent.artifact_refs if r.access=='task_input'}
        if not child.artifact_refs or any(r.access!='task_input' or (r.key,r.digest) not in permitted for r in child.artifact_refs):
            raise ValueError('Generator input must come from the approved planner input pack')
    return child


def decision(task,action,rationale,output_digest=None):
    if action not in {'complete','delegate','hold','reject'}: raise ValueError('Unknown internal decision')
    return {'task_id':task.id,'role':task.role,'task_digest':task.fingerprint,'binding_digest':task.binding_digest,
        'parent_digest':task.parent_digest,'action':action,'rationale':rationale,'output_digest':output_digest,
        'policy_digest':digest(POLICY),'authority':'compiled_local_fixture_executor_not_model_or_customer_claim'}
