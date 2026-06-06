# Create and activate a venv, then install requirements
param(
    [string]$VenvPath = ".venv"
)
if (-Not (Test-Path $VenvPath)) {
    python -m venv $VenvPath
}
$activate = Join-Path $VenvPath "Scripts\Activate.ps1"
Write-Output "Activate the venv with: & $activate"
& $activate
python -m pip install --upgrade pip
pip install -r requirements.txt
Write-Output "Done. Use the venv Python at: $VenvPath\Scripts\python.exe"
