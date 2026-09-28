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
