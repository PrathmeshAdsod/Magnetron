"""Offline local-development recovery copies; never activates restored workers.

Contains private data if the source does. Keep it on approved local storage.
Hashes detect corruption, not malicious replacement of the entire manifest.
No Neon/R2 backup or production recovery claim follows from this utility.
"""
import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import time
import io
import zipfile

from .artifacts import canonical

KEY = re.compile(r'([A-Za-z0-9]{1,64})/([a-f0-9]{64})\.(json|bin)')
MAX_BYTES = 256_000_000


def regular(path):
    if path.is_symlink() or path.is_junction() or not path.is_file():
        raise ValueError('Recovery copies accept regular files only')


def checksum(path):
    regular(path)
    if path.stat().st_size > MAX_BYTES: raise ValueError('Local recovery byte limit exceeded')
    with path.open('rb') as handle: return hashlib.file_digest(handle, 'sha256').hexdigest()


def inspect_database(path, keys, artifact_root):
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as database:
        if database.execute('PRAGMA integrity_check').fetchall()!=[('ok',)] or database.execute('PRAGMA foreign_key_check').fetchall():
            raise ValueError('Recovery database failed integrity checks')
        tables={r[0] for r in database.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {'projects','principals','project_memberships','outbox','checkpoints'}<=tables:
            raise ValueError('Not a supported local Magnetron database')
        for table in sorted(tables):
            if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',table): raise ValueError('Unsupported table identifier')
            cursor=database.execute('SELECT * FROM "'+table+'"')
            names=[r[0] for r in cursor.description]
            for row in cursor:
                pid=row[names.index('project_id')] if 'project_id' in names else None
                for column,item in zip(names,row):
                    if not isinstance(item,str): continue
                    if table=='dataset_campaigns' and column=='data':
                        value=json.loads(item)
                        if 'delivery_manifest' in value:
                            # ZIP member paths are not database artifact keys. Exempt only
                            # a manifest proven identical to its scoped, verified ZIP.
                            from .delivery_bundle import verify_bundle
                            ref=value.get('delivery_ref',{});match=KEY.fullmatch(ref.get('key',''))
                            if match is None or match[1]!=pid or ref['key'] not in keys or match[2]!=ref.get('digest'):
                                raise ValueError('Recovery delivery references missing or differently scoped bytes')
                            raw=(artifact_root/ref['key']).read_bytes();verify_bundle(raw)
                            with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                                manifest=json.loads(archive.read('manifest.json'))
                            if manifest.get('project_id')!=pid or canonical(manifest)!=canonical(value['delivery_manifest']):
                                raise ValueError('Recovery delivery manifest differs from its verified ZIP')
                            value.pop('delivery_manifest')
                            item=json.dumps(value)
                    for found in KEY.finditer(item):
                        if found[0] not in keys or (pid is not None and found[1]!=pid):
                            raise ValueError('Recovery database references missing or differently scoped bytes')


def verify(bundle):
    bundle=Path(bundle).resolve(strict=True)
    metadata=bundle/'snapshot.json'; regular(metadata)
    if metadata.stat().st_size>2_000_000: raise ValueError('Recovery manifest exceeds policy')
    value=json.loads(metadata.read_text(encoding='utf-8'))
    if value.get('schema_version')!='local-recovery-v1' or not isinstance(value.get('artifacts'),dict) or len(value['artifacts'])>10000:
        raise ValueError('Unsupported recovery manifest')
    if checksum(bundle/'state.db')!=value['database_sha256']: raise ValueError('Recovery database digest differs')
    total=(bundle/'state.db').stat().st_size
    artifact_root=bundle/'artifacts'
    if artifact_root.is_symlink() or artifact_root.is_junction() or not artifact_root.is_dir():
        raise ValueError('Unsupported recovery artifact root')
    for key,expected in value['artifacts'].items():
        if not KEY.fullmatch(key) or expected!=KEY.fullmatch(key)[2]: raise ValueError('Invalid artifact manifest identity')
        path=bundle/'artifacts'/key
        if path.parent.is_symlink() or path.parent.is_junction() or not path.resolve().is_relative_to(bundle/'artifacts') or checksum(path)!=expected:
            raise ValueError('Recovery artifact digest differs')
        total+=path.stat().st_size
        if total>MAX_BYTES: raise ValueError('Local recovery total byte limit exceeded')
    inspect_database(bundle/'state.db',set(value['artifacts']),artifact_root)
    return {'verified':True,'artifact_count':len(value['artifacts']),'bytes':total,
        'evidence_class':'local_recovery_only','workers_activated':False}


def snapshot(database_path,artifact_root,destination):
    regular(Path(database_path)); source=Path(database_path).resolve(strict=True)
    original_root=Path(artifact_root)
    if original_root.is_symlink() or original_root.is_junction(): raise ValueError('Linked artifact roots are not supported')
    root=original_root.resolve(strict=True)
    target=Path(destination).absolute()
    if target.exists() or target.is_symlink() or target.resolve().is_relative_to(root):
        raise ValueError('Use a new destination outside the source artifacts')
    target.mkdir(parents=False,exist_ok=False)
    (target/'artifacts').mkdir()
    # A failed copy remains a private incomplete directory; never erase source data.
    deadline=time.monotonic()+30
    def progress(*_):
        if time.monotonic()>deadline: raise TimeoutError('Local database snapshot exceeded time limit')
    with closing(sqlite3.connect(source.as_uri()+'?mode=ro',uri=True)) as incoming, closing(sqlite3.connect(target/'state.db')) as outgoing:
        incoming.backup(outgoing,pages=256,progress=progress,sleep=0.01)
    hashes={}; total=(target/'state.db').stat().st_size
    for project in root.iterdir():
        if project.is_symlink() or project.is_junction() or not project.is_dir() or not re.fullmatch('[A-Za-z0-9]{1,64}',project.name):
            raise ValueError('Unexpected artifact directory')
        for path in project.iterdir():
            regular(path)
            key=path.relative_to(root).as_posix()
            match=KEY.fullmatch(key)
            if not match: raise ValueError('Unexpected artifact filename')
            total+=path.stat().st_size
            if len(hashes)>=10000 or total>MAX_BYTES: raise ValueError('Local recovery copy exceeds bounds')
            data=path.read_bytes(); observed=hashlib.sha256(data).hexdigest()
            if observed!=match[2]: raise ValueError('Source artifact is corrupt')
            copied=target/'artifacts'/key; copied.parent.mkdir(exist_ok=True,parents=True)
            with copied.open('xb') as handle: handle.write(data)
            hashes[key]=observed
    (target/'snapshot.json').write_bytes(canonical({'schema_version':'local-recovery-v1','database_sha256':checksum(target/'state.db'),
        'artifacts':hashes,'production_recovery_qualified':False,'activation':'inspection_only'}))
    return verify(target)


def restore_copy(bundle,destination):
    # Verify before making a new, independently inspectable restore. Never overwrite.
    verify(bundle)
    bundle=Path(bundle).resolve(strict=True)
    return snapshot(bundle/'state.db',bundle/'artifacts',destination)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    backup=sub.add_parser('snapshot'); backup.add_argument('database'); backup.add_argument('artifacts'); backup.add_argument('destination')
    check=sub.add_parser('verify'); check.add_argument('bundle')
    restore=sub.add_parser('restore-copy'); restore.add_argument('bundle'); restore.add_argument('destination')
    args=parser.parse_args()
    if args.command=='snapshot': result=snapshot(args.database,args.artifacts,args.destination)
    elif args.command=='verify': result=verify(args.bundle)
    else: result=restore_copy(args.bundle,args.destination)
    print(json.dumps(result,indent=2))
