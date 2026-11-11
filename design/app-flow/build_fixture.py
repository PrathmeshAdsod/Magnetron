"""Rebuild the authored UI fixture ZIP, using the exact displayed sample records."""
from pathlib import Path
import hashlib
import json
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parent
result = subprocess.run(['node','--input-type=module','-e',
    "import {records} from './screens.js'; console.log(JSON.stringify(records));"],
    cwd=ROOT, check=True, capture_output=True, encoding='utf-8')
samples = json.loads(result.stdout)
records = [{'record_id':r['id'], 'group_id':r['category'].lower().replace(' ','-'),
            'input':{'policy':r['policy'],'query':r['input']},'target':r['target'],
            'evidence_class':'authored_fixture_not_qualified'} for r in samples]
files = {
    'records.jsonl':'\n'.join(json.dumps(r,ensure_ascii=False) for r in records)+'\n',
    'schema.json':json.dumps({'schema_version':'prototype/v1','record_id':'string',
        'group_id':'string','input':{'policy':'string','query':'string'},'target':'string',
        'evidence_class':'authored_fixture_not_qualified'},indent=2),
    'splits.json':json.dumps({'status':'example_only','groups':{
        r['group_id']:name for r,name in zip(records,['development','preview','qualification_example_only'])},
        'limitation':'Three authored fixtures do not establish a statistically useful split or scientific qualification.'},indent=2),
    'evidence.md':'# Fixture evidence and limitations\n\nThree authored UI examples, not provider-generated data. No model calls, judge calibration, representative sampling, coverage study, privacy validation, fresh-case qualification, training or downstream evaluation was run. Scientific checks are not run. This package demonstrates file delivery and integrity only.\n',
    'usage.md':'# Fixture origin and use\n\nAuthored examples for Magnetron interface review, identical to the displayed sample inspector. Contains no customer source data or provider receipts. Do not label the fixtures scientifically qualified or execution-verified. Production requires an approved contract, current rights and eligibility, evidence and scoped export permissions.\n'
}
manifest={'release_id':'illustrative-fixture-v1','evidence_class':'authored_fixture_not_qualified',
          'record_count':len(records),'files':[{'path':name,'sha256':hashlib.sha256(text.encode()).hexdigest()} for name,text in files.items()]}
files['manifest.json']=json.dumps(manifest,indent=2)
destination=ROOT/'fixtures'
destination.mkdir(exist_ok=True)
with zipfile.ZipFile(destination/'dataset-fixture.zip','w',zipfile.ZIP_DEFLATED) as archive:
    for name,text in files.items():archive.writestr(name,text.encode('utf-8'))
with zipfile.ZipFile(destination/'dataset-fixture.zip') as archive:
    assert archive.testzip() is None
    for item in manifest['files']:
        assert hashlib.sha256(archive.read(item['path'])).hexdigest()==item['sha256']
    assert len(archive.read('records.jsonl').decode().splitlines())==3
(destination/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('Built 3 exact displayed fixtures; ZIP CRC, manifest hashes and record count passed.')
