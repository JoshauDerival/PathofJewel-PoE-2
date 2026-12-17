# Builds dist\PathOfJewel.exe: one file, no Python needed on the machine that runs it.
#   powershell -ExecutionPolicy Bypass -File scripts\build_exe.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$venv = Join-Path $root ".venv-build"
if (-not (Test-Path (Join-Path $venv "Scripts\python.exe"))) {
    python -m venv $venv
    if (-not $?) { throw "Could not create the build environment. Is Python 3.10+ installed?" }
}
$python = Join-Path $venv "Scripts\python.exe"

& $python -m pip install --quiet --upgrade pip
& $python -m pip install --quiet -r backend\requirements.txt -r backend\requirements-desktop.txt
if ($LASTEXITCODE -ne 0) { throw "pip install failed" }

& $python -m PyInstaller --noconfirm --clean `
    --name PathOfJewel `
    --onefile `
    --windowed `
    --paths "$root\backend" `
    --add-data "$root\backend\app\data\currency_rates.json;app\data" `
    --add-data "$root\backend\app\data\mock_trade_listings.json;app\data" `
    --add-data "$root\backend\app\data\stat_mapping.json;app\data" `
    --add-data "$root\frontend;frontend" `
    --collect-submodules app `
    --collect-submodules uvicorn `
    --distpath dist `
    --workpath build `
    --specpath build `
    backend\desktop.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed" }

Write-Host ""
Write-Host "Built $root\dist\PathOfJewel.exe"
