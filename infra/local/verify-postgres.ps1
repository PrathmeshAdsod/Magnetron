$ErrorActionPreference = 'Stop'
$workspacePath = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$containerName = 'magnetron-pg-' + [guid]::NewGuid().ToString('N').Substring(0,12)
$env:POSTGRES_PASSWORD = [Convert]::ToBase64String([Security.Cryptography.RandomNumberGenerator]::GetBytes(32))
$testExit = 1
$postgresImage = 'postgres@sha256:123b17998ccaf47e53b502e8c6a1e79afd8f579c6f3eec83c563da026f957395'
try {
    $endpoint = docker context inspect desktop-linux --format '{{.Endpoints.docker.Host}}'
    if ($LASTEXITCODE -ne 0 -or $endpoint.Trim() -ne 'npipe:////./pipe/dockerDesktopLinuxEngine') { throw 'Refusing an unverified or remote Docker context' }
    # New disposable container only. No existing database, volume or cloud target.
    docker --context desktop-linux run --detach --rm --name $containerName --publish '127.0.0.1:55487:5432' --memory 512m --cpus 1 --tmpfs /var/lib/postgresql --env POSTGRES_PASSWORD --env POSTGRES_DB=magnetron_test $postgresImage | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Local PostgreSQL container did not start' }
    $ready = $false
    for ($attempt = 0; $attempt -lt 60; $attempt++) {
        docker --context desktop-linux exec $containerName pg_isready -h 127.0.0.1 -U postgres -d magnetron_test *> $null
        if ($LASTEXITCODE -eq 0) { $ready = $true; break }
        Start-Sleep -Seconds 1
    }
    if (-not $ready) { throw 'Disposable PostgreSQL did not become ready' }
    $encodedPassword = [Uri]::EscapeDataString($env:POSTGRES_PASSWORD)
    $env:MAGNETRON_TEST_POSTGRES_URL = 'postgresql+psycopg://postgres:' + $encodedPassword + '@127.0.0.1:55487/magnetron_test'
    Push-Location (Join-Path $workspacePath 'apps\api')
    try {
        & (Join-Path $workspacePath '.venv\Scripts\python.exe') -m pytest tests/test_postgres.py -q --tb=short --maxfail=1 --junitxml=../../docs/evidence/postgres-tests.xml
        $testExit = $LASTEXITCODE
    } finally { Pop-Location }
} finally {
    # Exact owned container name, no broad prune or unrelated resource mutation.
    if ($containerName -match '^magnetron-pg-[0-9a-f]{12}$') { docker --context desktop-linux rm --force $containerName *> $null }
    Remove-Item Env:POSTGRES_PASSWORD -ErrorAction SilentlyContinue
    Remove-Item Env:MAGNETRON_TEST_POSTGRES_URL -ErrorAction SilentlyContinue
}
exit $testExit
