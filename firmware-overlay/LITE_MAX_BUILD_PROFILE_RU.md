# TESLA 55S906BUS — LITE MAX: профиль облегчённой сборки

Статус: **BUILD SPECIFICATION / NOT FLASHABLE**  
Базовый образ: штатная прошивка, уже установленная на телевизоре и переданная владельцем: `MstarUpgrade_no_tvcertificatetvconfig_20220601`.  
SHA-256 исходного BIN: `7d78ed17b02a2a422502877e245bd65ceb4b4de6fb65a40bc95e8676f1ee18dd`  
Размер BIN: `2,583,703,552` bytes.  
Плата: 9K53G / 55G7A; MStar M7332 / MT9602; Android 10 API 29; 2 GB RAM; Mali-G52.

## Принцип сборки

Это не перенос на другую Android-сборку и не новая прошивка с чужого телевизора. LITE MAX должна быть минимально изменённой производной **именно указанного заводского образа**. Сохраняются исходные версии Android, kernel, vendor HAL, драйверов, MediaTek TV stack, framework, системных библиотек и аппаратных конфигураций. Изменения ограничиваются подтверждённым программным балластом и безопасными настройками производительности.

Никаких «оптимизаций» путём отключения неизвестных служб, вырезания библиотек, замены ядра или изменения boot chain.

## Целевой профиль

- Удалять только рекламные, рекомендательные, демонстрационные и явно ненужные пользовательские APK после проверки manifest/dependency/overlay/init references.
- Netflix, Prime Video и YouTube TV исключить из целевого системного набора согласно ранее заданному требованию владельца; отдельно проверить связанные launch services/observers, не затрагивая Widevine, DRM, HDCP и общие медиаслужбы.
- Не включать RAM Cleaner в системный образ или установочный пакет. Если он уже установлен владельцем, оставить установленным; не переустанавливать и не удалять.
- Не заменять CleanYourTV, не менять назначение HOME и не включать обратно Android TV Home после уже выполненной владельцем настройки.
- Целевые масштабы трёх системных анимаций: 0.5x; применять только как обратимую userspace-настройку с резервной копией текущих значений.
- Не делать агрессивный task-killer, не менять LMK/lowmemorykiller, zRAM, CPU/GPU governor, thermal policy, scheduler, SurfaceFlinger или MediaCodec без измерений на самом устройстве.

## Обязательное сохранение

1. Android framework/ART, SystemUI, Settings, Package Manager, Permission Controller, providers, WebView и компоненты установки APK.
2. Google Play Store, Play Services/GSF и необходимые Google TV компоненты.
3. Wi-Fi, Bluetooth framework/firmware, Ethernet, network stack, DHCP, captive portal.
4. Live TV/tuner, MediaTek TV Input/arbitrator, TV agent, hotkey dispatcher, setup components до подтверждения их взаимозаменяемости.
5. HDMI, CEC, ARC/eARC, audio HAL/DSP, DTS, video decoder, OMX/Codec2, Mali/GPU/HWC, SurfaceFlinger, 4K/HDR.
6. Widevine/DRM/HDCP, OEM crypto, сертификаты и ключи.
7. CleanYourTV HOME configuration и существующий RAM Cleaner package state.
8. MBOOT/MBOOTBAK, OP-TEE, boot, recovery, kernel, DTBO, vbmeta, vbmeta_system, GPT, super metadata, vendor, factory, NVRAM, PQ/AQ, EDID, TCON, panel calibration, FRC/MEMC, MAC/serial.

## Что запрещено

- Не менять MEMC/FRC.
- Не трогать Factory Menu, PQ/AQ, EDID, Overscan, panel/TCON, gamma/timing, NVRAM.
- Не удалять Bluetooth Audio/phone-control/Cast компоненты только по названию или размеру.
- Не удалять TTS/TalkBack, remote service, iCasting, MyApp или setup wizard до функциональных испытаний и явного решения владельца.
- Не удалять один из двух `com.mediatek.wwtv.setupwizard` APK без установления реально используемого варианта.
- Не выполнять `mmc rmgpt`, `mmc create userdata`, `mmc erase.p userdata`; не форматировать /data и не сбрасывать пользовательские настройки.
- Не обходить Secure Boot, MStar signature validation или Android AVB; не подменять OEM-подпись самодельной.
- Не объявлять образ готовым к прошивке, пока не доказаны подпись, verifier acceptance и восстановление.

## Измеренные кандидаты (не разрешение на немедленное удаление)

Read-only inventory исходного образа: 114 APK файлов, 111 system + 3 vendor overlays. Суммарный APK footprint: 1,188,038,113 bytes (1133.00 MiB).

Предварительная матрица:
- 33 APK / 545.36 MiB — кандидаты после reverse-dependency audit.
- 11 APK / 62.71 MiB — только после функциональных испытаний.
- 2 APK / 5.25 MiB — обратимое отключение; не уменьшает system image.
- 2 APK / 1.29 MiB — отключение только после первичной настройки.

Сумма 608.07 MiB для 44 APK — верхняя оценка размера самих APK, а не гарантированное уменьшение BIN/архива. Фактическое уменьшение нужно измерить после repack и проверки файловой системы.

## Сборочные этапы и release gates

1. Зафиксировать точный исходный BIN по SHA-256 и извлечь partition inventory.
2. Для каждого кандидата сопоставить AndroidManifest (uses/permissions/components/sharedUserId), providers/services/receivers, overlays, init rc, privapp permissions, SELinux, framework references и vendor config.
3. Сформировать allowlist только доказанно безопасных удалений; все сомнительные пакеты оставить.
4. Выполнить изменения в копии образа; исходный BIN и boot chain не изменять.
5. Пересобрать ext4/super и MStar container только с корректными размерами, offsets, metadata и CRC; выполнить повторный полный inventory/diff, e2fsck, lpdump и проверку целостности.
6. Проверить MStar secure-partition signature/encryption и AVB отдельно. Требуется тот же штатный доверенный OEM signing path, что принимает телевизор. Наличие public key/AES key не даёт возможности создать OEM RSA signature.
7. Проверить установщик на стенде/запасной плате; штатный USB script исходника небезопасен для сохранения пользовательских данных: он удаляет GPT и стирает userdata.
8. Только после всех ворот выпускать BIN/USB update и recovery package.

## Текущая фактическая готовность

- Исходный BIN и аппаратная платформа идентифицированы и хеш подтверждён.
- Read-only аудит разделов и APK inventory выполнен.
- Матрица кандидатов и список защищаемых компонентов подготовлены.
- Штатный USB updater признан destructive для userdata.
- MStar secure partition и Android AVB — отдельные уровни проверки; OEM private signing key / одобренный signing endpoint не предоставлены.
- Модифицированный подписанный BIN, безопасный UPDATE и физическое тестирование на телевизоре **не выполнены**.

**Итог:** этот профиль задаёт точную базу и состав LITE MAX. До доказательства штатной подписи допустима подготовка и тестирование userspace overlay, но не выдача изменённого system image за готовую прошивку.
