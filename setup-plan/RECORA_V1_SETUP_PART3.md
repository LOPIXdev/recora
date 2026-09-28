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
