$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
if (-not (Test-Path .venv)) {
    py -3 -m venv .venv
}
.\.venv\Scripts\python -m pip install -e ".[dev,docs,ui,mcp]"
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}
Write-Host "Ambiente pronto. Rode: .\.venv\Scripts\python -m pytest"
