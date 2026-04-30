$ErrorActionPreference = "Stop"

$model = "qwen2.5:14b"

if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
  Write-Error "Ollama is not installed or not in PATH. Install from https://ollama.com/download/windows and rerun this script."
}

Write-Host "Checking Ollama runtime..."
try {
  ollama list | Out-Null
}
catch {
  Write-Host "Ollama runtime appears unavailable. Attempting to start service..."
  Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden
  Start-Sleep -Seconds 3
}

Write-Host "Pulling model $model ..."
ollama pull $model

Write-Host "Model pull complete. Installed models:"
ollama list
