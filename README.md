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

The current implementation provides a small mobile-first lecture upload page,
health/environment diagnostics, secure session uploads, and metadata retrieval.
Audio processing, photo processing, and ZIP exports are not implemented yet.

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

- [Recora upload page](http://127.0.0.1:8000/) is the main local UI.
- [Health](http://127.0.0.1:8000/health) returns `{"status":"ok","app":"recora"}`.
- [System diagnostics](http://127.0.0.1:8000/api/system/status) checks Python,
  both audio tools, their versions, and actual data-directory writes.
- [API documentation](http://127.0.0.1:8000/docs) describes the endpoints and upload fields.

Health indicates the server is responding. Diagnostics return HTTP 200 with
`status: attention_required` when a prerequisite needs attention. Missing tools
or unwritable data folders do not prevent health and diagnostics from running.
Responses omit absolute paths, environment variables, and raw tool output.

## Browser workflow and checks

Enter a course, keep or change the browser's local date, choose one audio file,
and optionally choose multiple photos. The page shows the audio name/size and
photo count without previews. `PROCESS LECTURE` uploads originals and creates a
session only. Progress is shown using [browser upload events](https://developer.mozilla.org/en-US/docs/Web/API/XMLHttpRequest/upload);
controls remain disabled until the request finishes. A successful upload shows
course, date, lecture ID, stored audio filename, image count, and a link to the
existing JSON lecture-status endpoint. The form clears to prevent accidental
repeat uploads. No frontend build step or external assets are needed.

Desktop check: open the main page, upload a small supported audio file with and
without photos, confirm the summary and status link, and try an unsupported file
to check the error. Double-clicking during upload should create only one session.

iPhone check: use Safari on the same private Wi-Fi as the Windows PC. For this
manual LAN test, stop the loopback server and run:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open `http://<PC-LAN-IP>:8000/` on the iPhone; its own `localhost` cannot reach
the PC. The PC's existing private-network firewall rules must permit the connection.
This temporary binding permits local-network access to the unauthenticated app;
return to the normal loopback launcher after testing. Recora does not configure
firewalls, tunnels, or cloud access.

Check the native date picker, Files audio picker, optional multi-photo selection,
readability in portrait/landscape, progress/disabled controls, and the saved
summary. Inputs use 17px text, file-picker buttons have 44px minimum tap targets,
and the main action is at least 54px high. The layout includes safe-area padding.
Responsive desktop-browser checks do not replace a physical iPhone Safari check.

## Local configuration

Defaults are visible in `app/config.py`; no environment file is needed.
Optionally copy the JSON example and edit the local copy:

```powershell
Copy-Item config.example.json config.local.json
```

Supported path settings: `data_root`, `ffmpeg_path`, and `ffprobe_path`.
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

FFmpeg and ffprobe are optional for diagnostics/uploads and required for later
audio processing. If missing, install a Windows FFmpeg distribution manually,
then put its `bin` directory on PATH and restart the server, or set both executable
paths in `config.local.json`. Recora never installs or modifies system FFmpeg.

## Lecture uploads

`POST /api/lectures` accepts `multipart/form-data`:

| Field | Requirement |
| --- | --- |
| `course_name` | One nonempty text field, at most 200 characters |
| `lecture_date` | One valid date in `YYYY-MM-DD` format |
| `audio` | Exactly one nonempty `.m4a`, `.mp3`, `.wav`, or `.aac` file |
| `images` | Optional repeated file field: `.jpg`, `.jpeg`, `.png`, `.heic`, `.heif` |

From PowerShell, use `curl.exe` explicitly (replace the example file paths):

```powershell
curl.exe -X POST http://127.0.0.1:8000/api/lectures `
  -F "course_name=Physics" `
  -F "lecture_date=2026-09-28" `
  -F "audio=@C:/lectures/lecture.m4a;type=audio/mp4" `
  -F "images=@C:/lectures/board.jpg;type=image/jpeg" `
  -F "images=@C:/lectures/slide.png;type=image/png"
```

Omit the `images` fields for an audio-only upload. A successful request returns
HTTP 201 with `lecture_id`, session metadata, and `uploaded_files`: the stored
names, MIME headers, byte counts, and SHA-256 hashes of the audio and images.
Use the returned ID to fetch the same metadata:

```powershell
curl.exe http://127.0.0.1:8000/api/lectures/0123456789abcdef0123456789abcdef
```

The ID above is illustrative; unknown IDs return 404. Example completed layout:

```text
data/lectures/0123456789abcdef0123456789abcdef/
  session.json
  original/
    audio/lecture.m4a
    images/
      board.jpg
      slide.png
```

IDs are server-generated UUID hex strings. Filenames are safe leaf names:
path-like and Windows reserved names are rejected; other unsuitable characters
are replaced, stems shortened, and extensions lowercased. Image-name collisions
are resolved case-insensitively with `_2`, `_3`, etc. Audio duplicates are rejected.
`original_audio_filename` and `uploaded_image_filenames` contain the stored names.
Original file content is preserved exactly, independent of filename sanitization.

Limits are configurable integer values in `config.local.json`:

| Setting | Default |
| --- | --- |
| `max_audio_bytes` | 1,073,741,824 (1 GiB per audio file) |
| `max_image_bytes` | 20,971,520 (20 MiB per image) |
| `max_images` | 20 (zero disables image uploads) |
| `max_upload_bytes` | 2,147,483,648 (2 GiB for the entire multipart body) |

The total limit includes multipart overhead and is enforced while streaming,
even without a `Content-Length` header. Metadata fields are capped at 1,024 UTF-8
bytes; multipart headers also have fixed small bounds. Files stream directly
under the configured data root, without default system-temp spooling. Disk work
runs in a worker thread rather than blocking request handling.

Extensions and supplied MIME types must agree with the allowlists. Missing MIME
headers and `application/octet-stream` are accepted for browser compatibility.
These checks do not prove valid media: `media_validation` is `pending`, and
`processing_status` is `uploaded`. No probing, decoding, EXIF reading, or
re-encoding occurs. Later processing must probe media before using it.

Validation failures return 422, unsupported types 415, limit violations 413,
malformed/interrupted bodies 400, ID collisions 409, and storage problems 503.
Failures close files and clean only the exclusively created incomplete job.
`session.json` is published last, so incomplete jobs are not retrievable. Once
published, originals are retained even if the client disconnects before seeing
the response. Unsafe filesystem links cause writes/cleanup to be refused rather
than followed; local storage problems may require manual inspection.

## Tests

Tests use the standard library's unittest runner and HTTPX2 for FastAPI's test
client, following the current [Starlette guidance](https://starlette.dev/testclient/).
They use temporary folders, generated byte fixtures, and mock audio tools; no
external audio file or FFmpeg installation is required.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Runtime dependencies are FastAPI, Uvicorn, and python-multipart. HTTPX2 is
test-only. Direct dependencies are pinned to verified versions. Streaming
ingestion uses the documented [python-multipart callbacks](https://multipart.fastapiexpert.com/api/)
to enforce upload bounds and control storage paths.

## Project documentation

- [Architecture and proposed directory structure](docs/ARCHITECTURE.md)
- [v1 scope and invariants](docs/SCOPE.md)

Existing `setup-plan/` documents remain as planning references. Some describe
later work outside this v1 scope; they do not authorize implementing those phases.
