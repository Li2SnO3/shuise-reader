# 在 Windows 上重新生成桌面版 exe。
# 要求：Python 3.10+（本次用 3.12），能联网安装 pip 依赖。
$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

if (!(Test-Path -LiteralPath ".venv\Scripts\python.exe")) {
    py -3 -m venv .venv
}
$python = Join-Path $PWD ".venv\Scripts\python.exe"
& $python -m pip install -r requirements.txt

& $python -m PyInstaller `
    --noconfirm --clean --onefile --windowed `
    --name ShuiseReader `
    --icon app.ico `
    --add-data "..\index.html;." `
    --add-data "..\manifest.webmanifest;." `
    --add-data "..\icon-192.png;." `
    --add-data "..\icon-512.png;." `
    --add-data "web\sw.js;." `
    app.py

Write-Host ""
Write-Host "输出：$(Join-Path $PSScriptRoot 'dist\ShuiseReader.exe')"
