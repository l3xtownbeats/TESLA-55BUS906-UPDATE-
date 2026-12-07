# TESLA 55S906BUS — профиль максимально облегчённой прошивки (Lite)

Статус: проектирование по фактической конфигурации устройства и архиву обновления; это **не готовый для прошивки образ**.

## 1. Цель

Собрать минимальную, быструю и свободную от рекламных/партнёрских приложений систему для:
- TESLA 55S906BUS / Tesla S906;
- board/core 9K53G / 55G7A;
- panel profile 7694-55G7A0-TB01_V003_20200813;
- MediaTek MT9602 / MStar M7332;
- Android 10, API 29, 32-bit userspace;
- 4 × Cortex-A53, Mali-G52, 2 GB RAM, 16 GB eMMC-class storage;
- 4K panel, 60 Hz.

Основная цель — меньше фоновых процессов, автозапуска, рекламных экранов и неиспользуемых APK. Не удалять системные компоненты ради красивого списка или нескольких мегабайт.

## 2. Принцип сборки

**Сначала извлечение и инвентаризация всех разделов, затем минимальные изменения, затем повторная упаковка только штатным форматом и только при подтверждённой совместимости secure-boot/update verifier.**

Исходный архив:
`MstarUpgrade_no_tvcertificatetvconfig_20220601.part001.rar` … `part037.rar`.
В репозитории том 022 сохранён как `part022.rar`. Название архива само по себе не подтверждает модель, регион, подпись, совместимость или возможность прошивки. Эти свойства нужно подтвердить из manifest/script и внутренних образов.

Сравниваем найденные в архиве версии с известной конфигурацией телевизора:
- build fingerprint: `Tesla/SW4H_Tesla/SW4H:10/QTG3.200617.002/20220523:user/release-keys`;
- system version: `A.10.0.0_9602_H_EU_0.0.1`;
- board/core: `9K53G / 55G7A`;
- panel: `7694-55G7A0-TB01_V003_20200813`;
- AQ/PQ/EDID/Overscan versions — сверить полностью, не только модель SoC.

Несовпадение любого критического идентификатора означает stop: не собирать и не устанавливать такой пакет.

## 3. Что сохраняется обязательно

Не удалять и не заменять без точного reverse-dependency анализа:
- bootloader/MBOOT, secure boot, kernel, DTB, recovery, update scripts и partition table;
- system framework, ART, package manager, permissions, SELinux policy, init scripts;
- vendor/ODM HAL и библиотеки MStar/MediaTek;
- HWC, gralloc, SurfaceFlinger, display/scaler, PQ/AQ, panel timing и panel configuration;
- MediaCodec, OMX.MS декодеры, codec XML, audio/video services;
- HDMI input, HDMI-CEC, HDCP, TV input, DTV/live TV, tuner и remote-control stack;
- Wi-Fi, Bluetooth, Ethernet, audio routing, USB host, input devices;
- TV Settings, SettingsProvider, TV API/Factory services и системный launcher fallback;
- WebView и Google components, пока не доказано, что нужные приложения/DRM/обновление их не требуют;
- региональные файлы, сертификаты, ключи, calibration, NVRAM, EDID, MAC/serial, Widevine/Netflix/HDCP provisioning.

Не использовать разделы и ключи другого телевизора. Сертификаты, HDCP/Widevine, panel calibration и NVRAM привязаны к конкретному экземпляру.

## 4. Что является кандидатами на удаление из пользовательского интерфейса

Кандидат не означает автоматическое удаление: проверить package ownership, shared UID, providers, receivers, services, permissions и зависимости.

| Компонент / категория | Решение профиля |
|---|---|
| RAM Cleaner / RAM Booster | Удалить, если это отдельное стороннее приложение; не заменять другим cleaner |
| Рекламные/партнёрские витрины, demo, trial, промо-APK | Удалить после проверки, что не используется системным launcher или TV Settings |
| Дублирующиеся галереи, музыка, локальный видеоплеер | Удалить только при наличии альтернативы и отсутствии OEM-зависимостей |
| Live wallpapers, тяжёлые заставки, анимированные фоновые экраны | Удалить/отключить, оставить простой статичный фон |
| Автозапускаемые рекомендации/контентные ленты | Отключить штатными настройками, если возможно |
| YouTube TV / Netflix | Не вшивать в минимальный образ по умолчанию; установить отдельно по необходимости. Не удалять их DRM/provisioning и Google-зависимости без проверки |
| LAMPA / ViMu / TorrServe | Не вшивать в системный образ. Устанавливать отдельно как пользовательские приложения |
| App store / Google Play Store | Сделать отдельным вариантом: удаление уменьшает фон, но лишает штатного способа обновления/установки приложений |
| `com.smartdevice.livetv`, `com.mediatek.tvinput`, `com.mediatek.tv.agent` | Сохранить: критический TV/input/OEM stack |
| `com.smartdevice.factory` | Сохранить для диагностики и восстановления; не запускать без необходимости |
| `com.mediatek.tvinputservice.arbitratorservice` | Сохранить: маршрутизация TV input |
| `com.mstar.android.tv.disclaimercustomization` | Только после разбора manifest, receivers и зависимости от региональных/сертификационных экранов |

## 5. Какой релиз проектируется

### TESLA S906 Lite — рекомендуемый базовый вариант
- оригинальный vendor/system framework без модификации закрытых драйверов;
- удалены подтверждённые рекламные, demo, дублирующие и неиспользуемые пользовательские APK;
- отключён автозапуск необязательных приложений, если это доступно штатной конфигурацией;
- статичный фон, без live wallpaper и тяжёлых виджетов;
- сохранены HDMI, CEC, Wi-Fi, Bluetooth, USB, аудио, декодеры, TV input и заводские настройки;
- никакого RAM Cleaner, task killer, fake CPU/GPU booster или изменения thermal policy.

### TESLA S906 Lite TV-only — возможный второй вариант
- ещё меньше предустановленных приложений;
- без Play Store/пользовательской витрины только после проверки зависимостей;
- сохранить TV, HDMI, сеть, Settings и один лёгкий launcher;
- пользовательские плееры устанавливаются по мере необходимости.

Второй вариант не должен заменять первый, пока не проверены DRM, обновления, голосовой ввод и восстановление.

## 6. Ожидаемые эффекты и ограничения

На устройстве 2 GB RAM. В одном системном снимке было около 811 MB MemAvailable, но это не постоянная цифра и не означает, что вся память свободна для приложения. Android/Linux использует RAM под cache; ориентироваться нужно на MemAvailable, PSS, число процессов и реальные задержки.

Удаление фонового приложения может снизить число автозапусков и среднее потребление RAM/CPU. Уменьшение размера APK не гарантирует, что пользовательское хранилище вырастет на ту же величину: системные разделы могут иметь фиксированный размер, а update container — собственное сжатие.

Не обещать прирост FPS/частоты GPU: интерфейс и декодирование видео ограничены SoC и vendor stack. Не менять CPU/GPU governor, частоты, напряжение, thermal throttling, CMA, zRAM/swap или размер видеобуферов без документации и измерений. Не отключать системные процессы ради увеличения показателя Free RAM.

## 7. Что должно пройти до сборки образа

1. Успешная проверка всех 37 томов RAR и CRC/SHA.
2. Полное извлечение update container, manifest, scripts и всех partition images.
3. Подтверждение target model, board, region, panel, PQ/AQ и текущей ветки загрузчика.
4. Определение secure boot, encryption, signature verification и точного способа приёма OTA/USB upgrade.
5. Инвентаризация APK, services, init rc, permissions, shared UID, framework jars и vendor dependencies.
6. Список кандидатов с причиной удаления, размером, зависимостями и планом отката.
7. Проверка возможности repack/re-sign официальным инструментом производителя. Если частная подпись недоступна, не выдавать модифицированный пакет как прошиваемый.
8. Проверка установки/восстановления на резервном устройстве или документированным recovery-путём; один лишь успешный repack не доказывает boot.
9. Контрольные замеры до/после: cold boot, idle RAM/PSS, CPU idle, фоновые wakelocks, переключение HDMI, CEC, Wi-Fi, BT, звук, 4K60, HDR, YouTube/DRM и USB.

## 8. Безопасное правило

До появления проверенного полного дампа конкретного телевизора не удалять и не перезаписывать его partitions. Не прошивать чужие Skyworth/Metz/Coocaa образы. Не публиковать персональные device certificates, private keys, HDCP/Widevine data, MAC/serial или NVRAM.
