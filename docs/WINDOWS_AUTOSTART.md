# Recora autostart on Windows

## Chosen mechanism

Use **Task Scheduler at the current user's sign-in**, with an interactive token
and **Limited** privileges. No password, Administrator shell, service wrapper or
third-party manager is needed for the normal setup. Microsoft permits tasks for
your own account at normal privileges; see
[task security contexts](https://learn.microsoft.com/en-us/windows/win32/taskschd/security-contexts-for-running-tasks).
If organization policy denies registration outside the Codex sandbox, ask its
administrator to permit this task. Do not switch Recora to SYSTEM/highest privileges.

After reboot, **sign in as the account that installed the task**. Recora starts
15 seconds later without a terminal. This is login startup, not unattended
pre-login startup. Locking the session keeps it running; sign-out/shutdown may
terminate it. Sleep pauses availability. Pre-login operation requires a separate
account/service design.

The task uses the production-like mode from [RUNNING_WINDOWS.md](RUNNING_WINDOWS.md):
one worker, no reload, the same configuration, data root, rotating logs and
loopback origin. **No cloudflared installation or autostart changes are included
in this Recora task.** For the separate native connector service, see
[CLOUDFLARED_AUTOSTART.md](CLOUDFLARED_AUTOSTART.md).

## Task definition

| Setting | Value for this checkout |
| --- | --- |
| Task Scheduler Library name | `Recora Local` |
| Program | `C:\loxi\Recora\.venv\Scripts\pythonw.exe` |
| Arguments | `-m app.runtime` |
| Working directory | `C:\loxi\Recora` |
| Trigger | This user's sign-in, 15-second delay |
| Principal | Current user SID, interactive logon, Limited |
| Multiple instances | IgnoreNew |
| Execution time limit | None (`PT0S`) |
| Failed-exit retries | Three, one minute apart |
| Conditions | Allowed on battery; no idle or network requirement |

Task settings follow [Microsoft's reference](https://learn.microsoft.com/en-us/powershell/module/scheduledtasks/new-scheduledtasksettingsset).
The windowless venv interpreter is tracked directly by Task Scheduler, with no
detached shell wrapper. Windows may show a venv redirector and its Python child;
they form one runtime, not two server instances. Logging works without console
streams.

The helper derives absolute paths from its own location, independently of shell
working directory. Config paths still resolve against the repository. Defaults:

- Origin: **http://127.0.0.1:8000**.
- Data: `C:\loxi\Recora\data`.
- Rotating log: `C:\loxi\Recora\logs\recora.log`.

`config.local.json` overrides remain authoritative; `Status` reports resolved
paths. Configure absolute FFmpeg/ffprobe paths for reliable sign-in operation.
Missing tools keep the server alive with `/ready` 503; retries do not repair
dependencies or configuration.

## Install/register and start

Use the Windows account that owns your data. Prepare the existing virtual
environment and requirements using the Windows run guide; keep the checkout at
its final location. Finish lecture operations and stop any manual Recora with
**Ctrl+C**, then run in an ordinary PowerShell window:

```powershell
$recoraTask = 'C:\loxi\Recora\scripts\recora_task.ps1'
& $recoraTask -Action Install -WhatIf
& $recoraTask -Action Install
& $recoraTask -Action Start
& $recoraTask -Action Status
Invoke-RestMethod 'http://127.0.0.1:8000/health'
Invoke-RestMethod 'http://127.0.0.1:8000/ready'
```

Allow up to 30 seconds for initial startup before retrying health. Install
registers without starting; Start runs immediately. Repeating Install leaves a
matching task intact and refuses to overwrite an unrelated task. `-WhatIf`
previews changes. Installation writes no packages, passwords or config files.
Close PowerShell; the task continues. Inspect it with `taskschd.msc` under
**Task Scheduler Library > Recora Local**.

If local script execution is blocked, review the helper and invoke it with a
policy scoped only to this process:

```powershell
& "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy RemoteSigned -File 'C:\loxi\Recora\scripts\recora_task.ps1' -Action Install
```

Do not change machine-wide execution policy. An Internet-marked downloaded
script may need **Properties > Unblock** after review; enforced organization
policy may require administrator assistance. The task runs Python directly,
so later logon starts do not depend on PowerShell execution policy.

## Start, stop, restart, disable and remove

Define `$recoraTask = 'C:\loxi\Recora\scripts\recora_task.ps1'` in each new window.

| Operation | Command | Result |
| --- | --- | --- |
| Start | `& $recoraTask -Action Start` | Runs now; keeps an already running task |
| Stop | `& $recoraTask -Action Stop` | Stops this task; retains future logon starts |
| Restart | `& $recoraTask -Action Restart` | Stops, waits for exit, starts |
| Disable | `& $recoraTask -Action Disable` | Prevents future starts; does not stop the current run |
| Stop and disable | Run Disable, then Stop | Keeps it off for maintenance/development |
| Enable | `& $recoraTask -Action Enable` | Restores logon starts; use Start to run now |
| Uninstall/remove | `& $recoraTask -Action Remove` | Removes a stopped task; retains code, data and logs |
| Inspect | `& $recoraTask -Action Status` | Shows state/result, absolute paths and process IDs |

**Finish uploads/processing before Stop/Restart or Windows sign-out/reboot.**
Task Scheduler termination can force-stop the process rather than perform
Uvicorn's graceful Ctrl+C shutdown; a shutdown log is not guaranteed. Existing
restart recovery marks interrupted running audio jobs, retains originals and
does not silently resume them. No web shutdown endpoint is added.

Start/Restart refuse a busy configured port. IgnoreNew prevents overlapping task
actions. The normal Windows runtime also holds a global named mutex per resolved
data root **before opening logs or recovering lectures**. A duplicate normal
runner exits without touching the owner's jobs/logs; Windows releases the guard
after a crash. No lock file needs deleting. This guard does not cover the separate
development `uvicorn` command: disable/stop the task before development.

After three failed-exit retries, fix the cause and run Start. This task does not
monitor readiness, wake a sleeping PC or restart a live unresponsive server.
Restart applies config changes. To move the checkout, stop/remove its old task,
prepare the new location and install there. The helper will not silently replace
an old-location or another user's task. It never kills unknown Python processes.

## Inspect status and logs

```powershell
& 'C:\loxi\Recora\scripts\recora_task.ps1' -Action Status
Get-ScheduledTask -TaskName 'Recora Local' -TaskPath '\' | Select-Object TaskName, State
Get-ScheduledTaskInfo -TaskName 'Recora Local' -TaskPath '\' | Select-Object LastRunTime, LastTaskResult
Get-NetTCPConnection -LocalPort 8000 -State Listen | Select-Object LocalAddress, LocalPort, OwningProcess
Get-Content -LiteralPath 'C:\loxi\Recora\logs\recora.log' -Tail 20
```

Use your configured port/log if overridden. Expect Running, one loopback listener
owner, a startup log event and working health. `0x41301` is the usual Task
Scheduler running result; `0` is the last completed success, not proof of a live
server. Compare state with health. Inspect nonzero completed failures in Task
Scheduler's History or Event Viewer **Applications and Services Logs > Microsoft
> Windows > TaskScheduler > Operational** (history may be disabled).
`0x41306` after an explicit Stop means the user terminated the task and is
expected. See [Task Scheduler status codes](https://learn.microsoft.com/en-us/windows/win32/taskschd/task-scheduler-error-and-success-constants).

A bad interpreter or invalid/unwritable logging configuration can fail before
an app startup log is written. Do not add unbounded stdout capture. For `/ready`
503 inspect `/api/system/status` and tool/data permissions. For a busy port,
identify and stop the correct manual origin; never kill an unknown listener.
The helper checks task name, action, checkout and user before modifying it.

## Exact restart and data persistence checklist — user action

1. Before reboot, verify local health/readiness. Open an **existing lecture** at
   `http://127.0.0.1:8000/lectures/<LECTURE_ID>` and its status URL
   `/api/lectures/<LECTURE_ID>`. Record the ID; if exports exist, save/hash a
   sample download privately. Keep the same data root.
2. Finish active jobs, then **restart Windows yourself**. Sign in as the task's
   installing account, wait 15–30 seconds, and do not manually launch Recora.
3. Run Status and local `/health` and `/ready`. Expect Running, `status: ok`,
   `app: recora`, readiness 200 when dependencies are available, and a fresh
   startup event in the existing log location.
4. Check the port command above: one listener owner at `127.0.0.1:8000`.
   Status must show one runtime chain, allowing the venv redirector. Run Start
   twice: the listener PID must stay the same. A second normal
   `python.exe -m app.runtime` must report already running and exit without a
   second startup/recovery event.
5. Reopen the same lecture/status URL; confirm originals/metadata remain
   accessible and existing downloads work. Compare the sample hash if available.
   Close PowerShell, lock/unlock Windows and confirm health still responds.
6. When idle, exercise Stop/Start, Restart, Disable/Enable and optionally
   Remove/Install. Stop must remove this task's listener; Disable alone leaves
   the current run alive. Removal must retain lecture data and logs. Leave the
   task enabled and running when you want sign-in autostart.

## Verification recorded for this change

On **2026-09-29**, `Recora Local` was registered from a non-elevated process for
the current user at Limited privileges and left enabled/Running. Live checks
passed for Start, Stop, Restart, Disable/Enable, Remove/Install, repeated starts
and launcher duplicate rejection from another working directory. Local health
and readiness passed at `127.0.0.1:8000`; logging used the existing log location.
The helper also ran successfully under built-in Windows PowerShell 5.1, and its
syntax and the guide's PowerShell examples were checked.

All **237 application tests passed, none skipped**, including a full run while
the scheduled server was active. All 18 existing lecture status/results pages
remained accessible, 145 existing lecture file hashes were unchanged across the
handover/task-management checks, and an existing full archive download matched
its recorded hash. No Windows reboot was performed; the checklist above remains
a required manual check before claiming reboot reliability.

Manage cloudflared independently through its
[native service guide](CLOUDFLARED_AUTOSTART.md).
