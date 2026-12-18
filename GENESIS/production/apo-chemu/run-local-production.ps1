param(
  [string]$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..\..")).Path,
  [switch]$InstallAutostart,
  [switch]$Force
)
$ErrorActionPreference = "Stop"
$Python = (Get-Command python -ErrorAction Stop).Source
$Supervisor = Join-Path $PSScriptRoot "local_production_supervisor.py"
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue) -or -not (Get-Command ffprobe -ErrorAction SilentlyContinue)) {
  throw "FFmpeg/ffprobe missing. Install FFmpeg and add its bin directory to PATH."
}
if ($InstallAutostart) {
  $TaskName = "GENESIS-Local-Autonomous-Production"
  $ArgumentLine = '"' + $Supervisor + '" --daemon'
  $Action = New-ScheduledTaskAction -Execute $Python -Argument $ArgumentLine -WorkingDirectory $RepoRoot
  $Trigger = New-ScheduledTaskTrigger -AtLogOn
  Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Description "GENESIS local production without GitHub Actions" -Force | Out-Null
  Start-ScheduledTask -TaskName $TaskName
  Write-Host "Installed and started $TaskName"
} else {
  if ($Force) { & $Python $Supervisor --force --once } else { & $Python $Supervisor --once }
  exit $LASTEXITCODE
}
