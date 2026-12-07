# TESLA 55S906BUS — Lite firmware investigation

## Главная цель

Максимально быстрая и лёгкая система: минимальная ненужная фоновая нагрузка на RAM/CPU/GPU, быстрый запуск и интерфейс, отсутствие рекламы и ненужных предустановленных приложений. **CleanYourTV (com.gathin.tvhome) — основной HOME** после Android TV boot animation; RAM Cleaner MOD v2.0 (com.booster.ram.ramcleaner) — первая плитка, обычное пользовательское приложение. Сохраняются полноценные 4K-видео, HDMI/CEC, Live TV, DTS/звук, Wi-Fi/Bluetooth, пульт и заводская панельная калибровка.

## Материалы этой ветки

- Профиль TESLA S906 Lite на русском: TESLA_S906_LITE_PROFILE_RU.md — целевой состав, удаления/отключения, безопасные зависимости и измерения.
- Отчёт фактического аудита: firmware-overlay/FIRMWARE_AUDIT_RESULT_RU.md — проверка 37 RAR-томов, извлечение MStar container и logical partitions, обнаруженный состав HOME/TV.
- Workflow аудита прошивки: .github/workflows/firmware-audit.yml — проверка архива, извлечение, APK inventory и read-only AVB inspection.
- Workflow главного экрана: .github/workflows/home-layout-pack.yml — сборка официального CleanYourTV upstream APK, проверка темы и создание Windows provisioning ZIP.
- Официальный CleanYourTV: https://github.com/Gathin23/cleanyourtv — исходный Android TV Home launcher, используется без сторонней замены.
- RAM Cleaner MOD v2.0: https://github.com/l3xtownbeats/RAM-Cleaner-7/blob/main/RAM%2BCleaner%2Bv2.0%2B%5BMOD%5D.apk — первая плитка, не лаунчер.
- Эталон главного экрана: firmware-overlay/HOME_SCREEN_DEFAULT_LAYOUT_RU.md.
- RAM Cleaner APK audit: firmware-overlay/RAM_CLEANER_PAYLOAD.md.
- Windows theme provisioner: firmware-overlay/tvhome-theme/APPLY_TESLA_HOME_THEME.ps1.
- APPLY_TESLA_S906_LITE_DEFAULTS.ps1 — однократные системные анимации 0.5×.

## Последовательность включения

1. TESLA — фирменный экран остаётся.
2. Android TV — штатная короткая заставка остаётся.
3. CleanYourTV — default HOME автоматически открывается после заставки.
4. RAM Cleaner MOD v2.0 — первая плитка в верхнем левом углу. Сам Cleaner автоматически не запускается.

CleanYourTV собирается GitHub Actions из официального upstream source, устанавливается как обычное приложение в /data/app, имеет package ID com.gathin.tvhome и HOME Activity com.gathin.tvhome/.MainActivity. Release source v3.6: minSdk 26 / Android 8+, что совместимо с Android 10 API 29.

## Низкоресурсный профиль

Upstream CleanYourTV: около 575 KB release, plain Java, no INTERNET permission, no video, no blur and no background services. Tesla theme: шесть колонок, подписи видны; reduced_motion=true, animations=true, advanced_effects=false, wallpaper=false, ambient_glow=false, app_glow=false, clock_glow=false, dock_band=false, fade_rows=false, glass_style=rim, show_stats=false. Это снижает лишнюю работу UI/GPU; фактические RAM/CPU/GPU savings нужно измерить на телевизоре, проценты заранее не заявляются.

## Известная аппаратная конфигурация

- TESLA 55S906BUS / Tesla S906
- Board/Core 9K53G / 55G7A; panel profile 7694-55G7A0-TB01_V003_20200813
- MediaTek MT9602 / MStar M7332
- Android 10, 32-bit userspace, 4 × Cortex-A53, Mali-G52, 2 GB RAM, 16 GB eMMC-class storage
- 4K panel, 60 Hz

## Статус

**Provisioning build PASS (GitHub Actions run #19):** official CleanYourTV release APK and Windows provisioning ZIP were built and validated; artifact contains CleanYourTV + RAM Cleaner MOD v2.0 + six-column low-resource theme + PowerShell provisioner and docs. This is a separate provisioning ZIP, not a flashable firmware BIN. **Custom firmware image is still not built and not ready to flash.** Physical APK removal, full reverse-dependency audit, system/product repack, MStar update verifier/signature compatibility and runtime testing on the physical TESLA remain unfinished. Factory system/vendor contains Google TV Launcher but not CleanYourTV or RAM Cleaner; in-place UPDATE must preserve /data and installed app data. Do not flash a modified image until AVB/secure boot/update verifier and recovery are confirmed.

Изменения профиля и workflow находятся в ветке lite-firmware-audit; основная ветка main не затронута.
