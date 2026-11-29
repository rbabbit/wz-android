param(
  [string]$AdbPath = 'adb',
  [string]$Serial = '',
  [ValidateRange(15,120)][int]$Seconds = 45
)
$ErrorActionPreference = 'Stop'
$adbCommand = Get-Command $AdbPath -ErrorAction Stop
$adbExe = $adbCommand.Source
if (-not $Serial) {
  $deviceRows = & $adbExe devices
  $available = @($deviceRows | ForEach-Object { if ($_ -match '^([^\s]+)\s+device$') { $Matches[1] } })
  if ($available.Count -ne 1) { throw 'Connect and authorize one Android phone, or supply -Serial.' }
  $Serial = $available[0]
}
if ($Serial -notmatch '^[A-Za-z0-9._:-]+$') { throw 'Invalid device identifier.' }
$processText = (& $adbExe -s $Serial shell pidof com.rbabbit.warzonetowers.lab) -join ' '
$appProcessId = ($processText.Trim() -split '\s+')[0]
if ($appProcessId -notmatch '^\d+$') { throw 'Open Warzone 2100 and its Multiplayer lobby first.' }
$versionLines = & $adbExe -s $Serial shell dumpsys package com.rbabbit.warzonetowers.lab | Select-String 'versionCode=|versionName='
$folder = Join-Path ([Environment]::GetFolderPath('UserProfile')) 'Downloads'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$outputFile = Join-Path $folder ('Warzone-join-log-' + $stamp + '.txt')
$rawFile = Join-Path $folder ('Warzone-join-capture-' + $stamp + '.tmp')
$errorFile = Join-Path $folder ('Warzone-join-capture-' + $stamp + '.stderr.tmp')
$capture = $null
try {
  $capture = Start-Process -FilePath $adbExe -ArgumentList @('-s',$Serial,'logcat','--pid',$appProcessId,'-v','threadtime','-T','1','WarzoneMultiplayer:I','*:S') -WindowStyle Hidden -RedirectStandardOutput $rawFile -RedirectStandardError $errorFile -PassThru
  Write-Host ('Capturing for ' + $Seconds + ' seconds. NOW try joining the failing Wave room once.')
  try { Wait-Process -Id $capture.Id -Timeout $Seconds -ErrorAction Stop } catch { if (-not $capture.HasExited) { Stop-Process -Id $capture.Id; $capture.WaitForExit() } }
  $relevant = @(Get-Content -LiteralPath $rawFile | Where-Object { $_ -match 'Lobby HTTP|Lobby timing|Lobby transport|Gathering connection details|Failed to join|No supported connection|Connecting to|Socket \d|NET_ACCEPTED|NET_REJECTED|\[ip[46]\]|TCP.*(error|failed|closed)|join.*(error|failure)|Host did not respond' })
  @('Warzone 2100 failed-join network capture',('Captured: ' + (Get-Date -Format o)),('App PID: ' + $appProcessId),($versionLines | Out-String),$relevant) | Set-Content -LiteralPath $outputFile -Encoding UTF8
  Write-Host ('Saved: ' + $outputFile)
  Write-Host 'Send this text file back with the room name and whether Wi-Fi or mobile data was used.'
} finally {
  if ($capture -and -not $capture.HasExited) { Stop-Process -Id $capture.Id }
  foreach ($temporaryFile in @($rawFile,$errorFile)) { if (Test-Path -LiteralPath $temporaryFile) { Remove-Item -LiteralPath $temporaryFile } }
}
