param([switch]$WithDevOps)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) { throw 'Install Docker Desktop, start it, then rerun this script.' }
if (-not (Test-Path .env)) {
    $bytes = New-Object byte[] 32
    [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
    $password = [Convert]::ToBase64String($bytes)
    [IO.File]::WriteAllText((Join-Path $PSScriptRoot '.env'), "ADMIN_PASSWORD=$password`nPUBLIC_ORIGIN=http://localhost:8000`n")
}
docker compose up --build -d
if ($LASTEXITCODE -ne 0) { throw 'Docker startup failed. Read the output above.' }
Start-Process 'http://localhost:8000'
Write-Host 'Your private administrator password is inside .env. Do not show it in the video.'
if ($WithDevOps) {
    docker compose -f devops/compose.yaml up --build -d
    if ($LASTEXITCODE -ne 0) { throw 'DevOps stack startup failed.' }
    Write-Host 'Jenkins: http://localhost:8080 | SonarQube: http://localhost:9000'
    Write-Host 'Follow docs/MINIMUM_STEPS.md for first-time account setup.'
}
