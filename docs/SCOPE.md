# Recora v1 scope

## Responsibilities

- Accept exactly one raw lecture audio file per lecture through a browser.
- Accept optional lecture photos, preserve them, and read image headers/EXIF.
- Store an explicit, user-confirmed recording start wall-clock time separately
  from untrusted media creation-time candidates and media-relative audio timing.
- Store a manual integer photo-clock correction and separate raw/adjusted capture
  timestamps without changing EXIF or originals.
- Compute image timestamps on the original master audio timeline using confirmed
  recording start, with explicit range/ambiguity status and chronological preview.
- Assign aligned images to current completed audio parts with explicit nominal
  primary ownership and per-part local timestamps, including overlap context.
- Generate versioned factual lecture and part-scoped JSON/Markdown manifests from
  current session metadata, including unassigned visual diagnostics.
- Assemble verified per-part directories for manual ChatGPT upload, containing
  that audio part, both manifests and byte-identical assigned visual copies.
- Export deterministic per-part ZIPs and a full current-lecture archive with
  accepted media and factual metadata, preserving every source and earlier run.
- Preserve the original audio bytes without modification or automatic deletion.
- Inspect audio duration, streams, codec, and other technical properties using
  ffprobe/FFmpeg.
- Optionally produce a conservatively normalized working copy in separate storage.
- Detect quiet regions solely to choose segmentation boundaries.
- Split audio into approximately 20–25 minute parts, preferring natural quiet
  boundaries near the configured target. Short lectures and final remainders may
  be shorter; use a documented fallback when no suitable quiet region exists.
- Preserve the complete master timeline, including silence, and add approximately
  five seconds of overlap between adjacent exports when the recording permits it.
- Export to a deterministic local folder layout with metadata mapping each part
  to the original recording.
- Provide a small mobile-first web UI using FastAPI and plain HTML/CSS/JavaScript,
  served by Uvicorn on Windows.
- Provide a compact processed-lecture results page with verified local part
  downloads, full archive, warnings and an expandable visual timeline.

## Explicitly out of scope

- Transcription engines, transcripts, AI analysis, and any AI model calls.
- ChatGPT/OpenAI API, Notion API, or other external service integrations.
- Image conversion, OCR, and automatic clock calibration.
- Databases, Docker, authentication, accounts, and multi-user operation.
- Cloud deployment, Cloudflare configuration, and remote access setup.
- React, Vue, Angular, Next.js, or another SPA framework.
- Silence removal, time compression, automatic original-file deletion, and
  aggressive denoise, EQ, or compression chains.
- Distributed workers, durable job queues, and automatic background retry systems.

## Invariants future code must never violate

1. Original uploads are immutable after acceptance. Never overwrite, normalize,
   rename in place, or delete them automatically, including on processing failure.
2. Every derived file belongs in a separate processed/generated location. A rerun
   must not overwrite originals or a previously completed export run.
3. Preserve all original audio time and content. Quiet detection is analysis only;
   it must never remove silence or concatenate separated regions of the master.
4. Use the original recording's media-relative timeline for audio intervals. Keep
   capture/start wall-clock metadata separate; editing it never shifts audio. A
   working copy must preserve time alignment; each exported part must record its
   source interval, actual duration, and overlap. Reject timeline-changing output.
5. Parts must cover the recording from time zero through its end without gaps.
   Overlap intentionally repeats audio and must never subtract coverage.
6. Invoke tools with subprocess argument arrays and `shell=False`. Never turn
   uploaded filenames or other user input into shell commands, executable paths,
   FFmpeg options, filter expressions, or input URLs.
7. Server-generated identifiers determine storage paths. Sanitize filenames and
   reject suspicious paths, traversal, absolute/UNC/drive paths, Windows reserved
   names, alternate data streams, and paths escaping the configured data root.
8. Validate uploads with explicit type and size limits and actual media probing;
   an extension or browser MIME type alone is insufficient. Do not allow uploaded
   playlists or containers to cause tools to fetch external resources.
9. Partial or failed exports must never be presented as completed. Record errors
   and preserve originals; success requires verifying generated outputs.
10. Store user media and workflow metadata only on the local filesystem. Do not
    add network services, model calls, or out-of-scope integrations to this v1.

## Current step

Implemented: the local FastAPI server, environment diagnostics, secure lecture
uploads, session metadata retrieval, a small mobile-first upload page, and the
Step 2.1 read-only ffprobe layer, Step 2.2 opt-in conservative normalization, and
Step 2.3 quiet detection and segmentation planning, and Step 2.4 verified part exports.
Upload-time checks cover filenames,
extensions, MIME headers, and size/count limits. Accepted audio is probed with
a timeout; success/failure and optional media properties are stored separately
from upload facts. Failed probes retain accepted originals. Normalization measures
EBU R128 loudness. Policy v2 skips usable inputs without re-encoding or attenuation;
only inputs below -30 LUFS with safe headroom receive a positive boost capped at
3 dB. A skipped download is the byte-identical original. Amplified AAC M4A copies
belong in new processed run directories. Hash, duration/start-time, format, and encoded peak
checks gate success. There is no silence removal, time stretching, EQ, denoise,
or compressor chain. Uploads do not normalize automatically. The UI offers an
optional normalization action and verified download. A separate planning action
analyzes that verified source, preserves all quiet time, saves generated JSON, and
previews contiguous segments and boundary reasons. Default target/window is
25 minutes / 20–27 minutes, with configurable -40 dBFS / 1-second quiet detection
and deterministic exact-target fallback. Short files remain one planned segment.
Export explicitly approves the current saved plan. Parts preserve full coverage,
extend nominal ends by up to five configurable seconds, and use compact AAC/M4A
with sample-based cuts. A full-length compatible AAC/M4A or MP3 source can be
copied unchanged. Probe/full-decode/size/duration/source-hash checks gate success
and downloads; failed or interrupted runs stay unavailable. The UI shows ranges,
local durations, sizes, and verified per-part downloads. Step 3.1 now reads JPEG,
PNG, and HEIC/HEIF metadata into a separate per-image collection and displays
capture times/sources/warnings. Original images are never re-encoded or modified.
Missing capture times require manual timing; unknown timezones stay unknown.
At Step 3.1, photo/package export, automatic clock calibration, ZIP exports, and
the broader pipeline remained deferred. Its setup-plan prompt authorizes this metadata-only
extension of the earlier scope.

Step 3.2 adds recording start-time confirmation/override in the lecture UI and
session JSON, with optional explicit date/UTC offset, candidate diagnostics, and
bounded edit history. Metadata candidates are never automatically effective.
Estimated is a reserved distinct state; no automatic estimate is computed.
An effective-time revision lets later visual alignment detect stale inputs;
this step does not align images or recalculate any audio processing.

Step 3.3 adds `visual_clock_offset_seconds` (default zero), manual correction UI,
and separate `image_clock_corrections`. The convention is adjusted photo time =
raw photo time + correction; a photo device 3 seconds behind needs +3. Each
offset change recomputes corrected wall times and increments an input revision
for future alignment invalidation. EXIF/raw metadata, original media, effective
audio start time, and all audio timelines/exports remain unchanged. No image is
assigned an audio timestamp or part in this step.

Step 3.4 adds global image timing: adjusted capture time minus user-confirmed
recording start. A separate visual_timeline retains raw/adjusted values, exact
global seconds, display time, statuses, and warnings. Valid images sort
chronologically while failed/out-of-range images remain visible without clamping.
The original probe duration defines the audio range. Aware times compare as
instants; two unknown-zone local times use an explicit same-clock-basis assumption;
mixed known/unknown zones are ambiguous. Missing original duration cannot yield
an aligned result. Timeline values recalculate from current inputs on edits/reads.
No part assignment or media modification is implemented.

Step 3.5 adds separate visual_part_mapping records. Primary ownership uses nominal
half-open intervals, with internal boundaries belonging to the next part and the
final endpoint belonging to the last part. All covering exported ranges receive
an inclusion record for overlap context, with local time = global time - exported
start. Global values remain unchanged. Unaligned images and unavailable/stale/
invalid exports stay explicitly unassigned. Only session metadata/UI changes;
no photo package, manifest, media copy, or export-run file is produced or edited
by Step 3.5.

Step 4.1 adds manifest generation through an explicit local API action. The
versioned contract is documented in [MANIFEST_SCHEMA.md](MANIFEST_SCHEMA.md).
Lecture and part-scoped JSON/Markdown reuse original/master duration, effective
start state, correction, approved plan/export ranges and established visual
mapping. Measured part duration remains separate from timeline span. Unassigned
visuals/warnings stay visible. JSON and Markdown share one factual object; no
AI-derived content or transcription instructions are introduced. The action refuses
stale/incomplete exports and stages complete manifest-only snapshots in generated
storage. Sessions and media remain unchanged. Step 4.2 adds deterministic package
assembly through a separate local API action: exported audio-part bytes, assigned
visual bytes and package-aware part manifests in an immutable generated run.
Copies use accepted hashes; no re-encoding or hardlinks. Exact file membership and
manifest references are checked before publication and reuse. Unassigned visuals
remain diagnostics without package references; no unrelated media is copied.
Step 4.3 adds an explicit archive action with exact package-content ZIPs and a
full-lecture allowlist: original media, current processed master/parts, manifests,
session and visual alignment metadata, current packages and a factual README.
Fixed member paths/order/timestamps/permissions and stored ZIP entries make
rebuilds reproducible. Fresh immutable runs preserve previous ZIPs; publication
requires complete-set and source/hash verification. No temporary files, caches,
repository files, secrets or unrelated lectures enter the ZIPs.
Step 4.4 adds the local results page and fixed-kind audio/manifest/ZIP/visual
downloads. Preparing downloads reuses the completed package/archive generators
and publishes a separate index without editing session or media. Stale timing
or export inputs require rebuilding; missing/changed files return controlled
errors. The compact page has large touch targets and expandable warnings,
timeline and visual files. There is no ChatGPT API, browser upload automation or
cloud upload.
