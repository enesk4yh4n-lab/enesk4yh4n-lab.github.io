param([switch]$Stop, [switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
$siteRoot = $PSScriptRoot
$logDirectory = Join-Path $siteRoot 'logs'
$stateFile = Join-Path $logDirectory 'preview-process.json'
$serverScript = Join-Path $siteRoot 'scripts\serve.py'
$siteUrl = 'http://127.0.0.1:4173/'
if ($Stop) {
    if (Test-Path -LiteralPath $stateFile) {
        $state = Get-Content -LiteralPath $stateFile -Raw | ConvertFrom-Json
        $serverProcess = Get-CimInstance Win32_Process -Filter "ProcessId = $($state.processId)" -ErrorAction SilentlyContinue
        if ($serverProcess -and $serverProcess.CommandLine.Contains($serverScript)) {
            Stop-Process -Id $state.processId
            Write-Host 'Preview server stopped.'
        }
        Remove-Item -LiteralPath $stateFile
    }
    exit 0
}
Push-Location $siteRoot
try {
    $pythonCommand = Get-Command python -ErrorAction Stop
    & $pythonCommand.Source -X utf8 build.py
    if ($LASTEXITCODE -ne 0) { throw 'Site build failed.' }
    & $pythonCommand.Source -X utf8 scripts/check_site.py
    if ($LASTEXITCODE -ne 0) { throw 'Site validation failed.' }
    $existingResponse = $null
    try { $existingResponse = Invoke-WebRequest $siteUrl -UseBasicParsing -TimeoutSec 2 } catch {}
    if ($existingResponse -and $existingResponse.Content -notmatch 'enesk4yh4n-lab') {
        throw 'Port 4173 is in use by another application.'
    }
    if (-not $existingResponse) {
        New-Item -ItemType Directory -Path $logDirectory -Force | Out-Null
        $serverArguments = @('-X', 'utf8', ('"' + $serverScript + '"'), '--port', '4173')
        $startedServer = Start-Process -FilePath $pythonCommand.Source -ArgumentList $serverArguments -WorkingDirectory $siteRoot -WindowStyle Hidden -RedirectStandardOutput (Join-Path $logDirectory 'preview-output.log') -RedirectStandardError (Join-Path $logDirectory 'preview-error.log') -PassThru
        @{ processId = $startedServer.Id } | ConvertTo-Json | Set-Content -LiteralPath $stateFile -Encoding UTF8
        $ready = $false
        for ($attempt = 0; $attempt -lt 15; $attempt++) {
            Start-Sleep -Milliseconds 200
            try {
                $response = Invoke-WebRequest $siteUrl -UseBasicParsing -TimeoutSec 1
                if ($response.StatusCode -eq 200 -and $response.Content -match 'enesk4yh4n-lab') { $ready = $true; break }
            } catch {}
        }
        if (-not $ready) { throw 'Preview server could not start. See logs/preview-error.log.' }
    }
    Write-Host "Preview ready: $siteUrl"
    if (-not $NoBrowser) { Start-Process $siteUrl }
} finally {
    Pop-Location
}
