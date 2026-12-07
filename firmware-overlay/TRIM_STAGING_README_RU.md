# TESLA 55S906BUS — read-only APK dependency audit

**НЕ ПРОШИВАТЬ. Этот этап не удаляет APK и не производит system.img.**

## Текущее разрешение владельца

Только три приложения разрешено рассматривать как возможные кандидаты для последующего удаления:

- Netflix — `com.netflix.ninja`
- Prime Video — `com.amazon.amazonvideo.livingroom`
- YouTube TV — `com.google.android.youtube.tv`

Это разрешение на аудит, а не безусловное удаление. Все остальные 41 измеренные записи и любые support/observer/launch packages не утверждены к физическому удалению.

## Что делает workflow

- Проверяет SHA-256 исходного MStar BIN и распаковывает logical system для чтения.
- Проверяет APK identity, путь, размер и SHA-256 только для трёх разрешённых кандидатов.
- Проверяет protected package inventory.
- Сканирует файлы оставшейся системы на прямые Package ID references и сохраняет контекст найденных ссылок.
- Монтирует system.img только read-only с `ro,noload`.
- Не запускает удаление, не изменяет ext4, не пересобирает super/MStar, не подписывает и не прошивает устройство.
- Создаёт диагностический ZIP, который **не содержит system.img**.

Нулевое количество строк в статическом сканере не доказывает отсутствие JNI, reflection, binder, RPC, динамических intent или иных runtime dependencies. Для удаления всё равно нужны функциональные тесты на точной ревизии телевизора.

## Защищённые функции

Live TV, tuner, channel database, EPG, HDMI/CEC/ARC, USB, Ethernet, Wi-Fi, Bluetooth, пульт/управление телефоном, 4K60/HDR, MediaCodec/OMX, GPU/HWC, PQ/AQ, FRC/MEMC, аудио/Dolby/DTS, Widevine/HDCP, Google Cast, OEM Cast/iCasting, OEM local media, recovery, Secure Boot/AVB, сертификаты, tvconfig/tvcertificate, NVRAM, factory data и panel calibration остаются вне изменений.

## Два режима установки

Проектный контракт двух режимов описан в `INSTALLATION_MODES_RU.md` и `install-mode-policy.json`:

1. **Обновление поверх старой прошивки** — заменить утверждённые системные logical partitions, не трогая userdata.
2. **Чистая установка** — то же обновление плюс очистка только userdata после явного выбора владельца.

Оба режима пока выключены для выпуска: OEM signing/update verifier, восстановление и тесты потери питания не доказаны. Штатный MStar script не используется: он выполняет GPT/userdata destructive operations.

## Артефакты и статус

- CleanYourTV MINIMAL GLASS provisioning ZIP — отдельная настройка Android, не прошивка.
- APK dependency audit ZIP — отчёты, не прошивка; system.img внутри отсутствует.
- Signed USB UPDATE / recovery image — **НЕ ВЫПУЩЕН**.

Текущий статус firmware: **NO-GO / NOT FLASHABLE**.
