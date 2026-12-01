Set-Location (Join-Path $PSScriptRoot '..')
$env:KATALYSE_MODE = 'demo'
if (!$env:KATALYSE_DEMO_TOKEN) {$env:KATALYSE_DEMO_TOKEN = [guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')}
if (!$env:KATALYSE_REVIEWER_TOKEN) {$env:KATALYSE_REVIEWER_TOKEN = [guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')}
Write-Host "Local demo researcher token: $env:KATALYSE_DEMO_TOKEN"
Write-Host "Local demo reviewer token: $env:KATALYSE_REVIEWER_TOKEN"
$env:PYTHONPATH = 'backend'
$worker = Start-Process -FilePath (Get-Command python).Source -ArgumentList '-m','katalyse.worker' -NoNewWindow -PassThru
try {python -m uvicorn katalyse.api:app --host 127.0.0.1 --port 8000} finally {if (!$worker.HasExited) {Stop-Process -Id $worker.Id}}
