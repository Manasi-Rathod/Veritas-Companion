$ErrorActionPreference = "Stop"

Push-Location "$PSScriptRoot\backend"
try {
  if (-not (Test-Path ".venv")) {
    python -m venv .venv
  }

  .\.venv\Scripts\python.exe -m pip install -r requirements.txt
}
finally {
  Pop-Location
}

Push-Location "$PSScriptRoot\frontend"
try {
  npm install
}
finally {
  Pop-Location
}

Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\backend'; .\.venv\Scripts\python.exe -m uvicorn main:app --reload"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\frontend'; npm run dev"

Write-Host "Backend:  http://localhost:8000"
Write-Host "Frontend: http://localhost:5173"
