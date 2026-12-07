# TESLA 55S906BUS — Lite firmware investigation

## Главная цель

Максимально быстрая и лёгкая система: минимальная фоновая нагрузка на RAM/CPU/GPU, быстрый запуск и интерфейс, отсутствие рекламы и ненужных предустановленных приложений. При этом сохранить полноценные 4K-видео, HDMI/CEC, звук, Wi-Fi/Bluetooth, пульт и заводскую панельную калибровку.

## Материалы этой ветки

- [Профиль TESLA S906 Lite на русском](TESLA_S906_LITE_PROFILE_RU.md) — цели, безопасный список удаляемых кандидатов, что обязательно сохранить и методика сравнения Stock/Lite.
- [Read-only workflow проверки архивной прошивки](.github/workflows/firmware-audit.yml) — проверка всех 37 RAR-томов, извлечение и анализ контейнера, публикация отчёта как GitHub Actions artifact.

## Известная аппаратная конфигурация

- TESLA 55S906BUS / Tesla S906
- Board/Core 9K53G / 55G7A; panel profile 7694-55G7A0-TB01_V003_20200813
- MediaTek MT9602 / MStar M7332
- Android 10, 32-bit userspace, 4 × Cortex-A53, Mali-G52, 2 GB RAM, 16 GB eMMC-class storage
- 4K panel, 60 Hz

## Статус

**Custom firmware image не собран и не готов к прошивке.** Архив обновления должен сначала пройти проверку целостности, извлечение и сравнение target/board/region/panel/bootloader. Отдельно требуется выяснить secure boot, подписи и штатный update verifier. Нельзя считать имя архива или принадлежность к MStar доказательством совместимости.

Изменения профиля и workflow находятся в ветке `lite-firmware-audit`; основная ветка `main` не затронута.