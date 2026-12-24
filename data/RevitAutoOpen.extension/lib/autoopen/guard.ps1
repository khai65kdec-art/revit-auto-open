# Revit Auto Open - dialog guard (runs next to the Revit that the schedule starts).
# Some dialogs come BEFORE pyRevit is loaded, so the app inside Revit cannot see them:
#   "Security - Unsigned Add-In"            -> press Load Once (approved 11/12/2026)
#   "Revit has experienced a fatal error"   -> press nothing, only note it for the report
# Stops by itself: 2 min after every Revit logged "All done", when Revit is gone, or after -Minutes.
# Author: Nguyen Sy Khai
param([string]$Dir, [int]$Slots = 1, [int]$Minutes = 240, [string]$Proc = 'Revit', [string]$Sid = '', [switch]$SweepOnly, [string]$ReportDir = '')
$ErrorActionPreference = 'Continue'
if (-not $Dir) { $Dir = Split-Path -Parent $MyInvocation.MyCommand.Path }
function Write-Log($m) {
  try { [IO.File]::AppendAllText((Join-Path $Dir 'log.txt'), (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + '  ' + $m + "`r`n", [Text.Encoding]::UTF8) } catch { }
}
function Add-Event($title, $text, $action, $button) {
  $line = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + "`t" + $title + "`t" + ($text -replace "[`t`r`n]+", ' ') + "`t" + $action + "`t" + $button + "`r`n"
  try { [IO.File]::AppendAllText((Join-Path $Dir 'guard_events.txt'), $line, [Text.Encoding]::UTF8) } catch { }
}

# Reports left as HTML only (Revit closed before the app could make the PDF):
# mark them "Revit was closed" and turn them into PDF (approved 15/12/2026).
function Get-Browser {
  foreach ($r in @('Microsoft\Edge\Application\msedge.exe', 'Google\Chrome\Application\chrome.exe')) {
    foreach ($b in @(${env:ProgramFiles(x86)}, $env:ProgramFiles, $env:LOCALAPPDATA)) {
      if ($b -and (Test-Path (Join-Path $b $r))) { return (Join-Path $b $r) }
    }
  }
  return $null
}
function Convert-LeftHtml([datetime]$Since, [datetime]$Before) {
  $rd = $ReportDir
  if (-not $rd) { $rd = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Revit Auto Open - Bao cao' }
  if (-not (Test-Path $rd)) { return }
  $exe = Get-Browser
  foreach ($f in @(Get-ChildItem $rd -Filter 'BaoCao_*.html' -ErrorAction SilentlyContinue)) {
    if ($f.LastWriteTime -lt $Since -or $f.LastWriteTime -gt $Before) { continue }
    $pdf = [IO.Path]::ChangeExtension($f.FullName, '.pdf')
    if (Test-Path $pdf) { continue }
    try {
      $h = [IO.File]::ReadAllText($f.FullName, [Text.Encoding]::UTF8)
      if ($h -match 'class="status run"' -and $h -notmatch 'class="closed"') {
        $when = $f.LastWriteTime.ToString('HH:mm dd/MM')
        $note = '<div class="closed" style="margin:12px 0;padding:12px 16px;border-radius:8px;background:#fdecea;color:#b3261e;font-weight:600">' +
                'Revit was closed unexpectedly (around ' + $when + ') while opening files. Files marked "Waiting / opening…" did NOT open: please open them by hand.</div>'
        $h = $h.Replace('<div class="status run">Opening…', $note + '<div class="status bad">Revit was closed while opening').Replace('<div class="status run">', $note + '<div class="status bad">')
        [IO.File]::WriteAllText($f.FullName, $h, (New-Object Text.UTF8Encoding $false))
      }
      if (-not $exe) { Write-Log ('Report: Edge/Chrome not found, kept HTML only: ' + $f.FullName); continue }
      $prof = Join-Path $Dir ('pdf-profile\guard_' + [Diagnostics.Process]::GetCurrentProcess().Id)
      $url = 'file:///' + ($f.FullName -replace '\\', '/')
      $a = '--headless --disable-gpu --no-first-run --no-pdf-header-footer --user-data-dir="' + $prof + '" --print-to-pdf="' + $pdf + '" "' + $url + '"'
      for ($k = 0; $k -lt 2 -and -not (Test-Path $pdf); $k++) {
        $p = Start-Process $exe -ArgumentList $a -WindowStyle Hidden -PassThru
        [void]$p.WaitForExit(90000); Start-Sleep -Seconds 2
      }
      Remove-Item $prof -Recurse -Force -ErrorAction SilentlyContinue
      if (Test-Path $pdf) { Write-Log ('Report saved (after Revit closed): ' + $pdf) } else { Write-Log ('Report: PDF was not created, kept HTML: ' + $f.FullName) }
    } catch { Write-Log ('Report PDF error: ' + $_) }
  }
}
if ($SweepOnly) { Convert-LeftHtml (Get-Date).AddDays(-3) (Get-Date).AddHours(-5); exit 0 }
$mutex = New-Object Threading.Mutex($false, ('Local\RevitAutoOpenGuard_' + $Sid))
if (-not $mutex.WaitOne(0)) { exit 0 }   # one guard per schedule (its 2 Revit share it)

Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
# Dialogs owned by the Revit window are not children of the desktop in UI Automation:
# list every top-level window of the process with EnumWindows instead.
Add-Type -TypeDefinition @'
using System; using System.Collections.Generic; using System.Runtime.InteropServices;
public static class RaoWin {
  delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  public static List<IntPtr> Of(int pid) {
    var r = new List<IntPtr>();
    EnumWindows((h, l) => { uint p; GetWindowThreadProcessId(h, out p); if (p == pid && IsWindowVisible(h)) r.Add(h); return true; }, IntPtr.Zero);
    return r;
  }
  [DllImport("user32.dll")] static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] static extern bool GetClientRect(IntPtr h, out RECT r);
  public struct RECT { public int L, T, R, B; }
  public static void Click(IntPtr h) {
    RECT r; GetClientRect(h, out r);
    IntPtr xy = (IntPtr)(((r.B / 2) << 16) | (r.R / 2));
    PostMessage(h, 0x0201, (IntPtr)1, xy); PostMessage(h, 0x0202, IntPtr.Zero, xy);
  }
}
'@
$AE = [Windows.Automation.AutomationElement]
$TS = [Windows.Automation.TreeScope]
$CT = [Windows.Automation.ControlType]
# Texts and buttons of classic dialogs often show up as "Pane" in UI Automation, so do not
# filter by control type: take every named part that is not a button.
function Get-Texts($w) {
  (@($w.FindAll($TS::Descendants, [Windows.Automation.Condition]::TrueCondition)) | Where-Object {
      $_.Current.Name -and $_.Current.ClassName -notmatch 'Button' -and $_.Current.ControlType -ne $CT::Button
    } | ForEach-Object { $_.Current.Name -replace '\s{2,}', ' ' } | Where-Object { $_ -notmatch '^(MainInstructionIcon|What are the risks\?)$' }) -join "`n"
}
function Find-Button($w, $name) {
  $w.FindFirst($TS::Descendants, (New-Object Windows.Automation.PropertyCondition($AE::NameProperty, $name)))
}
function Press($b) {
  $ip = $null
  if ($b.TryGetCurrentPattern([Windows.Automation.InvokePattern]::Pattern, [ref]$ip)) { $ip.Invoke(); return 'invoke' }
  $h = [IntPtr]$b.Current.NativeWindowHandle
  if ($h -ne [IntPtr]::Zero) { [RaoWin]::Click($h); return 'click' }   # mouse message to the button only, cursor not moved
  return $null
}

$start = Get-Date; $seen = $false; $lastSeen = $start; $done = $null; $checked = @{}; $nextLog = $start
Write-Log ('Dialog guard: on (' + $Slots + ' Revit).')
while ($true) {
  Start-Sleep -Seconds 2
  $now = Get-Date
  if (($now - $start).TotalMinutes -gt $Minutes) { break }
  $ps = @(Get-Process -Name $Proc -ErrorAction SilentlyContinue | Where-Object {
      try { $_.StartTime -ge $start.AddMinutes(-2) } catch { $false } })
  if ($ps.Count) { $seen = $true; $lastSeen = $now }
  elseif ($seen) { if (($now - $lastSeen).TotalSeconds -gt 60) { break } }
  elseif (($now - $start).TotalMinutes -gt 10) { break }
  if ($now -ge $nextLog) {
    $nextLog = $now.AddSeconds(30); $n = 0
    try {
      foreach ($l in (Get-Content (Join-Path $Dir 'log.txt') -Tail 400 -Encoding UTF8)) {
        if ($l -match '^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)  All done') {
          if ([datetime]::ParseExact($matches[1], 'yyyy-MM-dd HH:mm:ss', $null) -ge $start.AddSeconds(-5)) { $n++ }
        }
      }
    } catch { }
    if ($n -ge $Slots -and -not $done) { $done = $now }
  }
  if ($done -and ($now - $done).TotalMinutes -gt 2) { break }
  foreach ($p in $ps) {
    try { $hs = @([RaoWin]::Of($p.Id)) } catch { continue }
    foreach ($hw in $hs) {
      try {
        $h = [string]$hw
        if ($checked.ContainsKey($h)) { continue }
        $w = $AE::FromHandle($hw)
        $name = $w.Current.Name
        if ($name -match 'Unsigned Add-In') {
          $b = Find-Button $w 'Load Once'
          if ($b) {
            $txt = Get-Texts $w
            $how = Press $b
            if ($how) {
              $checked[$h] = 1
              Write-Log ('Pop-up (before pyRevit): ' + $name + ' | ' + ($txt -replace "`n", ' '))
              Write-Log ('  -> answered: Load Once (' + $how + ').')
              Add-Event $name $txt 'auto' 'Load Once'
            }
          }
        } elseif ($w.Current.ClassName -eq '#32770' -or $name -eq 'Revit') {
          $txt = Get-Texts $w
          if ($txt) { $checked[$h] = 1 }
          if ($txt -match 'has experienced a fatal error') {
            Write-Log ('Revit FATAL ERROR: ' + ($txt -replace "`n", ' '))
            Write-Log '  -> not answered (left for the user: save recovery files or not).'
            Add-Event $name $txt 'left' ''
            [IO.File]::WriteAllText((Join-Path $Dir 'fatal.txt'),
              ((Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + "`r`nsid=" + $Sid + "`r`n" + $txt), [Text.Encoding]::UTF8)
          }
        }
      } catch { }
    }
  }
}
Write-Log 'Dialog guard: off.'
# Revit gone before the app made the PDF: do it now (not while a Revit of this run still runs)
if ($seen -and -not $ps.Count) { Convert-LeftHtml $start.AddMinutes(-5) (Get-Date) }
