$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

Write-Host "1/3 Building React dashboard..."
Push-Location dashboard
npm ci
npm run build
Pop-Location

Write-Host "2/3 Installing PyInstaller and building Windows app..."
.\.venv\Scripts\python.exe -m pip install -q pyinstaller
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm AIProductivityTracker.spec

Write-Host "3/3 Packaging portable zip..."
if (Test-Path "AIProductivityTracker-win64.zip") {
    Remove-Item "AIProductivityTracker-win64.zip" -Force
}
Compress-Archive -Path "dist\AIProductivityTracker\*" -DestinationPath "AIProductivityTracker-win64.zip"

$iscc = Get-Command iscc -ErrorAction SilentlyContinue
if ($iscc) {
    Write-Host "Building Inno Setup installer..."
    iscc installer.iss
} else {
    Write-Host "Inno Setup (iscc) not found locally; portable zip created at AIProductivityTracker-win64.zip"
}
