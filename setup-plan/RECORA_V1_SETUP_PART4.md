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
