#requires -Version 5.1
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('Install', 'Start', 'Stop', 'Restart', 'Disable', 'Enable', 'Remove', 'Status')]
    [string]$Action,
    [ValidatePattern('^[A-Za-z0-9][A-Za-z0-9 ._-]{0,79}$')]
    [string]$TaskName = 'Recora Local'
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module ScheduledTasks -ErrorAction Stop
$recoraRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$pythonExe = Join-Path $recoraRoot '.venv\Scripts\python.exe'
$pythonWindowless = Join-Path $recoraRoot '.venv\Scripts\pythonw.exe'
$taskArguments = '-m app.runtime'
$description = 'Recora local runtime; managed by scripts/recora_task.ps1'
$userSid = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$taskKey = @{ TaskName = $TaskName; TaskPath = '\' }

function Get-ManagedTask {
    # Enumerate explicitly so an access failure is not mistaken for "missing".
    $found = Get-ScheduledTask -TaskPath '\' -ErrorAction Stop | Where-Object TaskName -eq $TaskName
    if ($null -eq $found) { return $null }
    $actions = @($found.Actions)
    $registeredUser = $found.Principal.UserId
    if ($registeredUser -notlike 'S-1-*') {
        $registeredUser = ([Security.Principal.NTAccount]$registeredUser).Translate([Security.Principal.SecurityIdentifier]).Value
    }
    if ($found.Description -ne $description -or $actions.Count -ne 1 -or
        $actions[0].Execute -ne $pythonWindowless -or
        $actions[0].Arguments -ne $taskArguments -or
        $actions[0].WorkingDirectory -ne $recoraRoot -or
        $registeredUser -ne $userSid) {
        throw "Task '$TaskName' is not this checkout's task for this user. Refusing to modify it."
    }
    return $found
}

function Get-RecoraSettings {
    if (!(Test-Path -LiteralPath $pythonExe -PathType Leaf) -or
        !(Test-Path -LiteralPath $pythonWindowless -PathType Leaf)) {
        throw 'Create the project virtual environment and install requirements first.'
    }
    $probe = @'
import json, sys
try:
    import app.runtime
    from app.config import load_settings
    s = load_settings()
    print(json.dumps(dict(host=s.host, port=s.port, data_root=str(s.data_root), log_dir=str(s.log_dir))))
except Exception:
    print('Recora configuration/dependencies are invalid.', file=sys.stderr)
    sys.exit(1)
'@
    Push-Location -LiteralPath $recoraRoot
    try {
        $json = & $pythonExe -c $probe
        if ($LASTEXITCODE -ne 0) { throw 'Recora preflight failed; check local config and dependencies.' }
        return ($json | ConvertFrom-Json)
    } finally { Pop-Location }
}

function Start-RecoraTask {
    $current = Get-ManagedTask
    if ($null -eq $current) { throw 'Install the Recora task first.' }
    if ($current.State -eq 'Disabled') { throw 'Enable the Recora task before starting it.' }
    if ($current.State -eq 'Running') { Write-Output 'Recora task is already running.'; return }
    $settings = Get-RecoraSettings
    $listeners = [Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties().GetActiveTcpListeners()
    if (@($listeners | Where-Object Port -eq $settings.port).Count -gt 0) {
        throw 'The configured port already has a listener. Stop the manual origin or resolve the conflict first.'
    }
    Start-ScheduledTask @taskKey -ErrorAction Stop
    Write-Output 'Start requested. Check Status, /health and /ready.'
}

function Stop-RecoraTask {
    $current = Get-ManagedTask
    if ($null -eq $current) { throw 'The Recora task is not installed.' }
    if ($current.State -eq 'Running') {
        Stop-ScheduledTask @taskKey -ErrorAction Stop
        $deadline = [DateTime]::UtcNow.AddSeconds(30)
        do {
            Start-Sleep -Milliseconds 250
            $current = Get-ManagedTask
            if ([DateTime]::UtcNow -ge $deadline) { throw 'Task did not stop within 30 seconds. Inspect it before restarting.' }
        } while ($current.State -eq 'Running')
    }
    Write-Output 'Recora task stopped. Other/manual processes were not stopped.'
}

$existing = Get-ManagedTask
if ($Action -eq 'Status') {
    if ($null -eq $existing) { Write-Output 'Recora task is not installed.' }
    else {
        $info = Get-ScheduledTaskInfo @taskKey -ErrorAction Stop
        [pscustomobject]@{
            Task = $TaskName; State = $existing.State; Enabled = $existing.Settings.Enabled
            LastRunTime = $info.LastRunTime; LastTaskResult = $info.LastTaskResult
            LastTaskResultHex = ('0x{0:X}' -f $info.LastTaskResult)
            Interpreter = $existing.Actions[0].Execute; Arguments = $existing.Actions[0].Arguments
            WorkingDirectory = $existing.Actions[0].WorkingDirectory
        } | Format-List
    }
    $settings = Get-RecoraSettings
    $originHost = if ($settings.host.Contains(':')) { '[' + $settings.host + ']' } else { $settings.host }
    Write-Output "Local origin: http://${originHost}:$($settings.port)"
    Write-Output "Data root: $($settings.data_root)"
    Write-Output "Application log: $(Join-Path $settings.log_dir 'recora.log')"
    # Include the venv redirector and its child if Windows uses both.
    $pythonProcesses = @(Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'" -ErrorAction Stop)
    $runtimeProcesses = @($pythonProcesses |
        Where-Object { $_.CommandLine -and
            $_.CommandLine -match '(^|\s)-m\s+app\.runtime(\s|$)' -and
            ($_.ExecutablePath -eq $pythonWindowless -or $_.ExecutablePath -eq $pythonExe -or
             $_.CommandLine.Contains($pythonWindowless) -or $_.CommandLine.Contains($pythonExe)) })
    do {
        $runtimeIds = @($runtimeProcesses | ForEach-Object { $_.ProcessId })
        $children = @($pythonProcesses | Where-Object {
            $_.ParentProcessId -in $runtimeIds -and $_.ProcessId -notin $runtimeIds })
        $runtimeProcesses += $children
    } while ($children.Count -gt 0)
    $runtimeProcesses | Select-Object ProcessId, ParentProcessId, Name
    return
}

if ($Action -eq 'Install') {
    $null = Get-RecoraSettings
    if ($null -ne $existing) { Write-Output 'Matching Recora task already exists; no changes made.'; return }
    $taskAction = New-ScheduledTaskAction -Execute $pythonWindowless -Argument $taskArguments -WorkingDirectory $recoraRoot -ErrorAction Stop
    $trigger = New-ScheduledTaskTrigger -AtLogOn -User $userSid -ErrorAction Stop
    $trigger.Delay = 'PT15S'
    $principal = New-ScheduledTaskPrincipal -UserId $userSid -LogonType Interactive -RunLevel Limited -ErrorAction Stop
    $settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit ([TimeSpan]::Zero) `
        -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
        -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -ErrorAction Stop
    if ($PSCmdlet.ShouldProcess($TaskName, 'Register current-user Recora logon task (does not start it)')) {
        Register-ScheduledTask @taskKey -Action $taskAction -Trigger $trigger -Principal $principal `
            -Settings $settings -Description $description -ErrorAction Stop | Out-Null
        Write-Output 'Recora task installed. Use -Action Start to run it now.'
    }
    return
}

if ($null -eq $existing) { throw 'The Recora task is not installed.' }
if (!$PSCmdlet.ShouldProcess($TaskName, $Action)) { return }
switch ($Action) {
    'Start' { Start-RecoraTask }
    'Stop' { Stop-RecoraTask }
    'Restart' { Stop-RecoraTask; Start-RecoraTask }
    'Disable' { Disable-ScheduledTask @taskKey -ErrorAction Stop | Out-Null; Write-Output 'Disabled future starts; a running task is not stopped.' }
    'Enable' { Enable-ScheduledTask @taskKey -ErrorAction Stop | Out-Null; Write-Output 'Enabled future starts; use Start to run now.' }
    'Remove' {
        if ($existing.State -eq 'Running') { throw 'Stop the Recora task before removing it.' }
        Unregister-ScheduledTask @taskKey -Confirm:$false -ErrorAction Stop
        Write-Output 'Recora task removed. Application, data and logs retained.'
    }
}
