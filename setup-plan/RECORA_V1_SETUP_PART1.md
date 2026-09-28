# RECORA v1 — Kurulum ve Geliştirme Planı
## PART 1 / 4 — Faz 0–2
### Kapsam: Proje iskeleti → Local web arayüzü → Ses analiz/işleme → Akıllı segmentleme

**Proje adı:** Recora  
**Sürüm hedefi:** v1  
**Bu dosyanın kapsamı:** Faz 0, Faz 1 ve Faz 2  
**Sonraki dosya:** `RECORA_V1_SETUP_PART2.md`

---

# 0. Bu bölümün hedefi

Bu bölüm tamamlandığında Recora:

- Windows PC üzerinde local olarak çalışacak.
- Tarayıcıdan açılabilecek.
- Mobil uyumlu basit bir arayüzü olacak.
- Kullanıcı ders adı, tarih, ses dosyası ve opsiyonel görseller seçebilecek.
- Ses dosyasını güvenli biçimde kabul edecek.
- Orijinal dosyayı değiştirmeden saklayacak.
- FFmpeg / ffprobe ile teknik analiz yapacak.
- Gerekiyorsa kontrollü normalization uygulayacak.
- Sessizliği **silmeden**, yaklaşık 20–25 dakikalık doğal bölünme noktalarını bulacak.
- Yaklaşık 5 saniyelik overlap ile ChatGPT’ye uygun ses parçaları oluşturacak.
- İşlem sırasında ana zaman çizelgesini koruyacak.

> **Önemli kapsam kararı:** Bu bölümde Cloudflare, Notion, ChatGPT otomasyonu, EXIF-fotoğraf eşleme, kullanıcı hesabı, veritabanı, Docker ve AI API yoktur.

---

# 1. Recora v1 temel ilkeleri

## 1.1 Teknoloji yığını

- Python 3.11+ veya mevcut stabil Python 3.x
- FastAPI
- Uvicorn
- Basit HTML/CSS/JavaScript
- FFmpeg
- ffprobe
- Local filesystem
- Windows

## 1.2 Bilerek kullanılmayacaklar

İlk sürümde:

- React / Next.js yok
- Electron yok
- Docker yok
- SQL/veritabanı yok
- Kullanıcı sistemi yok
- ChatGPT API yok
- Notion API yok
- Otomatik transkripsiyon yok
- AI model çağrısı yok
- Ağır DSP zinciri yok
- Noise reduction varsayılan değil
- Sessizlik silme yok

## 1.3 Ana güvenlik prensipleri

1. `original` dosya hiçbir zaman değiştirilmez.
2. İşlenmiş ses her zaman yeni dosyaya yazılır.
3. Recora zaman çizelgesinden süre çıkarmaz.
4. Sessiz bölümler yalnızca segment noktası bulmak için kullanılır.
5. Audio işlemleri başarısız olursa original korunur.
6. Her işlem ayrı bir lecture/session klasöründe yapılır.
7. Dosya isimleri güvenli biçimde normalize edilir.
8. Path traversal kabul edilmez.
9. Kullanıcı dosya adı shell komutuna dönüştürülmez.
10. FFmpeg subprocess çağrıları güvenli argüman listeleriyle yapılır.

---

# FAZ 0 — Kapsamı kilitleme ve proje iskeleti

## Adım 0.1 — Recora teknik sözleşmesini oluştur

### Amaç

Codex’in projeyi gereksiz yere büyütmesini önlemek ve sonraki bütün adımların aynı mimariyi takip etmesini sağlamak.

### Neden bu adım var?

Recora basit bir kişisel ders işleme aracı olarak kalmalıdır. İlk promptta kapsam net çizilmezse gereksiz framework, veritabanı, auth sistemi, Docker veya AI entegrasyonu eklenebilir.

### Ön koşullar

- Windows PC
- Proje için ayıracağın klasör
- Git kullanmak tercih edilir ancak zorunlu değildir

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Codex Promptu

```text
We are starting a new local-first Windows project named "Recora".

Recora v1 is a small personal lecture-processing web application.

The purpose of Recora v1 is NOT transcription and NOT AI analysis.

Its only responsibilities in v1 are:

1. Accept one raw lecture audio file from a browser.
2. Accept optional lecture photos, but photo processing will be implemented in a later phase.
3. Preserve the original uploaded audio without modifying it.
4. Analyze audio using ffprobe/FFmpeg.
5. Optionally create a safely normalized working copy.
6. Detect suitable quiet regions only for finding segmentation boundaries.
7. Split the processed audio into approximately 20–25 minute parts.
8. Prefer natural quiet boundaries near the target duration instead of cutting blindly.
9. Keep the master/original timeline intact. Never remove silence from the audio.
10. Add approximately 5 seconds of overlap between adjacent exported parts when possible.
11. Export files into a deterministic local folder structure.
12. Expose the workflow through a very small mobile-first FastAPI web UI.

Technical constraints:

- Target OS: Windows.
- Backend: Python + FastAPI.
- Server: Uvicorn.
- Frontend: plain HTML/CSS/JavaScript only.
- Audio tools: FFmpeg + ffprobe.
- Storage: local filesystem only.
- No database.
- No Docker in v1.
- No React, Vue, Angular, Next.js, or SPA framework.
- No authentication yet.
- No cloud deployment yet.
- No Cloudflare configuration yet.
- No ChatGPT/OpenAI API.
- No Notion API.
- No transcription engine.
- No AI model calls.
- No automatic deletion of original files.
- No aggressive denoise, EQ, or compression chain.

Core design principles:

- Original uploads are immutable.
- All derived files go into separate generated/processed folders.
- Never delete silence from the master timeline.
- Audio duration/timestamps must remain traceable to the original recording.
- Use safe subprocess argument arrays; do not build shell command strings from filenames.
- Sanitize filenames and paths.
- Reject unsupported or suspicious file paths.
- Keep modules small and easy to inspect.
- Prefer explicit configuration over hidden magic.
- Avoid premature abstraction.

For now, do NOT implement the whole application.

Your task in this step:

1. Create or propose the minimal project architecture.
2. Create a concise architecture document at docs/ARCHITECTURE.md.
3. Create docs/SCOPE.md containing:
   - v1 responsibilities
   - explicitly out-of-scope features
   - invariants that future code must never violate
4. Create a minimal README.md describing the project purpose.
5. Propose the directory structure.
6. Do not add unnecessary dependencies.
7. If a repository already exists, inspect it first and preserve working behavior.

Before changing files:
- inspect the current repository
- summarize what is already present
- state the exact files you intend to add/change

After changes:
- list created/modified files
- explain important architectural decisions
- report any assumptions
- do not proceed to later phases
```

### Codex’in üretmesi gerekenler

En az:

```text
Recora/
├── README.md
├── docs/
│   ├── ARCHITECTURE.md
│   └── SCOPE.md
└── ...
```

### Bu adım sonunda manuel yapacakların

1. `docs/SCOPE.md` dosyasını aç.
2. Şunların açıkça bulunduğunu doğrula:
   - original immutable
   - silence deletion yok
   - database yok
   - AI/transcription yok
   - Cloudflare yok
   - Notion yok
3. Codex’in gereksiz teknoloji eklemediğini kontrol et.
4. Proje klasörünün kalıcı yerini belirle.

Öneri:

```text
C:\Recora
```

veya

```text
D:\Projects\Recora
```

### Test prosedürü

Kod testi gerekmez. Dokümantasyon kontrolü yapılır.

### Başarı kriterleri

- [ ] `README.md` mevcut.
- [ ] `docs/ARCHITECTURE.md` mevcut.
- [ ] `docs/SCOPE.md` mevcut.
- [ ] Recora v1 kapsamı net.
- [ ] Database yok.
- [ ] AI entegrasyonu yok.
- [ ] Cloudflare henüz yok.
- [ ] Orijinal sesin değiştirilmeyeceği açıkça yazıyor.
- [ ] Master timeline’ın korunacağı açıkça yazıyor.

### Sorun çıkarsa

```text
Re-read docs/SCOPE.md and reduce the project back to the explicitly defined Recora v1 scope.

Remove any premature database, Docker, frontend framework, authentication, AI, transcription, Notion, or cloud architecture that was introduced.

Do not implement new functionality. Only simplify the architecture so it matches the agreed local-first v1 scope.
```

### Sonraki adıma geçiş koşulu

Kapsam dosyaları doğru ve sade olmalı.

---

## Adım 0.2 — Windows geliştirme ortamı ve minimal scaffold

### Amaç

Recora’nın çalışacağı minimal Python/FastAPI iskeletini oluşturmak ve FFmpeg bağımlılığını doğrulamak.

### Neden bu adım var?

Sonraki audio işlemleri FFmpeg’e bağımlıdır. Çevre problemi ile uygulama problemini birbirine karıştırmamak için önce ortam doğrulanmalıdır.

### Ön koşullar

- Adım 0.1 tamamlanmış olmalı.
- Python bilgisayarda kurulu olmalı veya kurulabilir durumda olmalı.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** Medium

### Codex Promptu

```text
Continue the existing Recora repository.

First inspect:
- README.md
- docs/SCOPE.md
- docs/ARCHITECTURE.md
- current repository files

Do not change the agreed architecture.

Goal of this step:
Create the smallest runnable FastAPI application and environment diagnostics for Windows.

Requirements:

1. Create a Python virtual-environment-friendly project.
2. Add only the dependencies currently needed.
3. Add a minimal FastAPI application.
4. Add GET /health returning a small JSON payload such as:
   {
     "status": "ok",
     "app": "recora"
   }
5. Add an environment diagnostics module that checks:
   - Python version
   - FFmpeg availability
   - ffprobe availability
   - FFmpeg version when available
   - writable Recora data directory
6. Add GET /api/system/status exposing safe diagnostic results.
7. Do not expose sensitive environment variables or unnecessary private system information.
8. Add a configurable data root.
9. Default data root may be ./data for development.
10. Create required folders automatically:
    data/
      inbox/
      lectures/
      temp/
11. Add .gitignore entries for:
    - virtual environment
    - Python cache
    - data uploads/generated media
    - local environment files
12. Add .env.example only if configuration is actually needed.
13. Add a simple Windows launcher script such as run_recora.bat.
14. Do NOT install or modify system FFmpeg automatically.
15. If FFmpeg is missing, show a clear diagnostic message instead.
16. Do not implement audio upload or processing yet.

Prefer a structure similar to:

app/
  main.py
  config.py
  services/
  routes/
  utils/

but keep it minimal and adapt if the current repository already has a good structure.

Security:
- do not use shell=True
- do not execute user-controlled strings
- keep paths under the configured Recora data root

Testing:
- add minimal automated tests for /health and /api/system/status if practical
- tests must not require an audio file

Before edits:
1. inspect the repository
2. list planned file changes

After edits:
1. run the available tests
2. start/import-check the FastAPI app if possible
3. report exact commands for the user to run on Windows
4. report whether FFmpeg must be manually installed
5. stop after this step
```

### Codex’in üretmesi gerekenler

Yaklaşık:

```text
Recora/
├── app/
├── data/
├── tests/
├── requirements.txt
├── run_recora.bat
├── .gitignore
└── README.md
```

### Bu adım sonunda manuel yapacakların

Örnek kurulum:

```powershell
cd C:\Recora
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Recora’yı Codex’in verdiği komutla veya:

```powershell
.\run_recora.bat
```

ile başlat.

Tarayıcıdan:

```text
http://127.0.0.1:8000/health
http://127.0.0.1:8000/api/system/status
```

kontrol et.

FFmpeg ve ffprobe `available` olmalı.

### Test prosedürü

- Server başlasın.
- `/health` HTTP 200 dönsün.
- `/api/system/status` hata vermesin.
- `data/` yazılabilir olsun.
- FFmpeg ve ffprobe bulunabilsin.

### Başarı kriterleri

- [ ] FastAPI server çalışıyor.
- [ ] `/health` çalışıyor.
- [ ] Sistem durum endpoint’i çalışıyor.
- [ ] FFmpeg bulunuyor.
- [ ] ffprobe bulunuyor.
- [ ] Data root yazılabilir.
- [ ] Server restart sonrası tekrar açılabiliyor.

### Sorun çıkarsa

```text
Recora cannot detect FFmpeg on this Windows machine.

Do not rewrite the application architecture.

Inspect how the current diagnostics locate ffmpeg and ffprobe. Improve the diagnostics so they clearly report:
- whether each executable is found on PATH
- the resolved executable path when found
- a concise Windows-specific remediation message when missing

Do not auto-install FFmpeg.
```

### Sonraki adıma geçiş koşulu

Local FastAPI server ve FFmpeg/ffprobe doğrulaması stabil çalışmalı.

---

# FAZ 1 — Local web uygulaması

## Adım 1.1 — Lecture upload backend

### Amaç

Tek ders oturumu için ders adı, tarih, bir ses dosyası ve opsiyonel çoklu görsel kabul eden güvenli upload backend’i oluşturmak.

### Ön koşullar

- Faz 0 tamamlanmış.
- Server çalışıyor.
- Data root hazır.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** Medium

### Codex Promptu

```text
Continue the current Recora repository.

Read:
- docs/SCOPE.md
- docs/ARCHITECTURE.md
- existing upload/data-root code
- existing tests

Goal:
Implement a secure lecture-session upload backend.

A lecture upload contains:

Required:
- course_name
- lecture_date
- exactly one audio file

Optional:
- zero or more image files

Do not process audio yet.
Do not process EXIF yet.
Do not create ZIP exports yet.

Create a unique lecture/job identifier for each accepted upload.

Required storage layout for this phase:

data/
  lectures/
    <lecture_id>/
      session.json
      original/
        audio/
          <original audio filename>
        images/
          <uploaded images>

session.json should contain safe structured metadata such as:
- schema_version
- lecture_id
- course_name
- lecture_date
- created_at
- original_audio_filename
- uploaded_image_filenames
- processing_status
- errors as a list

Upload requirements:

1. Support:
   - .m4a
   - .mp3
   - .wav
   - optionally .aac if straightforward
2. Support images:
   - .jpg / .jpeg
   - .png
   - .heic / .heif as stored originals
3. Validate extension and, when practical, MIME type.
4. Never trust the client filename as a filesystem path.
5. Sanitize filenames.
6. Prevent path traversal.
7. Reject empty audio files.
8. Do not overwrite an existing lecture directory.
9. If upload fails halfway, fail/clean only the incomplete new job safely.
10. Preserve original bytes exactly.
11. Do not re-encode anything in this step.
12. Keep upload limits configurable.
13. Return lecture_id and uploaded-file summary.

Suggested endpoint:
POST /api/lectures

Also add:
GET /api/lectures/<lecture_id>

Do not add:
- database
- authentication
- cloud storage

Testing:
- valid audio-only upload
- audio + multiple images
- missing audio
- unsupported audio extension
- path traversal style filename
- duplicate/sanitized filenames
- malformed date
- lecture metadata retrieval

Before editing:
- inspect repository
- list exact changes

After editing:
- run tests
- report endpoint usage
- report one example file layout
- stop before frontend/audio processing
```

### Bu adım sonunda manuel yapacakların

Küçük bir gerçek M4A ile upload testi yap.

Kontrol et:

```text
data/lectures/<id>/original/audio/
data/lectures/<id>/original/images/
session.json
```

Original dosyanın boyutu kaynakla aynı olmalı.

### Başarı kriterleri

- [ ] Tek audio zorunlu.
- [ ] Görseller opsiyonel.
- [ ] M4A kabul ediliyor.
- [ ] HEIC ham dosya olarak saklanabiliyor.
- [ ] Orijinal byte’lar değişmiyor.
- [ ] `lecture_id` üretiliyor.
- [ ] Path traversal engelleniyor.

### Sorun çıkarsa

```text
Debug only the lecture upload/session-storage layer.

Do not add new features.

Reproduce the failing upload case with an automated test first, then implement the smallest fix.

Preserve:
- immutable original files
- local filesystem architecture
- no database
- no audio processing
- no frontend changes unless absolutely required for the bug

After the fix, run the complete current test suite.
```

### Sonraki adıma geçiş koşulu

Gerçek bir M4A dosyası güvenli biçimde session klasörüne yüklenebilmeli.

---

## Adım 1.2 — Mobile-first local web arayüzü

### Amaç

iPhone ve PC tarayıcısından birkaç dokunuşla lecture oluşturabilmek.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** Medium

### Codex Promptu

```text
Continue the Recora repository.

Read the current scope and backend API before editing.

Goal:
Create a very small mobile-first local web UI for creating a lecture upload.

Primary target:
- iPhone Safari
Secondary target:
- desktop browser

Main page:

Header:
RECORA

Fields:

1. Course
   - simple text input
2. Lecture date
   - HTML date input
   - default to today's local date in browser
3. Audio
   - exactly one audio picker
   - show filename and file size
4. Photos
   - optional multiple-image picker
   - show count
   - no heavy previews
5. Main action:
   PROCESS LECTURE

For this phase, the button only uploads and creates the lecture session.

UX:
- mobile-first
- large tap targets
- readable on iPhone
- no framework
- plain HTML/CSS/JS
- no frontend build step
- no unnecessary dashboard/settings

Upload feedback:
- selected audio
- photo count
- upload in progress
- success
- lecture_id
- concise error

Prevent double submission while upload is active.

After success show:
- course
- date
- lecture id
- original audio filename
- image count
- link/button to lecture status

Do not implement:
- audio processing controls
- Cloudflare
- auth
- Notion
- AI/transcription

Use existing FastAPI to serve page/static assets.

Security:
- never inject filenames as raw HTML
- escape metadata safely

Before edits:
- inspect routes/templates/static structure
- list planned changes

After edits:
- run tests
- report local URL
- explain desktop/iPhone test
- stop after this step
```

### Bu adım sonunda manuel yapacakların

PC:

```text
http://127.0.0.1:8000
```

iPhone local ağ testi için PC local IP’sini kullan:

```text
http://192.168.x.x:8000
```

Aynı Wi‑Fi üzerinde:

- Course gir
- tarih seç
- küçük M4A seç
- 2–3 fotoğraf seç
- upload et

### Başarı kriterleri

- [ ] PC’den çalışıyor.
- [ ] iPhone’dan LAN üzerinde çalışıyor.
- [ ] Mobil arayüz rahat.
- [ ] Audio seçilebiliyor.
- [ ] Çoklu image seçilebiliyor.
- [ ] Upload sonucu lecture ID gösteriyor.
- [ ] Frontend framework yok.

### Sorun çıkarsa

```text
Improve only the existing Recora mobile upload UI.

Do not redesign the product and do not add a frontend framework.

Target iPhone Safari first.

Fix the specific issue I report while preserving:
- current backend API
- plain HTML/CSS/JS
- simple one-page workflow
- large touch targets
- minimal UI

Run existing tests after the change.
```

### Sonraki adıma geçiş koşulu

iPhone’dan gerçek bir audio dosyası local Recora’ya yüklenebilmeli.

---


# FAZ 2 — Ses motoru

## Adım 2.1 — ffprobe teknik analiz servisi

### Amaç

Yüklenen ses dosyasının işlem öncesi teknik özelliklerini güvenilir biçimde çıkarmak.

### Neden bu adım var?

Segmentation ve normalization başlamadan önce gerçek süre, codec ve audio stream özellikleri bilinmelidir. Ayrıca sonraki hataları teşhis etmek için session metadata’da kaynak teknik bilgiler tutulmalıdır.

### Ön koşullar

- Faz 1 tamamlanmış.
- FFmpeg/ffprobe kullanılabilir.
- Gerçek upload session’ları oluşabiliyor.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** Medium

### Codex Promptu

```text
Continue the Recora repository.

Implement the audio-probe layer only.

Do not normalize or segment audio yet.

Goal:
For each uploaded lecture audio file, use ffprobe to extract safe technical metadata and store it in the lecture session metadata.

Required fields where available:

- container/format
- duration_seconds
- duration_human
- size_bytes
- detected audio codec
- sample_rate
- channels
- channel_layout if available
- bitrate if available
- stream count
- relevant creation_time metadata if present
- ffprobe success/failure
- probe timestamp
- original filename

Important:
creation_time metadata is optional and must never be treated as guaranteed correct.

Implementation requirements:

1. Use ffprobe through subprocess with an argument list.
2. shell=False.
3. Request machine-readable JSON output from ffprobe.
4. Parse defensively.
5. Add timeouts.
6. Capture stderr for diagnostics without dumping sensitive paths unnecessarily to the UI.
7. Never modify the input file.
8. Do not trust metadata duration without sanity checks when possible.
9. Keep a distinction between:
   - filesystem/session metadata
   - media metadata read from the audio file
10. Store results in session.json or the repository's current structured session metadata mechanism.
11. If probe fails:
    - retain the lecture session
    - mark probe status as failed
    - provide a concise error
    - do not delete the original

API/UI:
- expose probe results in lecture status
- keep the display concise

Avoid creating a generic background-job framework unless clearly necessary.

Testing:
- add tests around ffprobe result parsing
- test missing ffprobe behavior
- test invalid media behavior
- test that original file remains unchanged
- if practical, add one tiny generated audio fixture

Before changes:
- inspect current processing/session architecture
- list planned edits

After changes:
- run tests
- demonstrate one probe result
- report any FFmpeg assumptions
- stop before normalization/segmentation
```

### Codex’in üretmesi gerekenler

Örnek metadata:

```json
{
  "duration_seconds": 3664.2,
  "audio_codec": "aac",
  "sample_rate": 48000,
  "channels": 2,
  "size_bytes": 47185920
}
```

### Bu adım sonunda manuel yapacakların

Bugünkü gerçek uzun kaydı yükle.

Telefonun gösterdiği süre ile Recora’nın bulduğu süreyi karşılaştır.

Örnek:

```text
Telefon:
01:01:04

Recora:
01:01:04.xx
```

birbirine çok yakın olmalı.

Ayrıca codec, sample rate ve channel bilgisini kontrol et.

### Test prosedürü

En az:

- gerçek M4A
- küçük MP3
- geçersiz media dosyası

### Başarı kriterleri

- [ ] Süre doğru.
- [ ] Codec bulunuyor.
- [ ] Sample rate bulunuyor.
- [ ] Channels bulunuyor.
- [ ] Orijinal değişmiyor.
- [ ] ffprobe hatası session’ı yok etmiyor.
- [ ] Metadata lecture status’tan görülebiliyor.

### Sorun çıkarsa

```text
Debug only Recora's ffprobe/audio-metadata layer.

Use the provided failing media sample and current logs.

Do not implement normalization or segmentation.

First reproduce the failure.
Then make the smallest robust parsing/execution fix.

Preserve the original upload byte-for-byte.

Run the full current test suite afterwards.
```

### Sonraki adıma geçiş koşulu

Bugünkü uzun gerçek kayıt doğru süre ve teknik bilgilerle analiz edilebilmeli.

---

## Adım 2.2 — Güvenli loudness / normalization işleme

### Amaç

Düşük seviyeli ders kayıtlarını transkript açısından daha rahat işlenebilir hale getirirken sesi bozmamak.

### Neden bu adım var?

Ders kayıtlarında hoca zaman zaman uzakta kalabilir. Recora bir mastering aracı değildir. Amaç konuşmayı daha rahat işlenebilir seviyeye taşımak ve bunu minimum müdahaleyle yapmak.

### Ön koşullar

- Audio probing stabil.
- ffmpeg kullanılabilir.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

Bu adım ses kalitesini etkilediği için High önerilir.

### Tasarım kararı

İlk sürümde:

- ağır denoise yok
- EQ yok
- aggressive compressor yok
- silence truncation yok
- time-stretch yok

Normalization kontrollü, tekrar üretilebilir ve muhafazakâr olmalıdır.

### Codex Promptu

```text
Continue the Recora repository.

Read docs/SCOPE.md and the current audio-probe implementation first.

Goal:
Implement Recora's conservative processed-audio generation.

This is NOT an audio restoration/mastering feature.

Primary goals:
- preserve intelligibility
- raise/standardize low recording level conservatively
- avoid clipping
- preserve timing exactly
- preserve silence duration exactly
- create a new derived file
- never modify the original

Hard constraints:

1. Original audio remains immutable.
2. Do not remove silence.
3. Do not time-stretch.
4. Do not change playback speed.
5. Do not apply aggressive noise reduction.
6. Do not add EQ by default.
7. Do not add an aggressive compressor chain.
8. Do not introduce multi-stage processing unless technically justified.
9. Timeline duration before and after processing should match within normal container/codec tolerance.
10. If processing fails, original remains usable.

Implement a conservative normalization strategy using FFmpeg.

Prefer a standards-based/reproducible FFmpeg method such as loudnorm when appropriate, but choose settings conservatively for spoken university lectures.

Do not blindly maximize loudness.

Store processing metadata including:
- processing method
- FFmpeg parameters in a structured/safe representation
- input duration
- output duration
- success/failure
- output filename
- output size
- creation timestamp

Output layout concept:

data/lectures/<lecture_id>/
  original/
    audio/...
  processed/
    normalized.<appropriate-extension>

Choose an output format/container that:
- preserves good speech quality
- is compatible with downstream ChatGPT upload
- avoids unnecessarily huge files
- is reliable on Windows/FFmpeg

If input is already sufficiently usable, Recora may still create a deterministic processed copy, or it may mark normalization as unnecessary if that decision can be made robustly.
Do not over-engineer psychoacoustic quality scoring.

Add duration integrity checks:
- compare original and processed duration
- fail/warn if an unexpected timing change occurs

Add clipping/level diagnostics if feasible without bloating the implementation.

UI/status:
Show concise information such as:
- audio processed successfully
- method
- input duration
- output duration
- warning if timing mismatch

Testing:
- generated quiet speech-like or tone fixture
- already loud fixture
- invalid input
- verify output exists
- verify original hash remains unchanged
- verify duration is preserved within tolerance

Before edits:
- inspect current audio services
- describe the proposed normalization approach and why it is conservative
- list planned files

After edits:
- run tests
- report the exact FFmpeg approach/parameters chosen
- explain expected effect on lecture recordings
- explicitly confirm that silence/timeline are preserved
- stop before segmentation
```

### Codex’in üretmesi gerekenler

- `processed/` altında yeni ses
- İşleme metadata’sı
- Original integrity/hash kontrolü
- Süre koruma testi

### Bu adım sonunda manuel yapacakların

Bugünkü gerçek kaydın:

1. başlangıç
2. orta
3. son

bölümlerinden kısa örnekler dinle.

Original ve processed karşılaştır.

Kontrol et:

- hocanın sesi daha rahat duyuluyor mu?
- arka plan gereksiz derecede yükseldi mi?
- clipping/patlama var mı?
- metalik/yapay ses oluştu mu?
- süre aynı mı?

İlk gerçek kayıt için bu manuel kontrolü yap. Ayar doğrulandıktan sonra her derste tekrarlamak zorunda değilsin.

### Test prosedürü

61 dakikalık gerçek dosyada:

- processed dosya üret
- süreleri karşılaştır
- 3 ayrı noktayı dinle

### Başarı kriterleri

- [ ] Original değişmedi.
- [ ] Processed dosya oluştu.
- [ ] Konuşma seviyesi iyileşti veya en azından bozulmadı.
- [ ] Clipping duyulmuyor.
- [ ] Süre anlamlı biçimde değişmedi.
- [ ] Sessizlikler silinmedi.
- [ ] Audio doğal kalıyor.

### Sorun çıkarsa

```text
The current Recora normalization makes this real lecture recording worse.

Do not add denoise, EQ, or a larger DSP chain.

Compare the current processing configuration against the original and make the normalization more conservative.

Priorities in order:
1. preserve intelligibility
2. preserve natural speech
3. avoid clipping
4. preserve exact timeline
5. only then improve perceived level

Keep the original immutable.

Update automated duration/integrity tests and report the revised FFmpeg parameters.
```

### Sonraki adıma geçiş koşulu

Gerçek ders kaydında processed kopya güvenli ve kullanılabilir olmalı.

---

## Adım 2.3 — Sessizlik analizi ve doğal kesim adayları

### Amaç

Sesin içeriğini silmeden, yaklaşık 20–25 dakikalık parçalara ayırmak için uygun sessiz bölgeleri bulmak.

### Neden bu adım var?

Körlemesine her 20:00 veya 25:00 noktasında kesmek hocanın cümlesini bölebilir. Recora hedef süre civarında doğal sessizliği tercih etmelidir.

### Ön koşullar

- Processed audio stabil.
- Master timeline korunuyor.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Implement quiet-region detection and segmentation-boundary planning.

IMPORTANT:
This step must NOT cut audio yet.
It only analyzes audio and produces a segmentation plan.

Core invariant:
Detected silence/quiet regions are NEVER removed from the master audio timeline.

Use the processed audio as the segmentation-analysis source unless the architecture provides a better reason.

Target behavior:

- desired segment duration: configurable, default around 25 minutes
- acceptable target window: configurable, approximately 20–27 minutes
- prefer a suitable quiet region near the desired split point
- avoid extremely tiny pauses that are likely inside normal speech
- if no suitable quiet region exists in the search window:
  choose a deterministic fallback near the target point
- first segment begins at original timeline 00:00
- final segment ends at full processed duration

Generate a segmentation plan containing for each boundary:
- boundary index
- chosen global timestamp
- reason:
  - quiet_region
  - fallback_target
- quiet interval start/end when relevant
- distance from ideal target
- a simple transparent quality metric only if useful

Store a machine-readable plan such as JSON in the lecture generated metadata.

Expose a human-readable preview in the lecture status UI.

Implementation guidance:

- FFmpeg silencedetect may be used.
- Keep threshold and minimum-silence duration configurable.
- Choose conservative defaults for classroom lecture audio.
- Do not hardcode assumptions around one sample.
- Avoid speech recognition/VAD models in v1.

Testing:
Create synthetic/test audio with:
- quiet regions near ideal split
- no quiet region near ideal split
- multiple candidate quiet regions
- a very short file
- a file shorter than target duration

Test deterministic boundary selection.

Before edits:
- inspect current audio processing code
- explain proposed quiet-detection thresholds/configuration
- list planned changes

After edits:
- run tests
- show the boundary plan for a test fixture
- explain fallback behavior
- stop before actual splitting
```

### Codex’in üretmesi gerekenler

Örneğin:

```json
{
  "target_segment_seconds": 1500,
  "boundaries": [
    {
      "time": 1422.4,
      "reason": "quiet_region"
    },
    {
      "time": 2828.7,
      "reason": "quiet_region"
    }
  ]
}
```

### Bu adım sonunda manuel yapacakların

Bugünkü gerçek 61 dakikalık kaydı analiz ettir.

Recora’nın seçtiği örneğin:

```text
23:42
47:08
```

gibi noktaları original/processed ses üzerinde kontrol et.

Her sınırın yaklaşık 10–20 saniye çevresini dinle.

Sorular:

- cümle ortası mı?
- gerçek kısa boşluk mu?
- segment sınırı olarak kabul edilebilir mi?

### Başarı kriterleri

- [ ] Yaklaşık 20–27 dakika civarında mantıklı sınırlar bulunuyor.
- [ ] Cümle ortasında gereksiz kör kesim az.
- [ ] Sessizlik silinmiyor.
- [ ] 61 dakikalık kayıt yaklaşık 3 part planlıyor.
- [ ] Kısa dosyada gereksiz segment üretilmiyor.
- [ ] Boundary plan deterministik.

### Sorun çıkarsa

```text
The current Recora boundary planner chooses poor split points on this real classroom recording.

Do not add speech recognition or AI.

Inspect the current FFmpeg silencedetect output and boundary-selection heuristic.

Use the real sample as a validation case.

Tune the configurable quiet threshold, minimum quiet duration, candidate ranking, and/or search window conservatively.

The goal is:
- segments around 20–25 minutes
- natural quiet boundaries when possible
- deterministic fallback otherwise
- no removal of silence
- no timeline modification

Add a regression test for the failure pattern if practical.
```

### Sonraki adıma geçiş koşulu

Gerçek uzun kayıtta split adayları elle kontrol edildiğinde makul olmalı.

---

## Adım 2.4 — Gerçek segment dosyalarını üret + overlap

### Amaç

Planlanan sınırları kullanarak ChatGPT’ye yüklenebilir gerçek ses parçalarını oluşturmak.

### Neden bu adım var?

Bir part’ın sonundaki veya diğerinin başındaki cümleyi kaybetmemek için küçük overlap gerekir. Master/global timeline yine değişmemelidir.

### Ön koşullar

- Boundary planner stabil.
- Normalized processed audio stabil.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Generate the actual Recora audio parts from the approved segmentation plan.

Use the processed audio as the source for exported parts.

Core concepts:

1. Master/global timeline is immutable.
2. Silence is not deleted.
3. Segment boundaries come from the existing segmentation plan.
4. Adjacent parts should include configurable overlap, default approximately 5 seconds.
5. Overlap must not create negative timestamps or exceed source duration.
6. Every part must record both:
   - global/master timeline start/end
   - part-local duration

Example:

Planned split boundary:
00:23:42

With 5 second overlap:

Part 01:
global source range 00:00:00 -> 00:23:47

Part 02:
global source range 00:23:37 -> next end

The exact overlap convention may differ, but it must be:
- deterministic
- documented
- preserve full coverage
- avoid accidental gaps

Required output concept:

data/lectures/<lecture_id>/
  original/
  processed/
  generated/
    audio_parts/
      part_01.<ext>
      part_02.<ext>
      part_03.<ext>
    segmentation.json

For each part store:

- part_index
- filename
- global_start_seconds
- global_end_seconds
- global_start_human
- global_end_human
- duration_seconds
- overlap_before_seconds
- overlap_after_seconds
- source_processed_file
- export success/failure
- size_bytes

Audio export requirements:

- choose a reliable ChatGPT-friendly format/container
- preserve speech quality
- avoid unnecessarily huge output
- do not use destructive low bitrate
- avoid repeated unnecessary transcodes
- document whether splitting is stream-copy or re-encoded and why

Accuracy:
FFmpeg seek/cut behavior can differ depending on codec/container.
For audio, prioritize predictable time boundaries and compatibility over micro-optimization.

Integrity checks:
- every global time from 00:00 to final duration is covered
- no unintended timeline gap
- final part reaches source end
- part durations are sensible
- output files are non-empty

UI:
Add a concise result showing:
- total duration
- part count
- each part global range
- each part duration
- file size
- download link for each part

Do not implement ZIP export yet.
Do not implement photo-to-part mapping yet.
Do not implement Cloudflare.
Do not implement transcription.

Testing:
- short file -> one part
- ~61 minute generated/test sample -> about three parts
- overlap coverage correctness
- no negative range
- final end capped to source duration
- output exists and is probeable/playable
- original hash unchanged

Before edits:
- inspect current segmentation plan representation
- explain overlap convention
- list planned changes

After edits:
- run all tests
- show one example segmentation result
- explicitly state whether generated parts require re-encoding
- confirm global timeline preservation
- stop after this phase
```

### Codex’in üretmesi gerekenler

Örneğin:

```text
generated/audio_parts/
├── part_01.m4a
├── part_02.m4a
└── part_03.m4a
```

ve metadata:

```text
Part 1
Global 00:00:00 → 00:23:47

Part 2
Global 00:23:37 → 00:47:13

Part 3
Global 00:47:03 → 01:01:04
```

Gerçek zamanlar kayda göre değişecektir.

### Bu adım sonunda manuel yapacakların

Bugünkü 61 dakikalık gerçek kaydı Recora’dan tamamen geçir.

#### Kontrol 1 — Dosya sayısı

Yaklaşık 3 part beklenir.

#### Kontrol 2 — Boundary

Her part için:

- ilk 10–15 saniye
- son 10–15 saniye

dinle.

Cümle kaybı olmadığını kontrol et.

#### Kontrol 3 — Overlap

Part 1 sonu ile Part 2 başında yaklaşık aynı birkaç saniyeyi duyabildiğini doğrula.

#### Kontrol 4 — Son part

Orijinal dersin sonuna kadar gidiyor mu kontrol et.

#### Kontrol 5 — ChatGPT yükleme testi

İstersen yalnız Part 1’i ChatGPT’ye normal audio dosyası olarak yükleyip okunabildiğini doğrula.

Recora bu aşamada transcript üretmeyecek.

### Başarı kriterleri

- [ ] 61 dakikalık gerçek kayıt başarıyla işleniyor.
- [ ] Yaklaşık 3 segment oluşuyor.
- [ ] Segmentler oynatılabiliyor.
- [ ] ChatGPT’ye yüklenebilir formatta.
- [ ] Timeline gap yok.
- [ ] Yaklaşık 5 saniye overlap var.
- [ ] Son segment kaydın sonuna ulaşıyor.
- [ ] Original değişmedi.
- [ ] Normalized master korunuyor.
- [ ] Global start/end metadata doğru.

### Sorun çıkarsa

```text
Debug only Recora's segment-export stage.

Do not redesign the application.

Use the failing lecture and its existing segmentation plan.

Check:
- FFmpeg cut arguments
- global start/end calculation
- overlap calculation
- container/codec behavior
- duration integrity
- output playability

Preserve:
- original immutable
- silence never removed
- no master timeline changes
- no gaps
- deterministic ~5 second overlap
- final segment reaches the true source end

Add a regression test for the identified bug and run the full suite.
```

### Sonraki adıma geçiş koşulu

Bugünkü gerçek ders kaydı Recora tarafından baştan sona işlenip ChatGPT’ye hazır part’lara dönüşebilmelidir.

---

# FAZ 2 SONU — Acceptance Gate

Part 2’ye geçmeden önce aşağıdakilerin tamamı geçmelidir.

## Local sistem

- [ ] Recora Windows’ta local çalışıyor.
- [ ] PC browser’dan açılıyor.
- [ ] iPhone’dan aynı LAN içinde açılıyor.
- [ ] FastAPI stabil.
- [ ] FFmpeg ve ffprobe bulunuyor.

## Upload

- [ ] Course girilebiliyor.
- [ ] Date seçilebiliyor.
- [ ] M4A yüklenebiliyor.
- [ ] Görseller opsiyonel yüklenebiliyor.
- [ ] Original byte-for-byte korunuyor.
- [ ] Lecture session klasörü oluşuyor.

## Audio analysis

- [ ] Duration doğru.
- [ ] Codec doğru.
- [ ] Sample rate/channels okunuyor.
- [ ] Probe hataları güvenli ele alınıyor.

## Audio processing

- [ ] Normalized/processed copy oluşuyor.
- [ ] Ses doğal.
- [ ] Clipping yok.
- [ ] Timeline değişmiyor.
- [ ] Sessizlikler silinmiyor.

## Segmentation

- [ ] Hedef yaklaşık 20–25 dakika.
- [ ] Uygun sessizlik bölgesi tercih ediliyor.
- [ ] Cümle ortasında kör kesim minimum.
- [ ] Fallback deterministik.
- [ ] Yaklaşık 5 saniye overlap var.
- [ ] Global timeline saklanıyor.

## Gerçek dünya testi

Aşağıdaki zincir gerçek 61 dakikalık ders kaydıyla bir kez tamamlanmalı:

```text
iPhone/PC upload
        ↓
original preservation
        ↓
ffprobe
        ↓
conservative normalization
        ↓
quiet-region analysis
        ↓
segmentation plan
        ↓
3-ish audio parts
        ↓
manual boundary check
        ↓
ChatGPT Part 1 upload test
```

---

# Part 2’ye aktarılacak veri sözleşmesi

Part 2 bu aşamada üretilen yapıyı **bozmayacaktır**.

Part 2’nin konusu:

- Fotoğraf EXIF metadata
- Fotoğraf çekim saati
- Audio başlangıç saati
- Clock offset
- Global visual timestamps
- Görselleri doğru audio part’a dağıtma
- Global/local timestamp ayrımı
- Manifest standardı
- ChatGPT export paketleri
- Full archive/export ekranı

Bu nedenle Part 1 sonunda şu kavramlar stabil olmalı:

```text
lecture_id
course_name
lecture_date
original audio
processed audio
global master timeline
segment boundaries
part global start/end
overlap
session metadata
```

---

# Önerilen çalışma yöntemi

Her Codex adımında:

1. Promptu tek başına ver.
2. Codex’in değişiklikleri tamamlamasını bekle.
3. Test sonucunu kontrol et.
4. O adımın manuel kontrolünü yap.
5. Başarı kriterleri geçmeden sonraki prompta geçme.

Bir adım sorunluysa sonraki faz promptuna geçme; önce o adımı düzelt.

Recora’nın amacı hızlı geliştirmek değil, ders dönemi boyunca bozulmadan tekrar tekrar kullanılabilen küçük bir araç oluşturmaktır.

---

# PART 1 tamamlandığında elde edeceğin sistem

```text
RAW LECTURE AUDIO
        ↓
     RECORA
        ↓
   safe upload
        ↓
 original preserved
        ↓
 technical probe
        ↓
 conservative normalization
        ↓
 quiet-boundary detection
        ↓
 ~20–25 min segmentation
        ↓
 ~5 sec overlap
        ↓
 ChatGPT-ready audio parts
```

Henüz yapılmayacak:

```text
photos ↔ audio timestamps
manifest
ZIP/export bundle
Cloudflare
remote mobile access
Notion
ChatGPT workflow rules
PACE integration
```

Bunlar sonraki parçaların konusudur.

---

**Dosya sonu — RECORA v1 SETUP PART 1 / 4**
