# TESLA 55S906BUS — Lite firmware investigation

## Главная цель

Максимально быстрая и лёгкая система: минимальная ненужная фоновая нагрузка на RAM/CPU/GPU, быстрый запуск и интерфейс, отсутствие рекламы и ненужных предустановленных приложений. **CleanYourTV (com.gathin.tvhome) — основной HOME** после Android TV boot animation; MINIMAL GLASS — тема по умолчанию. RAM Cleaner (com.booster.ram.ramcleaner) — отдельное необязательное приложение, APK не включается в прошивку/ZIP, пользователь устанавливает его сам; при наличии ярлык автоматически находится первым. Сохраняются полноценные 4K-видео, HDMI/CEC, Live TV, DTS/звук, Wi-Fi/Bluetooth, пульт и заводская панельная калибровка.

## Материалы этой ветки

- Профиль TESLA S906 Lite на русском: TESLA_S906_LITE_PROFILE_RU.md — целевой состав, удаления/отключения, безопасные зависимости и измерения.
- Отчёт фактического аудита: firmware-overlay/FIRMWARE_AUDIT_RESULT_RU.md — проверка 37 RAR-томов, извлечение MStar container и logical partitions, обнаруженный состав HOME/TV.
- Матрица очистки APK: firmware-overlay/APK_CLEANUP_MATRIX_RU.md — заводские Package ID и точные пути, цели удаления, reversible disable, hold-пакеты и protected keep-list.
- Машиночитаемый manifest очистки: firmware-overlay/apk-cleanup-manifest.json — пакеты, условные проверки, обратимые отключения и защищённый allowlist.
- Workflow аудита прошивки: .github/workflows/firmware-audit.yml — проверка архива, извлечение, APK inventory и read-only AVB inspection.
- Workflow главного экрана: .github/workflows/home-layout-pack.yml — сборка официального CleanYourTV upstream APK, проверка темы и создание Windows provisioning ZIP.
- Официальный CleanYourTV: https://github.com/Gathin23/cleanyourtv — исходный Android TV Home launcher, используется без сторонней замены.
- RAM Cleaner (com.booster.ram.ramcleaner) — optional package preference; APK пользователь устанавливает сам, в ZIP его нет.
- Эталон главного экрана: firmware-overlay/HOME_SCREEN_DEFAULT_LAYOUT_RU.md.
- RAM Cleaner policy: firmware-overlay/RAM_CLEANER_OPTIONAL_APP_RU.md.
- MEMC/MJC policy: firmware-overlay/MEMC_DEFAULT_POLICY_RU.md.
- Windows theme provisioner: firmware-overlay/tvhome-theme/APPLY_TESLA_HOME_THEME.ps1.
- APPLY_TESLA_S906_LITE_DEFAULTS.ps1 — однократные системные анимации 0.5×.

## Последовательность включения

1. TESLA — фирменный экран остаётся.
2. Android TV — штатная короткая заставка остаётся.
3. CleanYourTV — default HOME автоматически открывается после заставки.
4. RAM Cleaner — если владелец установил приложение самостоятельно, CleanYourTV показывает его первым. В прошивке и ZIP APK нет.

CleanYourTV собирается GitHub Actions из официального upstream source, устанавливается как обычное приложение в /data/app, имеет package ID com.gathin.tvhome и HOME Activity com.gathin.tvhome/.MainActivity. Release source v3.6: minSdk 26 / Android 8+, что совместимо с Android 10 API 29.

## Низкоресурсный профиль

Upstream CleanYourTV: около 575 KB release, plain Java, no INTERNET permission, no video, no blur and no background services. Tesla MINIMAL GLASS: 6 колонок, собственные artwork приложений, видимые подписи, короткий reduced motion, стеклянная подсветка в цвет приложения, приветствие/яркая дата и Wi-Fi online/offline warning; без wallpaper и advanced effects. Это снижает лишнюю работу UI/GPU; фактические RAM/CPU/GPU savings нужно измерить на телевизоре, проценты заранее не заявляются.

## Известная аппаратная конфигурация

- TESLA 55S906BUS / Tesla S906
- Board/Core 9K53G / 55G7A; panel profile 7694-55G7A0-TB01_V003_20200813
- MediaTek MT9602 / MStar M7332
- Android 10, 32-bit userspace, 4 × Cortex-A53, Mali-G52, 2 GB RAM, 16 GB eMMC-class storage
- 4K panel, 60 Hz

## Измеренный аудит размера и план очистки

Повторный read-only аудит исходного BIN `7d78ed17b02a2a422502877e245bd65ceb4b4de6fb65a40bc95e8676f1ee18dd` завершился успешно (Actions run `47889764926`, artifact `16095222396`). Получены реальные bytes, package IDs, пути и SHA-256 APK из system/vendor:

- 114 APK файлов в инвентаре (111 system + 3 vendor overlays), суммарно **1,188,038,113 bytes / 1,133.00 MiB**.
- 32 кандидата на физическое удаление после reverse-dependency audit: **568,922,303 bytes / 542.57 MiB**.
- 11 кандидатов, которые можно удалять только после функциональных испытаний: **65,753,152 bytes / 62.71 MiB**.
- Верхняя сумма APK файлов в двух группах — **634,675,455 bytes / 605.27 MiB**. Это объём исходных APK, не обещание такого же уменьшения готового BIN/RAR.
- Rounded directory-use snapshot for 42 candidate app folders totals approximately **674.66 MiB**, including nearby OAT/compiled files; this is rounded `du -h` evidence, not exact byte-for-byte reclaim.
- Отдельно обнаружены два варианта `com.mediatek.wwtv.setupwizard`; нельзя удалять один до проверки региональной и панельной конфигурации.

Отчёт с полными package IDs, путями и размерами: `firmware-overlay/APK_SIZE_TRIM_ESTIMATE_RU.md`. Матрица удаления и protected keep-list: `firmware-overlay/APK_CLEANUP_MATRIX_RU.md`; машиночитаемый manifest: `firmware-overlay/apk-cleanup-manifest.json`.

Крупнейшие подтверждённые места-кандидаты: SwaiotHomeTV 84.34 MiB, Netflix 79.01 MiB, Prime Video 73.18 MiB, QJY Browser 60.29 MiB, E-POP 45.73 MiB, Google/Katniss 44.15 MiB и YouTube TV 41.07 MiB. Системные Google/MediaTek TV services, Cast, WebView/Trichrome, codecs, Play Store/GMS, DRM/HDCP, DTS, HDMI/CEC, tuner, panel/PQ/AQ и security chain находятся в protected keep-list.

Важно: `pm uninstall --user 0` и `pm disable-user` не уменьшают заводской system image. Для реального уменьшения нужно удалить проверенные файлы из исходной файловой системы, пересобрать ext4 и dynamic `super`, затем пересобрать MStar container и проверить все offsets/hashes. Исходный system.img — 1,766,825,984 bytes, ext4 почти заполнен; после чистки потребуется корректный shrink/repack, а не только удаление пакетов из активного пользователя.

### Два критичных UPDATE-блокера

1. MBOOT содержит Secure Boot/RSA/SHA, а AVB `vbmeta` использует `SHA256_RSA4096`. Доверенный OEM private signing key / подтверждённый update-verifier path не обнаружен. Перепаковка system/super изменит проверяемые digest; не обходить проверку и не публиковать изменённый BIN как flashable.
2. Исходный MStar `_script.bin` выполняет `mmc erase.p userdata` и не записывает исходный userdata обратно. Заводской USB BIN поэтому очищает пользовательский раздел. Для требуемого in-place UPDATE нужен отдельно проверенный script/container без очистки `/data`, плюс рабочая подпись и recovery.

Дополнительные MStar-разделы `3rd_a`, `3rd_rw`, `tvservice`, `swconfig`, `upgrade` и `linux_rootfs_a` не объявлять мусором по размеру: содержимое/зависимости не классифицированы полностью. `cache` занимает только 73,804 bytes в самом BIN, хотя целевая eMMC allocation — 100 MiB.

## Статус

**Актуальная сборка CleanYourTV MINIMAL GLASS — PASS (2026-12-07):** GitHub Actions run `47889141192`, build commit `3c8b52bc5345c365873dddfa62fb08d581337cf9`; все 15 шагов, включая unit tests, lint, manifest/package checks, theme validation, PowerShell syntax, ZIP packaging и upload, завершились успешно. Artifact ID `16090884048`. Внешний GitHub artifact ZIP — 439,387 bytes, SHA-256 `a947ab02d418fe35f2ebd0d53aebe363befb08e555c4244574a503f07605ee5c`; вложенный provisioning ZIP — 442,749 bytes, SHA-256 `64d7bc32896c85a06eafa0fc5a8b9b25a2e1b69acb8e62b8b3800f50ce83d719`. CleanYourTV APK — 589,193 bytes, package `com.gathin.tvhome`, SHA-256 `2afa42d974851671a398371298b7ae597dc76e113a6151db8a838cccf2d4a610`. Архив прошёл `unzip -t`; APK hash совпадает с вложенным checksum; RAM Cleaner APK в архиве отсутствует.

Это **только provisioning ZIP для CleanYourTV + темы; не flashable firmware BIN и не системный OTA/USB UPDATE**. **Custom Lite firmware image не собран и не готов к прошивке.** Read-only аудит подтвердил MBOOT Secure Boot/RSA/SHA и AVB. OEM private signing key / подтверждённый update-verifier signing path отсутствует; обход защиты не применяется. Физическое удаление system/product APK, полный reverse-dependency audit, пересборка filesystem/super/MStar container, подтверждение подписи и восстановление, а также аппаратные тесты на TESLA S906 не завершены. Не прошивать модифицированный BIN, пока не подтверждены подпись OEM, update verifier и recovery path. Новый read-only аудит фактических APK bytes и больших MStar-разделов запущен (run `47889764926`); экономию в мегабайтах зафиксировать после получения артефакта.

Изменения профиля и workflow находятся в ветке lite-firmware-audit; основная ветка main не затронута.
