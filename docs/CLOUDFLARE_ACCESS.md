# Protect Recora with Cloudflare Access

## Scope and architecture

This guide adds an access-control plan to the existing
[named tunnel](CLOUDFLARE_TUNNEL.md). It does not change the application or
configure a Cloudflare account. Official documentation was checked on
**2026-09-29**; dashboard labels may change. Follow the linked current pages if
your dashboard differs.

The inspected local origin remains **http://127.0.0.1:8000**:

```text
https://<PUBLIC_HOSTNAME>
    -> Cloudflare Access: allow only <APPROVED_EMAIL>
    -> named Cloudflare Tunnel
    -> cloudflared on the Recora Windows PC: validate Access application JWT
    -> http://127.0.0.1:8000
```

Keep the origin on loopback, with no inbound router port forwarding or public
port 8000. Use browser access to a public hostname; iPhone Safari does not need
WARP/Cloudflare One Client for this design. See
[application types](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/choose-application-type/).
Local Windows users/processes can still reach loopback directly: the Windows
machine is a trusted boundary for v1.

| Repository work completed here | User actions in Cloudflare / on devices |
| --- | --- |
| Document policy, sessions and checks; preserve existing code and ignore rules | Sign in, choose the account/domain and approved identity |
| Update tunnel health checks to expect Access | Create the Access application/policy and enable connector validation |
| Run existing app tests | Verify actual login, denial and downloads on the public hostname |

No public hostname, login or denial result is claimed by these documentation
changes. Windows autostart is deferred; use the normal foreground launcher for
this step.

## 1. Prepare without an anonymous exposure window

Start Recora with `C:\loxi\Recora\run_recora.bat`; confirm local `/health` and
`/ready` using [RUNNING_WINDOWS.md](RUNNING_WINDOWS.md). Keep the named tunnel's
origin URL unchanged. If its hostname is already public without Access, remove
that published application route while setting up protection, or stop a
connector dedicated to Recora. Do not stop a shared connector serving other apps.
Create the Access application **before publishing/re-enabling** the route, as
recommended by [Cloudflare's setup guide](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/).

## 2. Choose a login method — user action

Use an existing trusted identity provider (for example your Google or Microsoft
account), preferably with MFA on that account. Enable only the intended login
method for Recora. Cloudflare administrator access and Recora application access
are separate permissions.

If no suitable provider exists, email One-time PIN is a simple single-user
option. Under **Zero Trust > Integrations > Identity providers > Add new identity
provider**, select **One-time PIN**, then enable it for the Recora application.
Do not assume it is enabled by default in a new organization. Protect the approved
mailbox itself. A PIN is single-use and expires after ten minutes; an unapproved
address may see a generic "code emailed" message without receiving a code. That
message is not proof of access. See
[One-time PIN setup and behavior](https://developers.cloudflare.com/cloudflare-one/integrations/identity-providers/one-time-pin/).

## 3. Create the whole-hostname application — user action

1. Open **Zero Trust > Access controls > Applications > Create new application**.
2. The current guide calls the type **Self-hosted and private**; choose it, then
   **Add public hostname**. Name the app `Recora`. This is the public-hostname
   browser flow, not private IP routing.
3. Enter the exact `<PUBLIC_HOSTNAME>` (for example `recora.example.com`). Leave
   **Path empty** so protection covers the entire hostname.
4. Attach the policy below, select the intended login provider, set the
   application session duration to **8 hours**, and save/create the application.

See [current application setup](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/).

### Intended policy

| Field | Value |
| --- | --- |
| Name | `Recora owner` |
| Action | **Allow** |
| Include selector | **Emails** |
| Include value | Exact `<APPROVED_EMAIL>` authenticated by the selected provider |
| Policy session duration | **Same as application** |

Only the user's explicitly approved account may enter. Use one exact email for
v1; add another only when intentionally approving that identity. Do not use
**Everyone**, **Emails ending in**, or a login method alone as an Include rule.
Include entries are OR conditions: adding a broad entry would widen access.
Access denies unmatched identities by default. No catch-all Allow or extra Block
Everyone policy is needed. Add no **Bypass** or **Service Auth** policy. See
[policy selectors and evaluation](https://developers.cloudflare.com/cloudflare-one/access-controls/policies/).

Inspect other applications and attached policies for overlapping hostnames or
more-specific paths. A more-specific Access application can override the parent
instead of inheriting its rules. Protect every public hostname routed to Recora
or remove the alias. No exceptions for `/api/*`, uploads, results, downloads,
archives, static assets, `/docs`, `/health`, `/ready` or diagnostics. See
[hostname/path matching](https://developers.cloudflare.com/cloudflare-one/access-controls/policies/app-paths/).

## 4. Validate Access at the connector — user action

Cloudflare recommends origin token validation. Use `cloudflared` to perform it;
Recora does not need a second password system or custom JWT middleware. See
[origin protection](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/).

Under **Networking > Tunnels**, select the existing named tunnel, then
**Routes > Edit route** for Recora (or add its route after creating Access).
Expand **Additional application settings** and enable **Protect with Access**.
Use your Zero Trust team name and the **Recora Access application's AUD tag**
where requested. Obtain the AUD from that application's details; it is an
application identifier, not a service token. Require validation for this
application only, then save. Confirm the setting remains enabled after saving.

The documented configuration semantics are `access.required: true`, your
`teamName`, and an `audTag` list containing Recora's audience. The remotely
managed tunnel keeps these in the dashboard; no local YAML is needed. The
connector validates the Access JWT before forwarding requests. Do not replace
this with trust in an email header or disable it to fix login problems. See
[current origin parameters](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/configure-tunnels/origin-parameters/).

Publish/resume only the protected route to **http://127.0.0.1:8000** and run the
checks below. Preserve existing cache headers; do not add Cache Everything rules.

## Sessions and iPhone Safari

Open `https://<PUBLIC_HOSTNAME>/` directly in a normal Safari tab. Complete the
provider login/MFA or enter the emailed PIN, returning to the same Safari tab.
After authorization, expect Recora's normal upload UI. Access uses an
authorization cookie; Recora's relative API requests and download links use the
same hostname and browser cookie automatically. No token copying, JavaScript
cookie storage or credentials in download URLs is needed. See
[Access cookies](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/).

The proposed eight-hour lifetime applies to the application token. If the global
Access session remains valid and the identity still matches, Access may renew it
without prompting. Otherwise the next request requires login. Do not change the
account-wide global lifetime just for Recora. To sign out, visit
`https://<PUBLIC_HOSTNAME>/cdn-cgi/access/logout`; this can affect other Access
apps. Allow about 30 seconds for issued tokens to stop being accepted. For a
removed user, remove the Allow entry, then open Recora under **Applications >
Configure > Revoke existing tokens**. This signs out all Recora sessions; policy
edits alone should not be treated as immediate revocation. See
[session expiry, logout and revocation](https://developers.cloudflare.com/cloudflare-one/access-controls/access-settings/session-management/).

If a session expires during an upload/processing request, the existing UI may
show a redirect/login or response error. Open the main URL as a top-level page,
reauthenticate, then check the lecture status before retrying. A local job may
have continued; login does not replay the original POST. Keep downloads in the
authenticated Safari context; another browser/app may have no Access cookie.
Tunnel upload-size and timeout limits still apply; see the tunnel guide.

Cookies must be permitted for login. If Safari loops, check cookies/site content
blockers and retry in a normal tab; do not disable privacy protections globally.
Private tabs have separate state, but existing private tabs can retain a session:
locking them or switching to normal tabs is not logout. Close all existing
private tabs before testing, or use a fresh browser/device. See Apple's
[cookie troubleshooting](https://support.apple.com/en-us/105082) and
[Private Browsing behavior](https://support.apple.com/en-gb/105030).

## Health and future automation

Protect the **whole app**, including health/readiness. Local Windows checks
continue without Access:

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/health'
Invoke-RestMethod 'http://127.0.0.1:8000/ready'
```

An authenticated browser may open public `/health` (200, `status: ok`,
`app: recora`) and `/ready` (200 when ready, 503 when dependencies need attention).
An anonymous remote monitor must receive the Access login/denial response, not
Recora JSON. Use local monitoring for now. No public health exception, service
token, Service Auth policy or API credential is introduced. Later automation can
use the same stable URLs with a separately designed least-privilege policy;
do not add a bypass now to prepare for it.

## Exact manual verification checklist

Use a small non-sensitive sample lecture. Record pass/fail without tokens or
lecture contents. These checks require the actual account, hostname and devices.

1. **Configuration:** confirm loopback `127.0.0.1:8000`, tunnel Healthy, hostname
   resolves, whole-hostname Access application, only the exact approved email,
   no Bypass/Service Auth or overlapping exceptions, and connector **Protect with
   Access** enabled with Recora's AUD. Confirm each alias is protected or removed.
2. **Authenticated iPhone:** turn off Wi-Fi and use cellular Safari. Open the
   HTTPS hostname, log in as the approved identity, and confirm the UI loads.
   Open `/health` and `/ready`; check the expected JSON/status. Upload the small
   fixture and use the existing workflow/results page. Download an audio part,
   manifest, visual (if present), part ZIP and full archive; confirm they open/save
   correctly. Save the exact results and download URLs privately for negative
   checks; IDs are not an authentication mechanism.
3. **Fresh private/incognito browser:** before logging in, open `/`, `/health`,
   `/ready`, `/api/system/status`, `/docs`, `/static/app.js`, and the known valid
   results/download URLs from step 2. Each must show Access login/denial and no
   Recora page, JSON, JavaScript or file bytes. Try a valid **unapproved** account:
   it must not enter. With OTP, the generic code-sent message is not a pass; no
   code/access should be granted to that address. An existing approved IdP/Access
   session can silently authorize a private tab, so also run step 5.
4. **Unauthenticated device:** on another device with no approved session, using
   an external network, repeat root, health and the copied working download URLs.
   Expect login/denial. A copied download link must not grant anonymous access.
5. **Cookie-free HTTP checks:** in PowerShell, substitute the actual hostname:

   ```powershell
   $publicHostname = 'recora.example.com' # Replace with your actual hostname.
   $paths = '/', '/health', '/ready', '/api/system/status', '/docs', '/static/app.js'
   foreach ($testPath in $paths) {
       Write-Output $testPath
       curl.exe -q --silent --show-error --max-time 30 --output NUL --write-out "HTTP %{http_code}\n" "https://$publicHostname$testPath"
   }
   curl.exe -q --silent --show-error --max-time 30 --request POST --output NUL --write-out "Upload HTTP %{http_code}\n" "https://$publicHostname/api/lectures"
   # Paste a working sample download URL from step 2; do not save it in Git.
   $testDownloadUrl = Read-Host 'Exact sample download URL'
   curl.exe -q --silent --show-error --max-time 30 --output NUL --write-out "Download HTTP %{http_code}\n" $testDownloadUrl
   ```

   `-q` disables curl config; these requests send no session cookies or Access
   credentials and do not follow redirects. Expect a redirect to Access login
   (normally 302) or an Access denial (401/403). Confirm the redirect/denial is
   from Access in the fresh browser too. A 200 with app content is a failure;
   an application 404/405/415/422 is also a failure because the request reached
   Recora. DNS errors, 502/503, or a disconnected tunnel do not prove protection.
   The empty POST tests enforcement without uploading data.
6. **Logout:** in the authenticated browser visit the logout URL, wait about
   30 seconds, and request the known download again. Expect Access handling
   before any file. Provider SSO may authenticate the approved identity again;
   use cookie-free checks for definitive anonymous testing. Review Access logs
   for the approved login and any completed denied login attempts.

If anonymous app content appears or an unapproved identity enters, pause the
Recora published route and fix the application/policy/connector configuration
before using real lectures. Do not troubleshoot by adding a Bypass rule or
exposing the origin. App unit tests cannot prove the deployed Access policy.

## Secrets and application invariants

Keep tunnel tokens, credentials JSON, API/IdP secrets, login PINs, Access JWTs,
cookies and diagnostic exports outside Git. Existing `.gitignore` rules cover
`.env*`, `.cloudflared/`, root `cloudflared/` and `secrets/`, local tunnel YAML,
standard token/credentials files, UUID credentials and `cert.pem`. They cannot
protect arbitrary filenames, already tracked files or force-added secrets.
All values in this guide are placeholders; no new credential file is required.
Do not include authentication headers/cookies in shared logs or screenshots.

Access controls admission; existing lecture ID checks, safe paths, reparse-link
rejection, file hashes and download allowlists still validate requests. Original
media, global timelines, part boundaries/ownership, package/archive formats and
the mobile workflow are unchanged. Do not mount the data directory or replace
lecture-scoped downloads with a file server. Recora does not trust an identity
header as authentication; the edge and connector enforce it for Internet access.

Stop after Access verification. **Do not configure Windows autostart in this
step.**
