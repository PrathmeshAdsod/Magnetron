"""Parser execution authority is compiled, never granted by a document or skill."""
import hashlib
import json
from pathlib import Path
from .artifacts import digest

ROOT=Path(__file__).resolve().parents[3]
POLICY={'version':'local-document-v1','max_bytes':4_000_000,'max_chars':200000,'max_pages':40,'max_sections':1000,
    'lease_seconds':90,'attempts':2,'max_jobs_per_plan':40,'inference':False,'network':False,'scope':'local_parser_not_hostile_multitenant_qualified'}


def parser_digest():
    root=ROOT/'infra/local/documents'
    return digest({name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in ('parse_document.py','requirements.txt','Dockerfile')})


def environment():
    path=ROOT/'config/local-documents.lock.json'
    if not path.is_file():return None
    config=json.loads(path.read_text(encoding='utf-8-sig'))
    if config['parser_digest']!=parser_digest() or config['policy_digest']!=digest(POLICY) or config['confinement_source_digest']!=hashlib.sha256(Path(__file__).with_name('local_sandbox.py').read_bytes()).hexdigest():return None
    return {k:config[k] for k in ('image_id','parser_digest','policy_digest','sandbox_policy_digest','confinement_source_digest')}


def engine():
    return digest({'environment':environment(),'policy':POLICY,'sources':{name:hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
        for name in ('documents.py','document_contracts.py','document_worker.py','document_policy.py','document_sandbox.py','context.py','retrieval.py')}})
