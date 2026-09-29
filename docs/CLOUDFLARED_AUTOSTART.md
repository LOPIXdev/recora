# Cloudflare Tunnel autostart on Windows

## Inspected state and choice

Inspected **2026-09-29**: `cloudflared` **2026.9.3** is installed at
`C:\Program Files (x86)\cloudflared\cloudflared.exe`. Its current
`service install --help` accepts an optional positional tunnel token and says it
writes that token to a service configuration directory for `--token-file`.
**No `cloudflared` Windows service was found** at inspection time. A named tunnel,
token, hostname, Cloudflare login and public connectivity have not been verified
on this PC. Do not treat an installed executable as a connected tunnel.

Use Cloudflare's **native Windows service**, not a second Task Scheduler task or
custom wrapper. The [current Cloudflare setup guide](https://developers.cloudflare.com/tunnel/get-started/)
documents `cloudflared.exe service install <TUNNEL_TOKEN>` for a remotely managed
named tunnel. The [cloudflared Windows implementation](https://github.com/cloudflare/cloudflared/blob/master/cmd/cloudflared/windows_service.go)
creates an Automatic service, starts it, and configures a Windows Service Control
Manager restart action after 20 seconds on service failure. It also stores the
token under `%ProgramData%\cloudflared` with an ACL limited to Administrators and
SYSTEM. These are implementation details to **verify after installation**, not
proof that a service exists now. The service installer may report a recovery
configuration error even if installation succeeds; inspect `sc.exe qfailure`.

```text
Boot -> cloudflared Windows service -> outbound named tunnel to Cloudflare
Sign-in -> Recora Local scheduled task -> http://127.0.0.1:8000
Public HTTPS hostname -> Cloudflare Access -> tunnel -> Recora loopback origin
```

The service may connect before the user signs in and Recora starts. It need not
wait for Recora: until the origin listens, a protected request may return 502;
after Recora is ready, the same route can forward requests. Do not add startup
sleeps or dependencies between the two processes. A Healthy tunnel proves edge
connectivity, **not** origin health. Cloudflare documents this distinction in
[observability](https://developers.cloudflare.com/tunnel/observability/) and its
[502 troubleshooting](https://developers.cloudflare.com/tunnel/troubleshooting/).

The connector maintains multiple edge connections and retries disconnected
ones; Windows service recovery addresses process exits. After a real network
outage, verify reconnection rather than assuming it succeeded. See
[Cloudflare tunnel availability](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/configure-tunnels/tunnel-availability/)
and the [connector supervisor](https://github.com/cloudflare/cloudflared/blob/master/supervisor/supervisor.go).

## Prerequisites — manual account action

1. Confirm the existing **named, remotely managed** tunnel and its UUID in
   **Cloudflare > Networking > Tunnels**. Retrieve that tunnel's token privately
   from **Add a replica / Windows connector**. Never paste the token into this
   repository, chat, a ticket or a saved shell script. Cloudflare explains
   [token retrieval and sensitivity](https://developers.cloudflare.com/tunnel/reference/tunnel-tokens/).
2. Confirm the published application route targets exactly **HTTP
   `http://127.0.0.1:8000`** on this same PC, without a path filter. Keep Recora
   loopback-only. Protect the whole hostname with the exact-identity Access
   policy and **Protect with Access** connector validation in
   [CLOUDFLARE_ACCESS.md](CLOUDFLARE_ACCESS.md) before publishing/resuming the
   route. Do not create an anonymous exposure window.
3. Confirm the Recora task in [WINDOWS_AUTOSTART.md](WINDOWS_AUTOSTART.md) is
   enabled, and local `/health` and `/ready` work after sign-in. This service
   setup does not change Recora's task, media code, files or credentials.

## Register the connector service — manual Administrator action

The installed executable is not on PATH, so use its absolute path. Open
**PowerShell as Administrator**. Inspect the exact installed help again before
supplying a token, especially after updates:

```powershell
$cloudflaredExe = 'C:\Program Files (x86)\cloudflared\cloudflared.exe'
& $cloudflaredExe --version
& $cloudflaredExe service --help
& $cloudflaredExe service install --help
Get-Service -Name cloudflared -ErrorAction SilentlyContinue
```

If a `cloudflared` service already exists, establish which tunnel it serves
before changing it; do **not** overwrite an unrelated connector. For this
version, the installer refuses an existing service. If the intended service is
absent, obtain the token in the dashboard yourself. Supply it through a masked
prompt so its value is not written in a saved command, transcript or Git file:

```powershell
$cloudflaredExe = 'C:\Program Files (x86)\cloudflared\cloudflared.exe'
$tunnelSecret = Read-Host 'Named tunnel token from Cloudflare' -AsSecureString
$secretPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($tunnelSecret)
try {
    $tokenArgument = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($secretPointer)
    & $cloudflaredExe service install $tokenArgument
    if ($LASTEXITCODE -ne 0) { throw 'cloudflared service installation failed.' }
} finally {
    Remove-Variable tokenArgument -ErrorAction SilentlyContinue
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($secretPointer)
    $tunnelSecret.Dispose()
}
```

The installer must receive the token once as a process argument, briefly
visible to local administrators/process inspection. Its current implementation
then writes a restricted **token file under `%ProgramData%\cloudflared`**, outside
the repository; the service uses `--token-file`. An older version may handle
credentials differently. Do not print the token file, a service `ImagePath`,
registry exports, diagnostics or command line in shared output: older service
configurations can put a token directly in `ImagePath`. Do not store tunnel
credentials in `config.local.json`, `.env`, manifests, archives or source code.
The remotely managed route lives in Cloudflare's dashboard; no local ingress
YAML, `cert.pem` or tunnel UUID credentials JSON is needed for this setup.

## Verify installation, startup and recovery

Run these **only after** installation, without printing token-bearing fields:

```powershell
Get-Service -Name cloudflared | Select-Object Name, Status, StartType
Get-CimInstance Win32_Service -Filter "Name='cloudflared'" |
    Select-Object Name, State, StartMode, StartName, ProcessId
sc.exe qfailure cloudflared
sc.exe qfailureflag cloudflared
Invoke-RestMethod 'http://127.0.0.1:8000/health'
```

Expect `Running`, `Automatic`, a real process ID and a **RESTART** recovery
action (the inspected installer requests about 20 seconds). The failure flag
should apply recovery to nonzero service exits. If recovery is missing, use
**Services > cloudflared > Properties > Recovery** or the supported Windows
`sc.exe failure` / `sc.exe failureflag` commands to set a restart action, then
query again. Do not create a second wrapper service. A manual Stop is intentional
and should leave the service stopped until you Start it; recovery handles failure,
not operator shutdown. See [Windows service recovery guidance](https://learn.microsoft.com/en-us/dotnet/core/extensions/windows-service).

In **Cloudflare > Networking > Tunnels**, inspect the **same UUID** and an active
connector. Expect Healthy when connected; Degraded indicates partial connection
loss, Down indicates no live connector. These dashboard statuses are separate
from the Windows service state. Confirm the route still points to
`http://127.0.0.1:8000` and **Protect with Access** remains enabled. Check
`Resolve-DnsName <PUBLIC_HOSTNAME>` after replacing the placeholder; it should
resolve through Cloudflare, not to the PC's public IP. On iPhone Safari with
Wi-Fi off, open `https://<PUBLIC_HOSTNAME>/`, complete Access login as the
approved identity, then open `/health` on the same hostname. Expect Recora JSON
`status: ok`, `app: recora`. An anonymous client should receive Access
login/denial, never Recora JSON; use the negative checks in the Access guide.

### Reboot and temporary network loss — manual checks

1. Reboot Windows yourself, then sign in to the account that owns the `Recora
   Local` task. Allow the service and login task to start; **do not** impose a
   fixed sleep dependency or manually run either process.
2. Verify local `/health` and `/ready` and the Recora task. Verify the
   `cloudflared` service is Running/Automatic, recovery settings remain present,
   and the same tunnel UUID returns to Healthy in the dashboard.
3. From iPhone **mobile data**, verify the authenticated public hostname and
   `/health`. Repeat a known lecture results/download URL in the same Safari
   session; anonymous/private sessions must still be denied by Access.
4. When safe, briefly disconnect and restore the PC's Internet connection.
   Keep Recora running. Observe tunnel degradation/disconnection and its return
   to Healthy after connectivity returns; recheck public `/health` on mobile
   data. A service that remains Running can still be disconnected. If it fails
   to recover, troubleshoot below. Do not claim a pass without doing this test.

No reboot, account login, tunnel connection or mobile-data check was performed
by this documentation change. The service was **not installed** because no
tunnel token or verified Cloudflare account context was available here.

## Troubleshooting and maintenance

| Observation | Check |
| --- | --- |
| Recora local `/health` works, tunnel is Down/Inactive | Check `Get-Service cloudflared`, same tunnel UUID/token, Windows Event Viewer **Windows Logs > Application** and **System** service events, outgoing DNS and port 7844; inspect recovery settings. A running service alone does not prove a connected tunnel. |
| Tunnel Healthy, local Recora `/health` fails | Check `Recora Local` status, `C:\loxi\Recora\logs\recora.log`, loopback listener and route's exact HTTP URL. A protected remote request may return 502 until Recora is ready. |
| Local Recora and tunnel healthy, public DNS fails | Check the active Cloudflare zone, proxied hostname/CNAME and route; never point DNS at the PC's IP or open router ports. |
| Public DNS works, Access login/denial appears | Check the exact approved identity, whole-hostname policy, session and connector **Protect with Access** settings. A login response means an anonymous health monitor has not reached Recora; do not bypass `/health`. |
| Tunnel Degraded or does not recover after network restoration | Check connection events, outbound port 7844 UDP/TCP and DNS; compare dashboard UUID and service state. The installed connector performs startup connectivity pre-checks. If still stuck, after restoring network, restart **only** the cloudflared service and verify the public hostname again. Do not change Recora's binding. |

Installed `cloudflared` 2026.9.3 does not automatically update on Windows;
follow [Cloudflare's update guide](https://developers.cloudflare.com/tunnel/guides/update-cloudflared/)
at a maintenance time, inspect new `service --help`, restart the service if
needed and recheck recovery. For manual service control in an Administrator
shell use `Stop-Service cloudflared`, `Start-Service cloudflared` or
`Restart-Service cloudflared`. To remove only a service you installed for this
tunnel, inspect `cloudflared service uninstall --help` first, then invoke
`& $cloudflaredExe service uninstall`; never remove a shared/unknown connector.
The installed version's uninstall attempts to remove its token file too, but
verify privately and rotate a leaked token in Cloudflare. Keep the token file,
service diagnostics and any connector logs outside the checkout. Avoid routine
debug logging; it can record headers and URLs.
