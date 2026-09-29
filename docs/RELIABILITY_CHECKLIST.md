# Recora v1 reliability checklist

This is a focused review of the existing one-audio, multi-photo workflow. It does
not add another upload, processing, or authentication system. **Automated** means
the repository test suite checks the stated behavior. **Real device** records
only the completed deployment test supplied for this review. **Manual** items
need the actual Windows host, Cloudflare configuration, network, or phone.

## Automated coverage

Run from the repository with `\.venv\Scripts\python.exe -m unittest discover -s tests -q`.
The media integration tests require native FFmpeg and ffprobe on `PATH`, or the
`RECORA_TEST_FFMPEG` and `RECORA_TEST_FFPROBE` environment variables where those
tests support them. A skip is not an integration pass.
On 2026-09-29, the full suite completed with **253 tests, 0 failures, 9 skipped**
on this host. FFmpeg and ffprobe were not exposed on this shell's `PATH`.

| Area | Cases and evidence | Scope of the check |
| --- | --- | --- |
| Upload acceptance | Audio only, one audio with multiple images, unsupported extensions/MIME, zero-byte files, duplicate audio, and missing fields: `test_uploads.py`. Twelve images and one-click finalization: `test_resumable_uploads.py`. | API/storage tests; no physical phone. |
| Filenames | Traversal and Windows reserved names, sanitized name collisions: `test_uploads.py`. Long audio name, Turkish characters, duplicate photo names and distinct original bytes through chunk upload: `test_resumable_uploads.py`. | Server path and persisted bytes. Browser picker behavior is manual. |
| Upload interruption | Bad ranges, sizes, hashes, disconnect/retry, restart truncation to durable offset, final hash, >100 MiB bounded chunks, duplicate request lock: `test_resumable_uploads.py`. Truncated multipart and incomplete lecture cleanup: `test_uploads.py`. | Simulated interruptions and local API requests. Browser progress and reconnection are manual. |
| Audio probe/normalize | Malformed media, missing/failing ffprobe, FFmpeg errors, quiet/loud/silent level decisions, timing mismatch, partial output, retained original: `test_audio.py`, `test_normalization.py`, `test_runtime.py`. | Unit/mock coverage runs everywhere; real FFmpeg fixtures run only when native tools are available. |
| Duration and segmentation | Short/one-part, 61-minute plan, near 90-minute no-silence plan, fallback target, several parts, final end coverage, no gap, overlap and zero overlap, boundary/end cases: `test_segmentation.py`, `test_exports.py`. | The near 90-minute case checks plan/range arithmetic; it is not a real 90-minute transcode. |
| Images and alignment | HEIC/HEIF and JPEG metadata, missing/malformed EXIF, clock offset, before/after audio, boundary and overlap ownership: `test_images.py`, `test_clock_offset.py`, `test_visual_timeline.py`, `test_visual_parts.py`. | Metadata and mapping tests, including out-of-range photos. |
| Processing/filesystem | Transient restart, failed normalization/export retry, duplicate processing request, atomic session replace: `test_runtime.py`. Corrupt/partial generated output: `test_exports.py`, `test_manifests.py`. Old/recent/active temp, protected originals and full archives, unsafe links: `test_storage_cleanup.py`. Archive rebuild and source preservation: `test_archives.py`. | App restart is simulated with new `TestClient` lifespan; Windows reboot remains manual. |
| Downloads/security | Arbitrary IDs, traversal and cross-lecture downloads, changed-file hashes: `test_results.py`. Archive member allowlist/traversal and deterministic rebuild: `test_archives.py`. Safe upload leaf names: `test_uploads.py`. Log redaction: `test_runtime.py`. | Cloudflare Access admission cannot be proved by app tests. A tracked-path scan found no checked-in `data/`, `logs/`, local config, or credential-path files at this review; that is not a credential audit of the host. |

## Real-device evidence already completed

The reported completed check used **Android Chrome on mobile data** through the
public hostname and authenticated Cloudflare Access. It uploaded a real roughly
45 MB, roughly one-hour lecture with one audio file and multiple photos, then
processed, segmented/exported, and downloaded ZIP output. Out-of-range photo
timestamps remained unassigned. This demonstrates that path for that file size
and device; it does not establish iPhone Safari, >100 MB mobile transport,
anonymous denial, reboot, or tunnel outage recovery.

## Remaining manual checks

### Critical before real lecture use

- **Anonymous denial at the public hostname:** with a fresh cookie-free client,
  request `/`, `/health`, `/api/system/status`, an upload API, and a known valid
  results/download URL. Each must be stopped by Cloudflare Access before Recora
  responds. Confirm the tunnel route's **Protect with Access** setting, exact
  approved identity, and no unprotected alias or more-specific path. Follow
  [CLOUDFLARE_ACCESS.md](CLOUDFLARE_ACCESS.md). The authenticated Android run
  does not prove this negative check.

### Useful but non-blocking for the already working path

- **Windows restart:** reboot and sign in, then check the scheduled Recora task,
  one loopback listener, `/health`, `/ready`, an existing lecture and download.
  Follow [WINDOWS_AUTOSTART.md](WINDOWS_AUTOSTART.md). An app-lifespan restart is
  automated; a real reboot has not been recorded for this review.
- **Tunnel restart and temporary PC network loss:** verify service recovery,
  tunnel Healthy state, authenticated public health, and an existing download
  after each event. Follow [CLOUDFLARED_AUTOSTART.md](CLOUDFLARED_AUTOSTART.md).
- **iPhone Safari on cellular:** select one audio plus several photos once,
  observe preparing/uploading/upload-complete/processing/failure states,
  interrupt a chunk and resume the same selection, then download an audio part
  and full ZIP. Test a long/Turkish filename in the picker. Server-side duplicate
  request and retry behavior is automated; the Safari UI is not.
- **Larger real recording:** upload a representative >100 MB file on cellular
  when available, then verify final file size/hash privately and playable parts.
  The automated >100 MiB transfer is local and uses synthetic bytes.
- **Real media variants:** when native FFmpeg/ffprobe are available to the test
  process, run the suite without media skips. A real near 90-minute recording,
  very quiet/loud recording, and a no-silence section are useful playback and
  timing checks beyond deterministic unit fixtures.

## Known limits of this review

- Recora enforces configured byte/count limits (`config.example.json` and
  `app/config.py`); Cloudflare plan/edge request limits and mobile network
  behavior remain deployment-specific. Chunk requests default to 8 MiB.
- A resumed browser selection is matched by name, size, type and the first
  saved chunk hash. The server hashes each received chunk and the accepted
  original, but this does not prove a reselected file's later bytes are identical
  to the earlier local file. Verify the final original if that matters.
- The Windows/tunnel setup guides include historical inspection snapshots.
  The deployment evidence above is newer; verify current service and Access
  settings on the actual host rather than treating an old snapshot as live state.
