param(
  [switch]$InstallDependencies
)

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

if ($InstallDependencies) {
  python -m pip install -e ".[gui,packaging,doc]"
}

$oldErrorActionPreference = $ErrorActionPreference
$ErrorActionPreference = "Continue"
python -c "import PyInstaller" 2>$null
$pyInstallerExitCode = $LASTEXITCODE
$ErrorActionPreference = $oldErrorActionPreference
if ($pyInstallerExitCode -ne 0) {
  throw "PyInstaller is not installed. Run: python -m pip install -e `".[packaging]`""
}

$pySideOk = $false
$oldErrorActionPreference = $ErrorActionPreference
$ErrorActionPreference = "Continue"
python -c "from PySide6.QtCore import QThread; from PySide6.QtWidgets import QApplication; print('PySide6 OK')" 2>$null
$pySideExitCode = $LASTEXITCODE
$ErrorActionPreference = $oldErrorActionPreference
if ($pySideExitCode -eq 0) {
  $pySideOk = $true
} else {
  Write-Warning "PySide6/Qt cannot be imported in this Python environment. Building the Tkinter fallback GUI instead."
  Write-Warning "To build the full PySide6 GUI, fix/reinstall PySide6 first, for example: python -m pip install --force-reinstall PySide6 PySide6_Essentials shiboken6"
}

$pyinstallerArgs = @(
  "--noconfirm",
  "--clean",
  "--windowed",
  "--name", "tongji-thesis-checker",
  "--hidden-import", "tkinter",
  "--hidden-import", "tkinter.filedialog",
  "--hidden-import", "tkinter.messagebox",
  "--hidden-import", "tkinter.ttk",
  "--hidden-import", "pythoncom",
  "--hidden-import", "pywintypes",
  "--hidden-import", "win32com",
  "--hidden-import", "win32com.client",
  "--add-data", "icon;icon",
  "--add-data", "tongji_thesis_checker\standards;tongji_thesis_checker\standards",
  "--add-data", "tongji_thesis_checker\report\templates;tongji_thesis_checker\report\templates"
)

if ($pySideOk) {
  $pyinstallerArgs += @("--collect-all", "PySide6")
} else {
  $pyinstallerArgs += @("--exclude-module", "PySide6", "--exclude-module", "shiboken6")
}

$pyinstallerArgs += @(".\tongji_thesis_checker\gui.py")

python -m PyInstaller @pyinstallerArgs

$appDir = Join-Path $projectRoot "dist\tongji-thesis-checker"
$exePath = Join-Path $appDir "tongji-thesis-checker.exe"
$internalDir = Join-Path $appDir "_internal"

if (-not (Test-Path -LiteralPath $exePath)) {
  throw "Build failed: missing $exePath"
}
if (-not (Test-Path -LiteralPath $internalDir)) {
  throw "Build failed: missing $internalDir. Do not run the executable from the build directory."
}

$releaseDir = Join-Path $projectRoot "release"
New-Item -ItemType Directory -Force $releaseDir | Out-Null
$zipPath = Join-Path $releaseDir "tongji-thesis-checker-windows-x64.zip"
if (Test-Path -LiteralPath $zipPath) {
  Remove-Item -LiteralPath $zipPath -Force
}
Compress-Archive -Path $appDir -DestinationPath $zipPath

Write-Host "Build complete."
Write-Host "Runnable app directory: $appDir"
Write-Host "Double-click: $exePath"
Write-Host "GitHub Release asset: $zipPath"
Write-Host "Note: build\tongji-thesis-checker is only PyInstaller's intermediate work directory."
