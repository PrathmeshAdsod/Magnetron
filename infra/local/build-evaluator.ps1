$ErrorActionPreference = 'Stop'
$workspacePath = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$contextPath = Join-Path $PSScriptRoot 'evaluator'
# This directory contains only the reviewed Dockerfile and parser, never customer files.
$parserDigest = (Get-FileHash -LiteralPath (Join-Path $contextPath 'inspect_media.py') -Algorithm SHA256).Hash.ToLowerInvariant()
docker --context desktop-linux build --pull=false --network=default --build-arg "PARSER_DIGEST=$parserDigest" -t magnetron-local-media:v1 $contextPath
if ($LASTEXITCODE -ne 0) { throw 'Local image build failed' }
$images = @{}
foreach ($pair in @(@('python','python@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db'), @('javascript','node@sha256:ba849c60be29959425b8734d57b8b4b7d56f98edd9504c9af091d5281095a71e'), @('media','magnetron-local-media:v1'))) {
    $imageId = docker --context desktop-linux image inspect $pair[1] --format '{{.Id}}'
    if ($LASTEXITCODE -ne 0) { throw 'Reviewed local image absent; this script does not silently substitute images' }
    $images[$pair[0]] = $imageId.Trim()
}
$policyDigest = & (Join-Path $workspacePath '.venv/Scripts/python.exe') -c "import sys;sys.path.insert(0,'apps/api');from magnetron.local_sandbox import POLICY;from magnetron.artifacts import digest;print(digest(POLICY))"
if ($LASTEXITCODE -ne 0) { throw 'Policy digest failed' }
@{ images=$images; policy_digest=$policyDigest.Trim(); parser_digest=$parserDigest; scope='local-only; not a production hostile-code sandbox'; built_at=(Get-Date).ToUniversalTime().ToString('o') } | ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 (Join-Path $workspacePath 'config/local-evaluator.lock.json')
