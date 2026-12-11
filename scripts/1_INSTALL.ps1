# Installation unique (~10 min). Lancer depuis n'importe où :
#   powershell -ExecutionPolicy Bypass -File scripts\1_INSTALL.ps1
$root = (Join-Path $PSScriptRoot '..' | Resolve-Path).Path
Set-Location $root

Write-Host '== Environnement Python (.venv)' -ForegroundColor Cyan
if (-not (Test-Path .venv)) { python -m venv .venv }
$py = Join-Path $root '.venv\Scripts\python.exe'
& $py -m pip install --upgrade pip
# PyTorch version CPU (plus léger, suffit pour YOLO11n en temps réel)
& $py -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
& $py -m pip install -r requirements.txt

Write-Host '== Configuration' -ForegroundColor Cyan
if (-not (Test-Path .env)) { Copy-Item .env.example .env; Write-Host '.env créé depuis .env.example' }

Write-Host '== Modèle YOLO + vérification' -ForegroundColor Cyan
& $py -c "import sys; sys.path.insert(0, '.'); import config; from ultralytics import YOLO; m = YOLO(config.MODEL_PATH); print('Modele :', config.MODEL_PATH); print('Classes surveillees trouvees :', sorted(config.FORBIDDEN_OBJECTS & set(m.names.values())))"

Write-Host 'Terminé. Suite : scripts\2_START_DEMO.ps1' -ForegroundColor Green
