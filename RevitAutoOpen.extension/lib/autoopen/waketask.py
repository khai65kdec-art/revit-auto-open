# -*- coding: utf-8 -*-
"""Windows Task Scheduler entry that wakes the PC from Sleep (WakeToRun) and
starts this Revit version with the auto-open flag.

Runs as the current user, only while that user is signed in (locked is fine),
so it needs no admin rights and no stored password."""
import os
import datetime
import tempfile

from System import Environment
from System.Diagnostics import Process, ProcessStartInfo
from System.IO import File
from System.Text import Encoding

from autoopen import storage

ENV_FLAG = "REVIT_AUTOOPEN_PY"
_DAY_NAMES = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
_FMT = "%Y-%m-%dT%H:%M:%S"


def task_name(sid=None):
    """One Windows task per schedule: 'RevitAutoOpen pyRevit 2026 #1214-193512'.
    Without id: the single task of older versions."""
    return "RevitAutoOpen pyRevit " + storage.revit_version() + ((" #" + sid) if sid else "")


def test_task_name(sid=None):
    return task_name(sid) + " (test)"


def flag_for(mode, sid):
    """'1' + id -> '1@1214-193512' (the flag value before ':k/n')."""
    return mode + (("@" + sid) if sid else "")


def _esc(text):
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;").replace("'", "&apos;"))


def catchup_task_name(sid=None):
    return task_name(sid) + " (mo bu)"


def create(s):
    """One-off or weekly task, depending on the schedule, plus the catch-up task."""
    if not s.get("id"):
        raise ValueError("schedule without id")
    if s.get("repeat"):
        _create_weekly(s)
    else:
        _create_once(s)
    try:
        _create_catchup(s)
    except Exception as ex:
        storage.log("Catch-up task not saved: " + str(ex))


# Runs at sign-in and at unlock. Opens the files late if the wake task did not run
# (PC shut down, signed out, or it did not wake). Reads schedule.json each time.
_CATCHUP_PS1 = u"""$ErrorActionPreference = 'Stop'
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
function Write-Log($m) { [IO.File]::AppendAllText((Join-Path $dir 'log.txt'), (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + '  ' + $m + "`r`n", [Text.Encoding]::UTF8) }
try {
  $sp = Join-Path $dir '%(json)s'
  if (-not (Test-Path $sp)) { exit 0 }
  $s = [IO.File]::ReadAllText($sp) | ConvertFrom-Json
  if (-not $s.enabled) { exit 0 }
  $now = Get-Date; $due = $null
  if (-not $s.repeat) {
    $d = [datetime]::ParseExact([string]$s.once_date, 'yyyy-MM-dd', $null).Date.AddHours($s.hour).AddMinutes($s.minute)
    if ($d -le $now) { $due = $d }
  } else {
    $d = $now.Date.AddHours($s.hour).AddMinutes($s.minute)
    if ($d -le $now -and (@($s.days) -contains [int]$now.DayOfWeek)) { $due = $d }
  }
  if ($due -eq $null) { exit 0 }
  $late = ($now - $due).TotalMinutes
  if ($late -lt 2 -or $late -gt %(window)d * 60) { exit 0 }
  if ($s.last_run_date -eq $now.ToString('yyyy-MM-dd')) { exit 0 }
  $key = $due.ToString('yyyy-MM-dd_HHmm')
  $marker = Join-Path $dir ('catchup_%(sid)s_' + $key + '.txt')
  if (Test-Path $marker) { exit 0 }
  # Skip only if the wake task really ran (a refused attempt also sets LastRunTime).
  try {
    $info = Get-ScheduledTaskInfo -TaskName '%(main)s' -ErrorAction Stop
    if ($info.LastRunTime -ge $due -and ($info.LastTaskResult -eq 0 -or $info.LastTaskResult -eq 267009)) { exit 0 }
  } catch { }
  # ... or if a Revit started by it already wrote to the log.
  $logf = Join-Path $dir 'log.txt'
  if (Test-Path $logf) {
    foreach ($l in (Get-Content $logf -Tail 300 -Encoding UTF8)) {
      if ($l -match '^(\\d{4}-\\d\\d-\\d\\d \\d\\d:\\d\\d:\\d\\d)  Revit .* started by the wake task \\(%(flag)s:') {
        if ([datetime]::ParseExact($matches[1], 'yyyy-MM-dd HH:mm:ss', $null) -ge $due) { exit 0 }
      }
    }
  }
  Get-ChildItem $dir -Filter 'catchup_%(sid)s_*.txt' | Remove-Item -ErrorAction SilentlyContinue
  Set-Content -Path $marker -Value $now
  Write-Log ('Catch-up (sign-in / unlock / wake): the wake task did not run at ' + $due.ToString('yyyy-MM-dd HH:mm') + ', starting Revit now.')
  Start-Process -FilePath 'cmd.exe' -ArgumentList '%(args)s' -WindowStyle Hidden
} catch { Write-Log ('Catch-up check error: ' + $_) }
"""

CATCHUP_HOURS = 12
_WAKE_QUERY = ('<QueryList><Query Id="0" Path="System"><Select Path="System">'
               "*[System[Provider[@Name='Microsoft-Windows-Power-Troubleshooter'] and EventID=1]]"
               '</Select></Query></QueryList>')


def catchup_script(s):
    sid = s.get("id") or ""
    args = command_args(s["revit_exe"], flag_for("1", sid), storage.instances(s))
    return _CATCHUP_PS1 % dict(window=CATCHUP_HOURS, main=task_name(sid or None).replace("'", "''"),
                               args=args.replace("'", "''"), sid=sid,
                               json=("schedules\\" + sid + ".json") if sid else "schedule.json",
                               flag=flag_for("1", sid))


def catchup_ps1(sid):
    return os.path.join(storage.folder(), "catchup_" + sid + ".ps1")


def _create_catchup(s, name=None, ps1=None):
    name = name or catchup_task_name(s["id"])
    ps1 = ps1 or catchup_ps1(s["id"])
    File.WriteAllText(ps1, catchup_script(s), Encoding.UTF8)
    user = _esc(Environment.UserDomainName + "\\" + Environment.UserName)
    end = ""
    if not s.get("repeat"):
        end = ("<EndBoundary>" + (storage.once_at(s) + datetime.timedelta(hours=CATCHUP_HOURS)).strftime(_FMT) +
               "</EndBoundary>")
    triggers = ("<LogonTrigger>" + end + "<Enabled>true</Enabled><UserId>" + user + "</UserId>"
                "<Delay>PT1M</Delay></LogonTrigger>"
                "<SessionStateChangeTrigger>" + end + "<Enabled>true</Enabled><UserId>" + user + "</UserId>"
                "<Delay>PT30S</Delay><StateChange>SessionUnlock</StateChange></SessionStateChangeTrigger>"
                # PC back from Sleep (also when it woke late, or not by the wake timer)
                "<EventTrigger>" + end + "<Enabled>true</Enabled><Subscription>" + _esc(_WAKE_QUERY) +
                "</Subscription><Delay>PT1M</Delay></EventTrigger>")
    action = ('<Command>powershell.exe</Command><Arguments>' +
              _esc('-NoProfile -NonInteractive -ExecutionPolicy Bypass -WindowStyle Hidden -File "' + ps1 + '"') +
              '</Arguments>')
    _register_xml(name,
                  build_xml(triggers, s["revit_exe"], "1", not s.get("repeat"), action=action,
                            description="Opens your Revit model late if the PC did not wake for it "
                                        "(Revit Auto Open, pyRevit)."))


def _create_once(s):
    at = storage.once_at(s)
    if at <= datetime.datetime.now():
        raise ValueError(u"The time " + at.strftime("%H:%M %d/%m/%Y") +
                         u" has already passed. Choose another date or time.")
    trigger = ("<TimeTrigger><StartBoundary>" + at.strftime(_FMT) + "</StartBoundary>"
               "<EndBoundary>" + (at + datetime.timedelta(hours=6)).strftime(_FMT) + "</EndBoundary>"
               "<Enabled>true</Enabled></TimeTrigger>")
    _register(task_name(s["id"]), trigger, s["revit_exe"], flag_for("1", s["id"]), delete_when_expired=True,
              nslots=storage.instances(s))


def _create_weekly(s):
    if not s.get("days"):
        raise ValueError(u"Choose at least one day.")
    start = datetime.datetime.combine(datetime.date.today(), datetime.time(s["hour"], s["minute"]))
    days = "".join("<" + _DAY_NAMES[d] + " />" for d in sorted(s["days"]))
    trigger = ("<CalendarTrigger><StartBoundary>" + start.strftime(_FMT) + "</StartBoundary>"
               "<Enabled>true</Enabled>"
               "<ScheduleByWeek><DaysOfWeek>" + days + "</DaysOfWeek>"
               "<WeeksInterval>1</WeeksInterval></ScheduleByWeek></CalendarTrigger>")
    _register(task_name(s["id"]), trigger, s["revit_exe"], flag_for("1", s["id"]), delete_when_expired=False,
              nslots=storage.instances(s))


def create_test(s, minutes_from_now=3):
    """One-off test run a few minutes from now. Removes itself afterwards."""
    at = (datetime.datetime.now() + datetime.timedelta(minutes=minutes_from_now)).replace(second=0, microsecond=0)
    trigger = ("<TimeTrigger><StartBoundary>" + at.strftime(_FMT) + "</StartBoundary>"
               "<EndBoundary>" + (at + datetime.timedelta(hours=1)).strftime(_FMT) + "</EndBoundary>"
               "<Enabled>true</Enabled></TimeTrigger>")
    _register(test_task_name(s.get("id")), trigger, s["revit_exe"], flag_for("test", s.get("id")),
              delete_when_expired=True, nslots=storage.instances(s))
    return at


def delete(sid=None):
    """Removes the Windows tasks of one schedule (no id: the old single schedule)."""
    run_schtasks('/Delete /TN "' + task_name(sid) + '" /F')
    run_schtasks('/Delete /TN "' + test_task_name(sid) + '" /F')
    run_schtasks('/Delete /TN "' + catchup_task_name(sid) + '" /F')
    if sid:
        try:
            os.remove(catchup_ps1(sid))
        except Exception:
            pass


def exists(sid=None):
    code, _ = run_schtasks('/Query /TN "' + task_name(sid) + '"')
    return code == 0


def remove_schedule(sid):
    """Delete button: tasks + the schedule file."""
    delete(sid)
    storage.delete(sid)
    storage.log("Schedule " + sid + " deleted by the user.")


def turn_off(s):
    """Keeps the schedule in the list but stops it (tasks removed)."""
    delete(s["id"])
    s["enabled"] = False
    storage.save(s)
    storage.log("Schedule " + s["id"] + " turned off by the user.")


def migrate():
    """Before v0.9 there was one schedule (schedule.json, task without id).
    Moves it into schedules\\<id>.json with its own tasks. Safe to call often."""
    old = storage.schedule_path()
    if not os.path.isfile(old):
        return None
    s = storage._read(old)
    try:
        delete(None)
        try:
            os.remove(os.path.join(storage.folder(), "catchup.ps1"))
        except Exception:
            pass
        if os.path.isfile(old + ".old"):
            os.remove(old + ".old")
        if s is None or not storage.models(s):
            os.rename(old, old + ".old")
            return None
        s["id"] = storage.new_id()
        storage.save(s)
        with open(os.path.join(storage.folder(), "migrated_id.txt"), "w") as f:
            f.write(s["id"])
        os.rename(old, old + ".old")
        if storage.is_active(s):
            create(s)
        storage.log("Old schedule moved to schedules\\" + s["id"] + ".json (" + storage.when_text(s) + ").")
        return s["id"]
    except Exception as ex:
        storage.log("Schedule migration error: " + str(ex))
        return None


def flag_id(flag):
    """'1@1214-193512:2/3' -> '1214-193512' (None for older flags)."""
    mode = (flag or "").partition(":")[0]
    return mode.partition("@")[2] or None


def parse_flag(flag):
    """'1@id:2/3' or '1' -> ('1', 2, 3): mode, this Revit's number, how many Revit."""
    mode, _, slot = (flag or "").partition(":")
    mode = mode.partition("@")[0]
    k, n = 1, 1
    try:
        if slot:
            k, n = [int(x) for x in slot.split("/")]
    except Exception:
        k, n = 1, 1
    return mode, k, n


def command_args(revit_exe, flag_value, nslots=1):
    """cmd sets the flag, starts Revit and exits (Revit keeps the flag).
    Several Revit: started 30 s apart, each knows its number (1/2, 2/2 ...)."""
    parts = []
    try:
        from autoopen import guard
        parts.append(guard.command(nslots, flag_id(flag_value + ":")))  # dialogs before pyRevit loads (unsigned add-in), fatal error
    except Exception as ex:
        storage.log("Dialog guard not added: " + str(ex))
    for k in range(1, max(1, nslots) + 1):
        if k > 1:
            parts.append('ping -n 31 127.0.0.1 >nul')
        parts.append('set ' + ENV_FLAG + '=' + flag_value + ':' + str(k) + '/' + str(nslots) +
                     '&& start "" "' + revit_exe + '"')
    return '/c ' + ' & '.join(parts)


def build_xml(trigger_xml, revit_exe, flag_value, delete_when_expired, nslots=1, action=None,
              description=None):
    user = Environment.UserDomainName + "\\" + Environment.UserName
    if action is None:
        action = ("<Command>cmd.exe</Command><Arguments>" +
                  _esc(command_args(revit_exe, flag_value, nslots)) + "</Arguments>")
    wake = description is None  # only the main task wakes the PC
    description = description or "Wakes this PC and opens your Revit model (Revit Auto Open, pyRevit)."
    return (
        '<?xml version="1.0" encoding="UTF-16"?>'
        '<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">'
        '<RegistrationInfo><Author>Nguyen Sy Khai</Author>'
        '<Description>' + _esc(description) + '</Description>'
        '</RegistrationInfo>'
        '<Triggers>' + trigger_xml + '</Triggers>'
        '<Principals><Principal id="Author">'
        '<UserId>' + _esc(user) + '</UserId>'
        '<LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel>'
        '</Principal></Principals>'
        '<Settings>'
        '<MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>'
        '<DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>'
        '<StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>'
        # A missed run is caught up by the separate "(mo bu)" task at sign-in / unlock.
        '<StartWhenAvailable>false</StartWhenAvailable>'
        '<RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>'
        '<IdleSettings><StopOnIdleEnd>false</StopOnIdleEnd><RestartOnIdle>false</RestartOnIdle></IdleSettings>'
        '<AllowStartOnDemand>true</AllowStartOnDemand>'
        '<Enabled>true</Enabled><Hidden>false</Hidden>'
        '<RunOnlyIfIdle>false</RunOnlyIfIdle>'
        '<WakeToRun>' + ('true' if wake else 'false') + '</WakeToRun>'
        '<ExecutionTimeLimit>PT1H</ExecutionTimeLimit>'
        + ('<DeleteExpiredTaskAfter>PT1H</DeleteExpiredTaskAfter>' if delete_when_expired else '') +
        '<Priority>4</Priority>'
        '</Settings>'
        '<Actions Context="Author"><Exec>' + action + '</Exec></Actions>'
        '</Task>')


def _register(name, trigger_xml, revit_exe, flag_value, delete_when_expired, nslots=1):
    if not revit_exe or not os.path.isfile(revit_exe):
        raise ValueError(u"Revit.exe not found: " + (revit_exe or u"(empty)"))
    _register_xml(name, build_xml(trigger_xml, revit_exe, flag_value, delete_when_expired, nslots))


def _register_xml(name, xml):
    tmp = os.path.join(tempfile.gettempdir(), "RevitAutoOpen_pyRevit_task.xml")
    File.WriteAllText(tmp, xml, Encoding.Unicode)  # schtasks wants UTF-16
    try:
        code, out = run_schtasks('/Create /TN "' + name + '" /XML "' + tmp + '" /F')
        if code != 0:
            raise ValueError(u"Windows Task Scheduler did not accept the schedule:\n" + out)
        storage.log("Task '" + name + "' saved. " + out.strip())
    finally:
        try:
            os.remove(tmp)
        except Exception:
            pass


def run_schtasks(args):
    return run("schtasks.exe", args)


def run(exe, args, timeout_ms=30000):
    """Runs a console program without a window. Returns (exit code, output)."""
    psi = ProcessStartInfo(exe, args)
    psi.UseShellExecute = False
    psi.CreateNoWindow = True
    psi.RedirectStandardOutput = True
    psi.RedirectStandardError = True
    p = Process.Start(psi)
    out = p.StandardOutput.ReadToEnd()
    err = p.StandardError.ReadToEnd()
    p.WaitForExit(timeout_ms)
    return p.ExitCode, out + err
