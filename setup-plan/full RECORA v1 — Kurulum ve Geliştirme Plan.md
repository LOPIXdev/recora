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


# RECORA v1 — Kurulum ve Geliştirme Planı
## PART 2 / 4 — Faz 3–4
### Kapsam: Görsel zaman eşleme → Clock offset → Global/local timeline → Manifest → ChatGPT export paketleri

**Proje adı:** Recora  
**Sürüm hedefi:** v1  
**Bu dosyanın kapsamı:** Faz 3 ve Faz 4  
**Önceki dosya:** `RECORA_V1_SETUP_PART1.md`  
**Sonraki dosya:** `RECORA_V1_SETUP_PART3.md`

---

# 0. Bu bölümün hedefi

Part 1 sonunda Recora şunları yapabiliyor olmalıdır:

- lecture session oluşturmak
- original audio saklamak
- ffprobe analizi yapmak
- konservatif normalization yapmak
- sessiz bölgeleri analiz etmek
- yaklaşık 20–25 dakikalık segment planı oluşturmak
- ~5 saniye overlap ile gerçek ses part’ları üretmek
- global/master timeline’ı korumak

Bu bölümün sonunda Recora ayrıca:

- yüklenen görsellerin EXIF çekim zamanını okuyacak
- fotoğraf saatini audio zaman çizelgesine çevirecek
- gerekiyorsa cihaz saat farkı için manuel offset uygulayacak
- her görselin global audio timestamp’ini hesaplayacak
- görselleri doğru audio part’a dağıtacak
- her görsel için global ve part-local zamanı tutacak
- standart manifest dosyaları üretecek
- her part için ChatGPT’ye hazır export paketi oluşturacak
- full archive paketi oluşturacak
- mobil sonuç ekranında bunları kolay indirilebilir gösterecek

> **Bu bölümde hâlâ yapılmayacaklar:** Cloudflare dış erişim, authentication, Windows autostart, ChatGPT Project kuralları, Notion yazımı, PACE entegrasyonu.

---

# FAZ 3 — Fotoğraf ↔ Ses Zaman Sistemi

---

## Adım 3.1 — Görsel metadata / EXIF okuyucu

### Amaç

Yüklenen fotoğrafların çekim zamanını güvenilir biçimde okumak ve her görsel için normalize edilmiş metadata üretmek.

### Neden bu adım var?

Recora’nın görsel eşleme sisteminin omurgası fotoğrafın çekildiği zamandır.

Ama bütün görseller aynı metadata kalitesine sahip olmayabilir:

- iPhone HEIC
- JPEG
- PNG
- metadata eksik olabilir
- timezone bilgisi olmayabilir
- dosya sistemi zamanı EXIF ile farklı olabilir

Bu nedenle metadata okuma katmanı bağımsız ve savunmacı tasarlanmalıdır.

### Ön koşullar

- PART 1 tamamlanmış olmalı.
- Lecture session içinde `original/images/` bulunmalı.
- HEIC/HEIF dosyaları ham olarak saklanabiliyor olmalı.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** Medium

### Codex Promptu

```text
Continue the existing Recora repository.

First inspect:
- docs/SCOPE.md
- docs/ARCHITECTURE.md
- lecture session schema
- current original image storage
- current tests

Goal:
Implement a robust image metadata reader for Recora.

Do NOT map images to audio yet.
Do NOT calculate clock offsets yet.
Do NOT generate ChatGPT packages yet.

Supported source image types should include, where practical:
- JPEG / JPG
- HEIC / HEIF
- PNG

For every uploaded image, attempt to extract:

- original filename
- safe stored filename
- file size
- image format
- pixel dimensions if available
- EXIF DateTimeOriginal
- EXIF OffsetTimeOriginal or equivalent timezone/offset metadata if available
- EXIF CreateDate / DateTimeDigitized if useful
- file modification timestamp only as a fallback signal, clearly labeled as fallback
- metadata source used
- parse success/failure
- warnings

Important rules:

1. Prefer DateTimeOriginal when present and valid.
2. Preserve the raw metadata value in diagnostics if useful.
3. Normalize parsed timestamps into a structured representation.
4. Do not silently invent timezone information.
5. Clearly distinguish:
   - local wall-clock time from metadata
   - timezone-aware timestamp
   - timezone-unknown local timestamp
6. If metadata is missing, mark the image as requiring manual timing rather than guessing.
7. Never modify original image bytes.
8. Never re-encode images in this step.
9. Avoid OCR or AI.
10. Keep image parsing isolated in a service/module.

HEIC:
- choose a lightweight Python-compatible approach if needed
- avoid large unnecessary imaging frameworks
- if a dependency is required, document why
- metadata extraction is more important than rendering in this step

Session schema:
Store per-image metadata in a structured collection associated with the lecture.

Example conceptual fields:
{
  "image_id": "...",
  "filename": "...",
  "capture_time": "...",
  "capture_time_source": "DateTimeOriginal",
  "timezone_offset": null,
  "timezone_known": false,
  "metadata_status": "ok",
  "warnings": []
}

API/UI:
Expose a concise image metadata table/status:
- filename
- detected capture time
- metadata source
- warning if time is missing/ambiguous

Testing:
Add tests for:
- JPEG with DateTimeOriginal
- metadata missing
- malformed EXIF time
- PNG without EXIF
- timezone-present metadata if practical
- HEIC metadata parsing if practical
- ensure original hashes do not change

Use tiny fixture files or generated test metadata where practical.

Before editing:
- inspect existing file/session models
- list planned file changes
- explain the metadata priority order

After editing:
- run tests
- show one example parsed image record
- report any new dependency and why
- stop before audio/image alignment
```

### Codex’in üretmesi gerekenler

Her görsel için yapılandırılmış metadata.

Örnek:

```json
{
  "image_id": "img_001",
  "filename": "IMG_9182.HEIC",
  "capture_time_local": "2026-09-28T10:13:34",
  "timezone_known": false,
  "capture_time_source": "DateTimeOriginal",
  "metadata_status": "ok",
  "warnings": []
}
```

### Bu adım sonunda manuel yapacakların

Gerçek iPhone fotoğraflarından 3–5 tanesini aynı lecture session’a yükle.

iPhone Photos uygulamasındaki gösterilen çekim saatleriyle Recora’daki saatleri karşılaştır.

Özellikle kontrol et:

- saat doğru mu?
- dakika doğru mu?
- HEIC düzgün okunuyor mu?
- timezone bilinmiyorsa sistem bunu açıkça belirtiyor mu?

### Test prosedürü

En az:

- iPhone HEIC
- JPEG
- metadata’sız görsel

### Başarı kriterleri

- [ ] HEIC metadata okunabiliyor veya açık hata veriyor.
- [ ] JPEG metadata okunabiliyor.
- [ ] `DateTimeOriginal` öncelikli.
- [ ] Timezone bilinmiyorsa uydurulmuyor.
- [ ] Metadata olmayan görsel “manual timing required” oluyor.
- [ ] Original image byte’ları değişmiyor.

### Sorun çıkarsa

```text
Debug only Recora's image metadata extraction layer.

Do not implement audio alignment, clock correction, export packaging, OCR, or image conversion.

Use the failing real image as the validation sample.

Priorities:
1. preserve original bytes
2. correctly parse DateTimeOriginal when present
3. expose ambiguity instead of guessing
4. support iPhone HEIC metadata reliably

Add a regression test for the failing metadata pattern if practical.

Run the complete current test suite after the fix.
```

### Sonraki adıma geçiş koşulu

Gerçek iPhone fotoğraflarının çekim saatleri güvenilir biçimde okunabilmeli.

---

## Adım 3.2 — Audio başlangıç zamanı modelini oluştur

### Amaç

Master audio’nun gerçek dünya başlangıç saatini ayrı bir veri olarak tutmak.

### Neden bu adım var?

Bir fotoğrafın:

```text
10:13:34
```

saatinde çekildiğini bilmek yetmez.

Audio’nun:

```text
10:01:00
```

başladığını da bilmek gerekir ki:

```text
10:13:34 - 10:01:00 = 00:12:34
```

hesaplanabilsin.

Audio creation metadata bazı cihazlarda güvenilir olmayabilir. Bu nedenle Recora bunu açık ve düzeltilebilir bir alan olarak modellemelidir.

### Ön koşullar

- Audio probe metadata mevcut.
- Görsel metadata okunabiliyor.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Introduce an explicit lecture audio-start-time model.

Do NOT align images yet.

Recora must distinguish between:

A) Media metadata creation time
B) User-confirmed lecture recording start wall-clock time
C) Derived/estimated start time
D) Unknown start time

Requirements:

1. Add a structured audio_start_time field to the lecture session.
2. Track:
   - local wall-clock datetime
   - timezone if explicitly known
   - source
   - confidence/status
   - user override history if practical without overengineering
3. Never blindly trust ffprobe creation_time as the authoritative start time.
4. If ffprobe provides creation_time:
   - surface it as a candidate
   - do not automatically mark it user-confirmed
5. Allow the user to manually enter or override recording start time in the lecture UI.
6. Keep the date consistent with lecture_date unless the user explicitly chooses another date.
7. Accept second-level precision.
8. Support a "time only" user experience where lecture_date supplies the date.
9. Store the final effective audio start time separately from the raw ffprobe metadata.
10. Changing audio start time must NOT modify audio files or segmentation timestamps.
11. Updating start time should trigger only downstream visual-alignment invalidation/recalculation later.

UI concept:
Audio start time:
[10:01:00]

Candidate from media metadata:
10:00:58 (optional informational line)

Status:
user_confirmed / metadata_candidate / unknown

Do not add complex revision systems or databases.

Testing:
- user sets start time
- user overrides metadata candidate
- invalid time rejected
- seconds supported
- session serialization round-trip
- original audio untouched

Before edits:
- inspect session schema and UI
- explain how effective start time will be represented
- list planned changes

After edits:
- run tests
- demonstrate one lecture with user-confirmed start time
- stop before image alignment
```

### Bu adım sonunda manuel yapacakların

Gerçek bir ders için:

1. Ses kaydını başlattığın saati biliyorsan Recora’ya gir.
2. Örneğin:
   ```text
   10:01:00
   ```
3. ffprobe candidate varsa karşılaştır.
4. Session status’ta `user_confirmed` olduğunu doğrula.

### Başarı kriterleri

- [ ] Audio start time ayrı veri.
- [ ] ffprobe creation time doğrudan gerçek kabul edilmiyor.
- [ ] Kullanıcı elle override edebiliyor.
- [ ] Saniye hassasiyeti var.
- [ ] Değişiklik audio dosyasını etkilemiyor.
- [ ] Session metadata kalıcı güncelleniyor.

### Sorun çıkarsa

```text
Fix only Recora's audio-start-time model and UI.

Do not implement image alignment yet.

The effective recording start time must remain:
- explicit
- user-overridable
- separate from raw media metadata
- second-precision
- independent from audio file modification

Add/adjust tests for the reported failure and keep the rest of the application unchanged.
```

### Sonraki adıma geçiş koşulu

Audio başlangıç saati açık, güvenilir ve kullanıcı tarafından düzeltilebilir olmalı.

---

## Adım 3.3 — Clock offset / cihaz saat farkı sistemi

### Amaç

Fotoğrafı çeken cihaz ile kayıt cihazının saatleri birkaç saniye farklıysa bunu tek bir offset ile düzeltmek.

### Neden bu adım var?

Örneğin:

```text
Recorder gerçek başlangıç: 10:01:03
iPhone saat sistemi:       10:01:00
```

ise bütün fotoğraflar 3 saniye kayar.

Bu fark küçük olabilir ama sistemin timestamp doğruluğu için açık şekilde yönetilmelidir.

### Ön koşullar

- Audio start time mevcut.
- Görsel çekim zamanları okunuyor.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Implement a simple deterministic clock-offset model for visual/audio alignment.

Do NOT perform full visual alignment yet.

Context:
Lecture audio may be recorded on one device and photos may be taken on another device.
Their wall clocks may differ by a few seconds.

Requirements:

1. Add lecture-level visual_clock_offset_seconds.
2. Default: 0.
3. Support positive and negative offsets.
4. Support integer seconds in v1.
5. Optionally support sub-second values internally if architecture makes it trivial, but UI only needs seconds.
6. Clearly define the sign convention in code/docs/UI.

Recommended convention:
adjusted_photo_time = raw_photo_time + visual_clock_offset

Example:
if photo device is 3 seconds behind the audio-device clock:
offset = +3

But choose and document one convention consistently.

7. Add a simple UI field:
   Visual clock correction: [ +0 seconds ]
8. Changing the offset must invalidate/recompute future visual alignment data.
9. Do not modify EXIF metadata.
10. Do not modify image files.
11. Do not modify audio files.
12. Preserve both:
   - raw image capture time
   - adjusted capture time

Add a small explanatory hint in UI so the user understands + / -.

Optional future-friendly field:
clock_offset_source:
- manual
- calibrated
- default_zero

For v1, manual is enough.

Testing:
- +3 seconds
- -5 seconds
- zero
- round-trip persistence
- raw timestamp unchanged
- adjusted timestamp correct

Before edits:
- inspect session schema
- state sign convention explicitly
- list planned changes

After edits:
- run tests
- demonstrate raw vs adjusted photo timestamp
- stop before actual mapping to audio timeline
```

### Bu adım sonunda manuel yapacakların

İlk gerçek kullanımda iki cihazın saat farkını yaklaşık doğrula.

Eğer fark yok/önemsizse:

```text
0 sec
```

bırak.

Örneğin recorder 4 saniye ilerideyse, Codex’in tanımladığı işaret kuralına göre doğru offset’i gir.

### Başarı kriterleri

- [ ] Offset alanı var.
- [ ] + ve - değer kabul ediyor.
- [ ] İşaret kuralı dokümante.
- [ ] Raw photo time korunuyor.
- [ ] Adjusted photo time ayrı hesaplanıyor.
- [ ] Image/audio dosyaları değişmiyor.

### Sorun çıkarsa

```text
Fix only the visual clock-offset behavior.

Do not change image metadata extraction, audio processing, or segmentation.

Verify:
- the sign convention is documented and consistent
- raw timestamps remain unchanged
- adjusted timestamps use exactly one lecture-level offset
- tests cover positive, negative, and zero offsets

Do not introduce per-image offsets in v1 unless absolutely necessary.
```

### Sonraki adıma geçiş koşulu

Lecture-level offset doğru uygulanıyor olmalı.

---

## Adım 3.4 — Global visual timestamp hesaplama

### Amaç

Her fotoğrafın master audio timeline üzerinde kaçıncı saniyeye denk geldiğini hesaplamak.

### Neden bu adım var?

Recora’nın temel matematiği:

```text
visual_global_time =
adjusted_photo_capture_time
-
effective_audio_start_time
```

olacaktır.

Örnek:

```text
Audio start:       10:01:00
Adjusted photo:    10:13:34

Global timestamp:  00:12:34
```

### Ön koşullar

- Audio start time hazır.
- Fotoğraf metadata hazır.
- Clock offset hazır.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Compute each image's global timestamp on the immutable master audio timeline.

Required formula concept:

adjusted_photo_time =
raw_photo_capture_time + lecture visual_clock_offset

global_visual_seconds =
adjusted_photo_time - effective_audio_start_time

Requirements:

1. Use the lecture's effective/user-confirmed audio start time.
2. Use the adjusted image capture time.
3. Produce:
   - global_seconds
   - HH:MM:SS display string
4. Preserve:
   - raw capture time
   - adjusted capture time
   - calculation status
5. Handle these edge cases explicitly:
   - image timestamp before audio start
   - image timestamp after audio end
   - missing photo timestamp
   - unknown audio start time
   - date rollover across midnight if dates are known
6. Do not silently clamp invalid timestamps.
7. Mark out-of-range images clearly.
8. Keep valid images mapped even if some images fail.
9. Sort valid visuals chronologically by global timestamp.
10. Do not modify any media.

Suggested statuses:
- aligned
- before_audio
- after_audio
- missing_capture_time
- missing_audio_start
- ambiguous_time

UI/status:
Show a visual timeline table:

Image | Capture time | Global audio time | Status

Example:
IMG_9182.HEIC | 10:13:34 | 00:12:34 | aligned

Testing:
- normal in-range photo
- before-audio photo
- after-audio photo
- missing timestamp
- offset applied
- multiple visuals sorted
- midnight rollover if practical

Before edits:
- inspect time representations
- explain calculation/edge-case handling
- list planned changes

After edits:
- run tests
- show one example visual timeline
- stop before assigning images to parts
```

### Codex’in üretmesi gerekenler

Örneğin:

```json
{
  "image_id": "img_001",
  "global_visual_seconds": 754,
  "global_visual_time": "00:12:34",
  "alignment_status": "aligned"
}
```

### Bu adım sonunda manuel yapacakların

Gerçek 3–5 fotoğraf üzerinde elle hesap yap.

Örneğin:

```text
Audio start: 10:01:00
Photo:       10:13:34
Expected:    00:12:34
```

Recora sonucu ile aynı mı bak.

### Test prosedürü

En az üç gerçek fotoğrafı elle doğrula.

### Başarı kriterleri

- [ ] Global timestamp matematiği doğru.
- [ ] Görseller kronolojik sıralı.
- [ ] Out-of-range görsel silinmiyor.
- [ ] Hatalı/eksik metadata açıkça işaretleniyor.
- [ ] Offset hesaba katılıyor.
- [ ] Master timeline değişmiyor.

### Sorun çıkarsa

```text
Debug only the visual-to-master-timeline calculation.

Do not change audio processing, segmentation, or image metadata extraction unless the bug is proven to originate there.

For each failing image, print/test:
- raw capture time
- clock offset
- adjusted capture time
- effective audio start time
- expected global seconds
- actual global seconds

Fix the smallest arithmetic/timezone/date issue and add a regression test.
```

### Sonraki adıma geçiş koşulu

Gerçek fotoğrafların master audio timestamp’leri elle hesapla uyuşmalı.

---


## Adım 3.5 — Görselleri doğru audio part’larına dağıt

### Amaç

Her görseli ilgili ses segmentine atamak ve hem global hem de part-local timestamp üretmek.

### Neden bu adım var?

Bir görselin master timeline’da:

```text
00:31:16
```

noktasında olması yeterli değildir.

ChatGPT’ye Part 2 verildiğinde görselin bu part’ın içinde kaçıncı saniyeye denk geldiğini de bilmek gerekir.

Örneğin:

```text
Part 2 global start: 00:23:37
Visual global time:  00:31:16

Part-local time:     00:07:39
```

### Ön koşullar

- Global visual timestamps doğru.
- Part global start/end bilgileri mevcut.
- Overlap metadata mevcut.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Tasarım kararı

Bir görsel overlap bölgesine düşerse iki part’ın da zaman aralığında bulunabilir.

v1 için önerilen kural:

- **primary_part:** görselin nominal/non-overlap zaman çizelgesine göre ait olduğu ana part
- **included_in_parts:** gerektiğinde overlap nedeniyle birden fazla part

Böylece ChatGPT bağlamında görsel kaybolmaz ama arşivde tek bir “ana” konumu olur.

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Assign aligned lecture images to the generated audio parts while preserving both global and part-local timestamps.

Prerequisites already exist:
- each image may have global_visual_seconds
- each audio part has global_start_seconds/global_end_seconds
- overlap metadata exists

Requirements:

1. For every aligned visual, determine which audio part(s) cover its global timestamp.
2. Produce:
   - primary_part_index
   - included_in_parts
   - local timestamp for each included part
3. Local timestamp formula:
   local_visual_seconds = global_visual_seconds - part_global_start_seconds
4. Produce HH:MM:SS local display strings.
5. Never change the global timestamp.
6. Never modify media files.

Overlap behavior:

Because adjacent audio parts overlap, one visual may technically fall inside two exported part ranges.

Implement a deterministic rule:

- assign one primary part based on the nominal segmentation boundary / non-overlap ownership
- optionally include the visual in both part export packages when it lies inside the configured overlap and doing so preserves context
- document this behavior
- never create ambiguity in the manifest: primary ownership must remain explicit

Out-of-range or unaligned images must not be assigned silently.

Store per-image mapping such as:

{
  "global_time": "00:31:16",
  "primary_part": 2,
  "included_in_parts": [
    {
      "part": 2,
      "local_time": "00:07:39"
    }
  ]
}

If overlap causes dual inclusion, represent both.

UI:
Show:

Image | Global | Primary Part | Part-local | Notes

Testing:
- visual clearly inside Part 1
- visual clearly inside Part 2
- visual exactly near a boundary
- visual inside overlap
- visual at 00:00
- visual at final audio second
- unaligned image
- verify arithmetic and deterministic ownership

Before changes:
- inspect current segmentation/overlap metadata
- state the ownership rule explicitly
- list planned edits

After changes:
- run tests
- demonstrate at least one normal and one overlap case
- stop before manifest/export implementation
```

### Codex’in üretmesi gerekenler

Örnek:

```json
{
  "image_id": "img_004",
  "global_visual_time": "00:31:16",
  "primary_part": 2,
  "included_in_parts": [
    {
      "part": 2,
      "local_visual_time": "00:07:39"
    }
  ]
}
```

### Bu adım sonunda manuel yapacakların

Gerçek kayıt üzerinde en az:

- Part 1 ortasında bir görsel
- Part 2 ortasında bir görsel
- boundary’ye yakın bir görsel

kontrol et.

Elle:

```text
global - part start = local
```

hesabını doğrula.

### Başarı kriterleri

- [ ] Her aligned görselin primary part’ı doğru.
- [ ] Local timestamp doğru.
- [ ] Overlap durumu deterministik.
- [ ] Global timestamp değişmiyor.
- [ ] Unaligned görseller zorla bir part’a atanmıyor.

### Sorun çıkarsa

```text
Debug only Recora's visual-to-part assignment logic.

Do not change audio segmentation boundaries or image capture metadata.

For the failing visual, show:
- global visual timestamp
- each candidate part global range
- nominal ownership boundary
- expected primary part
- actual primary part
- expected local timestamp
- actual local timestamp

Fix the smallest deterministic ownership/arithmetic issue and add a regression test.
```

### Sonraki adıma geçiş koşulu

Gerçek görseller doğru audio part’larına ve doğru local timestamp’lere atanmalı.

---

# FAZ 4 — Manifest ve ChatGPT Export Sistemi

---

## Adım 4.1 — Manifest veri sözleşmesini oluştur

### Amaç

Recora ile ChatGPT arasındaki değişmeyecek veri sözleşmesini tanımlamak.

### Neden bu adım var?

Audio ve görsel dosyaları tek başına yeterli değildir.

ChatGPT’nin şunları kesin bilmesi gerekir:

- hangi ders
- hangi tarih
- hangi part
- part’ın master timeline’daki aralığı
- overlap
- her görselin global zamanı
- her görselin part-local zamanı
- görselin primary part olup olmadığı

Bu bilgi manifestte deterministik olarak bulunmalıdır.

### Ön koşullar

- Part metadata hazır.
- Visual alignment hazır.
- Visual-to-part mapping hazır.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Tasarım kararı

İki manifest üret:

1. **Machine-readable:** `manifest.json`
2. **Human/GPT-readable:** `manifest.md`

JSON sistem için, MD ChatGPT’ye yüklemek ve insan tarafından okumak için.

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Define and implement Recora v1 manifest generation.

The manifest is the stable data contract between Recora and downstream ChatGPT/manual workflows.

Generate BOTH:

1. machine-readable manifest.json
2. human/GPT-readable manifest.md

Do not add AI-generated content.

Lecture-level manifest must contain:

- schema_version
- lecture_id
- course_name
- lecture_date
- effective audio start time and source/status
- visual clock offset
- master duration
- original audio filename
- processed audio filename
- part count
- segmentation summary
- visual count
- warnings/errors

Each part must contain:

- part index
- audio filename
- global start
- global end
- duration
- overlap before/after
- included visuals

Each visual entry must contain where available:

- visual id
- original filename
- capture time raw
- adjusted capture time
- global audio timestamp
- primary part
- part-local timestamp for the current package
- whether this inclusion is primary or overlap-context
- metadata/alignment warnings

manifest.md should be concise and unambiguous.

Recommended human-readable format:

# Recora Lecture Manifest

Course: ...
Date: ...
Lecture ID: ...
Master duration: ...
Audio start: ...
Visual clock offset: ...

## Part 01

Global range: 00:00:00–00:23:47
Overlap after: 00:00:05

### Visuals

V001
- File: ...
- Global: 00:12:34
- Local: 00:12:34
- Primary: yes

Do not embed full image binary data.
Do not put transcription instructions in the manifest beyond a short factual note explaining timestamp semantics.

Timestamp semantics must be documented:
- Global = immutable master audio timeline
- Local = timestamp relative to this exported part
- overlap may cause a visual to appear in more than one package

Schema:
Create docs/MANIFEST_SCHEMA.md documenting the contract.

Avoid unnecessary schema frameworks unless the current code already uses one.
A simple versioned JSON schema/typed model is fine.

Testing:
- manifest generation for lecture with no images
- several visuals
- overlap visual
- unaligned visual warning
- serialization deterministic
- timestamps match session metadata
- generated MD and JSON agree

Before edits:
- inspect current session/part/image data structures
- propose manifest versioning strategy
- list planned files

After edits:
- run tests
- show one complete small manifest example
- confirm no AI-derived facts are introduced
- stop before package assembly
```

### Codex’in üretmesi gerekenler

En az:

```text
docs/MANIFEST_SCHEMA.md

generated/
├── manifest.json
└── manifest.md
```

ve part bazlı manifestler.

### Bu adım sonunda manuel yapacakların

`manifest.md` dosyasını elle oku.

Şunların insan gözüyle net olduğundan emin ol:

- Part global range
- Local timestamp
- Global timestamp
- Görsel filename
- Primary/overlap durumu

### Başarı kriterleri

- [ ] JSON manifest var.
- [ ] MD manifest var.
- [ ] Schema version var.
- [ ] Global/local anlamı dokümante.
- [ ] Görsel bilgileri doğru.
- [ ] Audio part bilgileri doğru.
- [ ] JSON ve MD çelişmiyor.
- [ ] AI-generated içerik yok.

### Sorun çıkarsa

```text
Fix only the Recora manifest contract/generation.

Do not change audio processing, segmentation, EXIF parsing, or visual alignment logic unless a manifest bug is proven to originate there.

Requirements:
- manifest.json and manifest.md must describe the same facts
- global/local timestamp semantics must be explicit
- schema must remain simple and versioned
- no inferred or AI-generated lecture content

Add a regression test for the reported mismatch.
```

### Sonraki adıma geçiş koşulu

Manifest tek başına okununca part’ın zaman yapısı tam anlaşılır olmalı.

---

## Adım 4.2 — ChatGPT part export paketlerini oluştur

### Amaç

Her ses parçasını ilgili görselleri ve manifestiyle birlikte tek bir export paketi haline getirmek.

### Neden bu adım var?

Mobilde dosya avlamak istemiyoruz.

Her part için tek klasör/paket olmalı:

```text
PART_01/
├── audio.m4a
├── manifest.md
├── manifest.json
└── visuals/
```

Böylece telefonda Part 1’e ait ne varsa tek yerde olur.

### Ön koşullar

- Manifest üretimi tamamlandı.
- Visual-to-part mapping tamamlandı.
- Audio part’lar mevcut.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** Medium

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Assemble deterministic per-part export packages for manual upload to ChatGPT.

Do NOT integrate with ChatGPT API.
Do NOT automate browser uploads.
Do NOT add cloud upload.

For each part create a package directory:

generated/
  chatgpt_packages/
    part_01/
      audio.<ext>
      manifest.md
      manifest.json
      visuals/
        ...

Package requirements:

1. Include exactly the exported audio part for that package.
2. Include part-scoped manifest.md.
3. Include part-scoped manifest.json.
4. Include all visuals assigned to that part.
5. Preserve original visual bytes when copying into package.
6. Do not re-encode images.
7. Use stable, ordered visual filenames for convenience while retaining original filename in manifest.

Recommended package visual naming:
V001_00h12m34s_<safe-original-name>.HEIC

But do not lose original filename metadata.

8. If a visual is included only due to overlap:
   - include it if current ownership rules say so
   - label its inclusion clearly in manifest
9. Do not include unrelated visuals.
10. If there are no visuals, package remains valid.

File naming:
Use deterministic part numbers with leading zeroes.

Do not duplicate master/original audio into every package.

Integrity:
- verify package audio exists/non-empty
- verify every manifest-referenced visual exists
- verify no extra visual is included accidentally

Testing:
- package with 0 visuals
- package with several visuals
- overlap duplicate inclusion
- deterministic naming
- original image hash equals packaged copy hash

Before edits:
- inspect manifest and generated-file layout
- list planned changes

After edits:
- run tests
- show one example package tree
- report any copy-vs-hardlink decision and why
- stop before ZIP/archive creation
```

### Codex’in üretmesi gerekenler

Örneğin:

```text
generated/chatgpt_packages/
├── part_01/
│   ├── audio.m4a
│   ├── manifest.md
│   ├── manifest.json
│   └── visuals/
│       ├── V001_00h07m22s_IMG1234.HEIC
│       └── V002_00h14m47s_IMG1235.HEIC
├── part_02/
└── part_03/
```

### Bu adım sonunda manuel yapacakların

Part 1 klasörünü aç.

Kontrol et:

- yalnız Part 1 audio var
- yalnız ilgili görseller var
- manifest doğru
- görsel kalitesi/original byte korunmuş

### Başarı kriterleri

- [ ] Her part ayrı paket.
- [ ] Audio doğru.
- [ ] Görseller doğru.
- [ ] Manifest doğru.
- [ ] Görseller yeniden encode edilmiyor.
- [ ] Overlap durumu manifestte açık.
- [ ] Paket ChatGPT’ye manuel upload için anlaşılır.

### Sorun çıkarsa

```text
Debug only Recora's ChatGPT package assembly.

Do not change upstream timing calculations unless the package proves an upstream data bug.

Verify:
- correct part audio
- correct visual membership
- manifest references match actual files
- image bytes remain unchanged
- deterministic filenames

Add a regression test for the failing package case.
```

### Sonraki adıma geçiş koşulu

Bir part klasörü, Recora dışındaki biri tarafından bile tek başına anlaşılabilir olmalı.

---

## Adım 4.3 — Part ZIP ve Full Archive oluştur

### Amaç

Mobil indirme kolaylığı ve kalıcı yedek için ZIP çıktıları üretmek.

### Neden bu adım var?

GPT’ye çıplak dosyaları yüklemek varsayılan yaklaşım olarak kalabilir.

Ancak mobilde toplu indirme ve uzun vadeli arşiv için ZIP çok kullanışlıdır.

### Ön koşullar

- ChatGPT package klasörleri hazır.
- Master/session dosyaları hazır.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** Medium

### Tasarım kararı

İki tür ZIP:

1. `part_01.zip`, `part_02.zip`...
2. `full_archive.zip`

GPT’ye ZIP yüklemek zorunlu workflow olmayacak.

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Add deterministic ZIP export for convenience and archival.

Create:

1. one ZIP per ChatGPT part package
2. one full lecture archive ZIP

Part ZIP:
- contains exactly that part package contents
- no unrelated master files

Full archive should include:

- original audio
- original images
- processed master audio
- generated audio parts
- lecture-level manifest.json
- lecture-level manifest.md
- part manifests
- visual alignment metadata
- session metadata
- ChatGPT package folders or equivalent exported contents

Do NOT include:
- Python virtual environment
- source code
- temp files
- caches
- unrelated lectures
- secrets/.env

Requirements:

1. Deterministic safe paths inside ZIP.
2. No path traversal.
3. Never mutate source files while archiving.
4. Preserve original image/audio bytes.
5. Report ZIP size.
6. If archive creation fails, do not delete existing source/generated files.
7. Allow rebuilding archive safely.

Optional:
Include a small archive README.txt or README.md describing contents and timestamp semantics, generated deterministically from known metadata only.

Testing:
- inspect ZIP member list
- verify no absolute paths
- verify expected files present
- verify unrelated files absent
- extract in temp directory and validate hashes for original media
- rebuild behavior

Before changes:
- inspect generated file tree
- list exact archive contents
- explain rebuild strategy

After changes:
- run tests
- show one example ZIP member list
- stop before final mobile results UI
```

### Codex’in üretmesi gerekenler

Örneğin:

```text
generated/exports/
├── part_01.zip
├── part_02.zip
├── part_03.zip
└── WebTasarimi_2026-09-28_FULL_ARCHIVE.zip
```

### Bu adım sonunda manuel yapacakların

Full archive ZIP’i indirip aç.

Şunları kontrol et:

- original audio var
- original photos var
- processed audio var
- audio parts var
- manifests var
- yanlış başka lecture dosyası yok

### Başarı kriterleri

- [ ] Part ZIP’ler açılıyor.
- [ ] Full archive açılıyor.
- [ ] Original media bozulmamış.
- [ ] Temp/source-code yok.
- [ ] ZIP path’leri güvenli.
- [ ] Rebuild çalışıyor.

### Sorun çıkarsa

```text
Fix only Recora's ZIP/archive export.

Do not change upstream media processing.

Inspect the exact archive member list and correct:
- missing expected files
- unexpected files
- unsafe paths
- duplicate entries
- rebuild failures

Preserve all source media bytes and run archive extraction/integrity tests.
```

### Sonraki adıma geçiş koşulu

Part ZIP ve full archive güvenilir biçimde üretilebilmeli.

---

## Adım 4.4 — Mobil sonuç / export ekranı

### Amaç

İşlem tamamlandıktan sonra telefonda hangi dosyayı indireceğini düşünmeden Part 1, Part 2, Part 3’e ulaşabilmek.

### Neden bu adım var?

Recora’nın asıl kullanıcı deneyimi:

```text
ders bitti
→ telefondan upload
→ işlem tamamlandı
→ gerekli part’ı indir
→ ChatGPT’ye yükle
```

olmalıdır.

### Ön koşullar

- Audio part’lar var.
- Görsel mapping var.
- Manifest var.
- ZIP/export var.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** Medium

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Create the final local results/export page for a processed lecture.

Primary target:
iPhone Safari.

This is not a dashboard.
Keep it compact and task-focused.

Header example:

RECORA
Web Tasarımı — 28.09.2026
✓ Ready

Summary:
- master duration
- part count
- visual count
- warnings if any

For each part show a compact card:

PART 01
Global: 00:00:00–00:23:47
Duration: ...
Visuals: 2

Actions:
- Download Audio
- Download Manifest
- Download Part ZIP

If practical, also offer:
- Open/Download visual files
but avoid clutter.

At bottom:
- Download Full Archive

Also show a concise Visual Timeline section or expandable area:

00:07:22 — IMG...
00:14:47 — IMG...

Do not expose full filesystem paths.

Requirements:

1. Large touch targets.
2. No frontend framework.
3. No build step.
4. Safe download endpoints.
5. Downloads must be restricted to files belonging to the lecture/session.
6. Prevent arbitrary path/file download via manipulated URL parameters.
7. Return sensible content-disposition filenames.
8. Display processing warnings clearly but compactly.
9. If a file is missing, show a controlled error rather than server traceback.
10. Keep original media downloads optional/separate; do not clutter primary ChatGPT workflow.

Testing:
- valid part audio download
- manifest download
- ZIP download
- full archive download
- invalid lecture id
- attempted path traversal
- missing generated file
- mobile page rendering smoke test

Before edits:
- inspect current lecture status UI
- list planned routes/templates/static changes

After edits:
- run tests
- report exact local URL pattern for a lecture
- explain the iPhone test
- stop after this phase
```

### Bu adım sonunda manuel yapacakların

iPhone’dan aynı LAN içinde gerçek lecture sonuç sayfasını aç.

Kontrol:

- Part 1 Audio indir
- Part 1 ZIP indir
- Manifest indir
- Full Archive indir
- dosya adları anlaşılır mı?
- mobilde butonlar rahat mı?

### Başarı kriterleri

- [ ] Sonuç ekranı mobilde rahat.
- [ ] Part global zamanları görünüyor.
- [ ] Görsel sayısı görünüyor.
- [ ] Audio tek dokunuşla indiriliyor.
- [ ] Manifest tek dokunuşla indiriliyor.
- [ ] Part ZIP indiriliyor.
- [ ] Full Archive indiriliyor.
- [ ] Arbitrary file download mümkün değil.

### Sorun çıkarsa

```text
Improve only the Recora lecture results/export page.

Do not redesign the backend architecture and do not add a frontend framework.

Target iPhone Safari.

Fix the specific UX/download problem while preserving:
- safe lecture-scoped download routes
- current package/archive structure
- plain HTML/CSS/JS
- large touch targets
- compact layout

Run all existing tests afterwards.
```

### Sonraki adıma geçiş koşulu

iPhone’dan Recora’nın bütün gerekli çıktılarına birkaç dokunuşla ulaşılabilmeli.

---

## Adım 4.5 — Gerçek ChatGPT upload testi

### Amaç

Recora’nın ürettiği paketin gerçek kullanımda ChatGPT transkript workflow’una uygun olduğunu doğrulamak.

### Neden bu adım var?

Kod tarafında “doğru paket” görünmesi yeterli değildir.

Gerçek test:

- audio okunabiliyor mu?
- görseller doğru part ile birlikte mi?
- manifest GPT tarafından kolay anlaşılıyor mu?
- global/local timestamp sistemi pratik mi?

### Ön koşullar

- Faz 4.1–4.4 tamamlanmış.
- En az bir gerçek lecture baştan sona işlenmiş.

### Önerilen model / efor

**Codex modeli:** GPT-5.6 Sol  
**Effort:** Medium

> Bu adımın ana testi ChatGPT tarafında yapılır. Codex yalnız gerekli düzeltmeleri yapar.

### İlk testte ChatGPT’ye verilecek dosyalar

Önerilen:

```text
part_01 audio
part_01 manifest.md
part_01 visuals/*
```

ZIP yerine önce çıplak dosyalarla test et.

### ChatGPT için geçici test mesajı

Bu henüz nihai Project promptu değildir.

```text
Bu dosyalar Recora tarafından hazırlanmış tek bir ders kaydının Part 01 paketidir.

manifest.md içindeki:
- Global timestamp = tüm orijinal ders kaydındaki zaman
- Local timestamp = bu ses parçasının içindeki zaman

Görsellerin zaman bilgisini transcript bağlamını anlamak için kullan.

Şimdilik yalnızca şunları kontrol et:
1. Ses dosyasını okuyabiliyor musun?
2. Manifest yapısı açık ve yeterli mi?
3. Görseller ile audio timeline ilişkisini anlayabiliyor musun?
4. Transkript üretmeden önce pakette eksik veya belirsiz bir teknik bilgi var mı?

Tam transkript üretme.
```

### Bu adım sonunda manuel yapacakların

ChatGPT’nin cevabına göre değerlendir:

- manifest fazla mı uzun?
- local/global karışıyor mu?
- görsel adları anlaşılır mı?
- part bilgisi açık mı?

Gerekirse yalnız manifest/export UX için küçük revizyon yap.

### Başarı kriterleri

- [ ] ChatGPT audio’yu okuyabiliyor.
- [ ] Manifesti anlayabiliyor.
- [ ] Global/local farkını doğru yorumluyor.
- [ ] Görseller doğru timeline bağlamında.
- [ ] Recora’dan ekstra manuel dosya düzenlemek gerekmiyor.

### Sorun çıkarsa

ChatGPT’nin belirttiği somut paket sorununu Codex’e:

```text
Recora's generated ChatGPT package has a usability/manifest issue discovered in a real upload test.

Problem:
[PASTE THE SPECIFIC PROBLEM HERE]

Fix only the export package/manifest representation needed to solve this issue.

Do not change:
- original media
- audio normalization
- segmentation boundaries
- EXIF extraction
- visual global timestamps

Preserve backward clarity and keep the manifest deterministic.

Update tests for the corrected package format.
```

### Sonraki adıma geçiş koşulu

Gerçek Part 1 paketi hiçbir manuel düzenleme olmadan ChatGPT tarafından doğru anlaşılmalı.

---

# FAZ 4 SONU — Acceptance Gate

Part 3’e geçmeden önce aşağıdaki zincir gerçek ders dosyalarıyla çalışmalı:

```text
RAW AUDIO + PHOTOS
        ↓
Recora upload
        ↓
Audio processing
        ↓
Audio segmentation
        ↓
Photo EXIF
        ↓
Audio start time
        ↓
Clock correction
        ↓
Global visual timestamps
        ↓
Part assignment
        ↓
Local visual timestamps
        ↓
Manifest
        ↓
ChatGPT packages
        ↓
Part ZIPs + Full Archive
        ↓
Mobile results page
        ↓
Real ChatGPT package test
```

## Görsel zaman sistemi

- [ ] Gerçek iPhone HEIC saatleri okunuyor.
- [ ] Missing metadata açıkça işaretleniyor.
- [ ] Audio start user-confirmed olabiliyor.
- [ ] Clock offset + / - çalışıyor.
- [ ] Global timestamps elle hesapla uyuşuyor.
- [ ] Global timeline sabit kalıyor.

## Part mapping

- [ ] Görseller doğru primary part’a gidiyor.
- [ ] Part-local timestamp doğru.
- [ ] Overlap davranışı açık ve deterministik.
- [ ] Görsel gerektiğinde overlap package’a da dahil olabiliyor.
- [ ] Unaligned görsel sessizce yanlış part’a konmuyor.

## Manifest

- [ ] `manifest.json` var.
- [ ] `manifest.md` var.
- [ ] Schema version var.
- [ ] Global/local tanımı açık.
- [ ] JSON/MD aynı gerçekleri taşıyor.
- [ ] AI-generated bilgi yok.

## Export

- [ ] Her part package klasörü var.
- [ ] Audio + manifest + ilgili visuals var.
- [ ] Görseller original byte kalitesinde.
- [ ] Part ZIP var.
- [ ] Full Archive var.
- [ ] Mobil sonuç ekranı kullanılabilir.
- [ ] Download route’ları güvenli.

## Gerçek dünya ChatGPT testi

- [ ] Part 1 çıplak dosyaları ChatGPT’ye yüklenebildi.
- [ ] GPT manifesti doğru yorumladı.
- [ ] Görsellerin audio zamanını doğru anladı.
- [ ] Ekstra manuel hazırlık gerekmedi.

---

# Part 3’e aktarılacak stabil sözleşme

Part 3 Cloudflare ve operasyonel güvenilirliği ekleyecek.

Bu nedenle aşağıdaki yapılar artık mümkün olduğunca değişmemelidir:

```text
lecture_id
session.json
original/
processed/
generated/audio_parts/
global master timeline
part global start/end
visual global timestamp
visual part-local timestamp
manifest schema v1
chatgpt_packages/
exports/
```

Part 3’ün konusu:

- Cloudflare Tunnel
- dışarıdan güvenli mobil erişim
- authentication / Cloudflare Access
- büyük dosya mobil upload davranışı
- retry / yarım kalan upload
- Windows autostart
- PC sleep davranışı
- server/tunnel restart recovery
- retention / cleanup
- edge-case testleri
- gerçek üniversite → ev PC testi

---

# Bu bölüm tamamlandığında günlük local workflow

```text
1. Recora'yı aç
2. Ders adı + tarih
3. Ham ses seç
4. O dersteki fotoğrafları seç
5. Upload
6. Audio start / offset gerekiyorsa doğrula
7. Process
8. Sonuç ekranı:
   - Part 1
   - Part 2
   - Part 3
   - Full Archive
9. Part dosyalarını ChatGPT'ye ver
```

Cloudflare henüz olmadığı için bu akış aynı LAN üzerindedir.

Part 3 sonrasında aynı workflow üniversiteden mobil internet üzerinden evdeki PC’ye çalışacaktır.

---

# Önerilen geliştirme disiplini

Her Codex adımında:

1. Önce mevcut repo’yu okut.
2. Yalnız ilgili adımı uygulat.
3. Testleri çalıştır.
4. Manuel başarı kriterini kontrol et.
5. Gerçek dosya ile doğrula.
6. Sonraki adıma ancak geçince ilerle.

Özellikle timestamp sistemi için:

> “Yaklaşık doğru” kabul edilmemeli.

Saat matematiği, global/local ayrımı ve primary part ownership deterministik olmalıdır.

---

**Dosya sonu — RECORA v1 SETUP PART 2 / 4**


# RECORA v1 — Kurulum ve Geliştirme Planı
## PART 3 / 4 — Faz 5–6
### Kapsam: Cloudflare dış erişim → Authentication → Windows autostart → Mobil upload dayanıklılığı → Recovery → Retention → Gerçek saha testi

**Proje adı:** Recora  
**Sürüm hedefi:** v1  
**Bu dosyanın kapsamı:** Faz 5 ve Faz 6  
**Önceki dosya:** `RECORA_V1_SETUP_PART2.md`  
**Sonraki dosya:** `RECORA_V1_SETUP_PART4.md`

---

# 0. Bu bölümün hedefi

Part 2 sonunda Recora local ağ üzerinde şunları yapabiliyor olmalıdır:

- ham lecture audio + photos upload
- original media koruma
- ffprobe analizi
- conservative normalization
- yaklaşık 20–25 dakikalık doğal segmentleme
- overlap
- EXIF okuma
- audio start time
- visual clock offset
- global visual timestamp
- part-local timestamp
- manifest
- ChatGPT part packages
- part ZIP
- full archive
- mobil sonuç ekranı

Bu bölüm tamamlandığında Recora:

- evde açık duran Windows PC üzerinde sürekli çalışabilecek
- üniversiteden iPhone ile güvenli şekilde erişilebilecek
- public internet’e açık anonim upload servisi olmayacak
- Cloudflare Tunnel üzerinden dışarı açılacak
- authentication ile korunacak
- Windows restart sonrası otomatik ayağa kalkacak
- PC sleep yüzünden ulaşılamaz hale gelmeyecek
- mobil upload kopmalarına karşı daha dayanıklı olacak
- yarım kalan job’ları güvenli yönetecek
- geçici dosyaları kontrollü temizleyecek
- gerçek “üniversiteden upload → ev PC processing → yolda download” senaryosunda test edilmiş olacak

> **Bu bölümde hâlâ yapılmayacaklar:** ChatGPT Project workflow’unun final promptları, Notion yazımı, PACE entegrasyonu. Bunlar Part 4’te.

---

# FAZ 5 — Güvenli dış erişim ve Windows operasyonu

---

## Adım 5.1 — Recora’yı production-like local servis haline getir

### Amaç

Cloudflare’e geçmeden önce Recora’yı yalnızca development terminalinde çalışan bir uygulama olmaktan çıkarıp stabil local servis davranışına yaklaştırmak.

### Neden bu adım var?

Cloudflare Tunnel yalnız ulaşım katmanıdır.

Önce local Recora:

- tutarlı portta çalışmalı
- kontrollü log üretmeli
- crash olduğunda teşhis edilebilir olmalı
- data path sabit olmalı
- development reload gibi üretim dışı davranışlara bağımlı olmamalıdır

### Ön koşullar

- PART 1 ve PART 2 acceptance gate’leri geçilmiş olmalı.
- Gerçek bir lecture local ortamda baştan sona işlenmiş olmalı.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Codex Promptu

```text
Continue the existing Recora repository.

Read first:
- docs/SCOPE.md
- docs/ARCHITECTURE.md
- current config
- current Windows launcher
- current logs/error handling
- current tests

Goal:
Make Recora stable as a long-running local Windows service/process before exposing it through a tunnel.

Do NOT configure Cloudflare yet.
Do NOT add authentication yet.

Requirements:

1. Define a clear production-like local run mode.
2. Use a stable configurable host/port.
3. Prefer binding the application itself to localhost when a tunnel will proxy to it.
4. Keep development mode separate if needed.
5. Add structured but simple application logging.
6. Log:
   - startup
   - shutdown
   - lecture upload accepted
   - processing start
   - processing completion
   - processing failure
   - archive generation
   - critical dependency failures
7. Do not log:
   - file contents
   - secrets
   - auth tokens
   - unnecessary sensitive full paths
8. Add rotating log files or another bounded logging strategy so logs cannot grow forever.
9. Add a health/readiness endpoint suitable for future service checks.
10. Verify data root is absolute/resolved and stable across Windows working-directory changes.
11. Avoid dependence on the shell's current working directory.
12. Do not use debug autoreload in the normal long-running mode.
13. Ensure graceful handling when FFmpeg is unavailable at startup.
14. Ensure one failing lecture job does not crash the whole web server.
15. Preserve current functionality and tests.

Add/update documentation:
- docs/RUNNING_WINDOWS.md
with:
- normal start command
- local URL
- data root
- log location
- stop/restart procedure

Before edits:
- inspect existing runtime behavior
- list exact planned changes

After edits:
- run full tests
- start the app in non-development mode
- verify health endpoint
- report the final local binding and port
- stop before any Cloudflare work
```

### Codex’in üretmesi gerekenler

- stabil run mode
- bounded logs
- health/readiness
- sabit data root
- Windows runtime dokümantasyonu

### Bu adım sonunda manuel yapacakların

1. Recora’yı normal production-like modda başlat.
2. Tarayıcıdan aç.
3. Bir küçük lecture upload et.
4. Log dosyasına bak.
5. Server’ı kapat/aç.
6. Lecture data’nın hâlâ durduğunu kontrol et.

### Başarı kriterleri

- [ ] Recora development reload olmadan çalışıyor.
- [ ] Data root sabit.
- [ ] Loglar oluşuyor.
- [ ] Loglar sınırsız büyümeyecek şekilde yönetiliyor.
- [ ] Bir lecture hatası server’ı çökertmiyor.
- [ ] Health/readiness endpoint’i var.
- [ ] Restart sonrası eski lecture data korunuyor.

### Sorun çıkarsa

```text
Fix only Recora's long-running local runtime behavior.

Do not add Cloudflare, authentication, databases, Docker, or new product features.

The goal is:
- stable localhost service
- stable data root
- bounded logs
- clean restart
- one job failure must not crash the server

Reproduce the reported runtime issue, add a regression test where practical, and make the smallest fix.
```

### Sonraki adıma geçiş koşulu

Recora birkaç saat local açık bırakıldığında stabil kalmalı.

---

## Adım 5.2 — Cloudflare Tunnel hazırlığı

### Amaç

Recora’yı port forwarding yapmadan internet üzerinden yalnızca tanımlı hostname ile ev PC’ye yönlendirmek.

### Neden bu adım var?

Hedef kullanım:

```text
iPhone (üniversite)
        ↓
HTTPS
        ↓
Recora hostname
        ↓
Cloudflare Tunnel
        ↓
127.0.0.1:RecoraPort
        ↓
Evdeki Windows PC
```

### Ön koşullar

- Adım 5.1 tamam.
- Cloudflare hesabı hazır.
- Kullanılacak domain Cloudflare üzerinden yönetilebilir durumda veya uygun hostname çözümü mevcut.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Prepare Recora for access through Cloudflare Tunnel on Windows.

Do not attempt to automate account login or domain ownership.
Do not hardcode Cloudflare credentials into the repository.
Do not expose Recora directly through router port forwarding.

First:
1. inspect current local binding/port
2. inspect docs/RUNNING_WINDOWS.md
3. preserve localhost-only application binding if compatible with tunnel design

Add documentation and helper configuration only where safe.

Create:
docs/CLOUDFLARE_TUNNEL.md

The document must describe a minimal secure architecture:

public HTTPS hostname
    -> Cloudflare
    -> named tunnel
    -> local Recora origin on Windows

Requirements:

1. Recora should remain bound to localhost unless there is a specific technical reason otherwise.
2. Do not require opening inbound router ports.
3. Do not store tunnel token, credentials JSON, API tokens, or secrets in Git.
4. Ensure secret/config paths are ignored by Git.
5. Use environment/config placeholders only.
6. Prefer a named persistent tunnel suitable for Windows startup.
7. Provide exact verification steps:
   - tunnel connected
   - hostname resolves
   - /health reachable through hostname
8. Clearly separate:
   - steps Codex/code can perform
   - steps requiring the user to log in to Cloudflare
9. Do not add authentication yet; that is the next step.
10. Do not weaken Recora download path protections.

If a small helper script/config template improves reliability, add it, but keep it secret-free.

IMPORTANT:
Cloudflare CLI commands and config syntax can evolve.
Use the currently installed cloudflared help/version and current official Cloudflare Tunnel documentation where available rather than relying on stale assumptions.

Before edits:
- inspect repository
- list files to add/change
- state current Recora local origin URL

After edits:
- run existing tests
- provide a concise ordered manual checklist for the user
- do not fabricate successful Cloudflare account actions
- stop before authentication configuration
```

### Bu adım sonunda manuel yapacakların

Cloudflare tarafında hesap gerektiren adımları sen yapacaksın.

Genel hedef:

1. `cloudflared` kurulu mu kontrol et.
2. Cloudflare hesabına giriş yap.
3. Recora için named tunnel oluştur.
4. Örneğin:
   ```text
   recora.senin-domainin.com
   ```
   hostname’i tanımla.
5. Tunnel origin’i local Recora adresine bağla.
6. Tunnel’ı çalıştır.
7. Mobil veri üzerinden:
   ```text
   https://recora.senin-domainin.com/health
   ```
   test et.

> Bu aşamada auth henüz eklenmediyse lecture upload yapma; yalnız health erişimini doğrula ve hemen Adım 5.3’e geç.

### Test prosedürü

- iPhone Wi-Fi kapalı
- mobil data açık
- hostname açılıyor mu?
- health endpoint doğru mu?
- router’da port forwarding yok mu?
- Recora local servis çalışmayı sürdürüyor mu?

### Başarı kriterleri

- [ ] Named Tunnel kurulmuş.
- [ ] HTTPS hostname çalışıyor.
- [ ] Router inbound port açılmamış.
- [ ] Cloudflare secret/token repo içinde değil.
- [ ] Recora origin local kalıyor.
- [ ] Mobil data üzerinden health görülebiliyor.

### Sorun çıkarsa

```text
Help debug only the Recora Cloudflare Tunnel connectivity.

Do not change Recora audio/image processing.

Inspect:
- Recora local health endpoint
- cloudflared version
- local origin URL
- tunnel config template
- cloudflared logs/errors

Do not ask me to expose router ports.

Do not put any Cloudflare secret/token into source control.

Identify whether the failure is:
- Recora local service
- cloudflared process
- tunnel config
- DNS/hostname
- Cloudflare-side configuration

Make only the minimum repository/config-template changes needed.
```

### Sonraki adıma geçiş koşulu

Mobil data üzerinden Recora hostname’ine erişilebilmeli.

---

## Adım 5.3 — Cloudflare Access / authentication

### Amaç

Recora’yı internete açık anonim bir upload/download servisi olmaktan çıkarmak.

### Neden bu adım var?

Recora:

- ders sesleri
- sınıf görselleri
- kişisel arşiv

işleyeceği için yalnızca hostname gizliliğine güvenilmemelidir.

### Ön koşullar

- Tunnel çalışıyor.
- Hostname erişilebilir.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Document and support protecting Recora behind Cloudflare Access (or the current equivalent Cloudflare Zero Trust access-control mechanism) so anonymous internet users cannot reach the application.

Do not implement a duplicate custom username/password system inside Recora unless there is a strong reason.
Prefer keeping authentication at the Cloudflare edge for v1.

Requirements:

1. Create/update docs/CLOUDFLARE_ACCESS.md.
2. Explain the intended policy:
   - only the user's approved identity/account may access Recora
3. Keep Recora origin on localhost behind the tunnel.
4. Do not store Cloudflare tokens/secrets in the repository.
5. Do not bypass Access for upload/download routes.
6. Health endpoint exposure:
   - prefer protecting the whole app
   - if a health check requires different handling, document it explicitly and minimize exposure
7. Document session/login behavior expected on iPhone Safari.
8. Document how to test access from:
   - authenticated iPhone
   - private/incognito browser
   - unauthenticated device
9. Do not weaken application-level path/file validation because Access exists.
10. Keep the architecture compatible with later automation, but do not add service tokens yet.

IMPORTANT:
Cloudflare dashboard labels and policy configuration can change.
Use current official Cloudflare Access/Zero Trust documentation where possible.

Code changes should be minimal.
This is primarily an access-control/deployment step.

Before changes:
- inspect current tunnel docs
- list any code/config change actually necessary

After changes:
- run existing app tests
- give the user an exact manual verification checklist
- stop before Windows autostart
```

### Bu adım sonunda manuel yapacakların

Cloudflare dashboard tarafında:

1. Recora hostname için Access uygulaması/policy oluştur.
2. Yalnız kendi hesabını veya seçtiğin kimlik sağlayıcısını izinli yap.
3. iPhone Safari’de giriş yap.
4. Normal kullanım ekranını aç.
5. Incognito/başka browser/device ile erişmeyi dene.

Beklenen:

```text
Sen → erişim var
Anonim kullanıcı → erişim yok
```

### Test prosedürü

- yetkili kullanıcı
- yetkisiz/incognito
- download endpoint
- upload endpoint
- sonuç ekranı

### Başarı kriterleri

- [ ] Anonim erişim engelli.
- [ ] iPhone login kullanılabilir.
- [ ] Audio upload route da korumalı.
- [ ] Download route da korumalı.
- [ ] Secret repo’da yok.
- [ ] App içi path güvenliği korunuyor.

### Sorun çıkarsa

```text
Debug only the Cloudflare Access protection around Recora.

Do not add a custom Recora password system unless Cloudflare Access is proven unsuitable.

Verify:
- hostname is routed through the expected tunnel
- Access policy is applied to the full Recora hostname/app
- authenticated requests reach Recora
- unauthenticated requests are blocked before Recora
- uploads/downloads are not accidentally excluded

Do not expose secrets in logs or source files.
```

### Sonraki adıma geçiş koşulu

Recora dışarıdan yalnız senin yetkili oturumunla kullanılabilmeli.

---

## Adım 5.4 — Windows autostart: Recora

### Amaç

PC restart olduğunda Recora backend’in manuel terminal açmadan otomatik başlaması.

### Neden bu adım var?

Üniversitedeyken:

> “Evde server’ı açmayı unuttum.”

sorunu olmamalıdır.

### Ön koşullar

- Recora production-like run mode stabil.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Tasarım kararı

İlk tercih:

- basit
- geri alınabilir
- görünür/loglanabilir
- Windows-native

bir autostart yöntemi.

Codex mevcut sistemde en uygun yöntemi seçsin:

- Task Scheduler
- startup task
- uygun bir Windows service wrapper

Fakat gereksiz servis framework’ü eklenmesin.

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Make the Recora backend start automatically and reliably after Windows boot/login.

Do not configure cloudflared autostart in this step; only Recora.

Requirements:

1. Choose the simplest reliable Windows-native approach.
2. Prefer Task Scheduler or another transparent reversible mechanism unless a service is clearly superior.
3. Use the project's virtual environment/interpreter explicitly.
4. Use absolute paths.
5. Use the production-like run mode from docs/RUNNING_WINDOWS.md.
6. Ensure logs are written to the existing Recora logging location.
7. Do not require a user to keep a terminal window manually open.
8. Avoid duplicate Recora instances.
9. Document:
   - install/register
   - start
   - stop
   - restart
   - disable
   - uninstall/remove
   - inspect status/logs
10. Create safe helper scripts if useful.
11. Do not require administrator privileges unless actually necessary; state clearly if they are.
12. Do not change application features.

Create/update:
docs/WINDOWS_AUTOSTART.md

Testing checklist must include:
- restart Windows
- wait for user session/system startup as appropriate
- verify local /health
- verify no duplicate process
- verify lecture data remains accessible

Before edits:
- inspect current launcher paths
- state chosen Windows mechanism and why
- list files/commands

After edits:
- run application tests
- validate helper scripts syntactically where possible
- give exact manual steps
- stop before cloudflared autostart
```

### Bu adım sonunda manuel yapacakların

1. Autostart task/service’i kaydet.
2. PC’yi restart et.
3. Terminal açmadan bekle.
4. Tarayıcıdan local `/health` aç.
5. Task Manager/process durumuna bak.
6. Aynı backend’den iki tane açılmadığını kontrol et.

### Başarı kriterleri

- [ ] Windows restart sonrası Recora otomatik başlıyor.
- [ ] Manuel terminal gerekmiyor.
- [ ] Duplicate process yok.
- [ ] Loglara ulaşılabiliyor.
- [ ] Eski lecture data duruyor.
- [ ] Autostart kolayca disable/remove edilebiliyor.

### Sorun çıkarsa

```text
Debug only Recora's Windows autostart mechanism.

Do not modify application features.

Check:
- absolute executable paths
- virtual environment interpreter path
- working directory independence
- user permissions
- Task Scheduler/service status
- logs
- duplicate instance behavior

Make the smallest reliable Windows-native fix and update docs/WINDOWS_AUTOSTART.md.
```

### Sonraki adıma geçiş koşulu

PC reboot sonrası Recora kendiliğinden erişilebilir olmalı.

---

## Adım 5.5 — Windows autostart: cloudflared + dependency ordering

### Amaç

Tunnel’ın da restart sonrası otomatik başlaması ve Recora ile birlikte dışarıdan erişilebilir olması.

### Neden bu adım var?

Recora backend açık ama tunnel kapalıysa üniversiteden erişilemez.

### Ön koşullar

- Recora autostart stabil.
- Named tunnel stabil.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Codex Promptu

```text
Continue the Recora repository/deployment documentation.

Goal:
Make the existing Recora Cloudflare Tunnel start automatically on Windows and recover reliably after reboot/network interruptions.

Do not expose secrets in source control.

Requirements:

1. Use the currently supported cloudflared Windows service/autostart mechanism when appropriate.
2. If cloudflared itself provides an official Windows service installation path, prefer that over inventing a custom wrapper.
3. Keep named tunnel credentials outside the repository.
4. Document credential/config location without copying secrets.
5. Ensure cloudflared points to the stable local Recora origin.
6. Tunnel should recover after temporary network loss.
7. Recora and cloudflared startup ordering should not require fragile sleep commands.
8. cloudflared may start before Recora; it should recover when origin becomes ready.
9. Add a verification procedure:
   - reboot PC
   - Recora local health
   - tunnel status
   - remote hostname from mobile data
10. Add troubleshooting:
   - Recora up, tunnel down
   - tunnel up, origin down
   - DNS/access problem
11. Keep all audio/image application code untouched.

IMPORTANT:
Use current installed cloudflared capabilities/current official docs, not assumed legacy commands.

Before changes:
- inspect current tunnel setup/docs
- state the chosen autostart mechanism

After changes:
- provide exact manual registration/verification steps
- do not claim service installation succeeded unless actually verified
```

### Bu adım sonunda manuel yapacakların

1. cloudflared autostart/service kurulumunu tamamla.
2. PC restart.
3. Hiç terminal açma.
4. iPhone Wi-Fi kapalı / mobil data açık.
5. Recora hostname’i aç.

### Başarı kriterleri

- [ ] Recora restart sonrası otomatik.
- [ ] cloudflared restart sonrası otomatik.
- [ ] Remote hostname otomatik erişilebilir.
- [ ] Ağ gidip gelince tunnel toparlıyor.
- [ ] Secret repo’da yok.

### Sorun çıkarsa

```text
Debug only cloudflared Windows autostart/recovery for Recora.

Do not touch Recora media-processing code.

Determine which layer fails after reboot:
- Recora local service
- cloudflared process/service
- tunnel credential/config
- DNS/hostname
- Cloudflare Access

Use current cloudflared logs/status and make the smallest deployment fix.
```

### Sonraki adıma geçiş koşulu

PC restart sonrası hiçbir manuel işlem olmadan dışarıdan Recora açılmalı.

---

## Adım 5.6 — Windows sleep/power davranışı

### Amaç

PC açık görünürken uykuya girip Recora’yı erişilemez hale getirmesini önlemek.

### Neden bu adım var?

Recora’nın gerçek uzaktan kullanımında en kolay unutulan operasyonel risk budur.

### Ön koşullar

- Autostart tamam.
- Remote access tamam.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** Medium

### Codex Promptu

```text
Continue Recora's Windows deployment documentation.

Goal:
Document and optionally provide safe diagnostics for Windows power/sleep settings that can make Recora unavailable remotely.

Do not silently change system-wide power settings.

Requirements:

1. Add a section to docs/WINDOWS_AUTOSTART.md or create docs/POWER_AND_AVAILABILITY.md.
2. Explain that the host PC must remain awake for Recora to be reachable.
3. Provide commands/instructions to inspect:
   - active power plan
   - sleep timeout while plugged in
   - hibernation behavior if relevant
4. Do NOT automatically disable sleep/hibernate without explicit user action.
5. If adding a diagnostic endpoint/status item, keep it read-only and avoid requiring elevated permissions.
6. Explain screen-off vs system-sleep distinction.
7. Provide a manual recommended configuration for a desktop PC that remains plugged in.
8. Do not change unrelated power settings.

Before edits:
- inspect existing Windows docs
- list planned documentation changes

After edits:
- provide the user with a short manual verification checklist
- do not modify media-processing code
```

### Bu adım sonunda manuel yapacakların

Windows güç ayarlarında:

- ekranın kapanması sorun değil
- sistemin sleep’e girmemesi gerekiyor

Özellikle prize takılı desktop için uygun ayarı seç.

Sonra 30–60 dakika PC’ye dokunmadan bırak ve telefondan Recora’yı aç.

### Başarı kriterleri

- [ ] PC ekranı kapanabilse de sistem uyumuyor.
- [ ] Recora uzaktan erişilebilir kalıyor.
- [ ] Güç ayarı bilinçli/manual yapılmış.
- [ ] Kod sistem ayarını sessizce değiştirmiyor.

### Sonraki adıma geçiş koşulu

PC unattended durumdayken de Recora erişilebilir kalmalı.

---

# FAZ 6 — Dayanıklılık, mobil upload ve gerçek saha testi

---

## Adım 6.1 — Lecture processing state machine / job recovery

### Amaç

Server veya PC işlem sırasında restart olursa lecture’ın hangi aşamada kaldığını kaybetmemek.

### Neden bu adım var?

Uzun lecture:

- upload
- probe
- normalize
- split
- image align
- manifest
- archive

aşamalarından geçebilir.

Bir hata tüm lecture’ı belirsiz durumda bırakmamalıdır.

### Ön koşullar

- Current session metadata yapısı stabil.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Tasarım kararı

Database yok.

State local `session.json` / job metadata ile tutulacak.

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Make lecture processing recoverable and explicit without adding a database.

Use the existing local session/job metadata.

Define a simple processing state model, for example:

- uploaded
- probing
- probed
- normalizing
- normalized
- planning_segments
- segments_planned
- exporting_segments
- segments_exported
- aligning_visuals
- visuals_aligned
- generating_manifests
- manifests_ready
- generating_archives
- ready
- failed

Adapt names to current architecture, but keep them explicit and finite.

Requirements:

1. Persist state transitions safely.
2. Record:
   - current state
   - last successful state
   - updated_at
   - current error if any
   - retryable/non-retryable indicator if useful
3. Write session metadata atomically enough to avoid corrupt JSON on crash.
4. Use temp file + replace or another robust local-filesystem strategy.
5. On startup, detect lectures left in transient/in-progress states.
6. Do not automatically destroy them.
7. Provide safe actions:
   - retry processing from appropriate point
   - restart processing from derived files while preserving original
8. Never delete original media during recovery.
9. Derived files may be regenerated safely.
10. Avoid two simultaneous processing runs for the same lecture.
11. Do not build a generic distributed job queue.

UI:
Show:
- current state
- last error
- Retry button when appropriate

Testing:
- simulate failure during normalization
- simulate failure during segment export
- malformed/incomplete generated file
- server restart with transient state
- duplicate process request
- original remains intact

Before edits:
- inspect current session writes/process pipeline
- propose the state list
- list planned changes

After edits:
- run full tests
- demonstrate one simulated failure + retry
- stop before upload-resume work
```

### Bu adım sonunda manuel yapacakların

Gerçek lecture veya test lecture ile:

1. Processing başlat.
2. Uygun bir test ortamında server’ı process ortasında kapat.
3. Yeniden başlat.
4. Lecture status’a bak.
5. Retry yap.
6. Original’ın durduğunu doğrula.

### Başarı kriterleri

- [ ] State açık.
- [ ] Crash sonrası session bozulmuyor.
- [ ] Original korunuyor.
- [ ] Retry mümkün.
- [ ] Duplicate processing engelli.
- [ ] Failed job tüm server’ı etkilemiyor.

### Sorun çıkarsa

```text
Debug only Recora's persisted processing-state/recovery behavior.

Do not add a database or external queue.

Reproduce the crash/interruption case.

Preserve:
- original media
- deterministic derived files
- single active processing run per lecture
- atomic/safe session metadata updates

Add a regression test for the interrupted state and retry path.
```

### Sonraki adıma geçiş koşulu

İşlem yarıda kesildiğinde lecture recoverable olmalı.

---

## Adım 6.2 — Mobil upload dayanıklılığı ve progress

### Amaç

Üniversiteden mobil veri üzerinden 45–100+ MB lecture upload ederken bağlantı dalgalanırsa kullanıcı deneyiminin bozulmaması.

### Neden bu adım var?

Bu sistemin günlük gerçek kullanımında en kritik noktalarından biri mobil upload’dır.

### Ön koşullar

- Tunnel + Access stabil.
- Lecture upload API stabil.
- Job/session mantığı var.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Tasarım kararı

Önce gereksiz complexity eklenmeden ölç.

Eğer normal tek-request upload gerçek mobil testlerde yeterince stabilse, v1’de onu korumak mümkündür.

Eğer kopma/limit sorunu görülürse:

- resumable/chunked upload

eklenir.

Yani Codex önce mevcut sınırları ve gerçek ortamı analiz etsin.

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Make mobile lecture upload robust enough for real-world iPhone -> Cloudflare Tunnel -> home Windows PC use.

Do not prematurely implement a complex resumable protocol without inspecting the current limits and failure modes.

First inspect:
- current upload implementation
- expected lecture audio sizes
- image upload sizes/counts
- current Cloudflare/tunnel path
- current server/request limits
- current frontend progress behavior

Then implement the smallest robust solution.

Required user experience:

1. Show upload progress when technically feasible.
2. Disable duplicate submit.
3. Provide clear states:
   - preparing
   - uploading
   - upload complete
   - processing
   - failed
4. If upload fails:
   - do not leave a fake successful lecture
   - clearly show what failed
5. Multiple images should not require the user to manually upload each one.
6. The user still selects:
   - one audio
   - multiple photos
   once.

Robustness:

- Avoid unnecessary in-memory buffering of large files.
- Stream uploads to disk where practical.
- Enforce configurable size limits.
- Prevent a partial upload from overwriting an existing lecture.
- Preserve completed files.
- Clean or mark incomplete temp files safely.
- Do not trust client-provided total size alone.

Decision gate:

A) If current single-request multipart upload is confirmed suitable for expected file sizes and current proxy limits:
   keep it simple and improve streaming/progress/error recovery.

B) If real limits or mobile reliability make single-request upload unsuitable:
   implement a simple lecture upload session with per-file upload and resumable/chunked behavior.

If implementing chunk/resume:
- keep protocol small
- persist upload state locally
- verify chunk ordering/ranges
- verify final size
- use a finalization step
- prevent arbitrary file writes
- support retry of only failed/incomplete file/chunks
- do not create a database

IMPORTANT:
Do not hardcode stale Cloudflare upload-limit assumptions.
Use the actual current deployment behavior/documentation/configuration.

Testing:
- normal small upload
- large audio
- many images
- interrupted request
- retry
- duplicate submit
- malformed range/chunk if chunking exists
- server restart during incomplete upload
- final byte size/integrity

Before edits:
- explain whether you recommend A or B and why
- list exact changes

After edits:
- run full tests
- give an iPhone/mobile-data test checklist
- report any remaining size constraints
```

### Bu adım sonunda manuel yapacakların

Gerçek mobil test:

1. Üniversite/ev dışından mobil data.
2. Gerçek 45 MB civarı audio.
3. 5–15 fotoğraf.
4. Upload başlat.
5. Progress’i izle.
6. Mümkünse ikinci testte bağlantıyı kısa süre bozup davranışı gör.
7. Final original file size/hash uygun mu kontrol et.

### Başarı kriterleri

- [ ] Gerçek lecture mobil data üzerinden yükleniyor.
- [ ] Progress/state anlaşılır.
- [ ] Double submit yok.
- [ ] Hata “success” gibi görünmüyor.
- [ ] Partial upload başka lecture’ı bozmuyor.
- [ ] Retry davranışı kontrollü.
- [ ] Dosya bütünlüğü korunuyor.

### Sorun çıkarsa

```text
Debug only Recora's remote/mobile upload reliability.

Use the exact failing file size, browser, and failure symptom.

Do not redesign unrelated processing.

Determine whether the failure is:
- browser/client
- Cloudflare/proxy request
- FastAPI upload handling
- filesystem write
- timeout
- size limit
- interrupted connection

Implement the smallest robust fix.

If resumable/chunked upload is already present, add a regression test for the failed retry/resume path.
```

### Sonraki adıma geçiş koşulu

Gerçek lecture mobil data üzerinden güvenilir biçimde ev PC’ye ulaşmalı.

---

## Adım 6.3 — Temporary files, retention ve cleanup politikası

### Amaç

Recora’nın disk kullanımını zaman içinde kontrol altında tutmak ama ders arşivini yanlışlıkla silmemek.

### Neden bu adım var?

Haftada birçok lecture işlendiğinde:

- temp
- duplicate generated data
- ZIP
- partial upload

birikebilir.

Ancak original ve final archive varsayılan olarak güvenli olmalıdır.

### Ön koşullar

- File layout stabil.
- Archive üretimi stabil.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** Medium

### Tasarım önerisi

v1 güvenlik önceliği:

**otomatik olarak yalnız açıkça geçici dosyaları temizle.**

Original lecture media ve final archive otomatik silinmesin.

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Implement a conservative storage-retention and cleanup policy.

Primary rule:
Recora must NEVER automatically delete original lecture media or final archive files in v1.

Classify storage:

A) Protected:
- original audio
- original images
- lecture/session metadata
- final manifests
- final archive

B) Regenerable:
- processed normalized audio
- generated segments
- ChatGPT package copies
- part ZIPs

C) Temporary:
- incomplete upload chunks/temp files
- temporary FFmpeg files
- interrupted archive temp files

Requirements:

1. Create docs/STORAGE_POLICY.md.
2. Mark categories explicitly in code/config where useful.
3. Automatic cleanup may target only temporary files by default.
4. Use age-based cleanup for orphaned temp files, configurable.
5. Never cleanup files belonging to an active job.
6. Never follow symlinks or escape Recora data root.
7. Log cleanup actions.
8. Provide a dry-run cleanup command or mode if practical.
9. Optional manual action may rebuild/remove regenerable outputs later, but do not make destructive UI prominent in v1.
10. Do not auto-delete completed lecture originals.

Testing:
- old orphan temp removed
- recent temp retained
- active-job temp retained
- original never removed
- archive never removed
- path traversal/symlink safety where applicable

Before edits:
- inspect current temp/generated layout
- classify each directory
- list planned changes

After edits:
- run tests
- show a dry-run example
- stop before broad edge-case testing
```

### Bu adım sonunda manuel yapacakların

1. Storage policy dosyasını oku.
2. Original ve final archive’ın protected olduğunu doğrula.
3. Dry-run cleanup çalıştır.
4. Silineceklerin sadece temp olduğunu kontrol et.
5. Sonra gerçek cleanup testini küçük test dosyalarıyla yap.

### Başarı kriterleri

- [ ] Original otomatik silinmiyor.
- [ ] Final archive otomatik silinmiyor.
- [ ] Temp cleanup var.
- [ ] Active job korunuyor.
- [ ] Cleanup loglanıyor.
- [ ] Dry-run mümkün veya eşdeğer güvenli kontrol var.

### Sonraki adıma geçiş koşulu

Disk temizliği original arşiv için risk oluşturmamalı.

---

## Adım 6.4 — Edge-case ve regression test turu

### Amaç

Gerçek dönem başlamadan Recora’nın yaygın hata koşullarını sistematik şekilde test etmek.

### Ön koşullar

- Tüm Faz 5 ve önceki Faz 6 adımları tamam.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Codex Promptu

```text
Perform a focused Recora v1 reliability review.

Do NOT add new product features.

Read:
- docs/SCOPE.md
- docs/ARCHITECTURE.md
- manifest schema
- storage policy
- Windows/tunnel docs
- current test suite

Goal:
Find and cover practical failure cases for the actual Recora workflow.

Review/test these categories:

UPLOAD
- audio only
- audio + many images
- long filename
- Turkish characters
- duplicate filenames
- zero-byte file
- unsupported extension
- interrupted upload
- retry
- duplicate submit

AUDIO
- short lecture
- 61 minute lecture
- ~90 minute lecture
- no suitable silence near target
- very quiet recording
- already loud recording
- malformed media
- FFmpeg failure
- ffprobe failure

SEGMENTATION
- one part
- several parts
- boundary near file end
- overlap
- no gap
- final source end coverage

IMAGES
- HEIC
- JPEG
- missing EXIF
- malformed timestamp
- photo before audio
- photo after audio
- clock offset
- boundary/overlap photo

FILESYSTEM
- restart mid-processing
- partial generated file
- duplicate processing request
- temp cleanup
- protected originals
- archive rebuild

REMOTE OPERATIONS
- app restart
- tunnel restart
- network temporary loss
- unauthorized request rejected
- authenticated upload/download

SECURITY BASICS
- path traversal upload filename
- path traversal download
- arbitrary lecture id attempts
- archive unsafe path
- no secrets in repo/logs

For each issue found:
1. reproduce with a test if practical
2. make the smallest fix
3. add regression coverage
4. avoid architecture rewrites

Create:
docs/RELIABILITY_CHECKLIST.md

The checklist should distinguish:
- automated tests
- manual tests
- real-device tests

After review:
- run the full automated suite
- summarize failures fixed
- list known limitations that remain
- do not start ChatGPT/Notion integration
```

### Bu adım sonunda manuel yapacakların

Codex’in `RELIABILITY_CHECKLIST.md` içindeki manual/real-device maddelerini uygula.

Özellikle:

- gerçek iPhone
- gerçek mobil data
- gerçek 61 dk audio
- birkaç HEIC
- PC restart
- network interruption

### Başarı kriterleri

- [ ] Full test suite geçiyor.
- [ ] Critical regression yok.
- [ ] Bilinen limitation’lar dokümante.
- [ ] Security basic testleri geçiyor.
- [ ] Gerçek cihaz testleri tamam.

### Sorun çıkarsa

Her bug için toplu prompt yerine tek bug promptu kullan:

```text
Recora reliability test found one concrete bug:

[DESCRIBE BUG]

Reproduce this bug first.
Fix only this behavior.
Do not add unrelated features.
Add a regression test.
Run the full relevant test subset afterwards.
```

### Sonraki adıma geçiş koşulu

Critical/major gerçek kullanım problemi kalmamalı.

---

## Adım 6.5 — End-to-end gerçek üniversite → ev PC acceptance test

### Amaç

Recora’nın asıl kullanım senaryosunu laboratuvar dışı gerçek koşullarda doğrulamak.

### Neden bu adım var?

Bu test geçmeden “Recora günlük kullanıma hazır” sayılmamalıdır.

### Ön koşullar

- Cloudflare Tunnel
- Access
- Autostart
- Sleep ayarı
- Mobil upload reliability
- Processing pipeline
- Export

hepsi tamam.

### Önerilen model / efor

**Codex modeli:** GPT-5.6 Sol  
**Effort:** High yalnız hata analizi gerekiyorsa.

Bu adımın büyük kısmı manuel saha testidir.

### Test senaryosu

Evde:

1. PC açık.
2. Recora autostart çalışıyor.
3. cloudflared çalışıyor.
4. PC sleep’e girmiyor.
5. Sen evden çıkıyorsun.

Üniversitede:

1. Gerçek bir ders ses kaydı al.
2. Gerçek ders görsellerini çek.
3. Ders bitince Wi-Fi kullanmadan mümkünse mobil data ile Recora hostname’i aç.
4. Cloudflare Access üzerinden giriş yap.
5. Ders adı/tarih seç.
6. Raw audio + photos seç.
7. Upload başlat.
8. Upload’ın tamamlandığını doğrula.
9. Processing başlat/otomatikse izle.

Yolda:

1. Lecture sonuç ekranını aç.
2. Part 1 audio/manifest/visuals erişilebilir mi kontrol et.
3. Part 1’i indir.
4. Part 2/3 erişimini kontrol et.
5. Full Archive’ın oluştuğunu doğrula.

Evde:

1. Original hash/file size kontrolü.
2. Visual timestamps kontrolü.
3. Segment boundary kontrolü.
4. Loglarda kritik hata var mı kontrol et.

### Saha testi kayıt formu

`docs/FIELD_TEST_TEMPLATE.md` oluşturulabilir.

Örnek:

```text
Date:
Course:
Network:
Audio size:
Photo count:
Upload duration:
Upload interrupted?:
Processing result:
Part count:
Remote download OK?:
Visual timestamps OK?:
Problems:
```

### Codex Promptu

```text
Prepare Recora for its first real end-to-end field acceptance test.

Do not add features.

Create docs/FIELD_TEST_TEMPLATE.md with a concise checklist for:

HOME PRECHECK
- Recora running
- cloudflared running
- remote hostname
- Access
- no sleep

UNIVERSITY
- real audio
- real photos
- mobile upload

COMMUTE
- processing status
- part downloads
- archive availability

HOME VERIFICATION
- original integrity
- segmentation
- visual alignment
- logs

Include fields to record:
- date
- course
- audio duration
- audio size
- image count
- network type
- upload success/failure
- processing success/failure
- part count
- visual mapping issues
- notes

Do not change application behavior in this step.

After the field test, I will provide any failures separately for targeted fixes.
```

### Bu adım sonunda manuel yapacakların

Bu testin tamamını gerçek bir ders günü uygula.

Bu Faz’ın en önemli manuel testi budur.

### Başarı kriterleri

- [ ] Evden çıkarken manuel server/tunnel açma gerekmiyor.
- [ ] Üniversiteden mobil Recora açılıyor.
- [ ] Auth çalışıyor.
- [ ] Gerçek audio/photos upload oluyor.
- [ ] Processing tamamlanıyor.
- [ ] Yolda output indirilebiliyor.
- [ ] Original bozulmuyor.
- [ ] Visual timeline doğru.
- [ ] Evde ekstra audio düzenleme gerekmiyor.

### Sorun çıkarsa

Field testte her sorunu ayrı başlıkla kaydet.

Ardından:

```text
Recora field test failure:

Environment:
[DETAILS]

Expected:
[EXPECTED]

Actual:
[ACTUAL]

Relevant logs:
[PASTE SAFE LOG EXCERPT]

Fix this specific field-test failure only.

Do not redesign unrelated parts.
Reproduce where possible.
Add regression coverage.
Preserve the current Recora v1 architecture.
```

### Sonraki adıma geçiş koşulu

Gerçek ders günü senaryosu bir kez baştan sona manuel müdahale minimumuyla başarıyla tamamlanmış olmalı.

---

# FAZ 6 SONU — Acceptance Gate

Part 4’e geçmeden önce:

## Remote access

- [ ] Recora HTTPS hostname üzerinden erişiliyor.
- [ ] Port forwarding yok.
- [ ] Cloudflare Tunnel persistent.
- [ ] Anonymous access engelli.
- [ ] iPhone auth rahat.

## Windows operasyonu

- [ ] Recora restart sonrası otomatik.
- [ ] cloudflared restart sonrası otomatik.
- [ ] PC unattended durumda sleep’e girmiyor.
- [ ] Loglar bounded.
- [ ] Data root stabil.

## Upload

- [ ] Gerçek 45+ MB audio mobil data ile yüklenebiliyor.
- [ ] Çoklu foto upload çalışıyor.
- [ ] Progress/state anlaşılır.
- [ ] Hata/retry davranışı güvenli.
- [ ] Partial upload yanlış success olmuyor.

## Recovery

- [ ] Process crash sonrası lecture recoverable.
- [ ] Original korunuyor.
- [ ] Retry mümkün.
- [ ] Duplicate processing engelli.
- [ ] Session metadata bozulmuyor.

## Storage

- [ ] Temp cleanup güvenli.
- [ ] Original protected.
- [ ] Final archive protected.
- [ ] Active job cleanup dışında.

## Saha testi

- [ ] Üniversite → ev PC upload tamamlandı.
- [ ] Yolda output erişildi.
- [ ] Audio parts indirildi.
- [ ] Görsel mapping doğru.
- [ ] Full Archive hazır.
- [ ] Ekstra eve gidip manual audio edit gerekmiyor.

---

# Part 4’e aktarılacak stabil operasyon

Part 4 artık Recora çekirdeğini değiştirmek yerine ChatGPT/Notion/PACE çalışma protokolünü kuracaktır.

Part 3 sonunda günlük Recora işlemi:

```text
DERS BİTER
   ↓
iPhone
   ↓
https://recora....
   ↓
Cloudflare Access
   ↓
Audio + Photos Upload
   ↓
Ev PC Recora
   ↓
Process
   ↓
Audio Parts + Visuals + Manifest
   ↓
Part Downloads
   ↓
Full Archive
```

Part 4 bunun üstüne:

```text
Recora output
   ↓
ChatGPT Project
   ↓
Process Part
   ↓
Finalize Lecture
   ↓
MASTER_TRANSCRIPT.md
   ↓
Write Notion
   ↓
Transcript + timestamped visuals
   ↓
PACE later reads/analyzes
```

ekleyecektir.

---

# Önerilen çalışma disiplini

Bu bölümde özellikle deployment adımlarını tek tek ilerlet.

Önerilen sıra:

```text
5.1 local runtime
↓
5.2 tunnel
↓
5.3 access
↓
5.4 Recora autostart
↓
5.5 cloudflared autostart
↓
5.6 sleep
↓
6.1 job recovery
↓
6.2 mobile upload
↓
6.3 cleanup
↓
6.4 regression
↓
6.5 field test
```

Cloudflare çalışmadan autostart optimizasyonuna geçme.

Mobil upload gerçek test edilmeden chunk/resume sistemini gereksiz yere büyütme.

---

# PART 3 tamamlandığında elde edeceğin sistem

```text
UNIVERSITY / MOBILE
        ↓
Cloudflare Access
        ↓
Cloudflare Tunnel
        ↓
HOME WINDOWS PC
        ↓
Recora
        ↓
safe + recoverable upload
        ↓
processing pipeline
        ↓
timestamped multimodal packages
        ↓
mobile download while commuting
```

Bu noktada Recora teknik olarak günlük kullanıma hazırdır.

Part 4 yalnızca:

- ChatGPT proje protokolü
- transcript üretim standardı
- nihai MD
- Notion write
- görsel yerleşimi
- Notion vision-read testi
- PACE kaynak kullanımı
- son güvenlik/repo review
- final acceptance

konularını tamamlayacaktır.

---

**Dosya sonu — RECORA v1 SETUP PART 3 / 4**


# RECORA v1 — Kurulum ve Geliştirme Planı
## PART 4 / 4 — Faz 7–8
### Kapsam: ChatGPT Project protokolü → Master transcript → Notion yazımı → Görsel yerleşimi → PACE kullanımı → Final review → Acceptance

**Proje adı:** Recora  
**Sürüm hedefi:** v1  
**Bu dosyanın kapsamı:** Faz 7 ve Faz 8  
**Önceki dosya:** `RECORA_V1_SETUP_PART3.md`  
**Bu seri:** 4 / 4

---

# 0. Bu bölümün hedefi

Part 3 sonunda Recora teknik olarak günlük kullanıma hazır olmalıdır:

- üniversiteden iPhone ile erişim
- Cloudflare Access
- Cloudflare Tunnel
- evdeki Windows PC
- audio + photos upload
- processing
- audio segmentation
- visual timestamp mapping
- manifests
- ChatGPT packages
- part ZIP
- full archive
- restart recovery
- mobile download

Bu son bölüm Recora’nın **AI / arşiv / akademik workflow katmanını** tamamlar.

Bu bölüm sonunda hedef zincir:

```text
Recora output
   ↓
ChatGPT Project
   ↓
Process Part
   ↓
Part transcripts
   ↓
Finalize Lecture
   ↓
MASTER_TRANSCRIPT.md
   ↓
Write Notion
   ↓
Transcript + timestamped original visuals
   ↓
Long-term lecture archive
   ↓
PACE later reads/analyzes
```

> Önemli: Recora uygulamasının içine OpenAI API veya Notion API eklemek bu fazın zorunlu hedefi değildir. İlk stabil sürümde ChatGPT’nin bağlı Notion yetenekleri kullanılarak kullanıcı kontrollü akış tercih edilir.

---

# FAZ 7 — ChatGPT Project + Transkript + Notion Protokolü

---

## Adım 7.1 — Recora için ayrı ChatGPT Project oluştur

### Amaç

Ders transkriptlerinin genel sohbetlerden ve PACE’den ayrı, temiz bir çalışma alanında tutulması.

### Neden bu adım var?

Recora transkriptleri yüksek hacimlidir.

PACE’in ana akademik bağlamını:

- ham uzun transcript
- audio part
- görsel dosyaları
- debug mesajları

ile şişirmemek gerekir.

### Önerilen yapı

Project:

```text
RECORA
```

İçeride ders bazlı / dönem bloklu chat’ler:

```text
Web Tasarımı — Hafta 1–3
Web Tasarımı — Hafta 4–6
Bilişim Sistemleri — Hafta 1–3
...
```

Bir lecture session aynı dersin ilgili chat’inde işlenir.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** Medium varsayılan

Problemli audio, ağır teknik terminoloji veya belirsiz bölümlerde:

**GPT-5.6 Sol / High**

### Manuel yapacakların

1. Yeni ChatGPT Project oluştur:
   ```text
   RECORA
   ```
2. Bu proje içine lecture-transcription odaklı chat’ler aç.
3. PACE Project’inden ayrı tut.

### Başarı kriterleri

- [ ] RECORA Project ayrı.
- [ ] PACE ile ham transcript bağlamı karışmıyor.
- [ ] Ders bazlı chat organizasyonu hazır.

---

## Adım 7.2 — Project Instructions: Recora transcript protokolü

### Amaç

Her part’ta aynı uzun talimatı tekrar yazmamak.

### Neden bu adım var?

Recora transcript workflow’unun tutarlı olması için ChatGPT’ye şu davranışlar kalıcı verilmelidir:

- ham transcript
- hallucination yok
- belirsiz yerleri işaretle
- manifest timestamp’lerine güven
- görsel bağlamı kullan
- özetleme yapma
- overlap tekrarlarını bilinçli yönet
- global timeline’ı koru

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

Bu adım prompt/protokol tasarımı olduğu için High önerilir.

### Codex kullanılacak mı?

Bu adım ChatGPT Project ayarıdır; Codex şart değildir.

Yine de tüm protokolü repo içinde versiyonlamak için Codex’e dokümantasyon ekletebiliriz.

### Codex Promptu

```text
Continue the Recora repository.

Goal:
Create a versioned documentation file for the ChatGPT Project transcription protocol.

Create:

docs/CHATGPT_PROJECT_PROTOCOL.md

This document is NOT application code.
It is the canonical human-readable protocol for using Recora packages inside a ChatGPT Project.

Define these commands:

1. Process Part
2. Finalize Lecture
3. Write Notion

Protocol requirements:

PROCESS PART:
- Input is one Recora part package:
  - part audio
  - manifest.md
  - related visuals
- Treat manifest timestamps as authoritative for file/timeline mapping.
- Global timestamp = immutable lecture master timeline.
- Local timestamp = current audio-part timeline.
- Transcribe Turkish lecture speech faithfully.
- Do not summarize.
- Do not rewrite the lecturer into polished prose.
- Preserve meaningful false starts/repetitions only where useful for fidelity; do not invent cleanup.
- Mark uncertain words visibly.
- Use visual context to resolve technical terms when justified.
- Never invent a word solely because it appears likely from a slide.
- If visual/audio conflict, preserve audio uncertainty and note the visual evidence separately.
- Do not write to Notion during Process Part.

FINALIZE LECTURE:
- combine all part transcripts
- remove overlap duplication only
- preserve global timeline
- preserve visual markers
- resolve repeated technical terms consistently where evidence supports it
- do not summarize or convert into study notes
- produce one master Markdown transcript
- keep uncertain regions marked

WRITE NOTION:
- only after final master transcript exists
- write the finalized transcript to the target Notion lecture page
- place visuals at their corresponding visual marker/timestamp positions
- preserve image quality by using the original Recora visual files where supported
- do not substitute screenshots or recompressed images if original upload is available
- keep transcript and visuals in chronological order
- do not insert summaries unless explicitly requested

Define recommended uncertainty notation, for example:
[anlaşılmadı]
[? olası_kelime]
[belirsiz teknik terim]

Define overlap behavior:
- duplicate content from Recora part overlap must appear only once in final transcript
- do not remove legitimate repeated speech outside overlap

Define output naming:
COURSE_YYYY-MM-DD_MASTER_TRANSCRIPT.md

The protocol should be concise enough to copy into ChatGPT Project Instructions later, plus include a longer reference section if needed.

Also create:
docs/CHATGPT_PROJECT_INSTRUCTIONS_COMPACT.md

The compact file should contain only the operational instructions suitable for direct paste into Project Instructions.

Do not add API integration.
Do not change Recora processing code.

After edits:
- show both files
- ensure they do not contradict manifest semantics
- stop after documentation
```

### Bu adım sonunda manuel yapacakların

1. `docs/CHATGPT_PROJECT_INSTRUCTIONS_COMPACT.md` içeriğini RECORA Project Instructions’a yapıştır.
2. Uzun referans dosyasını projeye kaynak olarak ekleyebilirsin.
3. Bir test chat aç.

### Başarı kriterleri

- [ ] Process Part tanımlı.
- [ ] Finalize Lecture tanımlı.
- [ ] Write Notion tanımlı.
- [ ] Global/local timestamp semantics doğru.
- [ ] Ham transcript davranışı açık.
- [ ] Belirsizlik notation açık.
- [ ] Overlap duplication kuralı açık.
- [ ] Notion sadece final aşamada.

### Sorun çıkarsa

```text
Revise only docs/CHATGPT_PROJECT_PROTOCOL.md and docs/CHATGPT_PROJECT_INSTRUCTIONS_COMPACT.md.

Problem:
[DESCRIBE THE SPECIFIC PROTOCOL ISSUE]

Keep:
- raw transcript fidelity
- no summarization during transcription
- global/local timestamp semantics
- overlap-only deduplication
- visual evidence as supporting context, not permission to invent speech
- Notion write only after finalization

Do not modify application code.
```

### Sonraki adıma geçiş koşulu

Project Instructions bir test part’ında istenen davranışı üretmeli.

---

## Adım 7.3 — “Process Part” gerçek workflow testi

### Amaç

Tek Recora package’ın ChatGPT tarafından doğru transcript edilmesini doğrulamak.

### Girdi

Örneğin:

```text
part_01/audio.m4a
part_01/manifest.md
part_01/visuals/*
```

### Kullanıcı komutu

Tercihen kısa:

```text
Process Part
```

Project Instructions geri kalan davranışı belirler.

### Beklenen çıktı

Chat içinde part transcript:

```markdown
## Part 01
Global range: 00:00:00–00:23:47

[00:00:00]
...

[00:07:22 — VISUAL V001]
...

[00:14:47 — VISUAL V002]
...
```

Her cümlede timestamp gerekmez.

Öneri:

- önemli doğal bölüm değişimlerinde
- görsel marker’larında
- gerektiğinde yaklaşık dakikalık anchor’larda

timestamp tutulabilir.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** Medium

Eğer transcript kalitesi yetersiz ise aynı problemli part veya yalnız problemli kısa audio bölümü:

**High**

### Manuel yapacakların

İlk gerçek part’ta yaklaşık 5 dakikayı sesle elle karşılaştır.

Kontrol:

- kelime uyduruyor mu?
- hoca yutunca belirsiz işaretliyor mu?
- teknik terimleri görselle doğru çözüyor mu?
- manifest global/local karıştırılıyor mu?
- transcript özetleniyor mu?

### Başarı kriterleri

- [ ] Transcript ham ve sadık.
- [ ] Belirsiz audio uydurulmuyor.
- [ ] Görsel bağlam doğru kullanılıyor.
- [ ] Global timestamp doğru.
- [ ] Görsel marker doğru.
- [ ] Özetleme yok.

### Sorun çıkarsa

Project instructions’ı değil önce part input’unu ve sorunu değerlendir.

Gerekirse kısa düzeltme:

```text
Re-process this part with stricter transcription fidelity.

Do not summarize or paraphrase.
Do not infer missing speech from the slide alone.
Use [anlaşılmadı] or [? ...] when the audio does not support certainty.
Keep Recora global timestamps and visual markers unchanged.
```

### Sonraki adıma geçiş koşulu

İlk gerçek part transcript kalitesi tatmin edici olmalı.

---

## Adım 7.4 — Part transcript ara-formatını standardize et

### Amaç

Part 1, Part 2, Part 3 çıktılarının daha sonra problemsiz birleştirilebilmesi.

### Neden bu adım var?

Her part farklı formatta yazılırsa Finalize Lecture aşaması daha kırılgan olur.

### Önerilen format

```markdown
# RECORA PART TRANSCRIPT

Course: Web Tasarımı
Date: 2026-09-28
Part: 02
Global range: 00:23:37–00:47:13

---

[00:23:37]
...

[00:31:16 — VISUAL V004]
...

[00:42:05]
...
```

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** Medium

### Codex Promptu

```text
Continue the Recora repository documentation.

Goal:
Define a stable intermediate Markdown format for ChatGPT-generated part transcripts.

Create:
docs/PART_TRANSCRIPT_FORMAT.md

Requirements:

Header fields:
- course
- lecture date
- lecture id if available
- part index
- global range

Body:
- transcript in chronological order
- global timestamp anchors
- visual markers using stable visual IDs
- uncertainty notation

Define visual marker syntax:

[VISUAL V001 — 00:12:34]

or another single canonical syntax.

Define uncertainty syntax:
[anlaşılmadı]
[? candidate]

Define that:
- timestamps in transcript output are GLOBAL unless explicitly labeled otherwise
- local timestamps are input/navigation aids, not the canonical transcript timeline
- overlap duplicate text may remain temporarily in individual part transcripts and is removed only during Finalize Lecture

Do not include study notes, summaries, or interpretations.

Also include one small example.

Do not modify application code.
```

### Bu adım sonunda manuel yapacakların

Project Instructions veya workflow promptunda bu formatı referansla.

İlk 2 part’ın aynı formatta çıktığını kontrol et.

### Başarı kriterleri

- [ ] Her part aynı header.
- [ ] Transcript canonical timeline = global.
- [ ] Visual marker syntax sabit.
- [ ] Uncertainty syntax sabit.
- [ ] Ara çıktıda özet yok.

### Sonraki adıma geçiş koşulu

Birden fazla part tutarlı biçimde aynı ara-formatta üretiliyor olmalı.

---

## Adım 7.5 — “Finalize Lecture” protokolü

### Amaç

Tüm part transcriptlerini tek master transcript’e birleştirmek.

### Neden bu adım var?

Final transcript:

- overlap tekrarlarından temiz
- tek global timeline
- görseller kronolojik
- teknik terimler tutarlı
- ham anlatım korunmuş

olmalıdır.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

Bu aşamada bütün lecture bağlamı birleştirildiği için High önerilir.

### Finalize komutu

```text
Finalize Lecture
```

### Beklenen davranış

ChatGPT:

1. tüm part transcriptlerini alır
2. Recora manifest aralıklarını kontrol eder
3. yalnız overlap kaynaklı duplicate text’i kaldırır
4. global timestamp sırasını korur
5. visual marker’ları tekilleştirir
6. belirsiz transcript’i sebepsiz kesinleştirmez
7. özet çıkarmaz
8. nihai `.md` üretir

### Master dosya adı

```text
Web_Tasarimi_2026-09-28_MASTER_TRANSCRIPT.md
```

### Master transcript önerilen yapı

```markdown
# Web Tasarımı — 28.09.2026

Lecture ID: ...
Duration: 01:01:04

---

## Transcript

[00:00:00]
...

[VISUAL V001 — 00:07:22]

...

[VISUAL V002 — 00:14:47]

...

[00:23:42]
...

```

### Codex Promptu

```text
Continue the Recora repository documentation.

Goal:
Define the canonical master transcript format and finalization rules.

Create:
docs/MASTER_TRANSCRIPT_FORMAT.md

Rules:

1. One master transcript per lecture session.
2. Canonical timeline uses Recora GLOBAL timestamps.
3. Merge part transcripts chronologically.
4. Remove duplicate transcript caused by configured audio overlap.
5. Do NOT remove genuine repeated speech outside overlap.
6. Keep visual markers exactly once at their global timestamps.
7. Preserve uncertainty markers.
8. Do not summarize, restructure into notes, or polish lecturer speech.
9. Minor punctuation/readability normalization is allowed only if it does not change meaning.
10. Technical spelling may be normalized when evidence from audio/visual/course context is sufficient.
11. If evidence remains uncertain, preserve uncertainty.

Header:
- course
- date
- lecture id
- master duration

Visual marker canonical syntax:
[VISUAL V001 — HH:MM:SS]

Output filename convention:
<COURSE_SAFE>_<YYYY-MM-DD>_MASTER_TRANSCRIPT.md

Also define a finalization checklist:
- part coverage complete
- no timeline gaps caused by missing part
- overlap duplicate removed
- visuals present
- uncertainties preserved

Do not add AI API or application code.
```

### Bu adım sonunda manuel yapacakların

İlk full lecture için:

1. `Finalize Lecture`
2. MD dosyasını indir.
3. Part boundary noktalarını kontrol et.
4. Overlap tekrarları gitmiş mi bak.
5. Görsel marker sırası doğru mu kontrol et.

### Başarı kriterleri

- [ ] Tek master MD oluştu.
- [ ] Part overlap duplicate yok.
- [ ] Genuine repeated speech korunmuş.
- [ ] Global timeline monoton/doğru.
- [ ] Visual markers doğru.
- [ ] Ham transcript karakteri korunmuş.
- [ ] Belirsizlikler korunmuş.

### Sorun çıkarsa

```text
Re-finalize this lecture.

The previous finalization incorrectly:
[DESCRIBE ISSUE]

Use Recora global timestamps and part ranges as authoritative.
Remove only overlap-induced duplicate transcript.
Do not summarize.
Do not remove genuine repetition.
Do not turn uncertain audio into certain wording.
Keep visual markers at their exact global timestamps.
```

### Sonraki adıma geçiş koşulu

Master transcript gerçek lecture arşivi olarak saklanabilir kalitede olmalı.

---

## Adım 7.6 — İndirilebilir master MD arşiv standardı

### Amaç

Notion’dan bağımsız kalıcı transcript kopyası tutmak.

### Neden bu adım var?

Notion tek kaynak olmamalı.

Her lecture için indirilebilir master MD:

- taşınabilir
- versiyonlanabilir
- gerektiğinde PACE’e doğrudan verilebilir
- Notion export/import bağımsızlığı sağlar

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** Medium

### Manuel workflow

Finalize Lecture sonrası:

1. ChatGPT master MD dosyasını üretir.
2. Kullanıcı indirir.
3. Recora Full Archive içine sonradan manuel eklenebilir veya ayrı akademik arşivde saklanabilir.

### Opsiyonel ileri v1.1

Recora sonuç ekranına:

```text
Upload finalized transcript
```

alanı eklenebilir.

Ama v1 için zorunlu değildir.

### Başarı kriterleri

- [ ] Her lecture’ın bağımsız master MD kopyası var.
- [ ] Notion silinse bile transcript elde.
- [ ] Filename standardı tutarlı.

---

## Adım 7.7 — Notion lecture page yapısını belirle

### Amaç

Her lecture session için tek, okunabilir, multimodal Notion sayfası.

### Önerilen Notion yapısı

Ders bazlı bir ana alan altında:

```text
Web Tasarımı
├── Week 1 — 21.09.2026
├── Week 2 — 28.09.2026
├── Week 3 — 05.10.2026
...
```

Her lecture page:

```text
Title
Course
Date
Week
Duration
Lecture ID

Transcript
  timestamped text
  visuals in chronological positions
```

### Neden database?

İstersen Notion database kullanmak ileride PACE açısından avantajlı olur.

Örnek properties:

- Course
- Date
- Week
- Duration
- Lecture ID
- Transcript Status
- Visual Count

Ama v1’de database zorunlu değil.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** Medium

### Manuel yapacakların

İlk Notion yapısını seç:

**A)** Ders başına ana sayfa + subpages  
veya  
**B)** Lecture database

Uzun vadede **database** daha güçlü, ama sade istersen subpage de yeterli.

### Başarı kriterleri

- [ ] Her lecture tek sayfa.
- [ ] Title/date/course açık.
- [ ] Transcript ve visuals aynı sayfada.
- [ ] Ham transcript ile study notes karışmıyor.

---

## Adım 7.8 — “Write Notion” protokolü

### Amaç

Master transcript + original visuals’ı doğru kronolojik noktalara Notion’a geçirmek.

### Neden bu adım var?

Manuel copy/paste ve görsel ekleme günlük workflow’u sürdürülemez hale getirir.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Kullanıcı komutu

```text
Write Notion
```

### Beklenen davranış

ChatGPT:

1. hedef lecture page’i bulur veya oluşturur
2. master transcript’i yazar
3. `[VISUAL Vxxx — HH:MM:SS]` marker’larını bulur
4. Recora package/full archive içindeki ilgili original visual dosyayı kullanır
5. görüntüyü marker noktasına yerleştirir
6. kronolojiyi korur
7. görüntüyü mümkün olduğunca original kaliteyle upload eder
8. transcript dışında özet eklemez
9. işlem sonunda sayfayı tekrar okuyup doğrular

### Codex Promptu

```text
Continue the Recora repository documentation.

Goal:
Define the Notion write protocol for finalized lectures.

Create:
docs/NOTION_WRITE_PROTOCOL.md

The protocol assumes ChatGPT has:
- finalized master transcript
- Recora visual files
- visual IDs/timestamps
- access to the user's target Notion workspace/page/database

Rules:

1. Never write partial part transcripts to the final lecture page.
2. Write only after Finalize Lecture.
3. Create or update exactly one target lecture page.
4. Preserve chronological transcript order.
5. At each canonical visual marker:
   [VISUAL Vxxx — HH:MM:SS]
   place the matching original visual file in that location.
6. Prefer original Recora visual file upload.
7. Do not recompress/convert unless required for Notion compatibility.
8. If conversion is required:
   - preserve original file separately
   - document that the Notion copy is converted
9. Do not invent a visual if source file is missing.
10. If a visual upload fails:
    - keep the transcript marker
    - report the failed visual ID
    - do not silently omit it
11. Do not add lecture summary/study notes unless explicitly requested.
12. After writing, re-fetch/re-read the page and verify:
    - title
    - transcript presence
    - visual count
    - visual order
    - final transcript tail exists
13. Avoid duplicate page creation on retry.
14. Prefer idempotent update behavior when possible.

Define a verification checklist and failure-retry protocol.

Do not add Notion API integration to Recora application code.
This file documents the ChatGPT-side workflow.
```

### Bu adım sonunda manuel yapacakların

İlk lecture:

1. `Write Notion`
2. Notion sayfasını aç.
3. Transcript başlangıç/orta/son kontrol et.
4. Görsel sayısını Recora visual count ile karşılaştır.
5. Görseller doğru yaklaşık noktalarda mı bak.
6. Duplicate page oluşmadığını kontrol et.

### Başarı kriterleri

- [ ] Tek lecture page.
- [ ] Full transcript var.
- [ ] Görseller doğru sırada.
- [ ] Visual count doğru.
- [ ] Original kalite korunmuş veya dönüşüm açıkça belirtilmiş.
- [ ] Partial transcript yazılmıyor.
- [ ] Retry duplicate page oluşturmuyor.

### Sorun çıkarsa

```text
Repair the existing Notion lecture page for this finalized Recora lecture.

Do not create a duplicate page.

Use the master transcript and Recora visual IDs/timestamps as authoritative.

Problem:
[DESCRIBE ISSUE]

Fix only the missing/misplaced content.
Then re-read the Notion page and verify:
- transcript completeness
- visual count
- visual order
- final transcript ending
```

### Sonraki adıma geçiş koşulu

İlk lecture transcript + visuals Notion’a manuel düzeltme olmadan doğru aktarılmalı.

---

## Adım 7.9 — Notion’daki görselleri tekrar okuyabilme testi

### Amaç

Gelecekte PACE’in Notion lecture page’inden transcript + görselleri birlikte analiz edip edemeyeceğini doğrulamak.

### Neden bu adım var?

Mimari açısından kritik soru:

> ChatGPT/Notion connector, sayfadaki gömülü görseli daha sonra gerçek vision input olarak kullanabiliyor mu?

Bunu varsaymak yerine test et.

### Test senaryosu

Notion lecture page’de belirgin bir slide/görsel olsun.

Örneğin görselde:

```text
Client-Server Architecture
```

gibi kolay doğrulanabilir text veya diagram.

Yeni/temiz bir ChatGPT context’inde:

- ilgili Notion page’i getir
- sadece transcript metninden çıkmayacak bir görsel detayı sor

Örneğin:

```text
Bu lecture sayfasındaki 00:31:16 görselinin başlığında ne yazıyor?
```

### Beklenen sonuçlar

#### A — Vision gerçekten çalışıyor

Harika.

PACE daha sonra:

```text
Notion lecture page
→ transcript
→ embedded visuals
→ multimodal analysis
```

yapabilir.

#### B — Connector yalnız image block/reference görüyor

Bu durumda mimari bozulmaz.

PACE gerektiğinde:

- Recora Full Archive
- ayrı visual files
- veya transcript MD + visuals

kaynağını kullanır.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** Medium

### Manuel yapacakların

Bu testi en az 2 farklı görselle yap.

Sonucu dokümante et:

```text
NOTION_EMBEDDED_IMAGE_VISION = YES / NO / PARTIAL
```

### Codex Promptu

```text
Continue the Recora repository documentation.

Create:
docs/NOTION_VISION_TEST.md

Document a repeatable manual test for determining whether the connected ChatGPT/Notion workflow can actually inspect embedded lecture images, rather than only seeing an image block/reference.

The test must:

1. use a finalized lecture page
2. choose a visual with a detail not duplicated in nearby transcript text
3. ask for that exact visual detail
4. test at least two images
5. classify result as:
   - YES
   - NO
   - PARTIAL/INCONSISTENT

Document fallback architecture:

If YES:
PACE may use Notion lecture pages as multimodal source.

If NO/PARTIAL:
Notion remains the transcript/index source, while original Recora visual files/full archives remain the authoritative visual source.

Do not modify application code.
Do not assume the result in advance.
```

### Başarı kriterleri

- [ ] Test yapıldı.
- [ ] Sonuç dokümante.
- [ ] Sistem bu yeteneğe bağımlı değil.
- [ ] Fallback belli.

### Sonraki adıma geçiş koşulu

PACE’in görsel kaynak stratejisi netleşmiş olmalı.

---

## Adım 7.10 — PACE için lecture-source kullanım protokolü

### Amaç

PACE’in Recora çıktılarını nasıl kullanacağını belirlemek ama PACE içine ham transcript workflow’unu taşımamak.

### Neden bu adım var?

PACE:

- transcript üretmez
- audio segmentleme yapmaz
- lecture upload yönetmez

PACE yalnız finalized academic source kullanır.

### PACE kaynak önceliği

Önerilen:

```text
1. Notion finalized lecture page
2. MASTER_TRANSCRIPT.md
3. Recora visuals / Full Archive
4. Raw audio yalnız gerektiğinde
```

### PACE örnek sorguları

```text
Web Tasarımı 4. hafta hocanın responsive design konusunda söylediği her şeyi çıkar.
```

```text
1–6. haftalarda hocanın sınav için önemli dediği noktaları kaynak göstererek bul.
```

```text
Bu slide ile hocanın aynı anda anlattıklarını birlikte değerlendir.
```

### Önerilen model / efor

PACE ağır analizlerinde:

**GPT-5.6 Sol / High**

### Codex Promptu

```text
Continue the Recora repository documentation.

Create:
docs/PACE_SOURCE_PROTOCOL.md

Purpose:
Define how an external academic analysis system such as PACE should consume finalized Recora lecture data.

PACE must NOT become the transcription pipeline.

Source priority:

1. Finalized Notion lecture page
2. Master transcript Markdown
3. Recora original visual files/full archive
4. Raw audio only when needed for verification

Rules:

- Never treat partial part transcript as final course evidence when a master transcript exists.
- Preserve lecture date/week/course identity.
- When making claims from transcript, prefer timestamp references.
- When using visual evidence, identify the visual/timestamp.
- Distinguish:
  - lecturer statement
  - slide content
  - PACE/AI interpretation
- Do not silently merge slide text with lecturer speech as if both were spoken.
- If transcript contains uncertainty marker, preserve that uncertainty in downstream analysis.
- Prefer finalized lecture sources over chat memory.

Define examples for:
- topic extraction
- exam-emphasis search
- week comparison
- slide + transcript joint analysis

Do not modify PACE itself.
Do not modify Recora application code.
```

### Bu adım sonunda manuel yapacakların

PACE planında Recora’yı ayrı source layer olarak not et.

Henüz otomatik entegrasyon şart değil.

### Başarı kriterleri

- [ ] PACE finalized source kullanıyor.
- [ ] Partial transcript kaynak sayılmıyor.
- [ ] Audio en son doğrulama katmanı.
- [ ] Slide text ile spoken transcript ayrımı korunuyor.

---

# FAZ 8 — Son stabilizasyon, güvenlik ve acceptance

---

## Adım 8.1 — Repository-wide code review

### Amaç

Recora v1’in tamamını final kullanımdan önce teknik olarak gözden geçirmek.

### Önerilen model / efor

**Model:** GPT-5.6 Sol  
**Effort:** High

### Codex Promptu

```text
Perform a final repository-wide review of Recora v1.

This is a stabilization pass, NOT a redesign.

Read:
- docs/SCOPE.md
- docs/ARCHITECTURE.md
- all deployment/storage/manifest protocol docs
- application code
- tests

Review for:

ARCHITECTURE
- scope creep
- unnecessary abstraction
- accidental database/cloud/AI dependencies

SECURITY
- upload path traversal
- download path traversal
- archive zip-slip/path issues
- unsafe subprocess usage
- shell=True
- user-controlled command strings
- secrets/tokens committed
- secrets in logs
- arbitrary file download
- unsafe temp handling

FILESYSTEM
- original media immutability
- atomic session writes
- cleanup safety
- Windows paths
- Unicode/Turkish filenames
- long path problems where practical

AUDIO
- duration preservation
- no silence deletion
- overlap correctness
- final source-end coverage
- FFmpeg error handling

VISUAL TIMING
- EXIF ambiguity
- clock offset
- global/local arithmetic
- overlap ownership

REMOTE
- localhost origin
- Cloudflare docs
- Access expectations
- autostart/recovery docs

RELIABILITY
- duplicate processing
- crash/retry
- partial upload
- temp cleanup
- archive rebuild

DEPENDENCIES
- unused packages
- unpinned/poorly constrained packages where important
- known unnecessary heavy dependencies

CODE QUALITY
- dead code
- duplicated logic
- unclear configuration
- hidden constants
- missing tests around critical invariants

Rules:

1. Do not rewrite working modules merely for style.
2. Fix concrete issues only.
3. For each material fix, add/adjust tests.
4. Preserve v1 scope.
5. Do not add OpenAI API or Notion API.
6. Do not introduce Docker/database/frontend frameworks.
7. Keep Windows-first behavior.

Create:
docs/FINAL_REVIEW.md

Include:
- issues found
- issues fixed
- known limitations
- deferred v1.1 ideas

After changes:
- run the complete automated test suite
- report pass/fail counts
- report any manual tests still required
```

### Bu adım sonunda manuel yapacakların

`FINAL_REVIEW.md` oku.

Özellikle:

- known limitations
- deferred v1.1
- manual tests required

kısımlarını kontrol et.

### Başarı kriterleri

- [ ] Critical security bug yok.
- [ ] Original immutability korunuyor.
- [ ] Test suite geçiyor.
- [ ] Scope creep yok.
- [ ] Secret repo’da yok.
- [ ] Bilinen limitation’lar açık.

### Sorun çıkarsa

Final review’da çıkan büyük problemi ayrı promptla çöz; toplu rewrite yaptırma.

---

## Adım 8.2 — Final acceptance test: teknik + ChatGPT + Notion

### Amaç

Recora v1’in bütün zincirini tek gerçek lecture ile baştan sona doğrulamak.

### Önerilen model / efor

**Codex:** GPT-5.6 Sol / High yalnız bug varsa  
**ChatGPT transcript:** Sol / Medium  
**Finalize/Notion:** Sol / High

### Gerçek test zinciri

## A. Ders sırasında

```text
1. Audio kaydını başlat.
2. Gerekli ekran/tahta fotoğraflarını çek.
3. Dersi bitir.
```

## B. Üniversiteden

```text
1. Recora hostname’i aç.
2. Access login.
3. Course/date.
4. Raw audio.
5. Photos.
6. Upload.
```

## C. Recora

```text
upload
↓
probe
↓
normalize
↓
segment
↓
EXIF
↓
clock correction
↓
global timestamps
↓
part mapping
↓
manifest
↓
packages
↓
archives
```

## D. Yolda ChatGPT

```text
Part 1 + visuals + manifest
→ Process Part

Part 2
→ Process Part

Part 3
→ Process Part
```

## E. Finalize

```text
Finalize Lecture
```

İndir:

```text
MASTER_TRANSCRIPT.md
```

## F. Notion

```text
Write Notion
```

## G. Verify

Notion:

- title
- date
- transcript start
- transcript middle
- transcript end
- visual count
- visual order
- no duplicate lecture page

## H. Archive

Elinde bulunmalı:

```text
Recora Full Archive
MASTER_TRANSCRIPT.md
Notion lecture page
```

### Acceptance kayıt şablonu

Codex’e:

```text
Create docs/FINAL_ACCEPTANCE_TEMPLATE.md for Recora v1.

It must cover one complete real lecture from capture to archive:

CAPTURE
- audio duration
- photo count

REMOTE UPLOAD
- mobile network
- upload success
- authentication

PROCESSING
- probe
- normalization
- segmentation
- visual timing
- manifest
- archive

CHATGPT
- all parts processed
- transcript quality spot-check
- overlap deduplication
- master transcript generated

NOTION
- page created/updated
- transcript complete
- visual count
- visual order
- no duplicate page

ARCHIVE
- full archive exists
- master MD exists
- originals preserved

FINAL RESULT:
PASS / PASS WITH MINOR ISSUES / FAIL

KNOWN ISSUES:
...

Do not change application code.
```

### Başarı kriterleri

Recora v1 **PASS** sayılması için:

- [ ] Üniversiteden remote upload başarılı.
- [ ] Eve gitmeden processing tamam.
- [ ] Audio part’ları doğru.
- [ ] Visual timestamp’ler doğru.
- [ ] ChatGPT part transcriptleri üretildi.
- [ ] Finalize Lecture başarılı.
- [ ] MASTER_TRANSCRIPT.md indirildi.
- [ ] Write Notion başarılı.
- [ ] Notion transcript tam.
- [ ] Görseller doğru sırada.
- [ ] Full Archive var.
- [ ] Original media korunmuş.
- [ ] Eve gidince audio düzenleme gerekmemiş.

---

## Adım 8.3 — v1 freeze

### Amaç

Sistem çalıştıktan sonra scope creep’i durdurmak.

### Neden bu adım var?

Ders dönemi başladıktan sonra Recora’nın sürekli yeni özellik eklenen bir projeye dönüşmesi günlük workflow’u riske atar.

### v1 freeze sonrası yalnızca

- bug fix
- security fix
- compatibility fix
- gerçek kullanım friction fix

yap.

### v1.1 için bekleyebilecek fikirler

Örnek:

- otomatik course preset
- otomatik notification
- finalized transcript’i Recora archive içine geri upload
- doğrudan Notion API
- ChatGPT API automation
- local Whisper alignment
- OCR
- slide title extraction
- automatic lecture summary
- PWA/share-sheet
- automatic background sync
- duplicate slide detection

Bunları v1 stabil olmadan ekleme.

### Codex Promptu

```text
Recora v1 has passed final acceptance.

Create:
docs/V1_FREEZE.md

Document:

1. current v1 feature set
2. invariants
3. supported daily workflow
4. what changes are allowed during the semester:
   - bug fixes
   - security fixes
   - compatibility fixes
   - high-impact friction fixes
5. what must be deferred to v1.1 unless critical
6. known limitations
7. backup/export expectations

Do not add features.
Do not refactor working code.
This is a release freeze document.
```

### Bu adım sonunda manuel yapacakların

Recora repo/tag/version için:

```text
v1.0
```

gibi bir release noktası oluşturabilirsin.

Git kullanıyorsan commit/tag mantıklı.

### Başarı kriterleri

- [ ] v1 scope frozen.
- [ ] Ders döneminde gereksiz geliştirme baskısı yok.
- [ ] Bugfix dışında çekirdek akış stabil.

---

# RECORA v1 TAM SİSTEM MİMARİSİ

```text
                    UNIVERSITY
                        │
                        │ raw audio + photos
                        ▼
                    iPhone
                        │
                        │ HTTPS
                        ▼
               Cloudflare Access
                        │
                        ▼
               Cloudflare Tunnel
                        │
                        ▼
               HOME WINDOWS PC
                        │
                        ▼
                     RECORA
                        │
          ┌─────────────┼─────────────┐
          │             │             │
          ▼             ▼             ▼
       Audio          Photos        Session
       Probe           EXIF         Metadata
          │             │             │
          ▼             ▼             │
    Normalization   Capture Time      │
          │             │             │
          ▼             ▼             │
     Segmentation   Clock Offset       │
          │             │             │
          ▼             ▼             │
     Audio Parts   Global Timestamp    │
          │             │             │
          └──────┬──────┘             │
                 ▼                    │
           Part Assignment            │
                 │                    │
                 ▼                    │
              Manifest ◄──────────────┘
                 │
                 ▼
        ChatGPT Part Packages
                 │
         ┌───────┴────────┐
         ▼                ▼
      Part ZIP       Full Archive
         │
         ▼
       iPhone
         │
         ▼
   ChatGPT RECORA Project
         │
         ▼
      Process Part
         │
         ▼
   Part Transcripts
         │
         ▼
    Finalize Lecture
         │
         ▼
 MASTER_TRANSCRIPT.md
         │
         ▼
      Write Notion
         │
         ▼
 Transcript + Visuals
         │
         ▼
       NOTION
         │
         ▼
       PACE
```

---

# Günlük minimum kullanıcı eforu

## Derste

```text
Record
+
gerektiğinde fotoğraf
```

## Ders sonrası / yolda

```text
Recora aç
→ audio + photos seç
→ upload
```

Gerekirse:

```text
audio start / clock correction
```

Sonra:

```text
Process
```

ChatGPT’de:

```text
Process Part
Process Part
Process Part
Finalize Lecture
Write Notion
```

Bu kadar.

---

# Model / efor özeti

## Codex geliştirme

### Medium yeterli

- basit UI
- dokümantasyon
- deterministic file layout
- küçük endpoint
- basit export

### High tercih et

- audio processing
- segmentation
- timestamp arithmetic
- recovery
- Cloudflare/Windows deployment
- security review
- final integration fixes

## ChatGPT lecture workflow

### Process Part

**GPT-5.6 Sol / Medium**

### Problemli audio

**GPT-5.6 Sol / High**

### Finalize Lecture

**GPT-5.6 Sol / High**

### Write Notion

**GPT-5.6 Sol / High**

### PACE sonradan çok haftalı analysis

**GPT-5.6 Sol / High**

---

# Recora v1’in başarı tanımı

Recora başarılıdır eğer:

> Ders bittikten sonra eve gidip Audacity/LosslessCut açmadan, iPhone’dan ham audio ve fotoğrafları yükleyip yolda ChatGPT transcriptini başlatabiliyor ve eve varmadan veya kısa süre sonra finalized transcript + görselleri Notion’a aktarabiliyorsan.

Teknik özellik sayısı başarı kriteri değildir.

**Günlük sürtünmenin minimum olması başarı kriteridir.**

---

# 4 parçalık setup serisinin özeti

## PART 1

```text
Faz 0–2
Project scaffold
Local UI
Upload
ffprobe
Normalization
Segmentation
```

## PART 2

```text
Faz 3–4
EXIF
Audio start
Clock offset
Global/local timeline
Manifest
ChatGPT packages
ZIP/archive
Mobile results
```

## PART 3

```text
Faz 5–6
Cloudflare Tunnel
Access
Windows autostart
Sleep
Recovery
Mobile upload reliability
Cleanup
Field test
```

## PART 4

```text
Faz 7–8
ChatGPT Project
Process Part
Finalize Lecture
MASTER_TRANSCRIPT.md
Write Notion
Notion vision test
PACE source protocol
Final review
Acceptance
v1 freeze
```

---

# Son not

Recora’nın çekirdek felsefesi:

```text
Deterministic work → Recora
Language/vision reasoning → ChatGPT
Long-term archive → Notion + MD + Recora Archive
Academic analysis → PACE
```

Bu ayrım v1 boyunca korunmalıdır.

---

**Dosya sonu — RECORA v1 SETUP PART 4 / 4**
