# TESLA 55S906BUS — офлайн APK dependency audit и staging-копия

**LAB ONLY / НЕ ПРОШИВАТЬ / NOT FLASHABLE.** Workflow исследует исходный образ read-only. При прямых конфигурационных ссылках staging копии не создаёт; только если все проверки проходят, может создать отдельную лабораторную копию `system.img`. Исходный BIN, исходный logical `system.img` и сам телевизор не изменяются.

## Ограниченная область staging

Только три Package ID присутствуют в утверждённом offline staging scope, поскольку владелец сообщил, что эти приложения уже удалены с работающего телевизора:

- Netflix — `com.netflix.ninja`
- Prime Video — `com.amazon.amazonvideo.livingroom`
- YouTube TV — `com.google.android.youtube.tv`

Это разрешение действует **только для одноразовой лабораторной копии logical system**. Оно не разрешает удалять APK из исходного BIN, из production firmware или с работающего телевизора. Ни один другой APK-кандидат не входит в этот staging scope.

## Что делает workflow

1. Проверяет 37 томов RAR5, тест архива и SHA-256 исходного MStar BIN.
2. Извлекает logical `system.img` и `vendor.img` для read-only анализа.
3. Проверяет APK identity, путь, размер и SHA-256 каждого из трёх указанных пакетов.
4. Проверяет наличие защищённых Android TV/OEM/Google/MediaTek пакетов.
5. Сканирует файлы system и vendor на прямые текстовые, бинарные и DEX-ссылки на три Package ID.
6. Если обнаружена хотя бы одна прямая ссылка, размер/хэш не совпал, protected package отсутствует или layout неоднозначен — workflow записывает статус `BLOCKED`, публикует dependency-отчёт и штатно завершает аудит; system image не копируется и не монтируется для записи.
7. Только при нуле прямых ссылок копирует оригинальный `system.img` в `staging/system_trimmed.img` и удаляет точные APK-каталоги только из этой копии.
8. Повторно проверяет файловую систему, отсутствие трёх целевых Package ID и наличие protected keep-list.

Сканирование выполняется на `system` / `vendor`, смонтированных `ro,noload`. Изменения разрешены только внутри отдельной staging-копии, никогда — в исходной файловой системе.

## Что workflow не доказывает

- Нулевой результат статического сканера не доказывает отсутствие JNI, reflection, binder, RPC, динамических intent или иных runtime dependencies.
- Проверка ext4/e2fsck не доказывает загрузку Android на реальном телевизоре.
- Не выполняются пересборка `super.bin` или полного MStar BIN, AVB signing, создание USB UPDATE, запись разделов или проверка OEM update verifier.
- Нет функционального теста на точной ревизии платы и нет испытания восстановления после потери питания.

## Артефакты

- `TESLA_S906_PACKAGE_DEPENDENCY_AUDIT_NOT_FLASHABLE.zip` — отчёты и документация; **staged system image в ZIP не включён**.
- При прямых ссылках: только `trim-reports/TRIM_STAGING_BLOCKED.json` и read-only dependency report; staged image отсутствует.
- Только если статические ссылки отсутствуют: `staging/system_trimmed.img` — disposable lab copy; `staging/SHA256SUMS.txt` — её SHA-256; `APK_REMOVAL_STAGE_VERIFICATION.json` — перечень лабораторных изменений.

Имя GitHub Actions artifact: `TESLA-S906-dependency-audit-NOT-FLASHABLE`.

## Защищённые функции

Live TV, tuner, channel database, EPG, HDMI/CEC/ARC, USB, Ethernet, Wi-Fi, Bluetooth stack, пульт, 4K60/HDR, MediaCodec/OMX, GPU/HWC, PQ/AQ, FRC/MEMC, аудио/Dolby/DTS, Widevine/HDCP, Google Cast, OEM Cast/iCasting, OEM local media, recovery, Secure Boot/AVB, сертификаты, tvconfig/tvcertificate, NVRAM, factory data и panel calibration остаются вне изменений.

CleanYourTV, текущий HOME resolver, отключённое состояние Android TV Home и пользовательский список удалённых приложений не изменяются этой процедурой.

## Выпуск прошивки

Оба режима установки из `INSTALLATION_MODES_RU.md` и `install-mode-policy.json` остаются выключенными. OEM signing/update verifier, восстановление, power-loss recovery и функциональные испытания не подтверждены. Штатный MStar script не используется, поскольку он изменяет GPT и userdata.

**USB UPDATE / recovery image не выпущен. Текущий firmware status: NO-GO / NOT FLASHABLE.**
