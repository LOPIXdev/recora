<div align="center">
  <img src="app/static/assets/recora-mark.svg" width="76" alt="RECORA logo" />

  <h1>RECORA</h1>

  <p><strong>Your lecture, kept together.</strong></p>
  <p>Local-first media preparation for transcription and AI-assisted analysis.</p>

  <p>
    <a href="https://projects.lopix.dev/live/recora-demo/"><img src="https://img.shields.io/badge/LIVE_DEMO-285B46?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Live Demo" /></a>
    <a href="https://projects.lopix.dev/recora"><img src="https://img.shields.io/badge/PROJECT_SHOWCASE-466F5C?style=for-the-badge&logo=readme&logoColor=white" alt="Project Showcase" /></a>
    <a href="https://github.com/LOPIXdev/recora-demo"><img src="https://img.shields.io/badge/DEMO_SOURCE-30363D?style=for-the-badge&logo=github&logoColor=white" alt="Demo Source" /></a>
    <a href="#quick-start"><img src="https://img.shields.io/badge/RUN_LOCALLY-30363D?style=for-the-badge&logo=gnubash&logoColor=white" alt="Run Locally" /></a>
  </p>
</div>

RECORA turns long audio recordings and optional photos into structured, transcription-ready packages. Built around the real workflow of a university student, it replaces the repetitive work of inspecting recordings, adjusting audio levels, splitting files, matching supporting visuals and organizing exports by hand.

Imagine leaving a lecture hall with an hour-long recording made with the lecturer's permission, plus a few photographs of the whiteboard. RECORA prepares manageable audio parts, preserves the recording timeline, associates photos using their capture metadata and brings the results together in downloadable packages for your preferred transcription or AI-assisted study workflow. The same approach is useful for permitted meeting recordings, seminars and workshops.

**Prepare the media once. Spend less time organizing it and more time working with the content.**

<p align="center">
  <img src="docs/assets/showcase/image%281%29.webp" width="850" alt="RECORA desktop interface with audio upload and optional lecture photos" />
</p>

**Python · FastAPI · FFmpeg · EXIF · HTML/CSS/JavaScript · Local filesystem**

## How it works

1. **Capture** — Record a lecture or meeting with permission. Add photos of relevant material if available.
2. **Import** — Enter the session name and date, then upload one recording and optional images through the desktop or mobile browser.
3. **Prepare** — Inspect the recording, apply conservative normalization when requested and useful, plan segment boundaries and export verified audio parts. Confirm the recording start time when aligning photos.
4. **Export** — Download the individual audio parts, associated visuals, Markdown/JSON manifests, part ZIPs or the complete lecture archive. Use these with a transcription tool or AI workflow of your choice.

Audio is the primary input; photos are entirely optional. RECORA prepares the source material rather than generating transcripts or summaries itself.

## What makes RECORA different?

| Capability | Design decision |
| --- | --- |
| Conditional normalization | Measures loudness and peak levels first. Already usable recordings remain unchanged; quiet recordings may receive a modest positive gain in a separate working copy. |
| Silence-aware segmentation | Targets 25-minute parts by default, looking for suitable quiet regions within a configurable 20–27 minute window. Uses a deterministic target cut when no suitable pause exists. |
| Context-preserving overlap | Adjacent parts share up to five seconds of audio, helping preserve speech around boundaries. The original timeline and pauses are retained. |
| Timestamp-aware visuals | Reads available EXIF capture times, compares them with the confirmed recording start and supports manual clock correction. Photos can be assigned to the corresponding audio parts. |
| Structured exports | Produces recording-wide and part-local timestamps, versioned manifests and verified ZIP packages. |
| Reliable local storage | Preserves original media, checks SHA-256 integrity, supports resumable uploads and exposes recovery actions for interrupted processing. |

### A recording, not a collection of disconnected clips

For example, a recording lasting 1 hour and 1 minute can be split into three overlapping parts when the planner uses its default target boundaries:

| Part | Recording-wide range |
| --- | --- |
| 01 | 00:00 – 25:05 |
| 02 | 25:00 – 50:05 |
| 03 | 50:00 – 61:00 |

Each part retains its position on the original timeline, so downstream transcription can use the recorded offsets to reconcile repeated context and combine the parts. Overlap helps reduce boundary-related context loss; it does not guarantee transcription accuracy or eliminate the need to reconcile duplicate words.

<p align="center">
  <img src="docs/assets/showcase/Screenshot_2026-09-29-22-12-59-121_com.android.chrome.jpg" width="245" alt="Mobile segment planning with explicit boundary fallback" />
  &nbsp;
  <img src="docs/assets/showcase/Screenshot_2026-09-29-22-16-40-464_com.android.chrome.jpg" width="245" alt="Mobile results showing three overlapping audio ranges" />
</p>
<p align="center"><sub>Mobile development captures: segment planning and the resulting audio-part ranges.</sub></p>

Photo alignment uses capture time, not image recognition. A photo taken later than the discussion may not represent what was being said at its timestamp. Missing or ambiguous metadata remains visible instead of being silently guessed.

## Export format

A typical part package contains:

```text
part_01.zip
├── audio.m4a
├── manifest.json
├── manifest.md
└── visuals/
    └── ...             # associated photos, when available
```

The manifests describe source intervals, local timestamps, overlap, visual ownership and relevant processing metadata. The full archive additionally preserves the accepted originals, current processed media and lecture-level records.

<p align="center">
  <img src="docs/assets/showcase/Screenshot_2026-09-29-22-17-21-228_com.rarlab.rar.jpg" width="320" alt="A part ZIP opened on Android, showing audio, manifests and the visuals directory" />
</p>

See the [manifest schema](docs/MANIFEST_SCHEMA.md) and [archive format](docs/ARCHIVE_FORMAT.md) for the exact contracts. A synthetic [JSON example](docs/examples/manifest.json) is also available.

## Architecture

```mermaid
flowchart LR
    A[Browser: audio + optional photos] --> B[Resumable upload]
    B --> C[Immutable originals]
    C --> D[Audio probe and level check]
    D --> E[Segment planning and export]
    C --> F[EXIF and clock alignment]
    E --> G[Timeline and manifests]
    F --> G
    G --> H[Part ZIPs and full archive]
```

- **Backend:** Python, FastAPI and Uvicorn; explicit processing stages and recovery state.
- **Media:** FFmpeg/ffprobe for audio analysis and export; Pillow and pillow-heif for image metadata.
- **Frontend:** Responsive HTML, CSS and vanilla JavaScript; no frontend build step.
- **Persistence:** Filesystem-backed sessions, atomic metadata updates and protected originals. No database or external AI API is required.

## Original application vs. live demo

| | Original RECORA (this repository) | [Public demo](https://projects.lopix.dev/live/recora-demo/) |
| --- | --- | --- |
| Purpose | Personal, local-first media preparation | Interactive portfolio showcase |
| Processing | On your own Windows host | On a separate hosted backend |
| Audio | Configurable upload limits | Up to 30 minutes / 48 MiB by default |
| Storage | Local originals and archives | Temporary, session-scoped media |
| Access | Loopback by default; private remote deployment optional | Public HTTPS with demo-specific safeguards |

The demo uses the RECORA engine with smaller resource limits, a synthetic sample and temporary sessions. Its separate [repository](https://github.com/LOPIXdev/recora-demo) includes the hosting configuration. Cold starts may delay the first visit. Use only media you have permission to share; keep confidential recordings in your own local installation.

## Quick start

Requires **Windows, Python 3.11+ and FFmpeg/ffprobe** available on PATH (or configured locally).

```powershell
git clone https://github.com/LOPIXdev/recora.git
cd recora
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\run_recora.bat
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000/). Local configuration can be set using `config.example.json` as a template for an ignored `config.local.json` file. For private remote access, use a trusted access-controlled proxy; do not expose the original unauthenticated application directly to the internet.

## Engineering & development

RECORA was developed incrementally: media ingestion and integrity → audio processing → visual alignment → manifests and packaging → mobile results → runtime and recovery → portfolio UX polish.

The final prototype review recorded **254 tests run, 0 failures or errors, and 9 environment-dependent skips** before the portfolio polish. Native-media checks require FFmpeg/ffprobe; see the [final review](docs/FINAL_REVIEW.md) for scope and pending manual checks.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

| Further reading | |
| --- | --- |
| [Architecture](docs/ARCHITECTURE.md) | System design and components |
| [Scope and invariants](docs/SCOPE.md) | Processing guarantees and boundaries |
| [Windows runtime](docs/RUNNING_WINDOWS.md) | Configuration and local operation |
| [Storage policy](docs/STORAGE_POLICY.md) | Protected originals, retention and cleanup |
| [Results workflow](docs/RESULTS_PAGE.md) | Mobile exports and downloads |

---

<div align="center">
  <strong>RECORA — a LOPIX project.</strong><br />
  <a href="https://projects.lopix.dev/live/recora-demo/">Live demo</a> · <a href="https://projects.lopix.dev/">Project portfolio</a>
</div>
