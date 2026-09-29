# Recora

Recora is a small, local-first Windows web application for preparing lecture
audio. Its planned v1 accepts one audio file and optional lecture photos,
preserves the original, analyzes audio with FFmpeg/ffprobe, and exports roughly
20–25 minute parts with natural quiet boundaries and about five seconds of
overlap. Optional conservative normalization creates a separate working copy.
Silence stays in the recording and all part timestamps trace back to the original.

The planned stack is Python, FastAPI, Uvicorn, plain HTML/CSS/JavaScript, and
local filesystem storage. Recora v1 has no transcription, AI calls, database,
authentication, or cloud deployment. Original photos are preserved; Step 3.1 reads
their image headers and EXIF capture metadata.

The current implementation provides a small mobile-first lecture upload page,
health/environment diagnostics, secure session uploads, read-only audio probing,
opt-in conservative normalization, quiet-region detection, segmentation planning,
verified overlapping audio-part exports, and metadata retrieval/downloads.
An explicit recording start wall-clock time can be confirmed or corrected in the
lecture UI, alongside a manual photo-clock correction in seconds. Image timestamps
are computed on the master audio timeline and assigned to current exported audio
parts with explicit primary ownership and local times. Step 4.1 generates versioned
lecture and part-scoped JSON/Markdown manifests. Step 4.2 assembles byte-verified
part directories for manual ChatGPT upload. Step 4.3 adds deterministic part ZIPs
and a full current-lecture archive. Step 4.4 adds a compact mobile results page
with lecture-scoped audio, manifest, visual and ZIP downloads. Automatic clock
calibration and OCR remain deferred.

## Run on Windows

Requires Python 3.11 or newer. From PowerShell in the repository:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\run_recora.bat
```

The launcher uses the repository's virtual environment and defaults to
`127.0.0.1:8000`, with configurable host/port, one worker, no reload, and rotating
JSON logs. See [Running on Windows](docs/RUNNING_WINDOWS.md) for settings,
readiness, log retention, and stop/restart procedures. It does not install packages or system tools.
For deployment preparation, see
[Cloudflare Tunnel on Windows](docs/CLOUDFLARE_TUNNEL.md): manual named-tunnel
setup, private credential handling and verification with the same loopback origin.
Then follow [Cloudflare Access](docs/CLOUDFLARE_ACCESS.md) for an exact-account
allow policy, whole-hostname protection and iPhone/private-browser checks.
Account/domain and Access dashboard actions remain manual user steps. For
windowless Recora startup at Windows sign-in, see
[Windows autostart](docs/WINDOWS_AUTOSTART.md), including registration, reversible
task management, duplicate prevention and reboot checks. The separate
[cloudflared native service guide](docs/CLOUDFLARED_AUTOSTART.md) covers connector
autostart, private token handling and recovery checks.
Activation is optional; all commands use the virtual environment directly.
To launch without the script:

```powershell
.\.venv\Scripts\python.exe -m app.runtime
```

- [Recora upload page](http://127.0.0.1:8000/) is the main local UI.
- Lecture results: `http://127.0.0.1:8000/lectures/<lecture_id>`; use the
  **Lecture results** link after loading/uploading a lecture. See
  [results workflow and iPhone checks](docs/RESULTS_PAGE.md).
- [Health](http://127.0.0.1:8000/health) returns `{"status":"ok","app":"recora"}`.
- [Readiness](http://127.0.0.1:8000/ready) returns HTTP 200 when dependencies and
  storage are ready, or HTTP 503 with safe boolean checks.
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
photo count without previews. `PROCESS LECTURE` sends bounded file chunks and
finalizes one lecture after every file is complete. Progress uses [browser upload events](https://developer.mozilla.org/en-US/docs/Web/API/XMLHttpRequest/upload)
for each chunk; controls remain disabled until the action finishes. If the
connection drops, select the same files and submit again to resume from the
saved offset. A successful upload shows
course, date, lecture ID, stored audio filename, image count, and a link to the
existing JSON lecture-status endpoint. The form clears to prevent accidental
repeat uploads. No frontend build step or external assets are needed.

The original `POST /api/lectures` multipart endpoint remains available for
existing clients. The browser uses the upload-session API described below.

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

ffprobe is required for successful audio checks; missing tools do not prevent
upload acceptance. FFmpeg is required for opt-in normalization.
If missing, install a Windows FFmpeg distribution manually,
then put its `bin` directory on PATH and restart the server, or set both executable
paths in `config.local.json`. Recora never installs or modifies system FFmpeg.

## Lecture uploads

### Browser upload sessions (Step 6.2)

The browser creates a local upload with `POST /api/uploads`, sending lecture
details and an ordered file list (audio first, then photos), each with filename,
content type, and byte size. The server checks configurable per-file, photo
count, and total limits before creating an upload ID. It responds with the
current offsets and `upload_chunk_bytes` (8 MiB by default, configurable from
64 KiB to 16 MiB). The client sends sequential
`PUT /api/uploads/{id}/files/{index}` requests with `Content-Range`,
`Content-Type: application/octet-stream`, and `X-Chunk-SHA256`. The server
streams each body to disk, verifies the exact range, byte count and digest,
flushes it, then publishes the new offset atomically. A failed chunk leaves the
previous offset intact. `GET /api/uploads/{id}` returns saved offsets after a
connection loss or restart; no lecture session exists yet. A resumed browser
selection must match the original file details and first-chunk digest.

`POST /api/uploads/{id}/finalize` requires every file to be complete. It uses
the existing session writer to publish immutable originals and `session.json`,
then runs the normal audio probe. Repeating finalization returns that same
lecture. Staged data is removed only after the lecture is published; startup
truncates uncommitted partial chunks and preserves incomplete upload sessions.
Upload offsets live under `data/uploads/`, separate from lecture processing
state under `data/lectures/`. A browser refresh requires selecting the same
audio and photos again; the server reuses their saved offsets. Chunk requests
do not need to fit the entire lecture into one Cloudflare request.

### Legacy single-request upload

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
| `max_upload_bytes` | 2,147,483,648 (2 GiB for the entire legacy multipart body or sum of session files) |
| `upload_chunk_bytes` | 8,388,608 (8 MiB maximum per browser chunk) |

The total limit includes multipart overhead and is enforced while streaming,
even without a `Content-Length` header. Metadata fields are capped at 1,024 UTF-8
bytes; multipart headers also have fixed small bounds. Files stream directly
under the configured data root, without default system-temp spooling. Disk work
runs in a worker thread rather than blocking request handling.

Extensions and supplied MIME types must agree with the allowlists. Missing MIME
headers and `application/octet-stream` are accepted for browser compatibility.
After acceptance, a read-only ffprobe check runs in the existing worker thread
with a 30-second timeout. The POST waits for this check; other requests remain
responsive. Upload alone does not request normalization; image EXIF is read separately.

### Audio probe (Step 2.1)

`audio_probe` is saved atomically in `session.json` and returned by both upload
and lecture status APIs. It contains `status`, `success`, `probed_at` (UTC),
`original_filename` (the safe stored name), `error`, and `media_metadata`.
The page shows duration, codec, sample rate, and channels, or a concise failure.

`media_metadata` holds container format, duration in seconds and HH:MM:SS.xx,
media-reported size, codec, sample rate, channels/layout, stream and container
bitrates, stream count, selected audio stream index, start offsets/time base,
and optional container/audio-stream creation-time tags. Missing fields are null.
Creation-time tags are **untrusted** and never determine lecture time. Actual
stored byte counts, SHA-256 hashes, MIME headers, and session creation time remain
separate in `uploaded_files` and `created_at`.

The first recognized audio stream supplies the audio properties. Positive finite
stream duration is preferred, then duration ticks multiplied by time base, then
container duration. Available estimates are compared with a tolerance of the
larger of one second or 1%; disagreement is recorded as a warning. These are
metadata sanity checks, not decoded duration verification. Missing durations and
estimates without a cross-check also produce warnings. No timeline is shifted.

Success sets `processing_status` to `probed` and `media_validation` to `probed`;
this does not certify that every audio packet can be decoded. Failure sets these
to `probe_failed` and `failed`, records a safe error, and still returns HTTP 201
with the accepted session. Originals are always retained. The lifecycle now
records `probing` before the check and marks an interrupted check retryable
after restart.

## Processing recovery (Step 6.1)

See [storage retention policy](docs/STORAGE_POLICY.md) for protected outputs and
the temporary-only cleanup command.

`session.json` keeps one lecture-level `processing_status`: `uploaded`,
`probing`, `probed`, `probe_failed`, `processing`, `processed`,
`normalization_not_needed`, `processing_failed`, `planning_segments`,
`segments_planned`, `planning_failed`, `exporting_segments`,
`segments_exported`, `export_failed`, `generating_manifests`,
`manifests_ready`, `manifests_failed`, `generating_archives`, `ready`, or
`archives_failed`. Visual alignment is calculated from session facts when read;
it has no separate job. Package assembly retains its existing action and output.

The same session also records `last_successful_state`, `updated_at`,
`current_error`, `retryable`, and `failed_operation`. Metadata updates write a
unique temporary JSON file, flush it, and replace `session.json`. Startup marks
transient work interrupted and retryable without deleting files. **Retry failed
step** reruns that step; **Restart processing from original** creates a fresh
normalization run. Both use the existing processing lock. Original media and
earlier derived runs remain intact. Existing sessions gain a compatible read
view for the new fields; a subsequent write persists them.

The configured ffprobe must support JSON output, `show_entries`, the file protocol
and MOV/MP3/WAV/AAC demuxers. Windows requires a native `.exe`; scripts are refused.
Only those demuxers and the file protocol are allowed; MOV external track loading
and absolute external paths are disabled. Raw stderr (up to 4,096 characters) is
kept only in private `probe.stderr.txt` beside session metadata, never in API/UI
responses. These options follow the [official ffprobe documentation](https://ffmpeg.org/ffprobe.html)
and [MOV demuxer documentation](https://ffmpeg.org/ffmpeg-formats.html#mov_002fmp4_002f3gp).
The probe itself does not transform audio.

Validation failures return 422, unsupported types 415, limit violations 413,
malformed/interrupted bodies 400, ID collisions 409, and storage problems 503.
Failures close files and clean only the exclusively created incomplete job.
`session.json` is published last, so incomplete jobs are not retrievable. Once
published, originals are retained even if the client disconnects before seeing
the response. Unsafe filesystem links cause writes/cleanup to be refused rather
than followed; local storage problems may require manual inspection.

## Conservative normalization (Step 2.2)

After upload, **Normalize audio** checks whether a modest low-level boost is useful. Uploads remain unchanged
and normalization defaults to off. Existing probed lectures can also use
`POST /api/lectures/<lecture_id>/normalize`; the request waits for processing.
FastAPI runs it in its existing threadpool, keeping health/status readable. One
normalization runs at a time; concurrent requests return 409. Use one Uvicorn worker.
There is no durable queue, automatic retry, or automatic resume. Restart changes
stored `running` attempts to `interrupted`.

The method is `ebu_r128_low_level_boost_v2` (policy version 2):

1. Verify the original SHA-256 and freshly probe its selected audio stream.
2. Fully decode and measure with FFmpeg
   `loudnorm=I=-26:TP=-3:LRA=50:print_format=json`, sending output to the null muxer.
   Only the **input** EBU R128 measurements are used; this pass creates no audio file.
3. Leave inputs at **-30 LUFS or louder unchanged**. For measured inputs below
   -30 LUFS, compute `max(0, min(-26 - input_LUFS, 3, -3 - input_true_peak))` dB,
   round downward to 0.001 dB, and skip gains below **0.5 dB**. Below-gate loudness
   also skips. Negative gain is never applied, including to enforce a peak ceiling.
   This is a conservative eligibility rule, not an intelligibility/quality score.
4. **On skip, return the original bytes**: no volume filter, AAC re-encode, resampling,
   metadata stripping, or derived audio file. Recheck SHA-256, record `status: not_needed`,
   `output_source: original`, and the decision reason. Durations are exactly identical
   because the download is the original. The UI says normalization was skipped.
5. **Only for a useful positive gain**, apply `volume=<gain>dB:precision=double` and
   encode AAC-LC in M4A with the native `aac` encoder: 128,000 bit/s mono or
   192,000 bit/s stereo, `-profile:a aac_low -movflags +faststart -f ipod`. Preserve channels and the
   source sample rate if AAC supports it, otherwise resample to 48,000 Hz at normal
   playback speed. Source rates outside 7,350–192,000 Hz and greater than two channels
   are refused rather than treated as ordinary mono/stereo lecture audio.
6. Probe and fully decode/measure the encoded file, verify duration/start time,
   format, nonempty size, and original SHA-256 again, then publish the final name.

The two measurement scans justify reading the recording before/after encoding;
only the constant gain pass alters audio. This avoids `loudnorm`'s documented
fallback from linear to dynamic normalization. There is no compressor, limiter,
EQ, denoise, trimming, silence removal, or speed change. Original pauses keep their
positions and duration; AAC can add ordinary codec padding/ringing. Constant gain
also raises existing room noise and cannot recover clipped or distant speech.
Boost is capped at 3 dB, so exceptionally quiet recordings may stay below target.

True peak is planned for -3 dBTP headroom. The encoded copy is rejected if its
measured peak exceeds -1 dBTP; peaks between -3 and -1 generate a codec-overshoot
warning. Existing usable recordings are never attenuated to hit a LUFS or peak
target; insufficient peak headroom simply prevents amplification. Existing clipped
peaks can be flagged, but the original is retained without an attempted repair.
The measurement is diagnostic and does not certify perceived speech quality.
The [official FFmpeg loudnorm documentation](https://www.ffmpeg.org/ffmpeg-filters.html#loudnorm)
describes the measurements and dynamic fallback.

Duration tolerance is **max(0.05 s, 2,048 / min(input_rate, output_rate))**: a fixed
two-frame AAC allowance, never a percentage of lecture length, for amplified copies.
Skipped recordings use byte identity and zero timing tolerance. Derived output audio must
also start within this tolerance of media-relative zero. Mismatch fails processing,
records a warning, and keeps the partial file unpublished. Conflicting source
duration estimates are refused. There are no seek/trim/shortest/tempo arguments.

All invocations use argument arrays, `shell=False`, native Windows executables,
file-only input protocols, MOV/MP3/WAV/AAC demuxers, and disabled MOV external tracks.
Selected audio is mapped explicitly; video, subtitles, data, chapters, and input
tags are omitted from the derived copy. FFmpeg decode errors fail the attempt.
Per-pass timeout is `min(21,600, max(120, ceil(input_seconds * 2 + 60)))` seconds.
FFmpeg must include `loudnorm`, `volume`, the native AAC encoder, and the M4A muxer.

Each server-generated run preserves previous attempts:

```text
data/lectures/<lecture_id>/processed/<run_id>/
  normalized.m4a           published only after all checks pass
  processing.json         method, safe parameters, measurements, hashes, timing, status
  input_analysis.stderr.txt
  encoding.stderr.txt
  output_analysis.stderr.txt
```

Failures can leave `normalized.pending.m4a` for inspection. They retain the original
and are never exposed as successful downloads. Private stderr tails are bounded
to 4,096 characters and excluded from API/UI responses. The latest result lives
in `session.json` as `audio_processing`; older results remain in their run folders.
The UI shows method, input/output duration, and warnings. Download the latest
successful result at `GET /api/lectures/<lecture_id>/processed-audio`. When skipped,
this endpoint verifies the original hash again and downloads the original with its
stored filename. Earlier rejected/processed run files remain untouched.

Real lecture regression: the 61:31.79 recording measured -27.70 LUFS / -1.39 dBTP.
The previous policy applied -1.61 dB to force -3 dBTP, then AAC re-encoded it;
its output measured -29.33 LUFS and was judged worse by the user. Version 2 selects
`already_usable_level`, gain 0 dB, and returns the original without encoding.

M4A avoids the size of full-length PCM WAV (about 58 MB/hour mono or 86 MB/hour
stereo at these bitrates, plus small muxing overhead). It is a common AAC container
and is listed by [OpenAI's audio input API](https://platform.openai.com/docs/api-reference/audio/createTranscription).
Compatibility and size limits of the particular ChatGPT upload flow still apply;
Recora adds no API integration. Step 2.4 uses this compact container for cut parts.

## Step 2.3: quiet detection and boundary preview

After upload, run **Normalize audio** to check levels (usable audio remains
byte-identical). Then choose **Plan segments**. This separately requested analysis
uses the latest verified Step 2.2 output: `normalized.m4a` for a safe boost or the
original when normalization was `not_needed`. Missing/failed processing must be
resolved first. No normalization rerun occurs during planning.

`POST /api/lectures/{lecture_id}/plan-segments` runs analysis in the existing
threadpool under the same processing lock. Busy requests return 409; lecture GET
status remains responsive. `audio_segmentation` stores running/success/failed or
interrupted status independently of `audio_processing`, so its download and level
decision remain available. Restart marks unfinished analysis interrupted.

Defaults, all configurable in `config.local.json` and `config.example.json`:

| Setting | Default | Meaning |
| --- | --- | --- |
| `quiet_threshold_db` | -40 | dBFS noise threshold, validated -90 to -10 |
| `minimum_quiet_seconds` | 1 | Minimum pause duration, validated 0.1 to 60 seconds |
| `target_segment_seconds` | 1500 | Desired nominal duration (25 minutes) |
| `segment_window_min_seconds` | 1200 | Window begins 20 minutes after previous boundary |
| `segment_window_max_seconds` | 1620 | Window ends 27 minutes after previous boundary |

Window settings satisfy `1 <= minimum <= target <= maximum <= 86400` seconds.
Thresholds are conservative starting values for classroom audio; steady background
noise can produce fewer candidates. This is an amplitude heuristic, not speech
recognition or a guarantee that a sentence has ended.

FFmpeg [silencedetect](https://ffmpeg.org/ffmpeg-filters.html#silencedetect) scans
the selected audio stream, with channels combined and decoded output discarded.
An analysis-only `asetpts=PTS-STARTPTS` expresses events relative to the first
sample, even for a nonzero container start. Audio bytes and timestamp spacing are
unchanged. Parse the complete log, not only its tail; keep at most 4,096 diagnostic
characters private. Full decoding must succeed before accepting any plan. Hash
checks before/after analysis guard the original and selected source.

For each internal boundary, rank quiet-region midpoints in the configured window
by absolute distance to the ideal (`previous boundary + target`), then longer
quiet interval, then earlier timestamp. If a long quiet region's midpoint lies
outside the window, consider the midpoint of its window intersection, provided
that intersection meets the minimum quiet duration. Pauses shorter than the
configured minimum do not qualify. When no candidate qualifies, choose the exact
ideal timestamp and record `fallback_target`; never disguise that as quiet.

Files at or below target duration remain one planned segment. A final remainder
may be short. The plan records internal boundary indices, global seconds, reason,
quiet start/end, ideal timestamp, and absolute distance. Separate timeline endpoints
and contiguous segment intervals cover exactly `[0, full processed duration]`;
there are no gaps or silence removal. Step 2.3 only plans; Step 2.4 adds overlap
and exports the audio from those saved intervals.
Distance and interval duration make selection transparent without a confidence
score that could suggest semantic understanding.

Each analysis gets `generated/<run_id>/segmentation.json`, containing source hash,
processing run/stream, detection settings, all quiet regions, and the plan. Earlier
runs remain intact. `GET /api/lectures/{lecture_id}` exposes the same result. The
lecture card previews segment ranges and boundary reasons. **Reopen lecture
preview** opens `/?lecture=<lecture_id>` and loads persisted status after refresh.
If normalization is rerun, an older plan is labeled as belonging to an earlier
processing run; choose **Plan segments** again for the current source.

Manual check: analyze a real long classroom recording, then listen around each
proposed boundary in the original/processed recording. Tune explicit settings only
when needed. Automated fixture checks do not replace this listening check.

## Step 2.4: export audio parts

After checking the plan, choose **Export audio parts**. This action approves that
saved plan for export; it does not detect quiet again or change nominal boundaries.
`POST /api/lectures/{lecture_id}/export-parts` requires a successful plan linked to
the current verified processed source. A stale plan, source hash mismatch, changed
saved plan, or nominal timeline gap is refused. The original remains immutable;
the `not_needed` original is still the processed source when no boost was needed.

The configurable `overlap_seconds` defaults to **5**, accepts finite values from
0 to 60, and extends only each nominal end:

```text
nominal [start, end] -> exported [start, min(full_duration, end + overlap)]
```

For nominal boundaries 25:00 and 50:00 in a 61-minute recording:

| Part | Global source interval | Requested local duration | Repeated before / after |
| --- | --- | --- | --- |
| 01 | 00:00–25:05 | 25:05 | 0s / 5s |
| 02 | 25:00–50:05 | 25:05 | 5s / 5s |
| 03 | 50:00–61:00 | 11:00 | 5s / 0s |

The following part starts at the unchanged nominal boundary, so the pair repeats
up to five seconds total. Near the recording end, overlap is capped by available
audio. First start is zero; final end is the full source duration. Global source
ranges and nominal ownership remain separate from measured part-local durations.

Cut parts are **AAC-LC in M4A**, targeting 128 kb/s mono or 192 kb/s stereo, with
channels preserved. Source sample rate is retained when supported by AAC;
otherwise it is resampled to 48 kHz without changing playback speed. This avoids
large PCM WAV delivery files and uses the same compact container as Step 2.2.
Actual size/bitrate depends on audio and source rate; silence compresses especially
well. No gain, loudness adjustment, denoise, or silence-removal filter is applied.

Multi-part exports **require one new encoding pass per part**, directly from the
verified processed source. They are not packet-aligned stream-copy cuts: FFmpeg
[`atrim` sample counters](https://ffmpeg.org/ffmpeg-filters.html#atrim) select the
decoded sample range, rounded to the nearest source sample, and `asetpts` rebases
only the resulting part to local time zero. No fast packet seeking is used. This
favors predictable audio boundaries over optimizing decode time. Parts never
become sources for later parts. A single full-length, single-stream AAC/M4A or MP3
source is byte-copied instead, preserving its format and avoiding unnecessary
re-encoding. Repeated export requests with unchanged source, plan, policy, and
overlap reuse the previous result after checking its metadata and every file hash.

Each new run owns this layout; previous runs and planner metadata stay intact:

```text
data/lectures/<lecture_id>/generated/<export_run_id>/
  segmentation.json
  audio_parts/
    part_01.m4a
    part_02.m4a
    part_03.m4a
  part_01_encode.stderr.txt   # bounded private diagnostics
  part_01_decode.stderr.txt
```

The export JSON embeds the approved nominal plan unchanged and records each
part's filename/index, nominal/global intervals and human timestamps, source file,
requested and measured duration, overlap before/after, method, success/error,
size, SHA-256, and probe/decode verification. `audio_exports` exposes the same
result in lecture status. New files are written under temporary names, then probed
for positive duration, codec/rate/channels, and nonempty size and fully decoded
before publication. Encoded duration/start tolerance is fixed at
`max(0.05, 2048 / min(source_rate, output_rate))` seconds, never a fraction of a
long lecture. Sample rounding is at most half a source sample. Copy verification
requires identical bytes and exact probed duration. Tolerances and measured
deltas are recorded; unexpected mismatches fail the export.

Successful runs require nominal full coverage, nonnegative capped export ranges,
every part passing verification, and source/original hashes matching after export.
Partial/failed/interrupted runs are unavailable for download. Status remains
responsive under the existing shared processing lock; restart marks an unfinished
export interrupted without resuming it. Normalization and planner status remain
independent. The mobile result shows total duration, part count, each source range,
local duration, size, and its verified download link. Old runs remain downloadable
and are labeled when they belong to an earlier plan.

`GET /api/lectures/{lecture_id}/audio-parts/{export_run_id}/{part_index}` resolves
only server-generated IDs and ordered filenames. It verifies size/hash before
serving an accepted part. The data directory remains private, not a static mount.
There is no ZIP export, photo mapping, transcription, or remote-access change.

## Step 3.1: image metadata

New uploads automatically inspect each JPEG/JPG, PNG, HEIC, or HEIF original.
The upload response and `GET /api/lectures/{lecture_id}` contain an additive
`image_metadata` collection, and the page shows filenames, detected capture times,
sources, and warnings. Existing lecture JSON stays unchanged; its page reports
metadata not checked. No image/audio matching, clock offset, OCR, AI, or packaging
is performed. Original image bytes and modification times are preserved.

Priority is valid EXIF `DateTimeOriginal`, followed by valid `DateTimeDigitized`
(also called CreateDate), with a digitization fallback warning. Each uses only its
matching `OffsetTimeOriginal` or `OffsetTimeDigitized`. The local wall-clock value
is always explicit; an aware timestamp exists only with a valid recorded offset.
No server timezone is inferred. Timezone ambiguity is displayed as a warning.
General EXIF `DateTime` is diagnostic only, since it can describe edits.

Missing/invalid capture metadata means `manual_timing_required: true`; capture
time remains null. The fallback `stored_file_mtime` is separately labeled as
storage/upload time and never used as a capture time. Browser multipart uploads
do not provide the original source file's modification timestamp. Raw selected
time/offset/subsecond tags stay available in `raw_metadata`. Status distinguishes
`ok`, `missing`, `invalid`, and `failed`; `parse_success` describes header/EXIF
reader completion separately from the availability of a valid capture time.

Two pinned runtime dependencies are added: **Pillow 12.3.0** for JPEG/PNG headers
and EXIF decoding, and **pillow-heif 1.8.0** for native HEIC/HEIF container metadata.
Its Windows wheel includes libheif; no separate converter installation is needed.
The reader uses standalone lazy
[open_heif](https://pillow-heif.readthedocs.io/en/stable/reference/API.html), without
requesting pixels or applying orientation transforms. It never saves or re-encodes
an image. SHA-256/size checks before and after inspection verify original integrity.
Parser errors are isolated to the affected image and do not reject the lecture.

Example from a generated JPEG fixture (selected fields):

```json
{
  "image_id": "img_001",
  "original_filename": "Board!.JPG",
  "stored_filename": "Board_.jpg",
  "image_format": "JPEG",
  "width": 8,
  "height": 6,
  "capture_time_local": "2026-09-28T10:13:34",
  "capture_time_aware": "2026-09-28T10:13:34+03:00",
  "capture_time_source": "DateTimeOriginal",
  "timezone_offset": "+03:00",
  "timezone_known": true,
  "metadata_status": "ok",
  "parse_success": true,
  "manual_timing_required": false,
  "integrity_verified": true,
  "warnings": []
}
```

Generated tiny fixtures cover nested JPEG EXIF, missing/malformed metadata,
PNG without EXIF, explicit/invalid offsets, digitized fallback, subseconds,
HEIC/HEIF metadata without pixel decoding, corrupt files, stored-name collisions,
API persistence, and unchanged original bytes/hashes/mtime. These do not substitute
for testing device-specific metadata: upload 3–5 real iPhone photos and compare
their capture times against Photos, including timezone-unknown cases.

## Step 3.2: recording start time

After upload, enter **Audio start time** in the lecture card and choose **Confirm
recording start**. A time such as `10:01:07` uses the lecture's date by default.
Enable **Choose a different recording date** only when the recording actually
started on another date. The optional UTC offset accepts explicit values such as
`+03:00`; leave it blank if unknown. The server never borrows the offset from
media metadata or the computer's timezone. Confirmed values reload with the lecture
preview. **Clear recording start** removes the effective time without deleting
its history or informational candidates.

ffprobe container/stream creation times appear as candidates, labeled as recorded
and unverified. A candidate never establishes an effective recording start, even
when its timestamp parses successfully. Invalid candidates retain the raw value
and a warning. The raw audio probe data stays unchanged.

Session `audio_start_time` distinguishes:

| Status | Meaning | Effective datetime |
| --- | --- | --- |
| `unknown` | No recording start or media candidate | null |
| `metadata_candidate` | Media creation metadata available but unconfirmed | null |
| `user_confirmed` | User supplied the recording start | explicit local value, aware value only with explicit offset |
| `estimated` | Reserved for a future derived estimate, with `source: derived_estimate` | separate from confirmed values; no estimate is generated now |

Update through `PATCH /api/lectures/{lecture_id}/audio-start-time`:

```json
{"time": "10:01:07", "timezone_offset": "+03:00"}
```

Omit `date` to use lecture_date. `HH:MM` also works and supplies zero seconds;
fractions, invalid dates/times/offsets, and extra fields are rejected with 422.
Send `{"time": null}` to clear. No new dependency is required.

Example effective state for a lecture dated `2026-09-28` (selected fields):

```json
{
  "local_datetime": "2026-09-28T10:01:07",
  "aware_datetime": "2026-09-28T10:01:07+03:00",
  "timezone_offset": "+03:00",
  "timezone_known": true,
  "source": "user",
  "status": "user_confirmed",
  "confidence": "user_confirmed",
  "date_source": "lecture_date",
  "revision": 1
}
```

Edits atomically update only session JSON. They preserve original audio/images,
normalization, segment intervals, overlaps, and existing exports. The last 20 edits
retain previous/current effective values and UTC edit time; identical saves are
no-ops. A monotonic effective-time revision is an input for future visual alignment
to detect stale results, not an audio processing trigger. No alignment, clock
correction, or downstream recalculation is implemented here. Edits during audio
processing return 409; a late upload probe cannot overwrite a user's confirmation.
Older sessions show a default candidate/unknown state without being modified by GET.

Tests cover time-only input and seconds, candidate overrides, unknown/explicit
offsets, explicit different dates, invalid inputs, persisted round trips, bounded
history, clearing, idempotence, old sessions, late probe publication, busy requests,
and unchanged audio bytes/hashes/mtime and segment/export session data.

## Step 3.3: visual clock correction

In the saved lecture card, enter integer seconds under **Visual clock correction**
and choose **Save clock correction**. Default is `+0 seconds` with source
`default_zero`; saving explicitly records source `manual`. The convention is:

```text
adjusted_photo_time = raw_photo_time + visual_clock_offset_seconds
```

Use **+3** when the photo device is three seconds behind the audio-device clock;
use **−5** when it is five seconds ahead. This is a clock correction, not a
timezone setting. Recorded offsets remain unchanged and unknown zones stay unknown.
The image table displays raw and adjusted capture times side by side.

Update through `PATCH /api/lectures/{lecture_id}/visual-clock-offset`:

```json
{"visual_clock_offset_seconds": 3}
```

The session persists `visual_clock_offset_seconds`, `clock_offset_source`,
`visual_clock_offset_revision`, and a separate `image_clock_corrections` collection.
Example from a JPEG fixture:

```json
{
  "image_id": "img_001",
  "raw_capture_time": "2026-09-28T10:13:34+03:00",
  "adjusted_capture_time": "2026-09-28T10:13:37+03:00",
  "adjusted_capture_time_local": "2026-09-28T10:13:37",
  "adjusted_capture_time_aware": "2026-09-28T10:13:37+03:00",
  "timezone_known": true,
  "offset_seconds": 3,
  "adjustment_status": "ok",
  "warnings": []
}
```

Each change recomputes from raw capture time, so changes never accumulate. Zero
restores the raw time; midnight rollover and existing fractional timestamp precision
are preserved. Missing times remain unavailable rather than using file mtime.
Invalid/overflowing timestamps get per-image diagnostics. Input must be integer
JSON seconds within ±2,147,483,647; fractional numbers, strings, booleans, null,
extra fields, and out-of-range values return 422 without saving.

Offset changes increase a revision that future visual alignment must check along
with the recording-start revision. Repeating the same value does not increase it.
Only session JSON and corrected wall-time records change: original files, EXIF,
raw image_metadata, audio start time, segmentation, overlaps, and exports are
preserved. Edits during audio processing return 409. Older sessions get a default
zero view without GET modifying their files. No new dependency, calibration,
audio-timeline mapping, part assignment, or alignment output is added.

Tests cover +3/−5/zero, persistence, noncumulative edits, known/unknown offsets,
subseconds, date rollover, missing/invalid timestamps, unchanged originals/EXIF,
start-time/segment/export preservation, legacy sessions, late probes, busy requests,
invalid API input, and identical-save behavior.

## Step 3.4: visual timeline on the master recording

After confirming **Audio start time**, the lecture card shows a **Visual timeline**
table with image, adjusted capture time, global audio time, and status. Clock/start
edits refresh it immediately. The existing image metadata table keeps raw and
adjusted times available alongside sources/warnings.

```text
adjusted_photo_time = raw_photo_capture_time + visual_clock_offset_seconds
global_seconds = adjusted_photo_time - user_confirmed_audio_start_time
```

For start `10:01:00`, raw photo `10:13:31`, and correction `+3`, the adjusted time
is `10:13:34` and the global audio timestamp is **754 seconds / 00:12:34**.
Only a confirmed recording start is used; ffprobe creation-time candidates and
estimated starts cannot establish it. The range uses the original audio probe's
duration, independent of normalization, segmentation, codec padding, and overlaps.

| Status | Meaning |
| --- | --- |
| `aligned` | Comparable timestamps and within `[0, original audio duration]` |
| `before_audio` | Negative global time, retained without clamping |
| `after_audio` | Beyond original audio end, retained without clamping |
| `missing_capture_time` | No usable image capture time; manual timing needed |
| `missing_audio_start` | Recording start is absent or unconfirmed |
| `ambiguous_time` | Invalid datetime or incompatible known/unknown timezone information |
| `missing_audio_duration` | Start/capture comparison is possible, but original end cannot be verified |

Timezone-aware photo/start timestamps compare as absolute instants even with
different offsets. Two timezone-unknown values compare as full local date/times
with a visible warning: this assumes the devices use the same local clock basis.
Their timezone remains unknown. Mixing an aware value and an unknown-zone value
produces ambiguous_time; set an explicit recording-start offset only if known.
Recorded dates handle midnight rollover; the app never wraps time-only subtraction
or substitutes file mtime. Fractions remain in numeric seconds and display time.

The upload/GET/start-edit/clock-edit responses expose `visual_timeline` with
`inputs`, `aligned_count`, `status_counts`, and `visuals`. Each row preserves raw
and adjusted capture values, `global_seconds`, `global_time`, status, warnings,
and time_basis. Aligned rows sort chronologically; equal-time rows preserve upload
order, and failures stay visible afterwards. A failed photo never blocks valid ones.
Input revisions and original duration/source identify the calculation basis.
Fresh results persist with uploads/probe publication and effective start/offset
edits. GET rebuilds old or stale views without changing session files.

Tests cover in-range/before/after/exact endpoints, missing/unconfirmed values,
partial success and stable sorting, +3 correction, date/offset rollover, mixed and
different known zones, local-clock assumptions, subseconds, missing duration,
edit-driven recalculation, stale-session reads, persisted round trips, and unchanged
media bytes/mtime. No new dependency, part ownership, image export, OCR, or AI is added.

## Step 3.5: images in exported audio parts

After successful audio-part export, **Images in audio parts** shows Image, Global,
Primary Part, Part-local, and Notes. The collection is returned through the existing
lecture/upload/action responses as `visual_part_mapping`; no additional action or
endpoint is needed. Start/clock changes recalculate it, and processing/replanning
clears stale assignments until matching completed parts exist.

The primary part owns the image's nominal interval `[start, end)`. At an exact
internal boundary the next part owns it. The final endpoint belongs to the last
part. Images are also included in **every covering exported range** to preserve
overlap context. Each inclusion has its own local time and is_primary flag:

```text
local_seconds = unchanged global_seconds - part.global_start_seconds
```

Example with nominal parts `[0,1500)`, `[1500,3000)`, `[3000,3660]` and five-second
overlap:

| Global | Primary | Included part/local times | Notes |
| --- | --- | --- | --- |
| 00:04:00 | 1 | Part 1: 00:04:00 | Normal |
| 00:31:16 | 2 | Part 2: 00:06:16 | Normal |
| 00:25:00 | 2 | Part 1: 00:25:00; Part 2: 00:00:00 | Boundary; overlap context |
| 00:25:02 | 2 | Part 1: 00:25:02; Part 2: 00:00:02 | Overlap context |
| 00:25:05 | 2 | Part 2: 00:00:05 | Earlier overlap ends |

Exported ranges are half-open at internal ends. Ranges capped at the full source
end include that endpoint, matching the global timeline's endpoint convention.
Zero overlap at a boundary includes only the following part. A very short final
remainder may have end-capped context inclusion in the earlier part as well.

Example row (selected fields):

```json
{
  "global_seconds": 1502,
  "global_time": "00:25:02",
  "status": "mapped",
  "alignment_status": "aligned",
  "primary_part_index": 2,
  "included_in_parts": [
    {"part_index": 1, "local_seconds": 1502, "local_time": "00:25:02", "is_primary": false},
    {"part_index": 2, "local_seconds": 2, "local_time": "00:00:02", "is_primary": true}
  ]
}
```

The mapping preserves raw/adjusted capture times and global values. Unaligned
images remain unassigned. Missing, incomplete, stale, or invalid export metadata
produces explicit unassigned status/notes; current verified nominal/global ranges
are required. An aligned timestamp outside exported coverage remains not_covered,
without clamping to a part. Valid images still map when another image is unaligned.
Collection metadata records export/plan IDs, global calculation inputs, mapped_count,
status/error, and the deterministic ownership policy.

Results are persisted only in session JSON. Original audio/images, raw EXIF,
approved plans, generated audio files, and existing export-run JSON remain unchanged.
GET rebuilds old or stale mapping views without writing. No new dependency,
photo/package export, copying, or re-encoding is added by Step 3.5.

Tests cover Part 1/2 interiors, exact/near boundaries, overlap/exclusive ends,
zero/final second/final endpoint, short/capped endings, unaligned images,
deterministic ownership/arithmetic, malformed/stale/incomplete export refusal,
edit-driven recalculation, JSON round trips, old-session reads, and unchanged
original/generated file bytes and modification times.

## Step 4.1 — Manifest contract and generation

After successful processing, planning, and verified audio-part export, generate
the factual lecture and part manifests through the API (also available in `/docs`):

```powershell
$lectureId = '<existing lecture_id>'
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/api/lectures/$lectureId/generate-manifests"
```

The response lists lecture-relative output paths under
`data/lectures/<lecture_id>/generated/manifests/<snapshot_id>/`. The root contains
`manifest.json` and `manifest.md`; each `part_NN/` subdirectory contains the same
two names with that part's inclusions/local times. These are manifest-only folders.
There is no media copy, image conversion, package assembly, ZIP or new download UI.

The independently versioned integer `schema_version: 1` contract is documented in
[docs/MANIFEST_SCHEMA.md](docs/MANIFEST_SCHEMA.md). A complete synthetic small
example is checked in as [JSON](docs/examples/manifest.json) and
[Markdown](docs/examples/manifest.md). Markdown is rendered from the same object
serialized to JSON. Source run IDs/revisions identify the inputs; no AI-derived
facts or generation timestamps are added.

Global timestamps retain the immutable master timeline; local timestamps retain
Step 3.5's per-part mapping. Overlap-context inclusions preserve a single primary
owner. The original ffprobe duration remains the master duration, while each
part records both measured file duration and its timeline span. Unassigned visuals
remain explicit with null local times and metadata/alignment warnings. Counts are
lecture totals in both scopes; overlapping inclusions do not inflate visual count.

Incomplete/stale/invalid exports return 409 rather than a misleading manifest.
Unknown start times and metadata failures remain diagnostic; candidates and file
mtime are never promoted. The action shares existing processing/metadata locks,
preserves session and all media bytes, and publishes only after every manifest is
written. Identical snapshots are reused without modification; changed facts get
a new snapshot while earlier ones are retained. Generation projects verified
session metadata and does not run a new media decode/integrity check.

Tests cover no images, multiple/overlapping/unaligned visuals, deterministic
serialization/snapshot reuse, exact session timestamps, JSON/Markdown agreement,
both scopes, partial publication/storage failures, stale export refusal, and
unchanged sessions, originals, and generated audio files.

## Step 4.2 — Per-part manual-upload packages

After verified audio-part export, explicitly assemble packages from the current
session using the local API (also exposed in `/docs`):

```powershell
$lectureId = '<existing lecture_id>'
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/api/lectures/$lectureId/assemble-packages"
```

The response returns `package_id`, `directory`, ordered `parts` paths, and
`copy_method: byte_copy`. Paths are relative to the lecture directory. Each package
set belongs to a separate immutable generated run, preserving earlier completed
exports and manifests:

```text
generated/<package_id>/chatgpt_packages/
  part_01/
    audio.m4a
    manifest.json
    manifest.md
    visuals/
      V001_00h04m00s_normal.jpg
      V002_00h25m02s_overlap.jpg
  part_02/
    audio.m4a
    manifest.json
    manifest.md
    visuals/
      V002_00h25m02s_overlap.jpg
  part_03/
    audio.m4a
    manifest.json
    manifest.md
    visuals/
```

The audio is exactly that part's exported bytes (`audio.mp3` for an MP3 part),
never an extra master/original audio file. Assigned originals are copied without
image decoding or re-encoding. Copies are used instead of hardlinks so editing or
moving a package cannot mutate the original through a shared filesystem inode,
and the package remains portable to another filesystem. The tradeoff is disk use.

Visual names use lecture-wide chronological numbering and the global timestamp;
the original upload name and stored source name remain in the manifest. The same
overlap visual has the same filename in both packages, with existing primary and
overlap-context labels and the correct different local times. No unrelated or
unaligned visual is copied. Empty `visuals/` directories are valid. Unassigned
visuals remain clearly labeled lecture-wide diagnostics without package references.

Part-scoped JSON/Markdown retain the Step 4.1 contract plus optional package paths
and hashes documented in [MANIFEST_SCHEMA.md](docs/MANIFEST_SCHEMA.md). Both
formats come from the same object. Package media is checked against accepted
upload/export SHA-256 values before and after copying, and the exact set of files
and directories is verified. Missing/empty/altered media, mismatched saved export
metadata, and extra package visuals are refused. Identical packages are checked
and reused without writes; changed facts produce a new complete package set.
Publication occurs only after all parts pass verification. Failed attempts stay
in unpublished `generated/packages_pending_<id>/` folders; no partial set is
reported as ready. Session metadata, originals, source audio exports and existing
manifest snapshots remain unchanged.

This step creates local directories only. It adds no ChatGPT API calls, browser
upload automation, cloud upload, ZIPs or archives.

## Step 4.3 — Part ZIPs and full lecture archive

Explicitly create or rebuild the current lecture's archives through the local API
(also available in `/docs`):

```powershell
$lectureId = '<existing lecture_id>'
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/api/lectures/$lectureId/export-archives"
```

The response reports each ZIP's lecture-relative path, `size_bytes`, SHA-256 and
member count. Each call publishes a new immutable run:

```text
data/lectures/<lecture_id>/generated/archives/<run_id>/
  part_01.zip
  part_02.zip
  full_archive.zip
```

Part ZIPs contain exactly the package contents at ZIP root: exported-part audio,
both package-aware part manifests, and assigned visuals only. Empty `visuals/`
directories remain valid. The full archive contains accepted original audio/all
images, current processed master and generated parts, lecture/part manifests,
current packages, session/alignment/processing/plan/export metadata, and a factual
README. If normalization was skipped, original audio also serves as the processed
master and is stored once; the README explains that choice.

An explicit allowlist excludes virtual environments, source code, caches, pending
files, stderr logs, secrets/.env and other lectures. Original/processed/exported
media hashes are checked against accepted records. JSON/Markdown reuse current
established facts; timestamps and ownership are unchanged. No AI content is added.
See [docs/ARCHIVE_FORMAT.md](docs/ARCHIVE_FORMAT.md) for the exact member layout.

ZIP paths are relative and traversal-safe; order, timestamps and permissions are
fixed. Stored entries avoid compression-library variability and preserve media
bytes, with ZIP64 support and streaming reads for large recordings. Each ZIP is
reopened to verify every member/hash, and source hashes are checked again before
publication. Identical inputs yield byte-identical ZIPs. Rebuilds use separate
run directories, retaining earlier archives even if an attempt fails. Incomplete
attempts remain unpublished in `generated/archives/pending_<run_id>/`.

This step adds local archive generation only. Final mobile results/download UI
remains deferred; no cloud upload or browser automation is added.

## Tests

Tests use the standard library's unittest runner and HTTPX2 for FastAPI's test
client, following the current [Starlette guidance](https://starlette.dev/testclient/).
They use temporary folders, a tiny generated PCM WAV, and mocked audio tools;
no external audio file or FFmpeg installation is required. A real WAV/invalid-media
integration check runs when ffprobe is on PATH, otherwise it is explicitly skipped.
Normalization tests cover positive-only gain, the -30 LUFS eligibility boundary,
the 0.5 dB minimum adjustment, this lecture's measured levels, byte-identical skips,
long-lecture timing mismatch rejection, below-gate silence, clipping/timing failures,
timeouts, original integrity, reruns, status/downloads, and restart handling. Real
FFmpeg tests generate quiet/loud/silent/stereo fixtures, decode the output, and check
that pauses remain in place. Set `RECORA_TEST_FFMPEG` and `RECORA_TEST_FFPROBE` to
portable executable paths, or put both tools on PATH, to run those tests.
Segmentation tests cover candidate ranking/ties, exact-target fallback, window
edges and long quiet intervals, a 61-minute nominal timeline, short files, full
coverage, configuration, complete-log parsing, integrity failures, reruns, shared
locking, and restart recovery. Real FFmpeg tests generate near-target, absent,
multiple-candidate, very-short, and below-target audio; compare repeated plans;
and verify boosted-source selection and stereo with one active channel.
Export tests exercise short files and full-length byte copies, a generated
61-minute recording with three playable outputs, overlap/end caps, unchanged
plans/hashes, sample-aligned pause positions, stereo bitrate, missing/stale/tampered
sources and plans, duration/size/decode failures, idempotent reuse, verified download
routes, shared locking, partial-run refusal, and restart interruption.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Runtime dependencies are FastAPI, Uvicorn, python-multipart, Pillow, and pillow-heif. HTTPX2 is
test-only. Direct dependencies are pinned to verified versions. Streaming
ingestion uses the documented [python-multipart callbacks](https://multipart.fastapiexpert.com/api/)
to enforce upload bounds and control storage paths.

## Project documentation

- [Architecture and proposed directory structure](docs/ARCHITECTURE.md)
- [v1 scope and invariants](docs/SCOPE.md)

Existing `setup-plan/` documents remain as planning references. Some describe
later work outside this v1 scope; they do not authorize implementing those phases.
