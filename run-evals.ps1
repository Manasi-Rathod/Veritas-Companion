$ErrorActionPreference = "Stop"

$baseUrl = $env:VERITAS_API_URL
if (-not $baseUrl) {
  $baseUrl = "http://localhost:8000"
}

Invoke-RestMethod -Uri "$baseUrl/evaluation" -Method Get | ConvertTo-Json -Depth 10
