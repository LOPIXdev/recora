# Recora

Recora is a small, local-first Windows web application for preparing lecture
audio. Its planned v1 accepts one audio file and optional lecture photos,
preserves the original, analyzes audio with FFmpeg/ffprobe, and exports roughly
20–25 minute parts with natural quiet boundaries and about five seconds of
overlap. Optional conservative normalization creates a separate working copy.
Silence stays in the recording and all part timestamps trace back to the original.

The planned stack is Python, FastAPI, Uvicorn, plain HTML/CSS/JavaScript, and
local filesystem storage. Recora v1 has no transcription, AI calls, database,
authentication, or cloud deployment. Photos are stored only; processing is deferred.

The current implementation is a minimal server with health and environment
diagnostics. Audio upload, processing, and the mobile UI are not implemented yet.

## Run on Windows

Requires Python 3.11 or newer. From PowerShell in the repository:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\run_recora.bat
```

The launcher uses the repository's virtual environment and binds to
`127.0.0.1:8000`. It does not install Python packages or system tools.
Activation is optional; all commands use the virtual environment directly.
To launch without the script:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- [Health](http://127.0.0.1:8000/health) returns `{"status":"ok","app":"recora"}`.
- [System diagnostics](http://127.0.0.1:8000/api/system/status) checks Python,
  both audio tools, their versions, and actual data-directory writes.
- [API documentation](http://127.0.0.1:8000/docs) describes these two endpoints.

Health indicates the server is responding. Diagnostics return HTTP 200 with
`status: attention_required` when a prerequisite needs attention. Missing tools
or unwritable data folders do not prevent health and diagnostics from running.
Responses omit absolute paths, environment variables, and raw tool output.

## Local configuration

Defaults are visible in `app/config.py`; no environment file is needed.
Optionally copy the JSON example and edit the local copy:

```powershell
Copy-Item config.example.json config.local.json
```

Supported settings: `data_root`, `ffmpeg_path`, and `ffprobe_path`.
Relative paths resolve from the repository root, independently of the working
directory. Absolute local paths are supported; use JSON escaping for Windows
backslashes or forward slashes, e.g. `C:/tools/ffmpeg/bin/ffmpeg.exe`.
Tool settings are executable names or paths, never command strings or arguments.
Invalid settings stop startup with a configuration error.

Startup creates `data/inbox/`, `data/lectures/`, and `data/temp/` by default.
Diagnostics write only temporary permission-check files within the configured
root and remove them immediately. Existing media is untouched. Child directories
that resolve outside that root are rejected. The data directory is not served.
If a custom data root is inside the repository, add it to `.gitignore` before
storing media there; `/data/` is already ignored.

FFmpeg and ffprobe are optional for this diagnostics step and required for later
audio processing. If missing, install a Windows FFmpeg distribution manually,
then put its `bin` directory on PATH and restart the server, or set both executable
paths in `config.local.json`. Recora never installs or modifies system FFmpeg.

## Tests

Tests use the standard library's unittest runner and HTTPX2 for FastAPI's test
client, following the current [Starlette guidance](https://starlette.dev/testclient/).
They use temporary folders and mock audio tools; no audio file or FFmpeg
installation is required.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Runtime dependencies are only FastAPI and Uvicorn. HTTPX2 is test-only; upload
dependencies will be added when uploads are implemented. Direct dependencies
are pinned to the versions verified in this step.

## Project documentation

- [Architecture and proposed directory structure](docs/ARCHITECTURE.md)
- [v1 scope and invariants](docs/SCOPE.md)

Existing `setup-plan/` documents remain as planning references. Some describe
later work outside this v1 scope; they do not authorize implementing those phases.
