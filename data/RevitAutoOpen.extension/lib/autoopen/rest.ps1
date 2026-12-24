# Revit Auto Open - end of day: after the Sync, wait until Revit has fully closed
# (panel with time waited + Cancel), close the other apps, count down 60 s (Cancel), then rest.
# -DryRun: everything except the real Sleep / Shut down (for tests).
# Author: Nguyen Sy Khai
param([string]$Dir, [int]$RevitPid, [string]$Mode = 'Sleep', [int]$Seconds = 60, [int]$WaitMin = 15, [string]$Report = '', [switch]$SyncFailed, [switch]$NoSync, [switch]$DryRun, [switch]$CloseApps, [int[]]$OnlyPids = @(), [string]$ReportDir = '', [string[]]$BlockerNames = @('DesktopConnector.Applications.Tray'))
$ErrorActionPreference = 'Continue'
function Write-Log($m) {
  try { [IO.File]::AppendAllText((Join-Path $Dir 'log.txt'), (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + '  ' + $m + "`r`n", [Text.Encoding]::UTF8) } catch { }
}
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$done = if ($NoSync) { 'Files saved, not synced' } else { 'Sync done' }


function New-Panel([string]$text, [string]$btn) {
  $f = New-Object Windows.Forms.Form
  $f.Text = 'Revit Auto Open'; $f.TopMost = $true; $f.StartPosition = 'CenterScreen'
  $f.FormBorderStyle = 'FixedDialog'; $f.MaximizeBox = $false; $f.MinimizeBox = $false; $f.ControlBox = $false
  $f.ClientSize = New-Object Drawing.Size(420, 150); $f.Font = New-Object Drawing.Font('Segoe UI', 10)
  $l = New-Object Windows.Forms.Label; $l.Name = 'msg'
  $l.Location = New-Object Drawing.Point(20, 14); $l.Size = New-Object Drawing.Size(380, 70); $l.Text = $text
  $f.Controls.Add($l)
  if ($btn) {
    $b = New-Object Windows.Forms.Button; $b.Name = 'btn'
    $b.Text = $btn; $b.Location = New-Object Drawing.Point(120, 92); $b.Size = New-Object Drawing.Size(180, 36)
    $f.Controls.Add($b); $f.CancelButton = $b
  }
  return $f
}

# 1. wait for Revit to fully close (its window goes first, the process can need minutes more)
$script:cancel = $false
if ($RevitPid -gt 0 -and (Get-Process -Id $RevitPid -ErrorAction SilentlyContinue)) {
  $t0 = Get-Date; $script:timedOut = $false
  $wf = New-Panel "$done. Waiting for Revit to close fully..." 'Cancel (keep PC on)'
  $wf.Controls['btn'].Add_Click({ $script:cancel = $true; $wf.Close() })
  $wt = New-Object Windows.Forms.Timer; $wt.Interval = 1000
  $wt.Add_Tick({
    if (-not (Get-Process -Id $RevitPid -ErrorAction SilentlyContinue)) { $wt.Stop(); $wf.Close(); return }
    $s = [int]((Get-Date) - $t0).TotalSeconds
    if ($s -gt $WaitMin * 60) { $script:timedOut = $true; $wt.Stop(); $wf.Close(); return }
    $wf.Controls['msg'].Text = "$done. Waiting for Revit to close fully (it is freeing memory)...`nWaited " + [int][Math]::Floor($s / 60) + " min " + ($s % 60) + " s."
  })
  $wf.Add_Shown({ $wt.Start(); $wf.Activate() })
  [void]$wf.ShowDialog(); $wt.Stop()
  if ($script:cancel) { Write-Log 'End of day: cancelled by the user while waiting for Revit, the PC stays on.'; exit 0 }
  if ($script:timedOut) {
    Write-Log ('End of day: Revit (pid ' + $RevitPid + ') did not close in ' + $WaitMin + ' min, the PC stays on.')
    if (-not $DryRun) { [void][Windows.Forms.MessageBox]::Show("Revit has not closed (it may be waiting for you to answer a dialog).`nThe PC will NOT rest. Please check Revit.", 'Revit Auto Open') }
    exit 0
  }
}
if ($SyncFailed) { if ($Mode -eq 'Shutdown') { $Mode = 'Hibernate' }; Write-Log ('End of day: sync failed, local copies saved, Revit stays open; ' + $Mode + ' after the countdown.') } else { Write-Log 'End of day: Revit closed.' }

# 2. close the other open apps (approved 16/12/2026); Save when asked; tray apps count as closed
if ($CloseApps) {
  . (Join-Path $PSScriptRoot 'closeapps.ps1')
  Write-Log 'End of day: closing the other open apps.'
  $cf = New-Panel "Revit has closed.`nClosing the other apps (pressing Save if they ask)..." ''
  $cf.Show(); [Windows.Forms.Application]::DoEvents()
  $r = Close-OtherApps -Log { param($m) Write-Log $m } -OnlyPids $OnlyPids -ListOnly:($DryRun -and -not $OnlyPids.Count) -Tick { [Windows.Forms.Application]::DoEvents() }
  $cf.Close()
  if ($r.Closed.Count) { Write-Log ('End of day: closed ' + $r.Closed.Count + ' app(s): ' + ($r.Closed -join ', ')) }
  if ($r.Left.Count) {
    Write-Log ('End of day: ' + $r.Left.Count + ' app(s) still open, the PC stays on: ' + (($r.Left | ForEach-Object { $_.Name + ' (' + $_.Why + ')' }) -join '; '))
    # PDF report in the usual folder
    try {
      $rd = $ReportDir; if (-not $rd) { $rd = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Revit Auto Open - Bao cao' }
      if (-not (Test-Path $rd)) { New-Item -ItemType Directory $rd | Out-Null }
      $stamp = Get-Date -Format 'yyyy-MM-dd_HHmm'
      $html = Join-Path $rd ('BaoCao_' + $stamp + '_dong-app.html'); $pdf = [IO.Path]::ChangeExtension($html, '.pdf')
      $rows = ($r.Left | ForEach-Object { '<tr><td>' + [Net.WebUtility]::HtmlEncode($_.Name) + '</td><td>' + [Net.WebUtility]::HtmlEncode($_.Title) + '</td><td>' + [Net.WebUtility]::HtmlEncode($_.Why) + '</td></tr>' }) -join ''
      $ok = if ($r.Closed.Count) { '<p>Closed: ' + [Net.WebUtility]::HtmlEncode(($r.Closed -join ', ')) + '</p>' } else { '' }
      $body = '<html><head><meta charset="utf-8"><style>body{font-family:Segoe UI;margin:30px}td,th{border:1px solid #ccc;padding:6px}table{border-collapse:collapse}.bad{color:#b00020;font-weight:600}</style></head><body>' +
        '<h2>Revit Auto Open - Closing apps at the end of the day</h2><p>' + (Get-Date -Format 'HH:mm dd/MM/yyyy') + '</p>' +
        '<p class="bad">Some apps could not be closed, so the PC did NOT rest. Save / close these apps, then put the PC to rest.</p>' +
        '<table><tr><th>App</th><th>Window</th><th>Reason</th></tr>' + $rows + '</table>' + $ok + '</body></html>'
      [IO.File]::WriteAllText($html, $body, (New-Object Text.UTF8Encoding $true))
      $exe = $null
      foreach ($q in @('Microsoft\Edge\Application\msedge.exe', 'Google\Chrome\Application\chrome.exe')) { foreach ($b2 in @(${env:ProgramFiles(x86)}, $env:ProgramFiles, $env:LOCALAPPDATA)) { if (-not $exe -and $b2 -and (Test-Path (Join-Path $b2 $q))) { $exe = Join-Path $b2 $q } } }
      if ($exe) {
        $prof = Join-Path $env:TEMP 'rao_pdf_profile'
        $a2 = '--headless --disable-gpu --no-first-run --no-pdf-header-footer --user-data-dir="' + $prof + '" --print-to-pdf="' + $pdf + '" "file:///' + $html.Replace('\', '/') + '"'
        Start-Process $exe $a2 -Wait -WindowStyle Hidden
      }
      if (Test-Path $pdf) { Remove-Item $html -ErrorAction SilentlyContinue; Write-Log ('Report saved: ' + $pdf) } else { $pdf = $html }
      if (-not $DryRun) { Start-Process $pdf }
    } catch { Write-Log ('End of day: report failed: ' + $_) }
    exit 0
  }
}

# 3. countdown with Cancel
$what = if ($Mode -eq 'Shutdown') { 'Shut down' } elseif ($Mode -eq 'Hibernate') { 'Hibernate' } else { 'Sleep' }
$f = New-Object Windows.Forms.Form
$f.Text = 'Revit Auto Open'; $f.TopMost = $true; $f.StartPosition = 'CenterScreen'
$f.FormBorderStyle = 'FixedDialog'; $f.MaximizeBox = $false; $f.MinimizeBox = $false
$f.ClientSize = New-Object Drawing.Size(420, 150); $f.Font = New-Object Drawing.Font('Segoe UI', 10)
$l = New-Object Windows.Forms.Label
$l.Location = New-Object Drawing.Point(20, 14); $l.Size = New-Object Drawing.Size(380, 70)
$f.Controls.Add($l)
$b = New-Object Windows.Forms.Button
$b.Text = 'Cancel (keep PC on)'; $b.Location = New-Object Drawing.Point(120, 92); $b.Size = New-Object Drawing.Size(180, 36)
$f.Controls.Add($b); $f.CancelButton = $b
$script:left = $Seconds
$head = if ($SyncFailed) { "Some files FAILED to sync (local copies saved, Revit left open)." } elseif ($CloseApps) { "$done, Revit and the other apps are closed." } else { "$done, Revit is closed." }
$l.Text = "$head`nThe PC will $what in $($script:left) seconds."
$b.Add_Click({ $script:cancel = $true; $f.Close() })
$tm = New-Object Windows.Forms.Timer; $tm.Interval = 1000
$tm.Add_Tick({
  $script:left--
  $head = if ($SyncFailed) { "Some files FAILED to sync (local copies saved, Revit left open)." } elseif ($CloseApps) { "$done, Revit and the other apps are closed." } else { "$done, Revit is closed." }
$l.Text = "$head`nThe PC will $what in $($script:left) seconds."
  if ($script:left -le 0) { $tm.Stop(); $f.Close() }
})
$f.Add_Shown({ $tm.Start(); $f.Activate() })
[void]$f.ShowDialog()
$tm.Stop()
if ($script:cancel) { Write-Log 'End of day: cancelled by the user, the PC stays on.'; exit 0 }

function Stop-Blockers([string[]]$Names) {
  foreach ($n in $Names) {
    $ps = @(Get-Process -Name $n -ErrorAction SilentlyContinue)
    if (-not $ps.Count) { continue }
    foreach ($p in $ps) { & taskkill.exe /PID $p.Id /T | Out-Null }   # polite close first
    $t0 = Get-Date
    while ((Get-Process -Name $n -ErrorAction SilentlyContinue) -and ((Get-Date) - $t0).TotalSeconds -lt 20) { Start-Sleep -Seconds 1 }
    $left = @(Get-Process -Name $n -ErrorAction SilentlyContinue)
    if ($left.Count) { $left | Stop-Process -Force -ErrorAction SilentlyContinue; Write-Log ('End of day: ' + $n + ' closed (forced, only this app).') }
    else { Write-Log ('End of day: ' + $n + ' closed.') }
  }
}

# 22/12/2026 (approved): a locked PC (e.g. TeamViewer locks it when its session ends)
# refuses a normal shutdown with code 1271. Only then send it again with /f, and only
# if no Revit is running. Returns @{ Code; Why } (Why = known reason, or '').
function Send-Shutdown([scriptblock]$Cmd = { & shutdown.exe @args }, [string]$RevitName = 'Revit') {
  & $Cmd /s /t 0 | Out-Null
  $code = $LASTEXITCODE
  Write-Log ('End of day: shutdown command sent (code ' + $code + ').')
  if ($code -ne 1271) { return @{ Code = $code; Why = '' } }
  if (Get-Process -Name $RevitName -ErrorAction SilentlyContinue) {
    Write-Log 'End of day: the PC is locked and another Revit is still open, so the shutdown is not forced.'
    return @{ Code = $code; Why = 'the screen is locked and another Revit is still open (not forced, so no work is lost)' }
  }
  Write-Log 'End of day: the PC is locked (code 1271), sending the shutdown again with /f.'
  & $Cmd /s /f /t 0 | Out-Null
  $code = $LASTEXITCODE
  Write-Log ('End of day: forced shutdown command sent (code ' + $code + ').')
  return @{ Code = $code; Why = $(if ($code) { 'the screen is locked and a forced shutdown failed too (code ' + $code + ')' } else { '' }) }
}

# 4. Sleep / Shut down
if ($DryRun -and $Mode -eq 'Shutdown' -and $BlockerNames -notcontains 'DesktopConnector.Applications.Tray') { Stop-Blockers -Names $BlockerNames }
if ($DryRun) { Write-Log ('End of day: TEST, would ' + $Mode + ' now (not done)' + $(if ($SyncFailed) { ', then show ' + $Report } else { '' }) + '.'); exit 0 }
Write-Log ('End of day: ' + $Mode + ' now.')
if ($Mode -eq 'Shutdown') {
  # 18/12/2026: Autodesk Desktop Connector refused the shutdown (17/12 19:35) and
  # Windows kept the PC on. Close only that app first (it starts again at the
  # next start-up). Forced only when the PC is locked, see Send-Shutdown.
  Stop-Blockers -Names $BlockerNames
  $sent = Get-Date
  $res = Send-Shutdown
  # still here after 2 minutes = an app refused the shutdown: keep the PC on, say why
  # (Windows refused the command itself: no need to wait)
  if ($res.Code -eq 0) { Start-Sleep -Seconds 120 }
  $who = @(Get-WinEvent -FilterHashtable @{ LogName = 'Application'; ProviderName = 'Microsoft-Windows-Winsrv'; Id = 10001; StartTime = $sent } -ErrorAction SilentlyContinue |
           ForEach-Object { ($_.Message -replace '^.*veto the shutdown:\s*', '').Trim().TrimEnd('.') }) | Select-Object -Unique
  $names = if ($res.Why) { $res.Why } elseif ($who.Count) { $who -join ', ' } elseif ($res.Code) { 'Windows error code ' + $res.Code } else { 'unknown' }
  Write-Log ('End of day: the PC did NOT shut down; blocked by: ' + $names + '. The PC stays on.')
  [void][Windows.Forms.MessageBox]::Show("The PC could NOT shut down: " + $names + ".`nIt stays on. Check which apps are still open and shut down again, or use Hibernate.", 'Revit Auto Open')
} else {
  Add-Type -Name P -Namespace RaoPower -MemberDefinition '[DllImport("powrprof.dll")] public static extern bool SetSuspendState(bool hibernate, bool force, bool disableWake);'
  [void][RaoPower.P]::SetSuspendState(($Mode -eq 'Hibernate'), $false, $false)   # Hibernate or Sleep, wake timers still allowed
  # returns after the PC wakes: show which files failed
  if ($SyncFailed -and $Report -and (Test-Path $Report)) { Start-Sleep -Seconds 20; Write-Log 'End of day: PC awake, showing the report of the failed sync.'; Start-Process $Report }
}
