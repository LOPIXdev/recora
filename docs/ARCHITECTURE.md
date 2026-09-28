# Recora v1 architecture

Status: diagnostics, lecture uploads, the upload UI, Step 2.1 audio probing, and
Step 2.2 opt-in normalization and Step 2.3 quiet detection/boundary planning are
implemented. Actual splitting and overlap exports remain deferred.
[SCOPE.md](SCOPE.md) defines the v1 responsibilities and invariants.

## Runtime and module boundaries

One local Uvicorn process serves a FastAPI application and static HTML/CSS/JS.
Default binding is `127.0.0.1`; the mobile-first layout does not imply LAN exposure.
One lecture contains one audio upload and optional photos. Photos are stored only.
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
| `app/segmentation.py` | Implemented: pure nominal boundary planning; no filesystem or subprocess work |

The UI uploads files, displays progress/errors, and lists verified part downloads.
Routes resolve server-generated lecture/run/part IDs; they never accept arbitrary
filesystem paths. Normalization uses FastAPI's existing threadpool with one active
request guarded by an in-process lock shared with quiet analysis. Status remains responsive and busy returns
409. POST waits for completion; there is no durable queue or generic job framework.
Persist status in JSON. On restart, mark running normalization/quiet analysis as interrupted;
do not silently resume or claim completion. Use one Uvicorn worker.

## Proposed directory structure

The tree below describes v1's intended structure. Diagnostics, upload/session
storage, read-only `app/audio.py` probing, opt-in `app/normalization.py`, and the
static upload UI exist. Quiet analysis/plans now exist; part exports are future work.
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
            manifest.json         settings, tool versions, status, errors, source intervals
            analysis/             probe, loudness, quiet regions, boundary plan
            parts/part_001.wav    stable ordered names within each run
            temporary/            incomplete derived output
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
   Step 2.2; downstream segmentation precision/format remains a future decision.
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
6. Deferred: add overlap to exports, without moving nominal boundaries. For nominal interval
   `[b_i, b_next]`, export `[b_i, min(duration, b_next + 5)]`; the final part ends at
   duration. The following part starts at `b_next`, repeating up to five seconds.
   Thus nominal parts stay around the target and exports may be five seconds longer.
7. Deferred: export PCM WAV parts by decoding and cutting at planned timestamps; avoid
   packet-aligned stream-copy cuts that can drift from requested boundaries. Probe
   each output, record actual duration, and finalize its temporary file only after
   verification. Mark the run complete only after all parts pass coverage and
   duration checks. Failures retain originals and identify incomplete outputs.

All times are seconds relative to the original audio's first decoded sample,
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

Expected minimal Python dependencies are FastAPI, Uvicorn, and `python-multipart`
for browser uploads. FFmpeg and ffprobe are separately installed Windows tools.
Use Python's standard library for paths, JSON, hashing, subprocesses, and worker
coordination. No template engine, settings package, audio library, or queue service
is required. Upload parsing now uses python-multipart; HTTPX2 is test-only.

## Assumptions and deferred choices

- This is a single-user local workflow with sequential processing.
- Loopback access is the initial runtime default; remote access is deferred.
- Step 2.2 uses AAC M4A for a compact processed upload copy. Proposed segmentation
  exports remain PCM WAV until that later phase decides its delivery format.
  Originals retain their uploaded formats and bytes.
- The exact audio/photo allowlists, upload limits, loudness targets, quiet settings,
  and timing tolerance will be explicit and validated during implementation.
- Existing setup plans describe broader phases; this architecture and the current
  requested scope govern v1. No later phase is implemented here.
