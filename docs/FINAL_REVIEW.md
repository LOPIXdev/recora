# Recora Prototype Final Review

## Current prototype status

The deterministic local workflow is complete for the prototype: one audio file
and optional photos enter through resumable mobile upload, then Recora probes and
optionally normalizes audio, plans and exports covering parts, maps visual times,
builds factual manifests and ChatGPT upload packages, and prepares part ZIPs,
the full archive, and verified mobile downloads. Originals and session metadata
remain under the stable local data root. The normal Windows runner is
localhost-bound, single-worker, guarded against a second instance, and paired
with the separately managed Cloudflare Tunnel and Access route.

Step 6.4 already covered upload rejection/retry, audio failures, segment and
visual boundaries, interrupted processing, temp cleanup, archive rebuild, and
path-safe downloads. The reported Android Chrome cellular test through the
authenticated public route completed a real roughly 45 MB, roughly one-hour
lecture with multiple photos, multiple exported parts, and remote ZIP download;
out-of-range photos remained unassigned.

Final automated verification: **254 tests run, 0 failures, 0 errors, 9 skips**.
One skip requires `ffprobe` on `PATH`; eight require native FFmpeg and ffprobe on
`PATH` or the supported test environment variables. These media integration
fixtures were not exercised by this shell. `pip check` found no broken installed
requirements. A tracked-file scan found no runtime data, local config, or
credential-like files; a tracked-content signature scan found no private-key or
token signatures. Existing log-redaction tests passed.

## Material issues found

| Severity | Evidence | Fix | Regression test |
| --- | --- | --- | --- |
| Moderate: accepted long photo names could prevent Windows package/archive preparation | A 100-character safe stored image name reproduced `FileNotFoundError` while writing its generated visual copy. Under the default data root, its calculated final package path was about 290 characters. The original remained intact. | Generated visual filenames exceeding 50 UTF-16 code units now use a short deterministic hash alias. Full original and stored names remain in the manifest; existing shorter package names and API fields are unchanged. | `test_packages.py::test_long_photo_name_uses_short_package_alias_and_preserves_original` passes. Focused package, archive, and results suites pass. |

No other material runtime or data-integrity defect was reproduced. Original-file
deletion/overwrite, session atomic replacement, upload finalization, source-end
coverage, overlap and visual ownership, archive protection, path validation,
subprocess safety, and crash/retry behavior retain the Step 6.4 coverage.

## Known limitations

### Acceptable prototype limitations

- Processing retry is explicit after interruption; there is no background queue.
  Existing originals and completed outputs remain available.
- Very deep custom Windows data roots can still exceed platform path limits.
  Keep the configured data root short; the long-photo correction covers the
  normal checkout layout and ordinary temporary test roots.
- A resumed browser selection checks name, size, type, and the first saved chunk.
  The server verifies each received chunk and records the accepted original's
  hash, but cannot prove the later bytes of a reselected local file match the
  earlier selection.
- Local media is retained, not backed up by Recora. Preserve the data root with
  the user's normal backup practice.

### Manual verification still pending

- A real Windows reboot and sign-in acceptance check for the Recora scheduled
  task, cloudflared service, existing lecture, and download has not been recorded.
- A full university-day field acceptance has not been recorded. The completed
  Android cellular lecture is strong evidence for the current upload path.
- iPhone Safari is optional for this Android-first prototype. A >100 MB cellular
  upload is optional for the expected roughly 45–70 MB lecture profile; local
  automated chunking coverage exceeds 100 MiB.
- The native FFmpeg/ffprobe media fixtures should be run on a test shell with
  those executables accessible. Tunnel outage recovery and anonymous Access
  denial are deployment checks, not freeze blockers under the current scope.

### Deferred Phase 7/8 work

- ChatGPT transcription/analysis workflow, Notion workflow, and PACE integration
  are intentionally deferred. No corresponding protocol or API integration is
  part of this freeze.

## Freeze recommendation

READY FOR PROTOTYPE FREEZE WITH NON-BLOCKING FLAGS
