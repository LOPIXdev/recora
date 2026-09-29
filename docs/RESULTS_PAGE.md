# Local lecture results (Step 4.4)

Open `http://127.0.0.1:8000/lectures/<lecture_id>` using the accepted lecture's
32-character hexadecimal ID. The upload/setup page links to these results.
The normal Windows launcher remains bound to loopback.

Complete the existing processing, segmentation and part-export steps in lecture
setup first. **Prepare downloads** then calls the existing package and archive
generators. It does not process audio, move timestamps or change original media.
The page shows course/date, readiness, master duration, part/visual counts and
expandable warnings. Each compact part card offers its audio, Markdown manifest
and ZIP; assigned visual files are collapsed by default and overlap context is
labeled. The expandable Visual Timeline uses immutable master times.
The full archive action is at the bottom, with size and original-media note.
Separate original-media buttons are omitted from the primary part workflow.

## Routes and storage

| Route | Purpose |
| --- | --- |
| `GET /lectures/{lecture_id}` | Results HTML; validates lecture existence |
| `GET /api/lectures/{lecture_id}/results` | Read-only compact summary and download links |
| `POST /api/lectures/{lecture_id}/prepare-results` | Prepare packages/archives and publish a results index |
| `GET /api/lectures/{lecture_id}/results/{result_id}/parts/{index}/audio` | Exactly this package's audio |
| Same prefix ending in `manifest`, `manifest-json`, or `zip` | Part Markdown, JSON, or package ZIP |
| Same part prefix ending in `visuals/{visual_id}` | An assigned packaged visual; unchanged bytes |
| `GET /api/lectures/{lecture_id}/results/{result_id}/full-archive` | Full current-lecture ZIP |

Results indices live in `generated/results/<result_id>/results.json` and contain
validated package/archive IDs, current manifest fingerprint, file sizes and hashes.
They are staged and published separately from `session.json`. Rebuilds preserve
earlier files and create fresh archive/index runs. Reads generate nothing.
Downloads from an older index are rejected when current manifest inputs change.

URLs accept IDs, integer part indices and fixed file kinds; they never accept a
filesystem path or a filename selector. Paths are built inside the validated
lecture root using existing containment/link checks. Visual downloads require
membership in that specific part. Arbitrary query parameters do not select files.
The data root is not mounted. API/page data exposes no absolute storage paths;
metadata renders through `textContent`.

Readiness checks file existence and recorded size. Downloads additionally verify
SHA-256 before serving an attachment, with no-store and nosniff headers. Audio
names are `part_01_audio.m4a` (or `.mp3`), manifests `part_01_manifest.md`/`.json`,
part ZIPs `part_01.zip`, and full archives `RECORA_<date>_FULL_ARCHIVE.zip`.
Missing files return controlled 404 errors, stale/altered outputs 409, and storage
or invalid private-index metadata 503. Unavailable summary links are disabled.
Preparation shares the existing processing lock; concurrent work returns 409.
Native browser download links avoid loading entire ZIPs into JavaScript memory.

## Verification and physical iPhone check

Automated route tests cover audio, both manifests, part/full ZIPs and visuals;
attachment names/content types and byte ranges; invalid lecture IDs, traversal
and cross-lecture indices; missing files and equal-size tampering; stale metadata
and safe rebuilding; read-only GET and controlled storage/busy/incomplete states.
Run `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`.

The rendered page was checked in the local browser at 320px and 390px widths:
no horizontal overflow, touch actions at least 48px, and expandable timeline.
This browser smoke check does not establish physical iPhone Safari compatibility.

For the physical test, put the iPhone and PC on the same private LAN. Stop the
normal server and explicitly bind to the PC's LAN address for this test:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host <PC-LAN-IP> --port 8000
```

Open `http://<PC-LAN-IP>:8000/lectures/<lecture_id>` in iPhone Safari; loopback
on the phone refers to the phone. Use the PC's existing local-network access
configuration. Recora does not configure the firewall or remote hosting.

1. Confirm course/date, counts, readiness and compact warnings in portrait.
2. Prepare downloads if needed; confirm disabled controls while preparing.
3. Tap Audio, Manifest, Part ZIP and Full Archive. Confirm attachment names and
   downloaded files; open the manifest and check its global/local timestamps.
4. Expand Visual Timeline and a part's visual files, including overlap context.
5. Check portrait/landscape scrolling, wrapping and comfortable tap targets.

Return to the normal loopback launcher after the manual check. This phase adds
no AI facts, browser uploads, API integration, cloud upload or subsequent work.
