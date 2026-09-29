# Recora v1 architecture

Status: diagnostics, lecture uploads, the upload UI, Step 2.1 audio probing, and
Step 2.2 opt-in normalization, Step 2.3 quiet detection/boundary planning, and
Step 2.4 verified overlapping audio-part exports, Step 3.1 image metadata, and
Step 3.2 explicit recording start time, Step 3.3 manual photo-clock correction,
Step 3.4 global image timestamps, Step 3.5 visual-to-part mapping, Step 4.1 manifests,
Step 4.2 manual-upload package assembly, Step 4.3 deterministic ZIP export,
and Step 4.4 local results/download UI are implemented.
[SCOPE.md](SCOPE.md) defines the v1 responsibilities and invariants.

## Runtime and module boundaries

One local Uvicorn process serves a FastAPI application and static HTML/CSS/JS.
Step 5.1 adds `app/runtime.py` as the normal Windows process entry point. It
loads validated host/port and resolved data/log paths, uses one worker without
reload, and configures bounded JSON console/file events in `app/logging_setup.py`.
The default log budget is six files of 5 MiB each, outside lecture archives.
Startup checks dependencies while keeping diagnostics/UI reachable if audio tools
are missing. `/health` retains its liveness contract; `/ready` rechecks tools and
storage and returns 200/503. Unexpected audio-job failures persist failed metadata
when storage permits and always release the processing lock. Restart recovery and
graceful shutdown emit safe events. See [RUNNING_WINDOWS.md](RUNNING_WINDOWS.md).
Default binding is `127.0.0.1`; the mobile-first layout does not imply LAN exposure.
One lecture contains one audio upload and optional photos. Photos are stored
unchanged; their headers/EXIF are inspected without pixel decoding or conversion.
No database, cloud services, frontend build system, or AI calls are needed.

Keep these modules small and concrete:

| Proposed module | Responsibility |
| --- | --- |
| `app/main.py` | FastAPI setup, upload/status/download routes, static UI |
| `app/config.py` | Explicit settings, validation, resolved local paths |
| `app/storage.py` | Safe names, lecture/run directories, atomic JSON metadata writes |
| `app/pipeline.py` | Ordered workflow, progress, failure handling, one active processing run |
| `app/audio.py` | Implemented: read-only probe, quiet detection, source validation, generated analysis metadata |
| `app/normalization.py` | Implemented: EBU measurements, bounded gain, AAC output, integrity checks |
| `app/segmentation.py` | Implemented: pure nominal boundary planning and export ranges; no filesystem or subprocess work |
| `app/exports.py` | Implemented: saved-plan/source validation, sample cuts, AAC exports, verification and downloads |
| `app/images.py` | Implemented: read-only JPEG/PNG/HEIF metadata, capture timestamp normalization, per-image diagnostics |
| `app/start_time.py` | Implemented: separate recording wall-clock state, untrusted media candidates, manual confirmation/override/history |
| `app/clock_offset.py` | Implemented: pure additive photo-clock correction; separate raw/adjusted wall times, no audio mapping |
| `app/visual_timeline.py` | Implemented: pure adjusted capture minus confirmed start, master-range/status checks, chronological global image timing; no part assignment |
| `app/visual_parts.py` | Implemented: pure nominal primary ownership, overlap inclusions and per-part local timestamps; no media/manifest writes |
| `app/manifests.py` | Implemented: v1 factual JSON/Markdown projection, lecture/part scope, immutable manifest-only snapshots |
| `app/packages.py` | Implemented: deterministic part packages, verified byte copies, exact membership and immutable complete-set publication |
| `app/archives.py` | Implemented: allowlisted part/full ZIPs, fixed ZIP metadata, streamed media/hash verification and fresh complete-run publication |
| `app/results.py` | Implemented: current-manifest results indices, compact status projection and fixed-kind lecture-scoped verified downloads |

The UI uploads files, displays progress/errors, and lists verified part downloads.
The dedicated `/lectures/{lecture_id}` results page uses plain static HTML/JS/CSS.
An explicit prepare action reuses package/archive generation and publishes a
separate immutable results index under `generated/results/<result_id>/results.json`.
GET is read-only. Current manifest fingerprints reject downloads after timing or
export changes; fixed server-side path construction and per-file hashes restrict
downloads to the selected lecture. See [RESULTS_PAGE.md](RESULTS_PAGE.md).
Routes resolve server-generated lecture/run/part IDs; they never accept arbitrary
filesystem paths. Normalization uses FastAPI's existing threadpool with one active
request guarded by an in-process lock shared with quiet analysis and exports. Status remains responsive and busy returns
409. POST waits for completion; there is no durable queue or generic job framework.
Persist status in JSON. On restart, mark running normalization/quiet analysis/exports as interrupted;
do not silently resume or claim completion. Use one Uvicorn worker.

## Proposed directory structure

The tree below describes v1's intended structure. Diagnostics, upload/session
storage, read-only `app/audio.py` probing, opt-in `app/normalization.py`, and the
static upload UI exist. Quiet analysis/plans and verified audio-part exports exist.
FastAPI serves the page at `/` and packaged assets at `/static`;
the data root is never mounted. Metadata is rendered with textContent, and only
validated lecture IDs become status links.

```text
Recora/
  README.md
  docs/
    ARCHITECTURE.md
    SCOPE.md
  setup-plan/                     existing planning references, preserved
  app/
    __init__.py
    main.py
    config.py
    storage.py
    uploads.py
    diagnostics.py
    pipeline.py
    audio.py
    normalization.py
    segmentation.py
    static/
      index.html
      styles.css
      app.js
  tests/                          path safety, boundary planning, audio integration
  config.example.json             documented explicit settings
  requirements.txt                only dependencies required by implemented code
  .gitignore                      exclude local data and environment before uploads
  data/                           configurable local root; not served as static files
    inbox/
    temp/
    lectures/
      <lecture_id>/
        session.json              upload facts, hashes, status, separate audio_probe result
        probe.stderr.txt          optional private bounded tool diagnostics
        original/
          audio/<safe_name.ext>
          images/<safe_name.ext>  collision suffixes preserve each original
        processed/
          <run_id>/
            normalized.m4a        verified AAC copy; earlier runs preserved
            processing.json       method, parameters, levels, hashes, timing, status
            *.stderr.txt          private bounded diagnostics
        generated/
          <run_id>/
            segmentation.json     implemented: source, settings, quiet regions, nominal plan
            quiet.stderr.txt      implemented: private bounded diagnostic tail
          <export_run_id>/
            segmentation.json     implemented: approved plan plus source, parts, overlap, verification
            audio_parts/
              part_01.m4a         implemented: AAC cut part; .mp3 for a compatible full-length copy
            part_*.stderr.txt     implemented: private export/decode diagnostics
          manifests/
            <snapshot_id>/        implemented: content hash of manifest filenames/bytes
              manifest.json       implemented: factual lecture contract v1
              manifest.md         implemented: Markdown from the same JSON object
              part_01/
                manifest.json     implemented: selected part, package-relative local times
                manifest.md       implemented: selected part readable view
            pending_<id>/         unpublished staging if a manifest write fails
          <package_id>/
            chatgpt_packages/
              part_01/
                audio.m4a         implemented: byte copy of this exported part (.mp3 when applicable)
                manifest.json     implemented: v1 part scope plus package filenames/hashes
                manifest.md       implemented: same facts in readable form
                visuals/          implemented: assigned original visual byte copies only; may be empty
          packages_pending_<id>/  unpublished if package assembly fails
          archives/
            <run_id>/
              part_01.zip         implemented: exact package contents, no wrapper or master files
              full_archive.zip    implemented: current-lecture allowlist, originals and current metadata/media
            pending_<run_id>/     unpublished if any archive or source verification fails
```

Lecture and run IDs are server-generated unique identifiers. Deterministic storage
means a fixed layout and part ordering for a given lecture/run; IDs do not depend
on user paths or lecture titles. Reruns get new run directories. Original media is
written once after upload validation and retained even if later processing fails.
Uploads use exclusive new lecture directories. File writes are bounded while
streaming, and session.json is published last. Failed incomplete jobs are cleaned
only within their owned directory; accepted sessions are preserved. Uploads
validate extensions/MIME headers before acceptance. After publication, ffprobe
runs in the existing request worker thread with a 30-second timeout and restricted
formats/protocols; no generic job system is introduced. `session.json` is atomically
replaced with the result, and failures retain the accepted session and originals.
POST and GET expose the probe result; the page shows a concise summary. Earlier
sessions are unchanged. `probed` means technical metadata was read. Full decoding,
derived duration/start verification, and encoded peak checks run only when
normalization is requested.
Metadata can change; original bytes cannot. Store the original audio's SHA-256
and byte count at acceptance for integrity checks.

## Workflow and audio policy

### Image metadata (Step 3.1)

SessionWriter reads each completed original image in the upload request's existing
worker thread before publishing session.json. The additive `image_metadata` array
is returned by the existing upload and lecture GET endpoints. It leaves audio
probe/normalization/planning/export status independent. Each record has a stable
lecture-local `img_001` ID, original and stored filenames, byte count, format,
dimensions, selected timestamp/source, separate local/aware time, offset/known
flag, raw time-related EXIF values, reader/status/success, warnings, manual-timing
flag, and hash-integrity result. Existing schema version 1 fields remain intact;
older sessions are unchanged and the UI labels them as metadata not checked.

Pillow reads JPEG/PNG headers and nested EXIF. Standalone pillow-heif.open_heif
reads primary HEIC/HEIF headers/EXIF lazily without pixel decoding, thumbnail
access, or the plugin's orientation rewriting. No image files are written.
Size/SHA-256 checks before/after extraction verify original integrity. Parser
errors become per-image diagnostics; accepted uploads remain retained.

Timestamp priority: valid DateTimeOriginal, then valid DateTimeDigitized (CreateDate),
with an explicit digitization fallback warning. Only OffsetTimeOriginal or
OffsetTimeDigitized belonging to the selected time is applied. Subseconds are
preserved to microsecond precision; finer raw precision remains in diagnostics.
Unknown/invalid offsets never inherit server timezone or another EXIF tag's offset.
DateTime/OffsetTime are diagnostic only because file edit time is not capture time.
No valid capture time means manual timing required. Stored-file mtime is recorded
only then as a UTC filesystem fallback diagnostic, never promoted to capture time:
multipart uploads do not preserve the source file's mtime. No clock correction,
audio matching, OCR, or image/package export occurs here.

### Recording start wall-clock time (Step 3.2)

The additive `session.audio_start_time` object keeps effective `local_datetime`,
`aware_datetime`, explicit `timezone_offset`/`timezone_known`, `source`, `status`,
`confidence`, `date_source`, `updated_at`, `revision`, and a bounded 20-edit history.
Statuses are `unknown`, `metadata_candidate`, `user_confirmed`, and reserved
`estimated`; future derived estimates must carry `source: derived_estimate` and
`confidence: estimated`, distinct from confirmation. No estimation occurs here.
Unknown/candidate states have null effective datetimes. Both container and selected
audio-stream creation timestamps are informational `metadata_candidates`, each
with raw source/value, parsed time/offset if valid, status, and warning. A UTC
candidate remains UTC as recorded, never converted to the server/browser zone.
The raw `audio_probe.media_metadata.creation_time` remains unchanged and untrusted.

`PATCH /api/lectures/{lecture_id}/audio-start-time` accepts strict JSON:
`time: HH:MM[:SS]`, optional `date: YYYY-MM-DD`, optional `timezone_offset: ±HH:MM`.
An omitted/null date uses lecture_date; supplying another date is explicit user
choice and never changes lecture_date. Seconds default to zero for minute-only
entry. An omitted/null offset stays unknown, even if media metadata has an offset.
`time: null` explicitly clears the effective value and returns to candidate/unknown
status, preserving candidates and history. Invalid fields, calendar dates, times,
offsets, or extra properties return 422 without writing. Updates touch session.json
only; no tools, original media, plans, processing results, or export files change.

The existing processing lock rejects edits during audio actions (409), preventing
stale writes. A small storage lock serializes these edits with upload probe
publication; a late probe reads the latest session and enriches candidates without
discarding confirmed values. Repeated identical confirmations are no-ops. Older
sessions receive a nonwriting default view on GET; first effective edit persists
the field. Every effective change increments revision; future visual alignment
must compare its saved input revision before reuse. No alignment output or generic
invalidation/recalculation system is created here.

### Manual photo-clock correction (Step 3.3)

The sign convention is `adjusted_photo_time = raw_photo_time + visual_clock_offset_seconds`.
A photo-device clock 3 seconds behind the audio clock needs +3; 5 seconds ahead
needs -5. This corrects clock readings, not timezones, and never changes EXIF.

Session fields: `visual_clock_offset_seconds` defaults to 0;
`clock_offset_source` defaults to `default_zero` and becomes `manual` on save;
`visual_clock_offset_revision` defaults to 0 and increments only when the numeric
offset changes. `calibrated` is a reserved future source; no calibration is run.
`image_clock_corrections` is a separate derived collection keyed by image_id.
It stores raw_capture_time, adjusted_capture_time and adjusted local/aware values,
the applied integer offset, unchanged timezone-known flag, adjustment status,
and warnings. `image_metadata` and all raw EXIF values stay unchanged.
Corrections always derive from raw capture time, never a prior adjusted result.
Recorded offsets and subseconds survive arithmetic, including date rollover.
Missing capture times remain null/manual; filesystem mtime is never substituted.
Invalid timestamps or date-range overflow get per-image failure diagnostics.

`PATCH /api/lectures/{lecture_id}/visual-clock-offset` accepts strict JSON with
`visual_clock_offset_seconds` as an integer, bounded symmetrically to ±2,147,483,647
seconds for exact JSON/UI arithmetic and bounded timedelta construction. Strings,
floats, booleans, null, extra fields, and out-of-range values return 422. No new
dependency is required. The UI uses whole seconds and shows both raw and adjusted
time with a +/− explanation. Updating offset atomically writes only session JSON
and recomputes corrected wall times. Repeated identical manual saves are no-ops;
explicitly saving zero records manual source without increasing revision.

Offset edits share the existing processing lock and storage metadata lock with
start-time edits/probe publication, preventing stale overwrites. Earlier sessions
receive zero/default correction views on GET without being rewritten. Future
visual alignment must save and compare both the audio_start_time revision and
visual_clock_offset_revision before reuse; a mismatch invalidates that alignment.
This step creates no alignment outputs, audio-relative timestamp, part ownership,
calibration, or audio processing trigger.

### Global visual timeline (Step 3.4)

`visual_timeline` is a separate derived session collection. Its formula is
`global_seconds = (raw_photo_time + visual_clock_offset_seconds) - effective_audio_start`.
Only `audio_start_time.status: user_confirmed` supplies a start; metadata
candidates and reserved estimated values do not. Image corrections are rebuilt
from raw image_metadata, so saved/stale corrections never accumulate or override
raw timestamps. The original successful audio_probe.media_metadata.duration_seconds
supplies the range, retaining its duration_source. Normalized copies, part durations,
container start PTS, and export overlaps do not alter global image seconds.

Records retain image_id/filename, raw_capture_time, adjusted_capture_time,
global_seconds, global_time, status, time_basis, and warnings. Numeric seconds keep
subseconds. Display is signed HH:MM:SS with fractional seconds when present;
hours never wrap at 24. Boundaries are inclusive `[0, original_duration]`:
negative values are before_audio, values greater than duration are after_audio.
Out-of-range values stay numeric and are never clamped or reassigned. Missing
photo time is missing_capture_time; unknown/unconfirmed recording start is
missing_audio_start; malformed/mixed-zone timestamps are ambiguous_time.
Unavailable/failed/nonfinite/nonpositive original duration yields
missing_audio_duration for nonnegative calculations, retaining numeric seconds
without certifying the range. A negative value remains before_audio even if
duration is missing because the start boundary is sufficient to establish it.

Two timezone-aware values compare as absolute instants, including different
explicit offsets. Two timezone-unknown values subtract full local date/times,
using an explicit same-local-clock-basis assumption recorded in warnings and
`time_basis: local_wall_clock`; no timezone is invented. One aware and one unknown
value cannot be compared safely and remains ambiguous. Date rollover follows
recorded dates, never a time-of-day wrapping heuristic.

Aligned rows sort by seconds with upload order as the deterministic tie-break;
other rows remain visible afterwards in upload order. aligned_count/status_counts
summarize partial success. Inputs record start/clock revisions and original
duration/source. SessionWriter, probe publication, and start/offset edits persist
fresh derived timelines. GET computes a fresh view for old/stale sessions without
writing. This replaces future-only invalidation with deterministic recalculation
for global timing, while part assignment remains deferred. No media I/O, audio
processing, generic jobs, or new endpoint/dependency is needed.

### Visual-to-part mapping (Step 3.5)

Session `visual_part_mapping` is separate from visual_timeline, raw image_metadata,
and image_clock_corrections. It rebuilds current global timing first and copies
each visual's raw/adjusted time, global_seconds/global_time, and alignment status
without modifying global values. Each row adds mapping status, primary_part_index,
included_in_parts (part_index, local_seconds, local_time, is_primary), and notes.
`local_seconds = global_seconds - part.global_start_seconds`; display shares
Step 3.4's HH:MM:SS/fraction precision. Rows retain the global timeline ordering.

Primary ownership is nominal `[start, end)`, with the final nominal interval
including the master endpoint. Thus an exact internal boundary belongs to the
following part, never the earlier one. Inclusion uses every covering exported
`[global_start, global_end)` range; ranges ending at the full source endpoint
include that endpoint consistently with Step 3.4. This includes an earlier part
whose overlap is capped by the end of a very short final remainder. At the
exclusive overlap end, the earlier part no longer includes the image. A zero
overlap boundary has only the following part. No epsilon, clamping, or reassignment
changes a timestamp. Multiple inclusions always carry exactly one is_primary.
Future packaging may use these inclusion records for context; no package is
created or image copied in this step.

Only complete successful audio_exports matching the current successful source/
processing run and segmentation plan can supply ranges. Export run IDs, source
identity/duration, total duration, coverage/integrity flags, per-part verification,
part ordering/count, and nominal/global/overlap fields are checked. Existing
export_ranges validates the approved plan and expected extended ranges; mapping
rejects geometry that differs. Measured encoded durations/codec padding do not
change local arithmetic or ownership. This is a metadata-derived mapping; existing
download routes still perform their own file integrity checks.

Collection status is ready, missing_exports, unavailable_exports, stale_exports,
or invalid_exports. Unaligned images have no ownership or inclusions, with their
alignment status retained. Aligned images lacking valid current parts carry the
collection's explicit failure status. A valid global time not covered by exported
ranges has not_covered, with no silent clamp (including small original/processed
endpoint differences). Nonfinite global values are invalid_global_time. Partial
image failures never prevent valid mapped rows.

Inputs record the global calculation revisions/duration and export/plan run IDs.
Uploads, probe publication, start/clock edits, processing, planning, and export
status changes persist fresh derived mappings alongside session JSON. Restart
interruption therefore removes active mappings too. GET rebuilds old/stale views
without writing; old completed audio runs and files remain unchanged. UI refreshes
after edits and audio actions. No new endpoint/dependency, generic manifest,
image packaging, or media-processing change is introduced.

### Audio processing workflow

1. Stream uploads into controlled staging storage with size limits. Reject unsafe
   filenames and unsupported media, probe the audio, then finalize the original
   without overwriting an existing file. Record a selected audio stream explicitly.
2. Probe duration and stream properties. Analyze only local media; restrict tool
   protocols and supported formats so inputs cannot reference remote or unrelated
   local resources. Use configured executable paths, bounded subprocess execution,
   argument arrays, and `shell=False`.
3. If requested, measure loudness/true peak using loudnorm to discarded output.
   Policy v2 preserves originals at -30 LUFS or louder, below the measurement gate,
   or without at least 0.5 dB of safe boost. Skips return original bytes without
   re-encoding and record `not_needed`. Never attenuate to force a LUFS/peak target.
   Only inputs below -30 LUFS may receive one positive constant gain toward
   -26 LUFS, capped at 3 dB and available headroom under -3 dBTP.
   Verify the encoded copy with a second measurement and re-probe. AAC M4A uses
   128 kb/s mono or 192 kb/s stereo, supported source rate, and unchanged channels.
   This compact delivery copy replaces the earlier PCM working-copy proposal for
   Step 2.2; Step 2.4 also uses AAC/M4A for compact cut parts.
   Do not trim, change tempo, denoise, or apply an EQ/compression chain. Recheck
   original SHA-256; reject unexpected duration/start shifts with a fixed codec
   tolerance. Original silence intervals stay on the master timeline. Skipped
   audio has exactly identical bytes, duration, metadata, and silence intervals.
4. On explicit `POST /api/lectures/{lecture_id}/plan-segments`, use the successful
   Step 2.2 source: derived AAC or original for `not_needed`. Verify its hash and
   duration against processing metadata. Run FFmpeg silencedetect with configurable
   -40 dBFS / 1-second defaults, channels combined, output discarded. Rebase only
   analysis PTS by its initial timestamp. Parse every event from spooled stderr;
   bounded private diagnostic tails cannot replace the complete event stream.
   Require successful decoding and recheck both source and original hashes.
5. Plan nominal contiguous intervals on the original timeline. Defaults: target
   1,500 seconds, search 1,200–1,620 seconds after the preceding chosen boundary.
   Rank quiet midpoints by distance to ideal target, then longer quiet interval,
   then earlier timestamp. For a long region with midpoint outside the window,
   consider its window intersection midpoint if at least the minimum quiet duration
   fits. With no candidate, plan the exact target and record `fallback_target`.
   Keep a lecture at or below target as one planned segment; a final remainder
   may be shorter. Endpoints are exactly zero and full processed duration. Store
   source/settings/quiet regions/plan in new `generated/<run_id>/segmentation.json`
   and `session.json.audio_segmentation`. Keep normalization status/downloads
   independent. The UI previews intervals/reasons and reloads via `/?lecture=<id>`;
   plans from earlier processing runs are labeled. No audio splitting happens here.
6. Add configurable overlap (default 5 seconds, validated 0–60) to exports, without moving nominal boundaries. For nominal interval
   `[b_i, b_next]`, export `[b_i, min(duration, b_next + 5)]`; the final part ends at
   duration. The following part starts at `b_next`, repeating up to five seconds.
   Thus nominal parts stay around the target and exports may be five seconds longer.
7. On explicit `POST /api/lectures/{lecture_id}/export-parts`, validate the current
   saved plan against session metadata and the verified source; never replan.
   Export AAC-LC M4A at 128 kb/s mono / 192 kb/s stereo, retaining channels and
   supported source rate (otherwise 48 kHz). Decode from the source and trim by
   rounded sample counters, then rebase only each part's local timestamps. Avoid
   packet-aligned stream-copy cuts. Full-length single-stream AAC/M4A or MP3 needs
   no cut and is byte-copied. Reuse a completed identical export after checking hashes;
   new settings/plans get new run directories. No previous part is transcoded.
   Probe each output and fully decode it. Nonempty size, expected format, positive
   measured duration, and fixed codec-duration/start allowance gate publication.
   Store the unchanged plan and detailed parts in `generated/<export_run_id>/segmentation.json`
   and `session.json.audio_exports`. Only overall success exposes downloads via
   server-generated lecture/run IDs and part indices; verify each size/hash again.
   Failures retain originals and identify incomplete outputs. ZIP/photo mapping is deferred.

All audio times are seconds relative to the original audio's first decoded sample,
not wall-clock time or raw container start timestamps. Record container start
offset and time-base details. Working-copy and export duration checks must use an
explicit tolerance appropriate to sample/time-base precision, never hide a lost
interval. The manifest records nominal and exported start/end times, actual
overlap, source stream, source hash, settings, tool versions, and verification.

## Configuration and dependencies

Use one documented local JSON settings file read by the standard library, with
visible defaults in `config.py`. Resolve relative data paths against a documented
project root rather than the current shell directory. Configure tool paths,
upload size/type limits, normalization opt-in and targets, quiet threshold and
minimum duration, target/search window, overlap, and subprocess timeouts. Validate
settings before accepting work; thresholds require real-recording validation in
the audio implementation phase. Normalization defaults to off.

Python dependencies include FastAPI, Uvicorn, and `python-multipart`
for browser uploads. FFmpeg and ffprobe are separately installed Windows tools.
Use Python's standard library for paths, JSON, hashing, subprocesses, and worker
coordination. No template engine, settings package, audio library, or queue service
is required. Upload parsing uses python-multipart; HTTPX2 is test-only. Step 3.1
adds Pillow 12.3.0 for JPEG/PNG headers and EXIF, and pillow-heif 1.8.0 for lazy
HEIC/HEIF container metadata through libheif (bundled in its Windows wheel).

## Assumptions and deferred choices

- This is a single-user local workflow with sequential processing.
- Loopback access is the initial runtime default; remote access is deferred.
- Steps 2.2 and 2.4 use AAC M4A for compact processed audio/cut parts. Full-length
  single-stream AAC/M4A and MP3 copies avoid another encoding pass. Originals
  retain their uploaded formats and bytes.
- The exact audio/photo allowlists, upload limits, loudness targets, quiet settings,
  and timing tolerance will be explicit and validated during implementation.
- Existing setup plans describe broader phases; this architecture and the current
  requested scope govern v1. No later phase is implemented here.
