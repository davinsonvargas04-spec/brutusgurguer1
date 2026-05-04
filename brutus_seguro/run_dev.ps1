# Arranque local — ejecuta en PowerShell desde esta carpeta:
#   .\run_dev.ps1
# Si bloquea la politica: powershell -ExecutionPolicy Bypass -File .\run_dev.ps1

Set-Location $PSScriptRoot
$ErrorActionPreference = "Stop"

$py = Get-Command py -ErrorAction SilentlyContinue
$pythonCmd = if ($py) { "py" } else { "python" }

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "Creando entorno virtual .venv ..."
    & $pythonCmd -m venv .venv
}

$pip = Join-Path $PSScriptRoot ".venv\Scripts\pip.exe"
$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

Write-Host "Instalando dependencias..."
& $pip install -q -r requirements.txt

Write-Host "Aplicando migraciones..."
& $python manage.py migrate --noinput

Write-Host ""
Write-Host "Listo. Abre en el navegador:" -ForegroundColor Green
Write-Host "  http://127.0.0.1:8000/" -ForegroundColor Cyan
Write-Host "  Login seguro: http://127.0.0.1:8000/seguridad/login/" -ForegroundColor Cyan
Write-Host ""
Write-Host "Primera vez: crea un admin con:" -ForegroundColor Yellow
Write-Host "  .\.venv\Scripts\python.exe manage.py createsuperuser" -ForegroundColor Gray
Write-Host ""
& $python manage.py runserver 127.0.0.1:8000
