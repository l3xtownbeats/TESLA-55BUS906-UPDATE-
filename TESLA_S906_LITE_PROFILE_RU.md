# TESLA 55S906BUS — профиль максимально облегчённой прошивки (Lite)

Статус: проектирование по фактической конфигурации устройства и архиву обновления; это **не готовый для прошивки образ**.

## 1. Главный приоритет — производительность ТВ

Приоритеты строго в таком порядке:
1. Минимальная фоновая нагрузка на CPU и RAM в режиме ожидания и при просмотре видео.
2. Быстрый запуск телевизора, домашнего экрана, настроек и переключения источников.
3. Минимальный размер системных и пользовательских приложений во внутренней памяти.
4. Сохранение полноценного 4K-видеотракта, HDMI, звука, сети, пульта и стабильности.
5. Удаление рекламы, промо, рекомендательных лент, demo и ненужных предустановленных приложений.

Цель — не просто уменьшить размер прошивки на бумаге, а получить измеримое снижение фоновых процессов, PSS/RAM, wakeups и CPU/GPU времени без ухудшения воспроизведения 4K.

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
- региональные файлы, сертификаты, ключи, calibration, NVRAM, EDID, MAC/serial, Widevine DRM provisioning и HDCP keys. Netflix-specific приложения и сервисы удаляются, но общие DRM/HDCP-компоненты и персональные ключи устройства сохраняются.

Не использовать разделы и ключи другого телевизора. Сертификаты, HDCP/Widevine, panel calibration и NVRAM привязаны к конкретному экземпляру.

## 4. Что является кандидатами на удаление из пользовательского интерфейса

Кандидат не означает автоматическое удаление: проверить package ownership, shared UID, providers, receivers, services, permissions и зависимости.

| Компонент / категория | Решение профиля |
|---|---|
| RAM Cleaner (`com.booster.ram.ramcleaner`) | СОХРАНИТЬ по прямому требованию пользователя; включить как обычное непривилегированное приложение и оставить первым ярлыком лаунчера |
| Рекламные/партнёрские витрины, demo, trial, промо-APK | Удалить после проверки, что не используется системным launcher или TV Settings |
| Дублирующиеся галереи, музыка, локальный видеоплеер | Удалить только при наличии альтернативы и отсутствии OEM-зависимостей |
| Live wallpapers, тяжёлые заставки, анимированные фоновые экраны | Удалить/отключить, оставить простой статичный фон |
| Автозапускаемые рекомендации/контентные ленты | Отключить штатными настройками, если возможно |
| YouTube TV | Не вшивать по умолчанию; при необходимости пользователь устанавливает отдельно. Не удалять Google-зависимости без проверки |
| Netflix (`com.netflix.ninja`, `com.mstar.netflixobserver`, `com.mediatek.partner.netflix`) | Полностью исключить из Lite: удалить три APK/пакета и только подтверждённые Netflix-specific hooks после проверки manifests и reverse dependencies; Widevine и HDCP оставить |
| LAMPA / ViMu / TorrServe | Не вшивать в системный образ. Устанавливать отдельно как пользовательские приложения |
| App store / Google Play Store | Сделать отдельным вариантом: удаление уменьшает фон, но лишает штатного способа обновления/установки приложений |
| `com.smartdevice.livetv`, `com.mediatek.tvinput`, `com.mediatek.tv.agent` | Сохранить: критический TV/input/OEM stack |
| `com.smartdevice.factory` | Сохранить для диагностики и восстановления; не запускать без необходимости |
| `com.mediatek.tvinputservice.arbitratorservice` | Сохранить: маршрутизация TV input |
| `com.mstar.android.tv.disclaimercustomization` | Только после разбора manifest, receivers и зависимости от региональных/сертификационных экранов |


## 5.1. RAM Cleaner и главный экран — обязательное пользовательское требование

Сохранить APK `com.booster.ram.ramcleaner` из отдельного репозитория RAM-Cleaner-7:
`firmware-overlay/RAMCleaner/RAMCleaner.apk` — отдельный payload provisioning ZIP, не системный раздел.

Эталон: `TESLA-55BUS906/Screenshot_2026-11-28_222216.png`. Плитка «Очистка памяти» должна быть в строке 1 / колонке 1 (верхняя левая позиция), сетка — шесть колонок, подписи приложений видны под плитками.

Дамп реального ТВ фиксирует активный Home component `com.gathin.tvhome/.MainActivity`. Однако аудит factory system/vendor image обнаружил Google TV Launcher `com.google.android.tvlauncher`, а `com.gathin.tvhome` и RAM Cleaner там отсутствуют. Следовательно, CleanYourTV из снимка установлен отдельно; его наличие после чистой перепрошивки не гарантируется. Не подменять его APK и не удалять Google TV Launcher без отдельного подтверждения совместимости.

Для CleanYourTV v3.6.0 найден поддерживаемый theme overlay: `/sdcard/Android/data/com.gathin.tvhome/files/config.json`, доступный через ThemeProvider `content://com.gathin.tvhome.theme/config.json`. Windows provisioner сохраняет старый внешний JSON, объединяет его с новой раскладкой, поднимает RAM Cleaner на первую позицию, проверяет запись чтением и назначает CleanYourTV default HOME через Android PackageManager. Он не заменяет APK лаунчера и не force-stop'ит его. Provisioner требует установленный CleanYourTV с совместимым ThemeProvider и ADB; на физическом ТВ ещё не запускался.

Важно: изменение theme signature может сбросить приватные настройки CleanYourTV (animations, advanced effects, wallpaper choice, dock opacity, clock format и другие). Старый внешний JSON резервируется; приватные SharedPreferences недоступны без root. Смена `dock_apps` также делает прежний ручной `order.txt` несовместимым. RAM Cleaner гарантированно получает первый приоритет; прежний ручной порядок остальных плиток не реконструируется.

RAM Cleaner устанавливается как обычное удаляемое приложение в `/data/app` через ADB, не в `/system/app`, `/system/priv-app` или `/product/app`. После первоначальной установки сценарий записывает marker в external files CleanYourTV; повторный запуск provisioner не восстановит Cleaner после ручного удаления. Пользователь может полностью удалить его в Android Settings → Apps → Uninstall. APK signer текущей установленной копии на ТВ ещё не сравнен; `adb install -r` должен завершиться отказом при несовпадении подписи, без принудительного удаления старой версии. Не выдавать privileged permissions и не запускать Cleaner автоматически.

## 5. Какой релиз проектируется

### TESLA S906 Lite — рекомендуемый базовый вариант
- оригинальный vendor/system framework без модификации закрытых драйверов;
- удалены подтверждённые рекламные, demo, дублирующие и неиспользуемые пользовательские APK;
- отключён автозапуск необязательных приложений, если это доступно штатной конфигурацией;
- статичный фон, без live wallpaper и тяжёлых виджетов;
- три системных масштаба анимации по умолчанию 0.5×; настройки остаются пользовательскими;
- Netflix-приложение и Netflix-specific сервисы исключаются, общие Widevine/HDCP компоненты остаются;
- сохранены HDMI, CEC, Wi-Fi, Bluetooth, USB, аудио, декодеры, TV input и заводские настройки;
- сохранить RAM Cleaner (`com.booster.ram.ramcleaner`) как обычное непривилегированное приложение; не запускать автоматическую очистку/автокилл в фоне без отдельного подтверждения и измерений. Другие task killer и fake CPU/GPU booster не добавлять.

### TESLA S906 Lite TV-only — возможный второй вариант
- ещё меньше предустановленных приложений;
- без Play Store/пользовательской витрины только после проверки зависимостей;
- сохранить TV, HDMI, сеть, Settings и один лёгкий launcher;
- пользовательские плееры устанавливаются по мере необходимости.

Второй вариант не должен заменять первый, пока не проверены DRM, обновления, голосовой ввод и восстановление.

## 6. План оптимизации именно под скорость и низкое потребление ресурсов

| Область | Что делаем | Что не делаем |
|---|---|---|
| Launcher / UI | Один лёгкий статичный домашний экран, без рекламной ленты, autoplay preview, live wallpaper и тяжёлых виджетов; reduced motion | Не заменяем TV input/Settings и не ломаем обработку пульта/HDMI CEC |
| Android animations | На первичной настройке задать window/transition/animator duration scales = 0.5×; пользователь может менять позже | Не переустанавливать значения при каждой загрузке |
| Background apps | Удаляем подтверждённые promo/demo/booster и лишние автозапускаемые пользовательские приложения; отключаем ненужную синхронизацию штатными средствами | Не отключаем Android System, SystemUI, Package Manager, SettingsProvider, TV API и системные службы |
| RAM | Снижаем число ненужных постоянно живущих процессов; сохраняем RAM Cleaner как запрошенное приложение и проверяем его фактический фоновой PSS/CPU | Не выдаём Cleaner привилегии, не включаем автокилл без теста, не «освобождаем» page cache и не отключаем zRAM наугад |
| CPU | Убираем polling, автозапуск, рекламу, индексаторы и фоновые задачи только после установления владельца процесса | Не меняем CPU governor, частоты, напряжение, scheduler и thermal policy |
| GPU / видео | Оставляем Mali driver, HWC/gralloc, OMX.MS аппаратные декодеры, codec XML, SurfaceFlinger и vendor video pipeline; убираем только постоянные визуальные эффекты лаунчера | Не удаляем GPU/display библиотеки, не форсируем частоты Mali, не отключаем аппаратное декодирование |
| Storage | Убираем ненужные APK и ресурсы, неиспользуемые языковые/демо-материалы только после проверки references | Не обещаем, что удалённые APK увеличат /data: system-раздел может иметь фиксированный размер |
| Power / idle | Убираем приложения с постоянными wakeups и фоновой сетью; проверяем deep idle и нагрев в простое | Не маскируем нагрузку остановкой системных служб и не отключаем охлаждение/защиту |

### Целевой набор системы

Один лёгкий launcher; Android TV framework и Settings; полный vendor TV/input/HDMI/audio/network stack; системный media framework и аппаратные кодеки; браузер/WebView и сертификационные компоненты только в той мере, в какой они нужны штатным сценариям. Все потоковые клиенты, магазин и утилиты — отдельно устанавливаемые пользовательские приложения, а не обязательная часть Lite system image.

### Как доказываем ускорение

Сравнение Stock vs Lite на одном и том же телевизоре, после одинакового cold boot и одинаковой выдержки:
- время от включения до готового домашнего экрана;
- idle MemAvailable и суммарный PSS фоновых процессов через 5 и 15 минут;
- средняя/пиковая CPU utilization в простое и во время одного и того же видео;
- число фоновых процессов, wakelocks и частота пробуждений;
- GPU load и frame drops, когда доступны корректные OEM-метрики;
- время открытия меню и переключения HDMI;
- 4K60, HDR, звук, CEC, Wi-Fi/BT и DRM — функциональные тесты.

Цифры «свободной RAM» без одинакового сценария не принимаются как результат. Увеличение MemFree само по себе не цель: Android использует память под файловый cache; важны MemAvailable, PSS, задержки и отсутствие фоновой нагрузки.

## 6.1. Анимации по умолчанию — 0.5×

При первичной настройке Android 10 скрипт `APPLY_TESLA_S906_LITE_DEFAULTS.ps1` однократно задаёт и проверяет три global settings:
- `window_animation_scale=0.5`;
- `transition_animation_scale=0.5`;
- `animator_duration_scale=0.5`.

Скрипт не запускается при каждом старте. Пользователь может менять значения в Developer options.

## 6.2. Удаление Netflix

Целевые пакеты в factory image:
- `com.netflix.ninja` — `system/app/Netflix/Netflix.apk`;
- `com.mstar.netflixobserver` — `system/product/app/MNetflixObserver/MNetflixObserver.apk`;
- `com.mediatek.partner.netflix` — `system/product/app/NetflixLaunchService/NetflixLaunchService.apk`.

Workflow собирает SHA-256, package metadata, permissions, manifest activities/services/receivers/providers и строки из этих APK, отдельно проверяет `com.mediatek.hotkey.dispatcher`, а также ищет package references в XML/RC конфигурации system/product/vendor. Удалять нужно три Netflix-пакета и только подтверждённые Netflix-specific hooks. Не удалять `com.mediatek.hotkey.dispatcher`, Widevine DRM, HDCP, OEM crypto services, MediaCodec/OMX, аппаратные декодеры, MediaTek TV/input/HDMI stack или персональные ключи. Физическое удаление из logical images и перепаковка ещё не выполнены: для этого сначала требуется завершить dependency audit и проверку штатного update verifier/подписей.

## 7. Ожидаемые эффекты и ограничения

На устройстве 2 GB RAM. В одном системном снимке было около 811 MB MemAvailable, но это не постоянная цифра и не означает, что вся память свободна для приложения. Android/Linux использует RAM под cache; ориентироваться нужно на MemAvailable, PSS, число процессов и реальные задержки.

Удаление фонового приложения может снизить число автозапусков и среднее потребление RAM/CPU. Уменьшение размера APK не гарантирует, что пользовательское хранилище вырастет на ту же величину: системные разделы могут иметь фиксированный размер, а update container — собственное сжатие.

Не обещать прирост FPS/частоты GPU: интерфейс и декодирование видео ограничены SoC и vendor stack. Не менять CPU/GPU governor, частоты, напряжение, thermal throttling, CMA, zRAM/swap или размер видеобуферов без документации и измерений. Не отключать системные процессы ради увеличения показателя Free RAM.

## 8. Что должно пройти до сборки образа

1. Успешная проверка всех 37 томов RAR и CRC/SHA.
2. Полное извлечение update container, manifest, scripts и всех partition images.
3. Подтверждение target model, board, region, panel, PQ/AQ и текущей ветки загрузчика.
4. Определение secure boot, encryption, signature verification и точного способа приёма OTA/USB upgrade.
5. Инвентаризация APK, services, init rc, permissions, shared UID, framework jars и vendor dependencies.
6. Список кандидатов с причиной удаления, размером, зависимостями и планом отката.
7. Проверка возможности repack/re-sign официальным инструментом производителя. Если частная подпись недоступна, не выдавать модифицированный пакет как прошиваемый.
8. Проверка установки/восстановления на резервном устройстве или документированным recovery-путём; один лишь успешный repack не доказывает boot.
9. Контрольные замеры до/после: cold boot, idle RAM/PSS, CPU idle, фоновые wakelocks, переключение HDMI, CEC, Wi-Fi, BT, звук, 4K60, HDR, YouTube/DRM и USB.

## 9. Безопасное правило

До появления проверенного полного дампа конкретного телевизора не удалять и не перезаписывать его partitions. Не прошивать чужие Skyworth/Metz/Coocaa образы. Не публиковать персональные device certificates, private keys, HDCP/Widevine data, MAC/serial или NVRAM.
