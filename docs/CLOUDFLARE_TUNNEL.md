# Cloudflare Tunnel on Windows

## Scope and current state

This guide prepares the existing Recora process for a **named, persistent,
dashboard-managed tunnel**. See [CLOUDFLARED_AUTOSTART.md](CLOUDFLARED_AUTOSTART.md)
for the inspected Windows connector and its native service registration/recovery.
Account login, DNS and Access policy changes remain manual.

Inspected on **2026-09-29**: the configured local origin is
**http://127.0.0.1:8000**. There is no `config.local.json` override, and
`cloudflared` **2026.9.3** is installed at
`C:\Program Files (x86)\cloudflared\cloudflared.exe`, but not on PATH. No
`cloudflared` Windows service was present. Its installed `service install --help`
supports an optional tunnel token and stores it in a protected service token
file. The account's tunnel UUID/hostname and public connectivity are unverified.

## Architecture

```text
Public HTTPS hostname: https://<PUBLIC_HOSTNAME>
    -> Cloudflare edge (public TLS certificate)
    -> named tunnel: <TUNNEL_NAME> / <TUNNEL_UUID>
    -> cloudflared Windows service on the Recora PC
    -> http://127.0.0.1:8000 (Recora, one worker, no reload)
```

Keep Recora on **127.0.0.1**, with `cloudflared` on the same Windows machine.
The local HTTP hop stays on loopback; the public connection uses HTTPS and the
tunnel connection is encrypted. Configure **HTTP**, not HTTPS, for this origin.
There is no reason to bind Recora to `0.0.0.0` for this design. Do not forward
router ports, expose port 8000 to the Internet, or point DNS at the PC's public
IP. Cloudflare Tunnel uses outbound connections. See the
[official architecture](https://developers.cloudflare.com/tunnel/).

Restrictive networks must permit outbound tunnel traffic on port **7844**:
UDP for QUIC or TCP for HTTP/2. Use the current official destination list if an
egress allowlist is required; DNS and dashboard/download access also need to
work. No inbound router or Windows firewall opening is needed. See
[tunnel firewall requirements](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/configure-tunnels/tunnel-with-firewall/).

Protect the whole hostname with [Cloudflare Access](CLOUDFLARE_ACCESS.md) before
publishing its route. A route without Access makes Recora's unauthenticated
endpoints public. Create the Access application/policy first, enable the
connector's **Protect with Access** validation, then publish and verify with
sample data. Creating a connector without publishing a route does not make
Recora's hostname available yet.

## Responsibility boundary

| Codex/repository work | User actions on Windows/Cloudflare |
| --- | --- |
| Inspect binding, document setup and ignore private files | Install/update `cloudflared` and inspect its actual help/version |
| Run local tests and verify secret-free templates | Sign in to Cloudflare and select the correct account |
| Preserve media, timelines, download validation and localhost binding | Add/verify a domain, change nameservers if needed, and choose a hostname |
| Prepare reproducible verification commands | Create the named tunnel, obtain its token, install the service as Administrator, publish DNS/route and run public checks |

No account login, ownership verification, connector connection, DNS resolution,
or public endpoint success is claimed by this repository change.

## 1. Check the local origin

Follow [RUNNING_WINDOWS.md](RUNNING_WINDOWS.md). If the current-user task from
[WINDOWS_AUTOSTART.md](WINDOWS_AUTOSTART.md) is already running, inspect it:

```powershell
& 'C:\loxi\Recora\scripts\recora_task.ps1' -Action Status
```

In another PowerShell window:

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/health'
Invoke-RestMethod 'http://127.0.0.1:8000/ready'
netstat -ano -p tcp | Select-String ':8000\s+.*LISTENING'
```

Expect health `status: ok`, `app: recora`, readiness `status: ready`, and a
listener at `127.0.0.1:8000`. Readiness HTTP 503 means local tools/storage need
attention; inspect `/api/system/status` and the Windows run guide first. If you
deliberately change the local port, update the tunnel's service URL to match.
Retain the existing `proxy_headers=False` setting; this setup does not need
client-IP forwarding or trust changes.

## 2. Install and inspect cloudflared — user action

The installed version is 2026.9.3. If it is missing or moved, use
[Cloudflare's official downloads](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/downloads/)
and adjust the absolute path below. Keep the executable at a stable path outside
the repository.

```powershell
$cloudflaredExe = 'C:\Program Files (x86)\cloudflared\cloudflared.exe'
& $cloudflaredExe --version
& $cloudflaredExe --help
& $cloudflaredExe tunnel --help
& $cloudflaredExe tunnel run --help
& $cloudflaredExe service --help
& $cloudflaredExe service install --help
```

Record the version without recording tokens. If installed help differs from
this guide, use its syntax and the dashboard's current Windows install command.
Recheck help after upgrades. The executable was already present at inspection;
this documentation change does not install a service.

## 3. Create a named tunnel — user login/domain action

1. Sign in to your Cloudflare account yourself. Ensure the intended domain is
   active in that account; domain onboarding/ownership is your manual step.
2. Open **Networking > Tunnels**. If a suitable named tunnel already exists,
   verify its UUID; otherwise choose **Create Tunnel**, name it `<TUNNEL_NAME>`
   (for example `recora-windows`) and record its UUID.
3. Select the Windows architecture under the connector setup instructions.
4. Retrieve the tunnel token privately from that tunnel's install command.
   Do not paste it into chat, an issue, this guide, or any repository file.

This is a remotely managed named tunnel: its routing configuration lives in
the dashboard, so a local ingress YAML file or account `cert.pem` is unnecessary
for the connector. This guide uses no API token and no quick/random tunnel.
See [named tunnel setup](https://developers.cloudflare.com/tunnel/get-started/)
and [tunnel tokens](https://developers.cloudflare.com/tunnel/reference/tunnel-tokens/).

## 4. Install the connector as a Windows service — user Administrator action

Follow [CLOUDFLARED_AUTOSTART.md](CLOUDFLARED_AUTOSTART.md) for the **current
installed CLI syntax**, masked token entry, `%ProgramData%\cloudflared` credential
location, automatic service/recovery checks and exact reboot/network-loss test.
Do not run `service install` without the intended named tunnel's token: no
`cloudflared` service was found at inspection, and no tunnel credentials were
available here. The service can start at boot before the Recora login task and
serve the route once the local origin becomes ready; no startup sleep is needed.

## 5. Publish the hostname — user DNS/route action

Choose `<PUBLIC_HOSTNAME>`, such as `recora.example.com`, within your active
Cloudflare domain. First complete the whole-hostname policy and connector
validation in [CLOUDFLARE_ACCESS.md](CLOUDFLARE_ACCESS.md). In the named tunnel's
**Routes**, add a **Published application** route for that hostname. Set service
type **HTTP**, service URL
**http://127.0.0.1:8000**, and leave the optional path empty to route the whole
application. If the UI splits type and URL, enter `127.0.0.1:8000` in its URL
field. Do not configure origin TLS bypass or an HTTPS redirect at Recora.

Confirm the hostname's DNS record is proxied and targets
`<TUNNEL_UUID>.cfargotunnel.com`; the dashboard route flow may create it for you.
Resolve any existing record conflict explicitly. Do not use a public-PC-IP
A record or a DNS-only workaround. This mapping follows the
[published application setup](https://developers.cloudflare.com/tunnel/get-started/).

Route to the application only. Never route a file server, data directory,
log directory, repository directory, or arbitrary filesystem download endpoint.
The existing ID validation, safe paths, file hashes and lecture-scoped download
routes stay authoritative. Preserve response cache headers; do not add a
Cache Everything rule or an edge TTL that overrides `no-store`. See
[Cloudflare cache behavior](https://developers.cloudflare.com/cache/concepts/default-cache-behavior/).

## 6. Exact verification checklist — user action

Replace the example hostname below with the one you published.

### A. Connector connected

```powershell
Get-Service -Name cloudflared | Select-Object Name, Status, StartType
```

Expect `Running` and `Automatic`. Then inspect the **same tunnel UUID** in
Cloudflare **Networking > Tunnels** and confirm **Healthy** with an active
connector. A Running Windows service alone does not prove an edge connection,
and Healthy does not prove the origin responds. See
[tunnel health status](https://developers.cloudflare.com/tunnel/observability/).

### B. Public hostname resolves

```powershell
$publicHostname = 'recora.example.com' # Replace with your actual hostname.
Resolve-DnsName -Name $publicHostname -Type A
```

Expect a successful answer. Check the proxied CNAME target in the dashboard;
public DNS may return Cloudflare edge addresses instead of showing the CNAME.
See [proxied DNS behavior](https://developers.cloudflare.com/dns/proxy-status/).
Do not expect the PC's public/private IP. If needed, repeat with a public
resolver: `Resolve-DnsName -Name $publicHostname -Type A -Server 1.1.1.1`.

### C. Health reachable through HTTPS

In a browser, open `https://<PUBLIC_HOSTNAME>/`, complete Access login as the
approved identity, then open `https://<PUBLIC_HOSTNAME>/health` in the same
browser. Expect HTTP 200 and JSON `status: ok`, `app: recora`. An anonymous
PowerShell request must instead receive Access login/denial; do not treat a
login page's HTTP 200 as a healthy Recora response or bypass health protection.

The hostname must have a valid public HTTPS certificate; do not skip certificate
verification. Repeat on cellular iPhone Safari with the approved login, and
run the private-browser, unauthenticated-device and cookie-free checks in
[the Access guide](CLOUDFLARE_ACCESS.md#exact-manual-verification-checklist).
Also check local `/ready` is still 200. Do not infer that large uploads or long
processing requests are supported from a successful health check.

### D. Windows restart and network loss

Follow the [connector autostart checklist](CLOUDFLARED_AUTOSTART.md#reboot-and-temporary-network-loss--manual-checks):
reboot/sign in, verify the Recora task and local `/health`, confirm the native
cloudflared service and same tunnel UUID, then verify the authenticated hostname
from mobile data. Briefly restore the PC's network after a controlled outage and
confirm the tunnel reconnects. Record results only after performing each check.

## Secrets and Git

Keep tunnel credentials outside the checkout. This installed cloudflared version
uses a restricted token file under **`%ProgramData%\cloudflared`** for a
token-installed service; see [connector autostart](CLOUDFLARED_AUTOSTART.md).
Never store tokens in `config.local.json`, source code, examples, manifests or
archives. The dashboard-managed service needs no UUID credentials JSON or API token.
If you later choose a locally managed setup, keep its `cert.pem`, tunnel UUID JSON
and filled configuration outside Git too.

As protection against accidental copies, `.gitignore` excludes `.cloudflared/`,
root `cloudflared/` and `secrets/`, local cloudflared YAML files, standard token/
credentials filenames, UUID-named JSON credentials and `cert.pem`. `.env` and
local Recora settings were already ignored. Check rules without creating secrets:

```powershell
git check-ignore .cloudflared/config.yml .cloudflared/tunnel-token.txt cloudflared.local.yml tunnel-token.txt cert.pem
git status --short
```

Each sample path should be printed as ignored. Ignore rules do not protect
already tracked or force-added files; never force-add credentials. If a token
leaks, rotate it in Cloudflare rather than just deleting the local file. Anyone
holding a tunnel token can run that connector; see
[token handling](https://developers.cloudflare.com/tunnel/reference/tunnel-tokens/).

## Recora compatibility limits

- Recora's local defaults allow **1 GiB audio / 2 GiB total upload**. The browser
  now sends one file chunk per request (8 MiB by default, configurable with
  `upload_chunk_bytes`), so an entire lecture
  does not need to fit Cloudflare's per-request limit. The original multipart
  endpoint still accepts one request for existing clients. Cloudflare currently
  documents **100 MB** upload limits for Free/Pro and **200 MB** for Business;
  the zone can impose a lower limit. Verify the actual zone setting and test on
  mobile data. See
  [Cloudflare upload limits](https://developers.cloudflare.com/support/troubleshooting/http-status-codes/4xx-client-error/error-413/).
- Recora processing POSTs wait for completion. Cloudflare's currently documented
  default proxy read timeout is **125 seconds**; longer requests may receive 524
  while the local operation is still running. Check lecture status before retrying
  to avoid unnecessary work. Keep long processing local in this step; tunnel
  settings cannot promise unlimited request time. See
  [Cloudflare timeout behavior](https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-5xx-errors/error-524/).

These are transport constraints for the existing workflow, not changes to media,
timelines, packages, archive formats, or download protections.

## Stop, restart and troubleshoot

In Administrator PowerShell, use `Stop-Service cloudflared`,
`Start-Service cloudflared`, or `Restart-Service cloudflared` for the connector.
Stop/restart Recora using its normal Windows procedure separately; drain active
lecture operations first. Pause public access by stopping the connector or
removing the published route while Access configuration needs repair. If the
connector serves other applications, pause only Recora's published route.

| Observation | Check next |
| --- | --- |
| Service missing/stopped | Executable path, installed help, service installation and user permissions |
| Tunnel Inactive/Down/Degraded | Correct tunnel/token, connector status and outbound 7844 reachability |
| DNS fails | Active domain, hostname spelling, record conflict and proxied tunnel target |
| HTTPS certificate fails | Cloudflare certificate issuance/hostname coverage; do not disable verification |
| Public 502 | Local `/health`, origin running, HTTP service URL and exact local port |
| Local readiness 503 | FFmpeg/ffprobe configuration and data permissions |
| Service Running but tunnel Down after network returns | Edge connectivity, DNS/7844, service events and the recovery checklist in the connector guide |
| 413 or 524 | Upload size or request duration constraints above |

Keep connector logs outside the repository and data/archive tree. Do not enable
debug logging routinely: it can include request headers and URLs. If persistent
file logs are needed, inspect help for `--log-directory` (documented to rotate)
and use a bounded location; avoid unbounded `--logfile` unless another system
rotates it. The default service credentials can appear in diagnostic exports, so
redact before sharing. See
[current run/log parameters](https://developers.cloudflare.com/tunnel/reference/run-parameters/).

Follow [CLOUDFLARE_ACCESS.md](CLOUDFLARE_ACCESS.md) for whole-hostname protection
and login/denial verification, then
[CLOUDFLARED_AUTOSTART.md](CLOUDFLARED_AUTOSTART.md) for service installation and
recovery. Dashboard changes remain manual user actions; no account
configuration is performed by these guides.
