# TESLA 55S906BUS — Lite firmware investigation

## Главная цель

Максимально быстрая и лёгкая система: минимальная ненужная фоновая нагрузка на RAM/CPU/GPU, быстрый запуск и интерфейс, отсутствие рекламы и ненужных предустановленных приложений. RAM Cleaner (`com.booster.ram.ramcleaner`) сохраняется по прямому требованию пользователя. При этом сохраняются полноценные 4K-видео, HDMI/CEC, звук, Wi-Fi/Bluetooth, пульт и заводская панельная калибровка.

## Материалы этой ветки

- [Профиль TESLA S906 Lite на русском](TESLA_S906_LITE_PROFILE_RU.md) — цели, безопасный список удаляемых кандидатов, что обязательно сохранить и методика сравнения Stock/Lite.
- [Отчёт фактического аудита](firmware-overlay/FIRMWARE_AUDIT_RESULT_RU.md) — проверка 37 RAR-томов, извлечение MStar container и logical partitions, обнаруженный состав HOME/TV.
- [Workflow аудита прошивки](.github/workflows/firmware-audit.yml) — проверка архива, извлечение, APK inventory и read-only AVB inspection.
- [Workflow пакета главного экрана](.github/workflows/home-layout-pack.yml) — проверка provisioner и ZIP для Windows.
- `firmware-overlay/APPLY_TESLA_S906_LITE_DEFAULTS.ps1` — однократные системные анимации 0.5×.
- `firmware-overlay/NETFLIX_REMOVAL_PLAN_RU.md` — три целевых Netflix-пакета и границы безопасного удаления.
- `firmware-overlay/RAMCleaner/RAMCleaner.apk` — RAM Cleaner для первичной установки как обычного, полностью удаляемого приложения в `/data/app`.
- [Windows provisioner](firmware-overlay/tvhome-theme/APPLY_TESLA_HOME_THEME.ps1) — на существующем CleanYourTV закрепляет RAM Cleaner первой плиткой, устанавливает его как удаляемое user app только один раз и задаёт CleanYourTV как HOME.

## Известная аппаратная конфигурация

- TESLA 55S906BUS / Tesla S906
- Board/Core 9K53G / 55G7A; panel profile 7694-55G7A0-TB01_V003_20200813
- MediaTek MT9602 / MStar M7332
- Android 10, 32-bit userspace, 4 × Cortex-A53, Mali-G52, 2 GB RAM, 16 GB eMMC-class storage
- 4K panel, 60 Hz

## Статус

**Исходные 37 томов прошли проверку, контейнер и logical partitions извлечены; custom firmware image всё ещё не собран и не готов к прошивке.** Физическое удаление Netflix из system/product и repack остаются после manifest/reverse-dependency audit и проверки MStar update verifier. В заводском system/vendor обнаружен Google TV Launcher, но не CleanYourTV; лаунчер на референсном снимке был установлен отдельно. AVB/secure boot/подписи и штатный update verifier требуют отдельного подтверждения. Не прошивать модифицированный образ до завершения этих проверок.

Изменения профиля и workflow находятся в ветке `lite-firmware-audit`; основная ветка `main` не затронута.