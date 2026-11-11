"""Portable, deterministic local review ZIP. Protected rows and gold stay private."""
import hashlib
import io
import json
import zipfile
from .artifacts import canonical,digest


def build_bundle(pid,records,store,evidence,diagnostic=False):
    visible=[r for r in records if r.project_id==pid and r.partition in {'development','preview'} and not r.quarantined]
    if len(visible)>100: raise ValueError('Local bundle record budget exceeded')
    files={}; exported=[]
    for row in visible:
        assets={}
        for name,ref in row.artifacts.items():
            raw=store.read_bytes(pid,ref.key,ref.digest)
            if len(raw)!=ref.byte_size: raise ValueError('Export artifact size mismatch')
            filename='assets/'+ref.digest+'.bin'
            files[filename]=raw
            assets[name]={'path':filename,'sha256':ref.digest,'media_type':ref.media_type,'rights_basis':ref.rights_basis.model_dump(mode='json')}
        exported.append({'id':row.id,'family':row.family,'case_id':row.case_id,'group_ids':list(row.group_ids),
            'input':row.inputs,'target':row.target,'artifacts':assets,'evidence_class':'authored_local_review_not_qualified'})
    files['dataset.jsonl']=b''.join(canonical(v)+b'\n' for v in exported)
    files['evidence.json']=canonical(evidence)
    files['README.txt']=('Magnetron local '+('diagnostic' if diagnostic else 'review')+' delivery.\n'
        'Not a qualified training dataset or production release.\n'
        'Reference/gold annotations, qualification and sealed records are excluded.\n'
        'Preserve artifact rights/provenance and all evidence limitations.\n').encode()
    if sum(map(len,files.values()))>15_000_000 or len(files)>120: raise ValueError('Local bundle byte/file budget exceeded')
    manifest={'schema':'local-review-delivery-v1','project_id':pid,'record_count':len(exported),
        'diagnostic':diagnostic,'protected_records_excluded':sum(r.partition not in {'development','preview'} for r in records),
        'capability_qualified':False,'intended_use':'local_integration_review_only','files':{name:{'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)} for name,raw in sorted(files.items())}}
    files['manifest.json']=canonical(manifest)
    output=io.BytesIO()
    with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for name,raw in sorted(files.items()):
            info=zipfile.ZipInfo(name,date_time=(2026,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            archive.writestr(info,raw)
    return output.getvalue(),manifest


def verify_bundle(raw):
    if len(raw)>16_000_000: raise ValueError('Bundle byte budget exceeded')
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        names=archive.namelist()
        if len(names)>121 or len(set(names))!=len(names) or 'manifest.json' not in names: raise ValueError('Invalid bundle identities')
        if sum(v.file_size for v in archive.infolist())>16_000_000 or any(v.flag_bits&1 or v.file_size>15_000_000 for v in archive.infolist()): raise ValueError('Bundle allocation/encoding budget exceeded')
        manifest=json.loads(archive.read('manifest.json'))
        if manifest.get('schema')!='local-review-delivery-v1' or set(names)!={*manifest['files'],'manifest.json'}: raise ValueError('Bundle manifest differs')
        for name,ref in manifest['files'].items():
            if name.startswith('/') or '\\' in name or '..' in name.split('/'): raise ValueError('Unsafe bundle path')
            data=archive.read(name)
            if len(data)!=ref['bytes'] or hashlib.sha256(data).hexdigest()!=ref['sha256']: raise ValueError('Bundle integrity failed')
        return {'verified':True,'records':manifest['record_count'],'capability_qualified':False}
