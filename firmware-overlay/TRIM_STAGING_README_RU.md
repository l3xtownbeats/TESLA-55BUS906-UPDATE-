# TESLA 55S906BUS — офлайн-очистка APK и подготовка staging

<badge>НЕ ПРОШИВАТЬ</badge>

**Приоритет проекта — не допустить превращения телевизора в кирпич.** Этот этап работает только с распакованной копией исходного logical `system.img`. Он не создает безопасный USB UPDATE и не доказывает совместимость измененного образа с Secure Boot / AVB.

## Что делает staging

- Проверяет точный SHA-256 исходного MStar BIN.
- Проверяет четыре разрешённых Package ID, точные пути, размеры и SHA-256 APK.
- Проверяет, что каталог APK не содержит второго неразрешённого приложения.
- Сканирует оставшуюся систему на ссылки на package IDs.
- Для DEX-файлов сохраняет классы и методы, в которых строка Package ID встречается в `const-string`.
- При обнаружении ссылок прекращает удаление всех четырёх кандидатов: никаких частичных удалений.
- Проверяет ext4 до и после staging и сохраняет диагностические отчёты.
- Никогда не прошивает устройство, не меняет GPT и не монтирует пользовательский телевизор.

## Четыре кандидата

- Facebook Watch — `com.facebook.katana`.
- Daily Play — `com.smartdevice.recommendation`.
- ARC Recommendation — `com.smartdevice.acr.recommendation`.
- Retail Display Demo — `fusion.android.tv.demo`.

Удаление всех четырёх разрешено только после анализа точных ссылок и проверки функциональных сценариев. Название приложения или отсутствие его плитки не доказывают, что оно не используется системой.

## Что сохраняется

- Live TV, tuner, channel database, EPG и региональные TV-конфигурации.
- HDMI, CEC, ARC, USB, Ethernet, Wi-Fi, Bluetooth и телефонный пульт.
- Google Cast, OEM Cast/iCasting, DLNA и локальный медиаплеер.
- 4K60, HDR, MediaCodec/OMX, GPU/HWC, PQ/AQ, FRC/MEMC и заводские настройки изображения.
- Audio HAL/DSP, Dolby/DTS, Widevine/HDCP и сертификационные компоненты.
- GMS, Play Store, WebView/Trichrome, voice search, TTS, TalkBack и Gboard.
- Recovery, Secure Boot / AVB, сертификаты, tvconfig/tvcertificate, NVRAM и factory data.

## Почему готовый USB UPDATE пока запрещён

В штатном MStar `_script.bin` обнаружены операции `mmc rmgpt`, `mmc create userdata` и `mmc erase.p userdata`, а также перезапись критических boot/security/factory-разделов. Штатный полный сценарий нельзя использовать для обновления без потери данных.

В исходном образе используется AVB `SHA256_RSA4096`. Наличие публичного ключа в `vbmeta` не предоставляет закрытый OEM signing key и не доказывает, что изменённый `super/system` будет принят загрузчиком. Восстановление после потери питания на точной ревизии платы также пока не испытано.

Обязательные условия выпуска перечислены здесь: [UPDATE_RELEASE_SAFETY_GATE_RU.md](UPDATE_RELEASE_SAFETY_GATE_RU.md).

## Статусы файлов

- `TESLA_S906_CleanYourTV_MINIMAL_GLASS_Provisioning.zip` — настройка Android launcher/theme, не прошивка.
- `system.trimmed.UNSIGNED_STAGING_ONLY_DO_NOT_FLASH.img` — офлайн-образ для лабораторного анализа, не прошивка.
- `TESLA_S906_FEATURE_PRESERVING_TRIM_STAGING_NOT_FLASHABLE.zip` — лабораторный staging с отчётами, не прошивка.
- USB UPDATE / flashable firmware — **НЕ ВЫПУЩЕН**.

Текущий статус — **NO-GO / NOT FLASHABLE**. Пока не подтверждены OEM-подпись, update verifier, backup/restore, безопасная схема без GPT/userdata erase и полные испытания на запасной плате той же ревизии, изменённый образ нельзя передавать на прошивку телевизора.
