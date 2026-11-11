"""Bounded evidence preparation and lexical retrieval, with no network by default."""
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo
import json
import re
from sqlalchemy import select, update
from .artifacts import digest,canonical
from . import retrieval
from .db import Membership, Outbox
from .execution_models import SpecVersion
from .context_models import ContextPlan, ContextSource, ContextSnapshot, ContextBinding, SearchGrant, SearchJob
from .model_access.web_search import FixtureWebSearch, SearchRequest
from .scope import DomainError, project_scope
from .document_models import DocumentJob

def fields(record):
    return {c.name: getattr(record, c.name) for c in record.__table__.columns}

def chunks(text):
    """Exact original offsets; overlap is deduplicated by source quota at retrieval."""
    return [{"ordinal": i, "start": start, "end": min(start + 800, len(text)),
             "text": text[start:start + 800]} for i, start in enumerate(range(0, len(text), 700))]

def terms(text):
    return set(re.findall(r"[^\W_]{3,}", text.lower(), re.UNICODE))

class ContextService:
    def __init__(self, sessions, artifacts, search=None, clock=None):
        self.sessions, self.artifacts = sessions, artifacts
        self.search = search or FixtureWebSearch()
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        if not self.search.is_fixture:
            raise ValueError("Live search requires separately approved composition, pricing and data scope")

    def scope(self, s, actor, pid, write=False):
        return project_scope(s, actor, pid, owner=write, lock=write)

    def latest(self, s, model, pid):
        return s.scalar(select(model).where(model.project_id == pid).order_by(model.sequence.desc()).limit(1))

    def read(self, pid, key, checksum):
        try: return self.artifacts.read(pid, key, checksum)
        except (ValueError, FileNotFoundError):
            raise DomainError(409, "Evidence artifact missing or corrupt; context is held") from None

    def event(self, s, pid, kind, **payload):
        s.add(Outbox(project_id=pid, kind=kind, payload=payload))

    def plan(self, s, pid, plan_id):
        plan = self.latest(s, ContextPlan, pid)
        if not plan or plan.id != plan_id: raise DomainError(409, "Use the current context plan")
        spec = self.latest(s, SpecVersion, pid)
        if plan.spec_digest != (spec.digest if spec else None):
            raise DomainError(409, "Requirement changed; revise the context plan")
        return plan

    def save_plan(self, actor, pid, body):
        with self.sessions.begin() as s:
            self.scope(s, actor, pid, True)
            old = self.latest(s, ContextPlan, pid)
            if body.expected_sequence != (old.sequence if old else 0): raise DomainError(409, "Context plan changed; reload")
            spec = self.latest(s, SpecVersion, pid)
            payload = body.model_dump(exclude={"expected_sequence"})
            if date.fromisoformat(payload["as_of"]) > self.clock().astimezone(ZoneInfo(payload['timezone'])).date():
                raise DomainError(422, "Future facts cannot be verified by current evidence")
            plan = ContextPlan(project_id=pid, sequence=body.expected_sequence + 1, spec_digest=spec.digest if spec else None,
                               payload=payload, digest=digest({"plan": payload, "spec": spec.digest if spec else None}))
            s.add(plan); s.flush()
            self.event(s, pid, "ContextPlanVersioned", plan_id=plan.id, plan_digest=plan.digest)
            return fields(plan)

    def overview(self, actor, pid):
        with self.sessions() as s:
            self.scope(s, actor, pid)
            plan = self.latest(s, ContextPlan, pid)
            snapshot = self.latest(s, ContextSnapshot, pid)
            sources = s.scalars(select(ContextSource).where(ContextSource.project_id == pid).order_by(ContextSource.created_at.desc()).limit(40)).all()
            grants = s.scalars(select(SearchGrant).where(SearchGrant.project_id == pid).order_by(SearchGrant.id).limit(40)).all()
            jobs = s.scalars(select(SearchJob).where(SearchJob.project_id == pid).order_by(SearchJob.created_at.desc()).limit(40)).all()
            ready, reason = self.readiness(s, pid)
            return {"plan": fields(plan) if plan else None, "snapshot": fields(snapshot) if snapshot else None,
                    "sources": [fields(v) for v in sources], "grants": [fields(v) for v in grants], "searches": [fields(v) for v in jobs],
                    "ready": ready, "reason": reason, "retriever": retrieval.VERSION, "live_search": False,
                    "limits": {"documents_per_plan": 20, "document_chars": 24000, "chunk_chars": 800}}

    def add_document(self, actor, pid, body):
        with self.sessions.begin() as s:
            self.scope(s, actor, pid, True)
            plan = self.plan(s, pid, body.plan_id)
            self.validate_keys(plan, body.need_keys)
            attrs = body.model_dump(exclude={"text", "title", "plan_id"})
            return self._source(s, pid, plan.id, body.title, body.text, "private_document", attrs)

    def add_original(self,actor,pid,body):
        from .source_ingestion import normalize_original
        with self.sessions.begin() as s:
            self.scope(s,actor,pid,True)
            plan=self.plan(s,pid,body.plan_id)
            self.validate_keys(plan,body.need_keys)
            raw=body.text.encode('utf-8')
            try: normalized=normalize_original(raw,body.format)
            except (ValueError,UnicodeError): raise DomainError(422,'Original document cannot be safely normalized within this source contract') from None
            original_key,original_digest=self.artifacts.put_bytes(pid,raw,'text/html' if body.format=='html' else 'text/plain')
            attrs=body.model_dump(exclude={'text','title','plan_id'})
            attrs.update({k:v for k,v in normalized.items() if k!='text'})
            attrs.update(original_artifact_key=original_key,original_artifact_digest=original_digest,original_kind=body.format,
                acquisition='owner_supplied_not_fetched',source_identity='owner_asserted_not_independently_verified')
            return self._source(s,pid,plan.id,body.title,normalized['text'],'original_document',attrs)

    def validate_keys(self, plan, keys):
        if len(keys) != len(set(keys)) or set(keys) - {n["key"] for n in plan.payload["needs"]}:
            raise DomainError(422, "Evidence must map to unique information needs in this plan")

    def _source(self, s, pid, plan_id, title, text, kind, attrs,sections=None):
        if len(s.scalars(select(ContextSource.id).where(ContextSource.project_id == pid, ContextSource.plan_id == plan_id)).all()) >= 20:
            raise DomainError(422, "This bounded context plan is full; narrow the evidence scope")
        attrs = {**attrs, "captured_at": self.clock().isoformat()}
        key, checksum = self.artifacts.put(pid, {"text": text, "chunks": retrieval.chunk_document(text,sections), "sections":sections or [], "kind": kind, "citations": attrs.get("citations", [])})
        source = ContextSource(project_id=pid, plan_id=plan_id, title=title, kind=kind, artifact_key=key, digest=checksum, attributes=attrs)
        s.add(source); s.flush()
        self.event(s, pid, "ContextSourceCaptured", source_id=source.id, source_digest=checksum, evidence_class=kind)
        return fields(source)

    def source(self, actor, pid, sid):
        with self.sessions() as s:
            self.scope(s, actor, pid)
            source = s.scalar(select(ContextSource).where(ContextSource.project_id == pid, ContextSource.id == sid))
            if not source: raise DomainError(404, "Source not found")
            return {**fields(source), **self.read(pid, source.artifact_key, source.digest)}

    def review(self, actor, pid, sid, body):
        with self.sessions.begin() as s:
            self.scope(s, actor, pid, True)
            source = s.scalar(select(ContextSource).where(ContextSource.project_id == pid, ContextSource.id == sid))
            if not source: raise DomainError(404, "Source not found")
            if source.status == "revoked": raise DomainError(409, "Revoked sources cannot be reactivated; import a reviewed replacement")
            if source.kind=='ingested_document' and body.decision=='approve' and not body.confirm_original_review:
                raise DomainError(422,'Inspect the original and normalized text; explicitly acknowledge extraction limits before source approval')
            self.read(pid, source.artifact_key, source.digest)
            source.status = {"approve": "approved", "quarantine": "quarantined", "revoke": "revoked"}[body.decision]
            source.attributes = {**source.attributes, "review": {"actor": actor, "reason": body.reason, "at": self.clock().isoformat()}}
            self.event(s, pid, "ContextSourceReviewed", source_id=sid, status=source.status)
            return fields(source)

    def eligibility(self, source, plan,session=None):
        a, p = source.attributes, plan.payload
        if source.status != "approved": return "Source is not approved"
        if source.kind=='ingested_document':
            from .document_policy import environment
            current_parser=environment()
            if current_parser is None or a.get('parser_environment')!=current_parser:
                return 'Document parser/image/policy changed; re-ingest and review a replacement source'
        if session is not None:
            reviewer=session.get(Membership,(source.project_id,a.get('review',{}).get('actor')))
            if reviewer is None or reviewer.role!='owner':return 'Source reviewer no longer has owner authority'
        if a.get('original_artifact_key'):
            try:self.artifacts.read_bytes(source.project_id,a['original_artifact_key'],a['original_artifact_digest'])
            except (ValueError,OSError,KeyError):return 'Original source bytes missing or corrupt; replace or quarantine the source'
        if a.get("jurisdiction", "").casefold() != p["jurisdiction"].casefold(): return "Jurisdiction mismatch"
        if a.get("effective_from", "9999") > p["as_of"] or (a.get("effective_to") and a["effective_to"] < p["as_of"]): return "Outside effective period"
        stamp = a.get("captured_at")
        if not stamp or (self.clock() - datetime.fromisoformat(stamp)).total_seconds() > p["max_age_hours"] * 3600: return "Source capture is stale; rechecking a box does not refresh evidence"
        return None

    def freeze(self, actor, pid, body):
        with self.sessions.begin() as s:
            self.scope(s, actor, pid, True)
            plan = self.plan(s, pid, body.plan_id)
            prior = self.latest(s, ContextSnapshot, pid)
            pending=s.scalar(select(DocumentJob.id).where(DocumentJob.project_id==pid,DocumentJob.plan_id==plan.id,DocumentJob.state.not_in(['review_ready','canceled','rejected','superseded'])))
            if pending:raise DomainError(409,'Resolve or cancel incomplete document ingestion before freezing the evidence snapshot')
            if body.expected_snapshot_sequence != (prior.sequence if prior else 0): raise DomainError(409, "Evidence snapshot changed; reload")
            sources = s.scalars(select(ContextSource).where(ContextSource.project_id == pid, ContextSource.plan_id == plan.id, ContextSource.status == "approved").order_by(ContextSource.id)).all()
            for src in sources:
                issue = self.eligibility(src, plan,s)
                if issue: raise DomainError(409, issue + "; quarantine or replace the source before freezing")
                self.read(pid, src.artifact_key, src.digest)
            missing = {n["key"] for n in plan.payload["needs"]} - {k for src in sources for k in src.attributes["need_keys"]}
            if missing: raise DomainError(409, "Missing reviewed evidence for: " + ", ".join(sorted(missing)))
            try:index=retrieval.make_index([(src,self.read(pid,src.artifact_key,src.digest)) for src in sources],{'aliases':plan.payload.get('retrieval_aliases',[])})
            except ValueError as exc:raise DomainError(422,str(exc)) from None
            key, checksum = self.artifacts.put(pid, {"plan_id": plan.id, "plan_digest": plan.digest, "spec_digest": plan.spec_digest,
                "sources": [{"id": src.id, "digest": src.digest, "artifact_key": src.artifact_key,"metadata_digest":digest(src.attributes)} for src in sources],
                "retriever": retrieval.VERSION,"retrieval_index":index, "semantic_validation": "not_measured"})
            snapshot = ContextSnapshot(project_id=pid, plan_id=plan.id, sequence=body.expected_snapshot_sequence + 1, artifact_key=key, digest=checksum)
            s.add(snapshot); s.flush()
            self.event(s, pid, "ContextSnapshotFrozen", snapshot_id=snapshot.id, context_digest=checksum)
            return fields(snapshot)

    def readiness(self, s, pid, snapshot_id=None):
        snapshot = self.latest(s, ContextSnapshot, pid)
        if not snapshot or (snapshot_id and snapshot.id != snapshot_id): return False, "Freeze a current reviewed evidence snapshot before research"
        try: plan = self.plan(s, pid, snapshot.plan_id)
        except DomainError as e: return False, e.message
        content = self.read(pid, snapshot.artifact_key, snapshot.digest)
        index=content.get('retrieval_index')
        if index and (index['engine_digest']!=retrieval.ENGINE or index['index_digest']!=digest(index['chunks'])):
            return False,'Retrieval implementation/index changed; review and freeze a new source snapshot'
        for ref in content["sources"]:
            src = s.scalar(select(ContextSource).where(ContextSource.project_id == pid, ContextSource.id == ref["id"]))
            if not src or src.digest != ref["digest"]: return False, "Evidence version is unavailable"
            if ref.get('metadata_digest') and ref['metadata_digest']!=digest(src.attributes):return False,'Source metadata or review changed; freeze a renewed evidence snapshot'
            issue = self.eligibility(src, plan,s)
            if issue: return False, issue
            self.read(pid, src.artifact_key, src.digest)
        return True, "Evidence scope reviewed; semantic correctness remains unqualified"

    def bind(self, s, pid, workflow_id):
        ready, reason = self.readiness(s, pid)
        if not ready: raise DomainError(409, reason)
        snap = self.latest(s, ContextSnapshot, pid)
        binding = ContextBinding(project_id=pid, workflow_id=workflow_id, snapshot_id=snap.id, digest=snap.digest)
        s.add(binding); s.flush()
        return binding

    def binding(self, s, pid, workflow_id):
        return s.scalar(select(ContextBinding).where(ContextBinding.project_id == pid, ContextBinding.workflow_id == workflow_id))

    def current_binding(self, s, pid, workflow_id):
        binding = self.binding(s, pid, workflow_id)
        return binding is not None and self.readiness(s, pid, binding.snapshot_id)[0]

    def retrieve_in(self, s, pid, snapshot_id, need_key, query,_prepared=None):
        if _prepared is None:
            ready, reason = self.readiness(s, pid, snapshot_id)
            if not ready: raise DomainError(409, reason)
            snap = self.latest(s, ContextSnapshot, pid)
            plan = self.plan(s, pid, snap.plan_id)
            content = self.read(pid, snap.artifact_key, snap.digest)
        else:snap,plan,content=_prepared
        if need_key not in {n["key"] for n in plan.payload["needs"]}: raise DomainError(422, "Unknown information need")
        if content.get('retrieval_index'):
            index=content['retrieval_index'];candidates=retrieval.rank(index,need_key,query)
            selected=retrieval.select_chunks(candidates,plan.payload['top_k'],plan.payload['context_chars'])
            return {'status':'retrieved_unqualified' if selected else 'evidence_gap','snapshot_id':snap.id,'context_digest':snap.digest,
                'need_key':need_key,'chunks':selected,'serialized_chunk_chars':len(canonical(selected).decode()),'budget_chars':plan.payload['context_chars'],
                'retriever':retrieval.VERSION,'retriever_digest':retrieval.ENGINE,'index_digest':index['index_digest'],
                'candidate_count':len(candidates),'omitted_by_budget_or_diversity':len(candidates)-len(selected),
                'semantic_support':'not_measured','automatic_web_call':False}
        candidates, query_terms = [], terms(query)
        for ref in content["sources"]:
            src = s.scalar(select(ContextSource).where(ContextSource.id == ref["id"], ContextSource.project_id == pid))
            if need_key not in src.attributes["need_keys"]: continue
            doc = self.read(pid, src.artifact_key, src.digest)
            for chunk in doc["chunks"]:
                score = len(query_terms & terms(chunk["text"]))
                if score:
                    candidates.append({**chunk, "source_id": src.id, "source_title": src.title, "source_digest": src.digest,
                        "chunk_id": f'{src.id}:{chunk["ordinal"]}', "kind": src.kind, "citations": doc["citations"], "score": score})
        candidates.sort(key=lambda c: (-c["score"], c["source_id"], c["ordinal"]))
        selected, used, per_source = [], 0, {}
        for c in candidates:
            # Exact chunks only. Budget counts serialized provenance as well as text.
            size = len(json.dumps(c, ensure_ascii=False))
            if len(selected) == plan.payload["top_k"]: break
            if per_source.get(c["source_id"], 0) >= 2 or used + size > plan.payload["context_chars"]: continue
            selected.append(c); used += size; per_source[c["source_id"]] = per_source.get(c["source_id"], 0) + 1
        return {"status": "retrieved_unqualified" if selected else "evidence_gap", "snapshot_id": snap.id, "context_digest": snap.digest,
                "need_key": need_key, "chunks": selected, "serialized_chunk_chars": used, "budget_chars": plan.payload["context_chars"],
                "retriever": "bounded_lexical_v1", "semantic_support": "not_measured", "automatic_web_call": False}

    def retrieve(self, actor, pid, body):
        with self.sessions() as s:
            self.scope(s, actor, pid)
            return self.retrieve_in(s, pid, body.snapshot_id, body.need_key, body.query)

    def retrieve_many_in(self,s,pid,snapshot_id,requests,budget=None):
        ready,reason=self.readiness(s,pid,snapshot_id)
        if not ready:raise DomainError(409,reason)
        snap=self.latest(s,ContextSnapshot,pid);plan=self.plan(s,pid,snap.plan_id)
        cap=min(plan.payload['context_chars'],budget or plan.payload['context_chars']);top_k=plan.payload['top_k']
        prepared=(snap,plan,self.read(pid,snap.artifact_key,snap.digest))
        packs=[self.retrieve_in(s,pid,snapshot_id,key,query,_prepared=prepared) for key,query in requests]
        selected=[];seen=set()
        # First serve each obligation once, then fill remaining slots fairly.
        for rank in range(top_k):
            for pack in packs:
                if rank>=len(pack['chunks']):continue
                chunk=pack['chunks'][rank]
                if chunk['chunk_id'] in seen:continue
                if len(selected)<top_k and len(canonical([*selected,chunk]).decode())<=cap:
                    selected.append(chunk);seen.add(chunk['chunk_id'])
        covered=[p['need_key'] for p in packs if any(c['chunk_id'] in seen for c in p['chunks'])]
        need_chunks={p['need_key']:[c['chunk_id'] for c in p['chunks'] if c['chunk_id'] in seen] for p in packs}
        return {'chunks':selected,'need_chunk_ids':need_chunks,'covered_needs':covered,'gaps':[key for key,_ in requests if key not in covered],
            'serialized_chars':len(canonical(selected).decode()),'budget_chars':cap,'top_k':top_k,'snapshot_id':snap.id,'snapshot_digest':snap.digest,
            'semantic_support':'retrieval_is_not_entailment','automatic_web_call':False,'retriever':packs[0]['retriever'] if packs else retrieval.VERSION}

    def row_context(self, s, pid, workflow_id, query):
        binding = self.binding(s, pid, workflow_id)
        if not binding: raise DomainError(409, "Workflow lacks a context snapshot")
        snap = self.latest(s, ContextSnapshot, pid)
        plan = self.plan(s, pid, snap.plan_id)
        pack=self.retrieve_many_in(s,pid,binding.snapshot_id,[(n['key'],query+' '+n['question']) for n in plan.payload['needs']])
        if pack['gaps']:raise DomainError(409,'Evidence gap or shared context budget cannot cover all row needs; research/review or narrow the task')
        return {**pack,'context_digest':binding.digest,'serialized_chunk_chars':pack['serialized_chars'],'mode':plan.payload['mode']}

    def authorize_search(self, actor, pid, body):
        with self.sessions.begin() as s:
            self.scope(s, actor, pid, True)
            plan = self.plan(s, pid, body.plan_id)
            if not plan.payload["allowed_domains"]: raise DomainError(422, "Set the public source domain scope before search")
            grant = SearchGrant(project_id=pid, plan_id=plan.id, authorized_by=actor, ceiling=body.ceiling, allow_row_gaps=body.allow_row_gaps)
            s.add(grant); s.flush()
            self.event(s, pid, "FixtureSearchAuthorized", grant_id=grant.id, ceiling=body.ceiling, unit="fixture_search_call")
            return fields(grant)

    def _grant(self, s, pid, gid):
        grant = s.scalar(select(SearchGrant).where(SearchGrant.project_id == pid, SearchGrant.id == gid))
        if not grant: raise DomainError(404, "Search scope not found")
        self.plan(s, pid, grant.plan_id)
        owner = s.get(Membership, (pid, grant.authorized_by))
        if grant.revoked or not owner or owner.role != "owner": raise DomainError(409, "Search authorization is no longer valid")
        return grant

    def queue_search(self, actor, pid, body):
        with self.sessions.begin() as s:
            self.scope(s, actor, pid, True)
            grant = self._grant(s, pid, body.grant_id)
            plan = self.plan(s, pid, grant.plan_id)
            self.validate_keys(plan, [body.need_key])
            if body.row_reference and not grant.allow_row_gaps: raise DomainError(403, "Row-gap searches are outside this scope")
            # Repeated equivalent gaps reuse the same logical search and reservation.
            checksum = digest({"query": " ".join(body.public_query.casefold().split()), "need": body.need_key})
            old = s.scalar(select(SearchJob).where(SearchJob.grant_id == grant.id, SearchJob.project_id == pid, SearchJob.query_digest == checksum))
            if old: return fields(old)
            if s.execute(update(SearchGrant).where(SearchGrant.id == grant.id, SearchGrant.spent + SearchGrant.reserved + 1 <= SearchGrant.ceiling).values(reserved=SearchGrant.reserved + 1)).rowcount != 1:
                raise DomainError(409, "Search ceiling reached; no additional call admitted")
            job = SearchJob(project_id=pid, grant_id=grant.id, query_digest=checksum, payload=body.model_dump(exclude={"grant_id"}))
            s.add(job); s.flush()
            self.event(s, pid, "FixtureSearchRequested", operation_id=job.id, grant_id=grant.id)
            return fields(job)

    def work_search(self, actor, pid, jid):
        if not self.search.is_fixture:
            raise DomainError(403, "Live search has no approved deployment composition or monetary scope")
        with self.sessions.begin() as s:
            self.scope(s, actor, pid, True)
            job = s.scalar(select(SearchJob).where(SearchJob.id == jid, SearchJob.project_id == pid))
            if not job: raise DomainError(404, "Search operation not found")
            if job.status != "queued": return {"status": job.status, "provider_called": False}
            grant = self._grant(s, pid, job.grant_id)
            plan = self.plan(s, pid, grant.plan_id)
            if s.execute(update(SearchJob).where(SearchJob.id == jid, SearchJob.status == "queued").values(status="executing", lease_expires=int(self.clock().timestamp()) + 120)).rowcount != 1:
                return {"status": "already_claimed", "provider_called": False}
            request = SearchRequest(jid, job.payload["public_query"], tuple(plan.payload["allowed_domains"]))
        try:
            receipt = self.search.search(request)
            if receipt.evidence_class != "authored_search_fixture_not_web" or receipt.usage != {"fixture_units": 1}:
                raise ValueError("Receipt is not the admitted fixture operation")
            with self.sessions.begin() as s:
                self.scope(s, actor, pid, True)
                job = s.get(SearchJob, jid)
                if job.status != "executing": raise DomainError(409, "Search lease was reconciled; preserve the late receipt for manual review")
                grant = s.get(SearchGrant, job.grant_id)
                plan = s.get(ContextPlan, grant.plan_id)
                # Capture output even if authorization was revoked after submission; hold it.
                source = self._source(s, pid, plan.id, "Authored search fixture · review required", receipt.note, "authored_search_fixture",
                    {"need_keys": [job.payload["need_key"]], "jurisdiction": plan.payload["jurisdiction"], "effective_from": plan.payload["as_of"],
                     "effective_to": None, "rights_confirmed": True, "citations": list(receipt.citations), "consulted_urls": list(receipt.consulted_urls),
                     "response_id": receipt.response_id, "observed_model": receipt.observed_model, "evidence_class": receipt.evidence_class})
                latest = self.latest(s, ContextPlan, pid)
                eligible = latest.id == plan.id and not grant.revoked
                job.source_id, job.status = source["id"], "pending_review" if eligible else "quarantined"
                if not eligible:
                    s.get(ContextSource, source["id"]).status = "quarantined"
                s.execute(update(SearchGrant).where(SearchGrant.id == grant.id, SearchGrant.reserved >= 1).values(reserved=SearchGrant.reserved - 1, spent=SearchGrant.spent + 1))
                self.event(s, pid, "FixtureSearchCaptured", operation_id=jid, source_id=source["id"], evidence_class=receipt.evidence_class)
                return {"status": job.status, "provider_called": True, "source_id": job.source_id}
        except Exception:
            with self.sessions.begin() as s:
                self.scope(s, actor, pid, True)
                job = s.get(SearchJob, jid)
                if job.status == "executing": job.status = "unknown"
                self.event(s, pid, "SearchOutcomeUnknown", operation_id=jid, automatic_retry=False)
            return {"status": "unknown", "provider_called": True}

    def revoke_search(self, actor, pid, gid):
        with self.sessions.begin() as s:
            self.scope(s, actor, pid, True)
            grant = s.scalar(select(SearchGrant).where(SearchGrant.project_id == pid, SearchGrant.id == gid))
            if not grant: raise DomainError(404, "Search scope not found")
            grant.revoked = True
            count = 0
            for job in s.scalars(select(SearchJob).where(SearchJob.project_id == pid, SearchJob.grant_id == gid, SearchJob.status == "queued")):
                job.status = "canceled"; count += 1
            grant.reserved -= count
            self.event(s, pid, "SearchScopeRevoked", grant_id=gid, canceled=count)
            return fields(grant)

    def recover_searches(self, actor, pid):
        with self.sessions.begin() as s:
            self.scope(s, actor, pid, True)
            count = 0
            for job in s.scalars(select(SearchJob).where(SearchJob.project_id == pid, SearchJob.status == "executing", SearchJob.lease_expires < int(self.clock().timestamp()))):
                job.status = "unknown"; count += 1
            self.event(s, pid, "SearchLeasesRecovered", unknown_operations=count, automatic_retry=False)
            return {"unknown_operations": count, "automatic_retry": False, "reserved_exposure_preserved": True}
