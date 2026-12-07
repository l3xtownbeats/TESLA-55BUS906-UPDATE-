# TESLA 55S906BUS — Lite firmware investigation

## Главная цель

Максимально быстрая и лёгкая система: минимальная ненужная фоновая нагрузка на RAM/CPU/GPU, быстрый запуск и интерфейс, отсутствие рекламы и ненужных предустановленных приложений. RAM Cleaner (`com.booster.ram.ramcleaner`) сохраняется по прямому требованию пользователя. При этом сохраняются полноценные 4K-видео, HDMI/CEC, звук, Wi-Fi/Bluetooth, пульт и заводская панельная калибровка.

## Материалы этой ветки

- [Профиль TESLA S906 Lite на русском](TESLA_S906_LITE_PROFILE_RU.md) — цели, безопасный список удаляемых кандидатов, что обязательно сохранить и методика сравнения Stock/Lite.
- [Read-only workflow проверки архивной прошивки](.github/workflows/firmware-audit.yml) — проверка алиасов/целостности всех 37 RAR-томов, извлечение и анализ контейнера; отдельная проверка APK RAM Cleaner с aapt/apksigner.
- `firmware-overlay/system/app/RAMCleaner/RAMCleaner.apk` — сохраняемое приложение. Требование по главному экрану: ярлык «Очистка памяти» первым, в верхнем левом углу, как на референсном снимке.

## Известная аппаратная конфигурация

- TESLA 55S906BUS / Tesla S906
- Board/Core 9K53G / 55G7A; panel profile 7694-55G7A0-TB01_V003_20200813
- MediaTek MT9602 / MStar M7332
- Android 10, 32-bit userspace, 4 × Cortex-A53, Mali-G52, 2 GB RAM, 16 GB eMMC-class storage
- 4K panel, 60 Hz

## Статус

**Custom firmware image не собран и не готов к прошивке.** Следующий этап — восстановить правильные имена недостающих RAR-томов из загруженных short aliases, пройти проверку целостности, извлечение и сравнение target/board/region/panel/bootloader. Проверка APK запускается независимо от большого архива. Отдельно требуется выяснить secure boot, подписи и штатный update verifier. Нельзя считать имя архива или принадлежность к MStar доказательством совместимости.

Изменения профиля и workflow находятся в ветке `lite-firmware-audit`; основная ветка `main` не затронута.