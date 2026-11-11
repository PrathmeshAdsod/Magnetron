$ErrorActionPreference = 'Stop'
$workspacePath = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$parserPath = Join-Path $PSScriptRoot 'documents'
$endpoint = docker context inspect desktop-linux --format '{{.Endpoints.docker.Host}}'
if ($LASTEXITCODE -ne 0 -or $endpoint.Trim() -ne 'npipe:////./pipe/dockerDesktopLinuxEngine') { throw 'Refusing an unverified/remote Docker endpoint' }
$parserDigest = & (Join-Path $workspacePath '.venv/Scripts/python.exe') -c "import sys;sys.path.insert(0,'apps/api');from magnetron.document_policy import parser_digest;print(parser_digest())"
if ($LASTEXITCODE -ne 0) { throw 'Parser fingerprint failed' }
# Build context contains trusted parser/dependency files only, never customer documents.
docker --context desktop-linux build --pull=false --network=default --build-arg "PARSER_DIGEST=$($parserDigest.Trim())" -t magnetron-local-documents:v1 $parserPath
if ($LASTEXITCODE -ne 0) { throw 'Document image build failed' }
$imageId = docker --context desktop-linux image inspect magnetron-local-documents:v1 --format '{{.Id}}'
if ($LASTEXITCODE -ne 0) { throw 'Document image absent' }
$metadata = & (Join-Path $workspacePath '.venv/Scripts/python.exe') -c "import sys,json,hashlib;sys.path.insert(0,'apps/api');from magnetron.document_policy import POLICY;from magnetron.local_sandbox import POLICY as S;from magnetron.artifacts import digest;from pathlib import Path;print(json.dumps({'policy_digest':digest(POLICY),'sandbox_policy_digest':digest(S),'confinement_source_digest':hashlib.sha256(Path('apps/api/magnetron/local_sandbox.py').read_bytes()).hexdigest()}))"
if ($LASTEXITCODE -ne 0) { throw 'Policy fingerprint failed' }
$lock = $metadata | ConvertFrom-Json -AsHashtable
$lock.image_id = $imageId.Trim(); $lock.parser_digest = $parserDigest.Trim(); $lock.built_at = (Get-Date).ToUniversalTime().ToString('o')
$lock.scope = 'local isolated parsing; no OCR or model inference; not production hostile-parser certification'
$lock | ConvertTo-Json | Set-Content -Encoding utf8 (Join-Path $workspacePath 'config/local-documents.lock.json')
