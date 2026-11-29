# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic) — licence PolyForm Noncommercial 1.0.0
# Construit la version Windows : dist\MosaicSaver\ (exe + scr) puis l'installateur.
# Prérequis : Python 3.11+ (python.org ou « winget install Python.Python.3.13 »)
#             Inno Setup 6 pour l'installateur (« winget install JRSoftware.InnoSetup »)
# Usage (PowerShell, depuis n'importe où) :
#   powershell -ExecutionPolicy Bypass -File windows\build.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$venv = Join-Path $root ".venv-win"
if (-not (Test-Path "$venv\Scripts\python.exe")) {
    Write-Host "== Création de l'environnement Python ($venv)"
    # $env:PYTHON : interpréteur imposé (CI) ; sinon le lanceur py de python.org
    if ($env:PYTHON) { & $env:PYTHON -m venv $venv } else { py -3 -m venv $venv }
}
$py = "$venv\Scripts\python.exe"
& $py -m pip install --upgrade pip
& $py -m pip install -r windows\requirements.txt

Write-Host "== PyInstaller"
& $py -m PyInstaller --noconfirm --clean windows\MosaicSaver.spec
if ($LASTEXITCODE -ne 0) { throw "PyInstaller a échoué" }

# Un .scr est un .exe renommé : les deux partagent le dossier _internal.
Copy-Item dist\MosaicSaver\MosaicSaver.exe dist\MosaicSaver\MosaicSaver.scr -Force
Write-Host "== OK : dist\MosaicSaver\  (test : dist\MosaicSaver\MosaicSaver.scr /s)"

$iscc = @("${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
          "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
          "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if ($iscc) {
    Write-Host "== Installateur (Inno Setup)"
    & $iscc windows\installer.iss
    if ($LASTEXITCODE -ne 0) { throw "Inno Setup a échoué" }
    Write-Host "== OK : dist\MosaicSaver-Setup-*.exe"
} else {
    Write-Host "Inno Setup introuvable : installateur non créé (winget install JRSoftware.InnoSetup)."
}
