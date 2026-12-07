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
- 33 кандидата на физическое удаление после reverse-dependency audit: **571,856,650 bytes / 545.36 MiB**.
- 11 кандидатов, которые можно удалять только после функциональных испытаний: **65,753,152 bytes / 62.71 MiB**.
- Верхняя сумма APK файлов в двух группах — **637,609,802 bytes / 608.07 MiB**. Это объём исходных APK, не обещание такого же уменьшения готового BIN/RAR.
- Rounded directory-use snapshot for 43 candidate app folders totals approximately **679.76 MiB**, including nearby OAT/compiled files; this is rounded `du -h` evidence, not exact byte-for-byte reclaim.
- Отдельно обнаружены два варианта `com.mediatek.wwtv.setupwizard`; нельзя удалять один до проверки региональной и панельной конфигурации.

Отчёт с полными package IDs, путями и размерами: `firmware-overlay/APK_SIZE_TRIM_ESTIMATE_RU.md`. Матрица удаления и protected keep-list: `firmware-overlay/APK_CLEANUP_MATRIX_RU.md`; машиночитаемый manifest: `firmware-overlay/apk-cleanup-manifest.json`.

Дополнительно в MStar raw partitions найдено до **339.72 MiB** теоретических free-block/padding bytes (3rd_rw, swconfig, linux_rootfs_a, 3rd_a, tvservice). Это не removable apps: 3rd_rw содержит DLNA/Freeview/Dolby/Marlin services, swconfig — model-specific board/panel configs, linux_rootfs_a/3rd_a — runtime SquashFS payloads, а tvservice root directory не удалось полностью прочитать. Допустим только проверенный image repack с неизменной eMMC partition geometry; RAR download saving пока не измерен.

Крупнейшие подтверждённые места-кандидаты: SwaiotHomeTV 84.34 MiB, Netflix 79.01 MiB, Prime Video 73.18 MiB, QJY Browser 60.29 MiB, E-POP 45.73 MiB, Google/Katniss 44.15 MiB и YouTube TV 41.07 MiB. Системные Google/MediaTek TV services, Cast, WebView/Trichrome, codecs, Play Store/GMS, DRM/HDCP, DTS, HDMI/CEC, tuner, panel/PQ/AQ и security chain находятся в protected keep-list.

Важно: `pm uninstall --user 0` и `pm disable-user` не уменьшают заводской system image. Для реального уменьшения нужно удалить проверенные файлы из исходной файловой системы, пересобрать ext4 и dynamic `super`, затем пересобрать MStar container и проверить все offsets/hashes. Исходный system.img — 1,766,825,984 bytes, ext4 почти заполнен; после чистки потребуется корректный shrink/repack, а не только удаление пакетов из активного пользователя.

### Два критичных UPDATE-блокера

1. MBOOT содержит Secure Boot/RSA/SHA, а AVB `vbmeta` использует `SHA256_RSA4096`. Доверенный OEM private signing key / подтверждённый update-verifier path не обнаружен. Перепаковка system/super изменит проверяемые digest; не обходить проверку и не публиковать изменённый BIN как flashable.
2. Исходный MStar `_script.bin` выполняет `mmc erase.p userdata` и не записывает исходный userdata обратно. Заводской USB BIN поэтому очищает пользовательский раздел. Для требуемого in-place UPDATE нужен отдельно проверенный script/container без очистки `/data`, плюс рабочая подпись и recovery.

MStar partition audit уже классифицировал часть структуры: 3rd_rw и swconfig содержат живые DLNA/Freeview/Dolby/DRM и board configs; 3rd_a и linux_rootfs_a — SquashFS runtime payloads; tvservice остаётся нечитабельным по root directory; upgrade.bin остаётся opaque. Ни один из этих разделов не удалять по одному размеру. `cache` занимает только 73,804 bytes в самом BIN, хотя целевая eMMC allocation — 100 MiB.

## Статус

**Последняя сборка CleanYourTV MINIMAL GLASS — PASS:** GitHub Actions run `47890080374`, commit `059b91219c717acb910615133e4c61cb83023a59`; все шаги сборки/проверки/упаковки завершились успешно. Artifact ID `16091942260`; внешний artifact ZIP — 439,737 bytes, SHA-256 `279ac8555ebb9fc1bcec5523a7355908cf9192b9f898d4b3de0843c782ee92f7`. Внутренний provisioning ZIP — 443,278 bytes, SHA-256 `3f0c9d710d499a6ecc9c8915e05a6cbc7f4f4c517f7674aeb001dc1279bcf540`; `unzip -t` прошёл. CleanYourTV APK — 589,193 bytes, package `com.gathin.tvhome`, SHA-256 `fd9cd9243578553489d5cbef3197e24e3ffec8c7e9662b722f86a50c44635089`. В архиве 17 файлов, RAM Cleaner APK отсутствует; остаётся только optional package preference `com.booster.ram.ramcleaner`.

**Размеровой аудит завершён:** firmware audit run `47889764926`, artifact `16095222396`; source BIN SHA совпадает с исходным `7d78ed17...`. В inventory 114 APK файлов суммарно 1,133.00 MiB; потенциальная физическая чистка по матрице — до 608.07 MiB APK bytes, а округлённый footprint каталогов кандидатов по `du -h` — около 679.76 MiB с OAT и соседними файлами. Точная ведомость: `firmware-overlay/APK_SIZE_TRIM_ESTIMATE_RU.md`. **Никакой APK ещё не удалён из образа**; все таблицы — кандидаты с dependency/functional gates.

Это **только provisioning ZIP для CleanYourTV + темы; не flashable firmware BIN и не системный OTA/USB UPDATE**. **Custom Lite firmware image не собран и не готов к прошивке.** Для реального удаления требуется пересобрать ext4/system, dynamic `super` и MStar container. MBOOT Secure Boot/RSA/SHA и AVB `SHA256_RSA4096` обнаружены; OEM private signing key / доверенный update-verifier path не подтверждён. Кроме того, заводской MStar `_script.bin` выполняет `mmc erase.p userdata`, то есть исходный USB BIN очищает пользовательские данные. Data-preserving UPDATE требует отдельного проверенного скрипта/контейнера без очистки `/data`, корректной подписи и recovery-теста. Не прошивать неподписанный/перепакованный BIN и не использовать полный заводской BIN как in-place UPDATE.

Изменения профиля, cleanup manifest и workflow находятся в ветке `lite-firmware-audit`; основная ветка `main` не затронута.
