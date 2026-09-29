# Running Recora on Windows

## Normal local process

Requires Python 3.11+ and the repository's installed virtual environment:

```powershell
cd C:\loxi\Recora
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\run_recora.bat
```

After initial setup, the normal start command is `C:\loxi\Recora\run_recora.bat`.
The launcher changes to its own repository directory and uses its own Python.
You can run it from another working directory, or use Task Scheduler with that
absolute launcher path. No environment activation or package installation occurs
at startup. Keep one instance per data root; this launcher is a foreground
process, not an installed Windows service. For windowless sign-in startup,
retries and reversible task management, use
[WINDOWS_AUTOSTART.md](WINDOWS_AUTOSTART.md).

Equivalent command from the repository:

```powershell
.\.venv\Scripts\python.exe -m app.runtime
```

Normal mode uses one Uvicorn worker, no debug/autoreload, no access log, and no
proxy-header trust. Default binding is **127.0.0.1:8000**. Open the
[local upload page](http://127.0.0.1:8000/). Results and downloads retain the
existing workflow. Keep this loopback binding for a local tunnel proxy.
See [CLOUDFLARE_TUNNEL.md](CLOUDFLARE_TUNNEL.md) for manual named tunnel setup
and [CLOUDFLARE_ACCESS.md](CLOUDFLARE_ACCESS.md) for whole-hostname access control
and iPhone login/denial checks. Recora-only login autostart is documented in
[WINDOWS_AUTOSTART.md](WINDOWS_AUTOSTART.md).

## Configuration and storage

Copy `config.example.json` to `config.local.json` in the repository if you need
overrides. Existing configuration files remain supported. Runtime settings:

| Setting | Default | Meaning |
| --- | --- | --- |
| `host` | `127.0.0.1` | Explicit IPv4/IPv6 address; loopback is preferred |
| `port` | `8000` | Integer TCP port, 1–65535 |
| `data_root` | `./data` | Existing lecture/original/processed/generated storage |
| `log_dir` | `./logs` | Application and server event log directory |
| `log_max_bytes` | `5242880` | Rotate each log at 5 MiB |
| `log_backup_count` | `5` | Retain five rotated files |
| `ffmpeg_path` | `ffmpeg` | Native executable path or name searched on PATH |
| `ffprobe_path` | `ffprobe` | Native executable path or name searched on PATH |

Relative configuration paths resolve against the repository containing
`app/config.py`, never the launcher's or shell's current directory. Paths are
resolved once at startup. With this checkout the default data root is
`C:\loxi\Recora\data`, and logs are at `C:\loxi\Recora\logs\recora.log`.
Windows absolute paths in JSON require escaped backslashes or forward slashes.
Drive-relative paths such as `C:media` are rejected. Bare tool names use PATH;
for unattended execution, configure absolute paths to your installed native
FFmpeg/ffprobe `.exe` files so the launching account's PATH is irrelevant.

Changing the data root selects another storage location; it does not move or
delete existing lectures. Stop the process before changing configuration.

## Logs

Normal mode writes one JSON event per line to the console (when present) and
`recora.log`. The windowless scheduled mode uses the same rotating file log.
Rotation retains `recora.log.1` through `.5`; default total retention is about
30 MiB. Logs include startup/shutdown, accepted lecture IDs, processing
start/completion/failure, completed archive generation and dependency failures.
Expected media failures record an operation/status; unexpected failures also
record the exception type. Use the lecture's existing status/errors for media
diagnostics. No upload contents, course names, uploaded filenames, full data/tool
paths, request URLs, tokens, exception messages or tracebacks enter these logs.
Logs are outside lecture archives and are never served as static files.

An unusable log directory stops normal startup with a safe console error. A
later write/rotation failure emits a safe critical console event. Media-specific
bounded private stderr diagnostics retain their existing behavior under the data
root; this application log does not copy their contents.

## Health and readiness

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8000/ready
```

- `/health`: HTTP 200, `{"status":"ok","app":"recora"}` means the process responds.
- `/ready`: HTTP 200 with `status: ready` only when Python, FFmpeg, ffprobe and
  actual data-folder writes are available. Otherwise HTTP 503 with
  `status: not_ready` and boolean checks. No private paths appear in the response.
- `/api/system/status`: existing HTTP 200 detailed, safe dependency diagnostics.

These commands check loopback directly. Through the public tunnel hostname,
Access protects health, readiness and diagnostics along with the rest of the
app. Remote checks require an approved browser session; no public health bypass
is needed. See [Access health handling](CLOUDFLARE_ACCESS.md#health-and-future-automation).

Startup checks both tools with bounded version-check timeouts. Missing or broken
FFmpeg/ffprobe does not crash the server: health, diagnostics and the UI remain
reachable, readiness reports 503, and accepted originals remain retained if probing
fails. Install the tools manually or fix their configured paths. Each readiness
request rechecks dependencies, so recovery is visible without stale cached health.
Checks can take up to roughly ten seconds if both tools time out; allow at least
15 seconds for a service check and poll at a modest interval (e.g. 30 seconds).

A lecture operation failure releases the processing lock and cannot terminate
the server. Unexpected audio-job failures are recorded as failed when storage is
writable. Existing completed exports remain on disk. Earlier jobs recorded as
running are marked interrupted on startup; there is no automatic resume/retry.

## Stop and restart

1. Finish active uploads/processing when possible, then press **Ctrl+C once** in
   the running terminal.
2. Wait for Uvicorn to finish active requests and exit. Subprocesses have their
   existing bounded timeouts; a long audio operation can delay shutdown. The
   application writes `shutdown` when its lifespan closes.
3. Start the same launcher again; verify `/health` and `/ready`.

Do not start a second instance while the first is shutting down. A force stop,
power loss or Task Scheduler termination cannot guarantee a shutdown event;
restart recovery handles existing running audio statuses. Configure scheduled
launches to avoid overlapping instances. Configuration changes apply on restart.

For a scheduled instance, use the Stop/Restart commands in
[WINDOWS_AUTOSTART.md](WINDOWS_AUTOSTART.md). Task termination can force-stop an
active operation; finish lecture work first. The normal Windows runner guards
against a second instance for the same resolved data root. Disable/stop the task
before running the separate development command below.

## Development mode

For source editing only, run from the repository:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

This separate development command uses Uvicorn's console logging and explicit
CLI binding. Use the normal launcher for configured binding and rotating logs.
Never use multiple workers: processing coordination is intentionally in-process.
Tunnel preparation is documented separately in
[CLOUDFLARE_TUNNEL.md](CLOUDFLARE_TUNNEL.md); keep the normal loopback runner as
its origin. Edge authentication is documented in
[CLOUDFLARE_ACCESS.md](CLOUDFLARE_ACCESS.md); no custom login is added to Recora.
