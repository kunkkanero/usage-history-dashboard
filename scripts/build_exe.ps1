param(
  [string]$Python = "python"
)

& $Python -m pip install --index-url https://pypi.org/simple -r requirements.txt
& $Python -m PyInstaller --clean --noconfirm `
  --name UsageHistoryDashboard `
  --onedir --windowed `
  --add-data "app/static;app/static" `
  run.py
Write-Host "Build complete: dist/UsageHistoryDashboard/UsageHistoryDashboard.exe"

