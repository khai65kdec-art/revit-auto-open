# Revit Auto Open - end of day (approved 16/12/2026): close the other open apps
# before the PC rests. Each app gets a normal "close" (like clicking X). If it
# asks to save, the Save button is pressed. If it then asks for a file name
# (Save As), or it is still open after the wait, the app is left open and the
# PC does NOT rest.
# Dot-source it, then: Close-OtherApps -Log { param($m) ... } [-OnlyPids 1,2] [-ListOnly]
# Returns @{ Closed = @(names); Left = @(@{Name; Why}) }
# Author: Nguyen Sy Khai
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
if (-not ('RaoWin' -as [type]) -or -not ([RaoWin].GetMethod('IsIconic'))) {
Add-Type -TypeDefinition @'
using System; using System.Text; using System.Collections.Generic; using System.Runtime.InteropServices;
public static class RaoWin {
  delegate bool EnumProc(IntPtr h, IntPtr p);
  [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc f, IntPtr p);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
  [DllImport("user32.dll")] public static extern bool IsWindow(IntPtr h);
  [DllImport("user32.dll")] static extern IntPtr GetWindow(IntPtr h, uint c);
  [DllImport("user32.dll")] static extern int GetWindowLong(IntPtr h, int i);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("dwmapi.dll")] static extern int DwmGetWindowAttribute(IntPtr h, int a, out int v, int s);
  public static string Title(IntPtr h) { var s = new StringBuilder(512); GetWindowText(h, s, 512); return s.ToString(); }
  public static string Cls(IntPtr h) { var s = new StringBuilder(256); GetClassName(h, s, 256); return s.ToString(); }
  public static uint Pid(IntPtr h) { uint p; GetWindowThreadProcessId(h, out p); return p; }
  static bool Cloaked(IntPtr h) { int v = 0; DwmGetWindowAttribute(h, 14, out v, 4); return v != 0; }
  // app windows as on the taskbar: visible, not cloaked, no owner, not a tool window, with a title
  public static List<IntPtr> AppWindows() {
    var r = new List<IntPtr>();
    EnumWindows((h, p) => {
      if (IsWindowVisible(h) && !Cloaked(h) && GetWindow(h, 4) == IntPtr.Zero &&
          (GetWindowLong(h, -20) & 0x80) == 0 && Title(h).Length > 0) r.Add(h);
      return true; }, IntPtr.Zero);
    return r;
  }
  // every visible top-level window of a process (main window and its dialogs)
  public static List<IntPtr> ProcWindows(uint pid) {
    var r = new List<IntPtr>();
    EnumWindows((h, p) => { if (IsWindowVisible(h) && Pid(h) == pid) r.Add(h); return true; }, IntPtr.Zero);
    return r;
  }
}
'@
}

# never closed: Windows itself, Revit (handled before), Claude, terminals,
# remote-access tools, and this script's own PowerShell
$script:RaoKeep = @('explorer','Revit','Claude','claude','ShellExperienceHost','StartMenuExperienceHost',
  'SearchHost','SearchApp','TextInputHost','LockApp','ShellHost','Widgets','WidgetBoard','dwm','csrss','winlogon',
  'ApplicationFrameHost','SystemSettings','SecurityHealthSystray','Taskmgr','WindowsTerminal','OpenConsole',
  'conhost','cmd','powershell','pwsh','powershell_ise','AnyDesk','TeamViewer','TeamViewer_Service','rustdesk',
  'remoting_host','mstsc','msrdc','UltraViewer_Desktop','Ultraviewer_Desktop','msedgewebview2','CrossDeviceResume',
  'PhoneExperienceHost','RuntimeBroker','sihost','ctfmon')
$script:RaoSave = '^(&?Save|&?Lưu|Lưu lại|Speichern|Enregistrer)$'
$script:RaoSaveAs = 'Save As|Lưu thành|Lưu dưới|Save as'

function Find-SaveButton([IntPtr]$h) {
  try {
    $e = [Windows.Automation.AutomationElement]::FromHandle($h)
    $all = @($e.FindAll([Windows.Automation.TreeScope]::Descendants, [Windows.Automation.Condition]::TrueCondition))
    # "Save changes to Drawing1.dwg?"  Yes / No (AutoCAD and older apps): Yes means Save
    $asksSave = @($all | Where-Object { $_.Current.Name -match '(?i)save|lưu' -and $_.Current.Name.Length -gt 12 }).Count -gt 0
    foreach ($b in $all) {
      $ct = $b.Current.ControlType
      if ($asksSave -and $b.Current.Name -match '^(&?Yes|&?Có)$' -and $b.Current.IsEnabled -and
          ($ct -eq [Windows.Automation.ControlType]::Button -or $ct -eq [Windows.Automation.ControlType]::Pane)) { return $b }
      if ($b.Current.Name -match $script:RaoSave -and $b.Current.IsEnabled -and
          ($ct -eq [Windows.Automation.ControlType]::Button -or $ct -eq [Windows.Automation.ControlType]::Pane -or
           $ct -eq [Windows.Automation.ControlType]::Custom)) { return $b }
    }
  } catch { }
  return $null
}

function Press-Button($b) {
  $ip = $null
  if ($b.TryGetCurrentPattern([Windows.Automation.InvokePattern]::Pattern, [ref]$ip)) { $ip.Invoke(); return }
  $h = $b.Current.NativeWindowHandle
  if ($h) { [void][RaoWin]::PostMessage([IntPtr]$h, 0x00F5, [IntPtr]::Zero, [IntPtr]::Zero); return }  # BM_CLICK
  throw 'cannot press'
}

function Close-OtherApps {
  param([scriptblock]$Log = { param($m) }, [int[]]$OnlyPids = @(), [int]$WaitSec = 45, [switch]$ListOnly, [scriptblock]$Tick = { },
        [string[]]$MinimizeNames = @('claude', 'Claude'))
  $me = $PID
  $byPid = @{}
  foreach ($h in [RaoWin]::AppWindows()) {
    $p = [int][RaoWin]::Pid($h)
    if ($p -eq $me -or $p -eq 0) { continue }
    if ($OnlyPids.Count -and $OnlyPids -notcontains $p) { continue }
    $pr = Get-Process -Id $p -ErrorAction SilentlyContinue
    if (-not $pr) { continue }
    # Claude (approved 17/12/2026): only taken off the screen (minimized), never closed, so it keeps running
    if ($MinimizeNames -contains $pr.ProcessName) {
      if (-not [RaoWin]::IsIconic($h)) {
        if ($ListOnly) { & $Log ('  would minimize: ' + $pr.ProcessName + ' - ' + [RaoWin]::Title($h)) }
        else { [void][RaoWin]::ShowWindow($h, 6); & $Log ('  minimized (kept running): ' + $pr.ProcessName + ' - ' + [RaoWin]::Title($h)) }
      }
      continue
    }
    if (-not $OnlyPids.Count -and $script:RaoKeep -contains $pr.ProcessName) { continue }  # tests pass -OnlyPids
    if (-not $byPid[$p]) { $byPid[$p] = @{ Name = $pr.ProcessName; Title = [RaoWin]::Title($h); Wins = @() } }
    $byPid[$p].Wins += $h
  }
  $res = @{ Closed = @(); Left = @() }
  if ($ListOnly) { foreach ($k in $byPid.Keys) { & $Log ('  would close: ' + $byPid[$k].Name + ' - ' + $byPid[$k].Title) }; return $res }
  # 1. ask every app to close (like clicking X)
  foreach ($k in $byPid.Keys) {
    & $Log ('  closing: ' + $byPid[$k].Name + ' - ' + $byPid[$k].Title)
    foreach ($h in $byPid[$k].Wins) { [void][RaoWin]::PostMessage($h, 0x10, [IntPtr]::Zero, [IntPtr]::Zero) }
  }
  # 2. wait; press Save on save questions; stop at Save As
  $t0 = Get-Date; $pressed = @{}; $saveAs = @{}; $hidSince = @{}; $hidden = @{}
  while ($true) {
    # an app that hid all its windows (Teams, WhatsApp... go to the tray) counts as closed (approved 16/12/2026)
    foreach ($k in @($byPid.Keys)) {
      if ($hidden[$k] -or $saveAs[$k] -or -not (Get-Process -Id $k -ErrorAction SilentlyContinue)) { continue }
      if (@([RaoWin]::ProcWindows([uint32]$k)).Count -eq 0) {
        if (-not $hidSince[$k]) { $hidSince[$k] = Get-Date }
        elseif (((Get-Date) - $hidSince[$k]).TotalSeconds -ge 3) { $hidden[$k] = $true; & $Log ('  ' + $byPid[$k].Name + ': hidden to the tray (counts as closed).') }
      } else { $hidSince.Remove($k) }
    }
    $open = @($byPid.Keys | Where-Object { -not $hidden[$_] -and (Get-Process -Id $_ -ErrorAction SilentlyContinue) })
    if (-not $open.Count -or ((Get-Date) - $t0).TotalSeconds -gt $WaitSec) { break }
    foreach ($k in $open) {
      if ($saveAs[$k]) { continue }
      foreach ($h in [RaoWin]::ProcWindows([uint32]$k)) {
        $t = [RaoWin]::Title($h)
        if ($t -match $script:RaoSaveAs) { $saveAs[$k] = $true; & $Log ('  ' + $byPid[$k].Name + ' asks for a file name (Save As): left open.'); break }
        $b = Find-SaveButton $h
        if ($b) {
          $key = "$k/$h"
          if (($pressed[$key] | Measure-Object).Count -eq 0 -or ((Get-Date) - $pressed[$key]).TotalSeconds -gt 5) {
            try { Press-Button $b; $pressed[$key] = Get-Date
                  & $Log ('  ' + $byPid[$k].Name + ': pressed Save.') } catch { }
          }
        }
      }
    }
    & $Tick; Start-Sleep -Milliseconds 700
  }
  foreach ($k in $byPid.Keys) {
    if (-not $hidden[$k] -and (Get-Process -Id $k -ErrorAction SilentlyContinue)) {
      $why = if ($saveAs[$k]) { 'asks for a file name (Save As), please save it yourself' } else { 'did not close within ' + $WaitSec + ' seconds' }
      $res.Left += @{ Name = $byPid[$k].Name; Title = $byPid[$k].Title; Why = $why }
    } else { $res.Closed += $byPid[$k].Name }
  }
  return $res
}
