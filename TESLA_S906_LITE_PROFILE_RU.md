# TESLA 55S906BUS — профиль максимально облегчённой прошивки (Lite)

Статус: проектирование по фактической конфигурации устройства и архиву обновления; это **не готовый для прошивки образ**.


## Актуальное решение по HOME и приложениям — приоритет над прежними заметками

- Основной системный HOME: CleanYourTV, package `com.gathin.tvhome`, Activity `com.gathin.tvhome/.MainActivity`; использовать его как полноценный Android TV launcher.
- Boot flow: TESLA logo → Android TV boot animation → CleanYourTV home screen. Родной Android TV Home не показывается после заставки.
- RAM Cleaner (`com.booster.ram.ramcleaner`) — отдельное необязательное приложение: APK не включать в прошивку/ZIP; владелец устанавливает и удаляет его сам. При наличии пакет отображается первой плиткой HOME.
- Google TV Launcher `com.google.android.tvlauncher` отключать только после подтверждённого HOME handover и успешного отката.
- Не считать `com.gaihin.tvhome` правильным идентификатором: upstream-исходники и manifest используют `com.gathin.tvhome`.
- Эта актуальная схема заменяет противоречивые старые формулировки в исторических разделах ниже.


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
- DTS Studio Sound / surround-sound processing: сохранить штатные библиотеки, HAL/DSP-компоненты и конфигурацию, если они присутствуют в исходной прошивке и требуются аудиотракту;
- HDMI input, HDMI-CEC, HDCP, TV input, DTV/live TV, tuner и remote-control stack;
- Wi-Fi, Bluetooth, Ethernet, audio routing, USB host, input devices;
- TV Settings, SettingsProvider, TV API/Factory services; штатный Google TV Launcher сохранять только как временный rollback до установки и проверки CleanYourTV, затем отключить безопасным HOME-handover workflow;
- WebView и Google components, пока не доказано, что нужные приложения/DRM/обновление их не требуют;
- региональные файлы, сертификаты, ключи, calibration, NVRAM, EDID, MAC/serial, Widevine DRM provisioning и HDCP keys. Netflix-specific приложения и сервисы удаляются, но общие DRM/HDCP-компоненты и персональные ключи устройства сохраняются.

Не использовать разделы и ключи другого телевизора. Сертификаты, HDCP/Widevine, panel calibration и NVRAM привязаны к конкретному экземпляру.

## 4. Приложения, которые удаляются или отключаются в Lite MAX

По прямому требованию пользователя перечисленные ниже категории не оставляются в интерфейсе и не должны работать в фоне. Перед физическим удалением APK выполнить read-only проверку package ownership, shared UID, providers, receivers, services, permissions, launcher references и reverse dependencies. Если отдельный файл обслуживает критическую функцию, удалить только рекламный/пользовательский компонент, не системную зависимость.

| Компонент / категория | Решение Lite MAX |
|---|---|
| Рекламные/партнёрские витрины, demo, trial и промо-APK | УДАЛИТЬ; рекламные и промо-автозапуски отключить |
| Дублирующиеся галереи, локальные плееры и музыкальные приложения | УДАЛИТЬ дубликаты; оставить не более одного подтверждённого штатного средства локального USB-воспроизведения, если оно реально нужно TV stack |
| Live wallpapers, тяжёлые заставки и анимированные фоновые экраны | УДАЛИТЬ/ОТКЛЮЧИТЬ; оставить статичный фон |
| Автозапускаемые рекомендации и контентные ленты | УДАЛИТЬ/ОТКЛЮЧИТЬ; убрать рекомендации и autoplay из HOME |
| Автозапускаемые рекламные сервисы | ОТКЛЮЧИТЬ/УДАЛИТЬ после проверки; запретить самозапуск, рекламные receivers/jobs и рекламные уведомления |
| Ненужные фоновые пользовательские приложения | УДАЛИТЬ, если они не нужны владельцу для использования ТВ и не являются OEM-зависимостью |
| Speed Channels (`com.smartdevice.speedchannels`) | ОТКЛЮЧИТЬ; физическое удаление — только если reverse-dependency audit подтверждает отсутствие системной зависимости |
| Dynamic System Updates (`com.android.dynsystem`) | ОТКЛЮЧИТЬ после проверки, что штатный OTA/MBOOT/UPDATE DATE путь не использует пакет; не удалять Android update/recovery механизмы |
| Google TV Launcher (`com.google.android.tvlauncher`) | ОТКЛЮЧИТЬ только после того, как CleanYourTV назначен HOME, запущен и проверен после cold boot; выполнять через CleanYourTV upstream installer/Home guard с rollback |
| Google Services Framework (`com.google.android.gsf`) | Целевое ОТКЛЮЧИТЬ по требованию пользователя; проверить Play Store sign-in/updates, GMS apps and network-dependent TV features; вернуть при регрессии |
| Trichrome Library (`com.google.android.trichromelibrary`) | Целевое ОТКЛЮЧИТЬ; только если WebView/Settings/Play Store проходят тесты без неё; иначе оставить включённой |
| Google TTS (`com.google.android.tts`) | ОТКЛЮЧИТЬ; проверить голосовой поиск, озвучивание и accessibility |
| Google TV Recommendations (`com.google.android.tvrecommendations`) | ОТКЛЮЧИТЬ после перехода HOME на CleanYourTV |
| Netflix (`com.netflix.ninja`, `com.mstar.netflixobserver`, `com.mediatek.partner.netflix`) | УДАЛИТЬ три Netflix-specific APK/hooks; Widevine, HDCP, common DRM и OEM crypto сохранить |
| Facebook Watch | Package ID извлечь из APK inventory | УДАЛИТЬ приложение и его собственные автозапуски |
| Retail Demo / OceanusDemo | Точные package ID извлечь из APK inventory | УДАЛИТЬ demo-приложения и promo receivers; не трогать общие Factory/TV services |
| EPOP Player | Точный package ID извлечь из APK inventory | УДАЛИТЬ пользовательский EPOP Player; сохранить общие codecs/media framework/TV input |
| DailyPlay / recommendations | Точный package ID извлечь из APK inventory | УДАЛИТЬ DailyPlay и его рекламные/рекомендательные компоненты |
| Live Wallpapers / Backdrop | Точные package ID извлечь из APK inventory | УДАЛИТЬ приложения и их собственные фоновые ресурсы; оставить только нужный системный screensaver path, если без него есть риск выгорания панели |
| Дублирующиеся плееры и галереи | Package ID извлечь из APK inventory | УДАЛИТЬ дубликаты; сохранить Android Media Provider, TV input, аппаратные декодеры и один действительно необходимый системный media component |
| Рекламные приложения и промо | Package ID извлечь из APK inventory | УДАЛИТЬ приложения, отключить их receivers/jobs/автозапуск |
| YouTube TV (`com.google.android.youtube.tv`) | НЕ включать в Lite system image по умолчанию; пользователь может установить отдельно. Google-зависимости сохранить |
| Prime Video (`com.amazon.amazonvideo.livingroom`) | УДАЛИТЬ по прямому требованию пользователя |
| Google Play Store (`com.android.vending`) | СОХРАНИТЬ для установки и обновления пользовательских приложений |
| LAMPA / ViMu / TorrServe | Не вшивать в system image; это отдельно устанавливаемые пользовательские приложения |
| CleanYourTV (`com.gathin.tvhome`) | СОХРАНИТЬ и назначить единственным основным HOME; автоматически показывать после загрузочной заставки Android TV |
| RAM Cleaner MOD v2.0 (`com.booster.ram.ramcleaner`) | НЕ ВШИВАТЬ и не добавлять в ZIP; пользователь устанавливает/удаляет самостоятельно. Только optional first-tile package preference в CleanYourTV |
| `com.smartdevice.livetv`, `com.mediatek.tvinput`, `com.mediatek.tv.agent` | СОХРАНИТЬ: критический TV/input/OEM stack |
| `com.mediatek.tvinputservice.arbitratorservice` | СОХРАНИТЬ: маршрутизация TV input |
| `com.smartdevice.factory` | СОХРАНИТЬ для диагностики и восстановления; не запускать без необходимости |
| `com.mstar.android.tv.disclaimercustomization` | СОХРАНИТЬ до отдельного подтверждения, что региональные/сертификационные экраны не зависят от него |



## 4.1. Базовый список приложений и служб, которые остаются в Lite MAX

Этот список собран по APK inventory заводских `system/vendor` разделов и подтверждённым требованиям пользовательской конфигурации. Это целевой состав после оптимизации, а не утверждение, что Lite MAX уже собрана или установлена.

### Интерфейс и приложения пользователя

| Назначение | Пакет / компонент | Решение |
|---|---|---|
| Основной HOME | CleanYourTV — `com.gathin.tvhome/.MainActivity` | СОХРАНИТЬ; назначить системным HOME и запускать автоматически после заставки Android TV; родной Android TV Home не показывать |
| Необязательная первая плитка HOME | Package ID `com.booster.ram.ramcleaner` | Только preference по Package ID в `dock_apps`/`library_apps`; без APK payload/автоустановки; если приложения нет, ярлык пропускается |
| Полные настройки телевизора | `com.android.tv.settings` | СОХРАНИТЬ; не подменять урезанным быстрым меню |
| Системный интерфейс | `com.android.systemui` | СОХРАНИТЬ |
| Магазин приложений | `com.android.vending` | СОХРАНИТЬ Google Play Store |
| Prime Video | `com.amazon.amazonvideo.livingroom` | УДАЛИТЬ |
| Sky Local Media | `com.tianci.localmedia` | УДАЛИТЬ по прямому требованию пользователя; отдельно сохранить системный USB/media framework и codecs |
| Google TV Launcher | `com.google.android.tvlauncher` | ОТКЛЮЧИТЬ после успешной передачи HOME на CleanYourTV и проверки отката; не удалять физически до завершения испытаний |

YouTube TV (`com.google.android.youtube.tv`) не включать в Lite system image по умолчанию. Пользователь сможет установить его отдельно через Play Store. LAMPA, ViMu и TorrServe также не вшивать в системный образ.

### ТВ, пульт, экран, звук и подключения

Сохранить следующие заводские компоненты, обнаруженные в inventory, после проверки точных зависимостей:
- Live TV и ТВ-службы: `com.smartdevice.livetv`, `com.mediatek.tvinput`, `com.mediatek.tv.agent`, `com.mediatek.tvinputservice.arbitratorservice`, `com.mediatek.wwtv.setupwizard`.
- Пульт и клавиши: `com.mediatek.hotkey.dispatcher`, Android Input Devices; назначение INFO на полные TV Settings реализовать через фактический штатный key dispatch.
- Экран/OEM: `com.mediatek.OledFuctionService`, действующие TV resource overlays, `com.mstar.android.tv.disclaimercustomization`.
- Звук и Bluetooth: штатные audio HAL/DSP/DTS-компоненты и `com.smartdevice.duplebluetooth`, если он является OEM-мостом Bluetooth Audio.
- Сеть: Android NetworkStack, `com.mediatek.network`, Wi-Fi/Bluetooth/Ethernet и `com.smartdevice.firewall`.
- Дополнительные ТВ-подключения: `com.smartdevice.dtv.icast` для casting, если проверка подтверждает его назначение; `com.smartdevice.factory` оставить для диагностики и восстановления.

### Android и Google-службы, которые остаются

Сохранить Android Framework/ART, SystemUI, Package Manager, Permission Controller, SettingsProvider, системные провайдеры TV/Media/Downloads/External Storage, Android Bluetooth/Input Devices, NetworkStack, Captive Portal, KeyChain/CertInstaller, backup/restore providers, а также:
- Google Play Services `com.google.android.gms`, Permission Controller и Google Play Store — сохранить до отдельного функционального решения;
- Google Services Framework `com.google.android.gsf` — целевое ОТКЛЮЧИТЬ по требованию пользователя, с обязательным тестом Play Store/GMS/account/sync/push;
- Trichrome Library `com.google.android.trichromelibrary` — целевое ОТКЛЮЧИТЬ по требованию пользователя, только если тесты подтверждают работу WebView-dependent компонентов;
- TTS `com.google.android.tts` — ОТКЛЮЧИТЬ по требованию пользователя; проверить voice/accessibility сценарии;
- Google Ext Services/Shared, WebView и Google TV Remote Service — проверить реальные зависимости и сохранить только нужные системные компоненты;
- MediaCodec/OMX, audio/video services, DRM/Widevine/HDCP и OEM crypto;
- полный vendor HAL, USB/HDMI/CEC, tuner, display/PQ/AQ и panel stack.

DTS Studio Sound остаётся частью штатного аудиотракта и включается по умолчанию только при первичной настройке; после изменения пользователем его выбор не перезаписывается.

### Не остаются в Lite MAX

После read-only dependency audit удалить или отключить:
- Netflix APK и Netflix-only hooks;
- Facebook Watch, Retail Demo/OceanusDemo, EPOP Player, DailyPlay, рекламные магазины и промо-APK — УДАЛИТЬ;
- Speed Channels (`com.smartdevice.speedchannels`) — ОТКЛЮЧИТЬ;
- ACR/Google TV recommendations (`com.smartdevice.acr.recommendation`, `com.google.android.tvrecommendations`, а также фактический OEM recommendation package) — ОТКЛЮЧИТЬ/УДАЛИТЬ собственные компоненты после проверки HOME;
- Live Wallpapers/Backdrop — УДАЛИТЬ;
- дублирующие плееры, EPOP, галереи и музыкальные приложения — УДАЛИТЬ;
- ненужные фоновые пользовательские приложения, игры, рекламные receivers/jobs и автозапускаемые промо-сервисы.

Не удалять WebView, Play Services, codecs, system providers или OEM TV services только из-за фоновой активности. GSF, Trichrome и TTS целево отключаются по требованию пользователя, но только после read-only dependency audit и функциональных тестов; отключение GSF может нарушить Play Store/GMS. Каждый фактический APK deletion фиксировать по package ID, пути, SHA-256, зависимостям и результату теста.


## 5.1. CleanYourTV HOME и первый ярлык RAM Cleaner — обязательное требование

**CleanYourTV — полноценный Android TV Home-лаунчер именно для TESLA S906**, а не обычная пользовательская плитка и не приложение RAM Cleaner.

- Репозиторий исходников: https://github.com/Gathin23/cleanyourtv
- Подтверждённый package ID по исходникам: `com.gathin.tvhome`; Activity: `com.gathin.tvhome/.MainActivity`.
- Проект использует `minSdk 26` (Android 8.0+); целевая прошивка Android 10 / API 29 проходит минимальное требование.
- Документированный размер release launcher — около 575 KB; plain Java, AndroidX RecyclerView и DynamicAnimation; в README заявлены отсутствие INTERNET permission и фоновых сервисов. Фактический собранный APK всё равно сверять по manifest и размеру.
- В AndroidManifest у MainActivity есть HOME / DEFAULT / COMMON_HOME и LEANBACK_LAUNCHER intent filters. По назначению это настоящий HOME, а не только ярлык.
- В проекте есть theme/config механика для dock order, hidden apps, Live TV app, 4–7 плиток в ряду и reduced motion; есть App Library и управление плитками с пульта. Не включать ненужные add-ons.
- На главном экране порядок и внешний вид строить по эталону владельца: `TESLA-55BUS906/Screenshot_2026-11-28_222216.png`. RAM Cleaner (`com.booster.ram.ramcleaner`) — только необязательный ярлык по Package ID. APK не входит в образ/ZIP и не устанавливается скриптами; владелец ставит или удаляет его самостоятельно. Если приложение установлено, CleanYourTV показывает его первым; если отсутствует или удалено — запись пропускается.
- YouTube TV не вшивать по умолчанию; установить отдельно через Play Store при необходимости. LAMPA, ViMu и TorrServe не вшивать.

### Требуемая последовательность запуска
1. Фирменный экран TESLA остаётся штатным.
2. Сохраняется короткая плавная заставка Android TV.
3. После неё Android HOME автоматически открывает CleanYourTV (`com.gathin.tvhome/.MainActivity`).
4. Родной Android TV Home (`com.google.android.tvlauncher`) не должен показываться пользователю после заставки; его отключать только после того, как CleanYourTV реально назначен HOME, успешно запущен и проверен на cold boot/reboot.
5. Если HOME handover не прошёл, оставить/восстановить stock launcher. Не допускать пустого HOME или factory-test activity.

### Безопасная передача HOME
- Использовать процедуру upstream CleanYourTV: сначала backup package list, disabled packages, getprop и релевантных settings; затем установить подходящий release APK; затем назначить HOME через поддерживаемую Android процедуру; проверить `resolve-activity` / `dumpsys package` и focused activity; только потом отключить распознанный stock launcher.
- Upstream scripts применяют reversible `pm disable-user --user 0`, не выполняют массовый `pm uninstall`; сохранять этот принцип для live device debloat и хранить restore record. Физическое исключение APK из будущего system image вести отдельно, с manifest/зависимостями/хэшами и возможностью восстановления.
- Upstream Home guard распознаёт ряд stock launchers, но это не заменяет проверку конкретной прошивки TESLA S906. Не копировать вслепую чужой device debloat list и не отключать setup wizard/TV components по названию.
- Точная модель/board уже указана в разделе 2; конкретную комбинацию HOME resolver, stock package и boot flow подтвердить на устройстве до образной интеграции.
- После handover проверить HOME, BACK, D-pad, OK, Settings, INFO, Live TV, HDMI/Input, long-press volume, Bluetooth/USB и возврат из приложений; проверить cold boot, warm reboot и восстановление после force-stop/сбоя лаунчера.
- При UPDATE сохранить CleanYourTV APK, его данные, config/theme и пользовательские настройки. Не переустанавливать поверх существующей версии без проверки подписи и без backup.

### RAM Cleaner — только самостоятельная установка владельцем
- Не добавлять APK в firmware image, system/product/vendor, CleanYourTV APK или provisioning ZIP.
- Скрипты прошивки не устанавливают, не обновляют, не включают, не восстанавливают и не удаляют RAM Cleaner.
- Package ID `com.booster.ram.ramcleaner` записан первым в `dock_apps` и `library_apps` только как необязательная настройка ярлыка.
- Если владелец установил приложение, CleanYourTV помещает его в первую позицию. Если оно отсутствует или удалено, launcher пропускает его.


## 5. Какой релиз проектируется

### TESLA S906 Lite — рекомендуемый базовый вариант
- CleanYourTV (`com.gathin.tvhome`) установлен и назначен основным Android TV HOME; тема MINIMAL GLASS по умолчанию; загрузочная последовательность TESLA → Android TV → CleanYourTV сохранена;
- оригинальный vendor/system framework без модификации закрытых драйверов;
- удалены подтверждённые рекламные, demo, дублирующие и неиспользуемые пользовательские APK;
- отключён автозапуск необязательных приложений, если это доступно штатной конфигурацией;
- статичный фон, без live wallpaper и тяжёлых виджетов;
- три системных масштаба анимации по умолчанию 0.5×; настройки остаются пользовательскими;
- Netflix-приложение и Netflix-specific сервисы исключаются, общие Widevine/HDCP компоненты остаются;
- сохранены HDMI, CEC, Wi-Fi, Bluetooth, USB, аудио, декодеры, TV input и заводские настройки;
- RAM Cleaner (`com.booster.ram.ramcleaner`) не вшивать и не включать в provisioning ZIP. В CleanYourTV оставить только необязательную preference первой плитки; владелец устанавливает/удаляет APK самостоятельно. Не запускать его автоматически и не включать автокилл/очистку в фоне. Другие task killer и fake CPU/GPU booster не добавлять.

### TESLA S906 Lite TV-only — возможный второй вариант
- ещё меньше предустановленных приложений;
- без Play Store/пользовательской витрины только после проверки зависимостей;
- сохранить TV, HDMI, сеть, Settings и один лёгкий launcher;
- пользовательские плееры устанавливаются по мере необходимости.

Второй вариант не должен заменять первый, пока не проверены DRM, обновления, голосовой ввод и восстановление.

## 6. План оптимизации именно под скорость и низкое потребление ресурсов

| Область | Что делаем | Что не делаем |
|---|---|---|
| Launcher / UI | CleanYourTV — основной HOME, MINIMAL GLASS по умолчанию: 6 колонок, быстрый reduced motion, стеклянный фокус и мягкий app-colour glow, приветствие/яркая дата, подписанные кнопки и цветовой Wi-Fi status; без обоев и advanced effects. RAM Cleaner — необязательный ярлык по Package ID, без APK | Не заменяем TV input/Settings и не ломаем обработку пульта/HDMI CEC |
| Android animations | На первичной настройке задать window/transition/animator duration scales = 0.5×; пользователь может менять позже | Не переустанавливать значения при каждой загрузке |
| Audio / DTS Studio Sound | При первичной настройке Lite установить DTS Studio Sound / объёмный звук в положение ВКЛ по умолчанию, если штатный аудиодрайвер и интерфейс действительно предоставляют эту настройку | Не включать DTS принудительно при каждой загрузке, не сбрасывать пользовательский выбор после UPDATE и не подменять звуковой профиль без согласия пользователя |
| Background apps | Удаляем подтверждённые promo/demo/booster и лишние автозапускаемые пользовательские приложения; отключаем ненужную синхронизацию штатными средствами | Не отключаем Android System, SystemUI, Package Manager, SettingsProvider, TV API и системные службы |
| RAM | Минимизируем автозапуски и постоянные процессы; CleanYourTV не имеет INTERNET permission/фоновых служб по upstream README; RAM Cleaner запускается только пользователем | Не выдаём Cleaner привилегии, не включаем автокилл, не «освобождаем» page cache и не отключаем zRAM наугад |
| CPU | Убираем polling, автозапуск, рекламу, индексаторы и фоновые задачи только после установления владельца процесса | Не меняем CPU governor, частоты, напряжение, scheduler и thermal policy |
| GPU / видео | Оставляем Mali driver, HWC/gralloc, OMX.MS аппаратные декодеры, codec XML, SurfaceFlinger и vendor video pipeline; убираем только постоянные визуальные эффекты лаунчера | Не удаляем GPU/display библиотеки, не форсируем частоты Mali, не отключаем аппаратное декодирование |
| Storage | Убираем ненужные APK и ресурсы, неиспользуемые языковые/демо-материалы только после проверки references | Не обещаем, что удалённые APK увеличат /data: system-раздел может иметь фиксированный размер |
| Power / idle | Убираем приложения с постоянными wakeups и фоновой сетью; проверяем deep idle и нагрев в простое | Не маскируем нагрузку остановкой системных служб и не отключаем охлаждение/защиту |

### Целевой набор системы

CleanYourTV (`com.gathin.tvhome`) как основной HOME; Android TV framework и Settings; полный vendor TV/input/HDMI/audio/network stack; системный media framework и аппаратные кодеки; браузер/WebView и сертификационные компоненты только в той мере, в какой они нужны штатным сценариям. Все потоковые клиенты, магазин и утилиты — отдельно устанавливаемые пользовательские приложения, а не обязательная часть Lite system image.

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

### 6.1.1. DTS Studio Sound — включено по умолчанию, без принудительного повторного включения

- В первой установке/первичной настройке TESLA S906 LITE MAX целевое значение **DTS Studio Sound / объёмный звук = ВКЛ**.
- Это стартовое значение по умолчанию, а не постоянно навязываемое состояние.
- После того как пользователь изменил DTS (выключил или выбрал другой звуковой режим), прошивка обязана сохранить его выбор.
- Не добавлять команду включения DTS в boot scripts, init services, периодические задания или обработчики каждого запуска настроек.
- При UPDATE поверх установленной системы не перезаписывать сохранённый пользовательский аудиовыбор. Если настройки аудио мигрируют, переносить фактическое значение; при невозможности безопасной миграции не включать DTS повторно автоматически.
- Не менять эквалайзер, режим диалога, динамический диапазон, баланс, SPDIF/HDMI ARC/eARC и другие параметры звука ради включения DTS.
- Перед реализацией проверить, что DTS Studio Sound действительно присутствует в исходной прошивке этого экземпляра/варианта платы, доступен в штатном меню и имеет поддерживаемый способ задания значения. Не подменять его похожей настройкой или неподтверждённым ключом. Если штатной DTS-функции нет, сохранить аудиотракт и отметить пункт как неподдерживаемый, не встраивать сомнительные бинарные компоненты.

### 6.1.2. Клавиша INFO на штатном пульте — открыть полные настройки телевизора

- Одно короткое нажатие **INFO** на штатном пульте должно открывать **полное главное окно настроек телевизора**, а не только информационный баннер, OSD канала или урезанное Quick Settings.
- В открывшемся интерфейсе должны быть доступны все штатные разделы настроек, которые поддерживаются этой моделью и исходной прошивкой, в том числе:
  - **Изображение:** режим изображения, яркость, контрастность, цвет, резкость, подсветка, формат/масштаб, параметры PQ и доступные настройки HDR.
  - **Звук:** DTS Studio Sound / объёмный звук, звуковой профиль, эквалайзер и другие реально поддерживаемые аудиопараметры, выход звука, HDMI ARC/SPDIF и синхронизация, если доступны.
  - **Сеть и подключения:** Wi-Fi, Ethernet, Bluetooth, HDMI, CEC, USB и сопряжённые устройства.
  - **Приложения:** список установленных приложений, сведения о приложениях, разрешения, уведомления, автозапуск/фоновые настройки, очистка кэша и удаление пользовательских приложений — в пределах штатных возможностей Android TV.
  - **Система и устройство:** язык, дата и время, клавиатура/ввод, пульт, хранилище, память, обновление системы, сведения об устройстве и доступные параметры разработчика.
  - **ТВ и источники:** Live TV, каналы, входы, настройки тюнера и параметры HDMI, если соответствующие пункты присутствуют в штатном меню модели.
- Не создавать фиктивные пункты меню и не добавлять настройки, которых нет в драйверах, HAL или OEM-приложениях. Lite не должна удалять штатные панели и компоненты Settings, нужные для перечисленных функций.
- Открытие должно работать с домашнего экрана, во время просмотра Live TV и при использовании HDMI. После закрытия пользователь возвращается к прежнему экрану/источнику без перезапуска приложения и без потери воспроизведения.
- Назначить действие через существующий системный маршрут обработки клавиш и фактический компонент полного TV Settings. Сначала снять key layout/keycode кнопки INFO, проверить dispatch и определить точную Activity/intent. Не угадывать keycode, package name, activity или vendor action.
- Сохранить com.mediatek.hotkey.dispatcher и OEM remote/input stack. Не заменять глобальный обработчик кнопок самодельным сервисом и не менять поведение POWER, HOME, BACK, SOURCE/INPUT, VOL, CH, MUTE и навигационных клавиш.
- Не допускать двойного срабатывания или перехвата INFO посторонним приложением. Если штатный INFO вызывает полезную информацию о программе/канале, проверить конфликт и сохранить эту возможность другим штатным способом, не ломая Live TV.
- Проверить навигацию по всем разделам пультом, вход/выход из подразделов, BACK/INFO, возврат к источнику и сохранение аудио/видео/CEC.
- Поведение должно сохраняться после штатного UPDATE и не требовать постоянно работающего фонового remapper-процесса, если действие можно назначить штатной конфигурацией.

**Статус:** требование INFO → полное TV Settings со всеми штатными разделами зафиксировано. Реальные keycode, Settings component и точный перечень доступных на этой модели пунктов ещё нужно извлечь из прошивки и проверить на телевизоре; функция пока не реализована.

## 6.2. Удаление Netflix

Целевые пакеты в factory image:
- `com.netflix.ninja` — `system/app/Netflix/Netflix.apk`;
- `com.mstar.netflixobserver` — `system/product/app/MNetflixObserver/MNetflixObserver.apk`;
- `com.mediatek.partner.netflix` — `system/product/app/NetflixLaunchService/NetflixLaunchService.apk`.

Workflow собирает SHA-256, package metadata, permissions, manifest activities/services/receivers/providers и строки из этих APK, отдельно проверяет `com.mediatek.hotkey.dispatcher`, а также ищет package references в XML/RC конфигурации system/product/vendor. Удалять нужно три Netflix-пакета и только подтверждённые Netflix-specific hooks. Не удалять `com.mediatek.hotkey.dispatcher`, Widevine DRM, HDCP, OEM crypto services, MediaCodec/OMX, аппаратные декодеры, MediaTek TV/input/HDMI stack или персональные ключи. Физическое удаление из logical images и перепаковка ещё не выполнены: для этого сначала требуется завершить dependency audit и проверку штатного update verifier/подписей.


## 6.3. UPDATE поверх установленной системы — штатными средствами ТВ, без чистой установки

**Основной пользовательский сценарий — обновление поверх уже установленной системы с сохранением пользовательских данных.** Не предлагать отдельный ПК/ADB-установщик как основной способ установки релиза.

### Предусмотренные пользователем точки запуска UPDATE

Релиз должен быть подготовлен для следующих штатных точек входа. Это три требуемых пользовательских маршрута, но не предположение, что все они принимают один и тот же файл или контейнер:

1. **Android TV → Настройки → Об устройстве → Обновление системы (System update).** Предпочтительный штатный экран обновления. Публичная инструкция именно для Tesla 55S906BUS описывает через него поиск доступной новой версии ([инструкция](https://www.tvsfaq.com/en/system-update/55s906bus)); она не подтверждает загрузку произвольного локального файла с USB и не раскрывает требования к OEM-подписи. Поэтому для этого маршрута необходимо установить фактический механизм получения OTA, формат пакета, сервер/URL обновлений, правила проверки подписи, версии и rollback. Не считать, что одного помещения BIN на USB достаточно для появления обновления в этом разделе.
2. **Сервисное меню → UPDATE DATE.** Поддержать этот маршрут, если именно этот пункт присутствует в сервисном меню целевой прошивки. До сборки привязать пункт к реальному handler: определить, откуда он читает пакет (USB/локальный путь/сеть), какое имя и расширение ожидает, какой контейнер распознаёт и какие разделы реально записывает. Не менять соседние сервисные параметры, дату, panel/PQ/AQ/EDID и заводские настройки ради активации обновления.
3. **USB.** Подготовить пакет для штатного USB/MBOOT-пути конкретной платы 9K53G / 55G7A. Имя файла, файловую систему накопителя, расположение файла, способ запуска и формат контейнера брать только из проверенного кода/документации именно этой платформы и из поведения штатного обновлятора. Не переносить вслепую инструкции для других MT9602/Hisense-плат или других MStar-проектов.

Для каждого из трёх маршрутов требуется отдельная проверка совместимости контейнера и update verifier. Если Android System Update, сервисное меню и USB используют разные форматы или цепочки подписи, допустимы разные тонкие контейнеры/обёртки с одинаковым проверенным набором разрешённых обновляемых компонентов. Нельзя объявлять один пакет универсальным, пока каждый путь не проверен отдельно.

### Режимы релиза

1. **UPDATE / In-place upgrade — основной режим.** Установка поверх совместимой штатной прошивки Tesla S906 без factory reset и без форматирования/очистки `/data`. Требуется сохранить пользовательские приложения и их данные, аккаунты, Wi-Fi, настройки, установленный пользователем лаунчер и его конфигурацию, насколько это допускает подтверждённая схема миграции.
2. **FULL / Clean install — отдельный режим.** Полная установка для первичного развёртывания или восстановления. Любая операция очистки пользовательских данных допускается только с явным предупреждением и отдельным подтверждением; FULL не должен запускаться по умолчанию из меню UPDATE.

### Жёсткие требования к UPDATE

- UPDATE-пакет не должен выполнять `mmc erase userdata`, форматировать/очищать `/data`, пересоздавать GPT/partition table или сбрасывать пользовательские данные.
- Не использовать штатный полный USB BIN как UPDATE без переработки: аудит исходного `MstarUpgrade_no_tvcertificatetvconfig_20220601.bin` обнаружил в его скрипте `mmc rmgpt`, операции создания разделов и `mmc erase userdata`. Это поведение несовместимо с обновлением поверх системы.
- Нужен отдельный update-script/container для каждого фактически отличающегося штатного механизма приёма. Он должен записывать только заранее разрешённые и проверенные разделы. Не включать MBOOT, recovery, vbmeta, boot, tvcertificate, tvconfig, NVRAM, калибровки и пользовательские разделы в список записи по умолчанию.
- `tvconfig`, `tvcertificate`, panel/PQ/AQ/EDID данные, серийные идентификаторы и индивидуальные DRM/HDCP-данные должны сохраняться без изменений.
- До записи проверить точную модель/board, текущий build fingerprint, регион, panel profile, разметку разделов, версии исходных компонентов, целостность пакета и достаточное свободное место.
- UPDATE должен проверять питание/состояние накопителя и доступное место, выполнять резервирование пользовательских данных и критичных конфигураций, если это поддерживается штатным механизмом. При провале проверки совместимости или обязательного backup — безопасно прекратить установку до записи.
- После записи проверить контрольные суммы/метаданные, корректность загрузки и наличие `/data`; предусмотреть документированный путь восстановления. Никакого автоматического factory reset как «исправления» неудачного UPDATE.
- Обновление должно быть идемпотентным: повторный запуск после прерывания не должен форматировать пользовательские данные или записывать неподходящие разделы.
- Сохранение данных — обязательный критерий приёмки. Успешная распаковка или перепаковка BIN сама по себе не доказывает, что UPDATE безопасен.

### Текущий технический статус и блокирующие проверки

Аудит исходного образа показывает AVB-структуру `vbmeta` с алгоритмом `SHA256_RSA4096` и цепочку доверия для recovery и `vbmeta_system`. Это подтверждает наличие механизма проверки, но не доказывает, что модифицированный образ будет принят загрузчиком/обновлятором. Встроенный публичный ключ ещё не подтверждён как ключ, которому доверяет конкретный телевизор.

В `super` обнаружены logical partitions `system` и `vendor`; значение `Metadata slot count: 2` в отчёте `lpdump` само по себе **не доказывает наличие стандартной A/B OTA-схемы**. Нельзя проектировать A/B update, пока не проверены реальные GPT, recovery/update binary, boot control, fstab и поведение загрузчика.

До объявления каждого маршрута UPDATE готовым необходимо установить, какой штатный механизм принимает пакет:
- для **System update** — OTA client/update engine, источник метаданных и payload, схема подписания и OEM trust chain;
- для **UPDATE DATE** — точный пункт меню, его handler, источник пакета и вызываемый updater;
- для **USB** — MBOOT/USB loader, формат контейнера, допустимые имена файлов и точная карта записываемых разделов.

Затем каждый маршрут проверяется на совместимом резервном устройстве или с восстановимым полным дампом, включая тест сохранения данных и прерывания питания. Если для принятия модифицированных компонентов требуется OEM-подпись, которой у нас нет, не обходить проверку и не выдавать такой пакет за устанавливаемый. Не использовать заводской сброс, очистку EEPROM или пункт Clear all как обязательный шаг после UPDATE: это может противоречить требованию сохранения пользовательской среды.

**Статус:** три точки входа UPDATE зафиксированы как требования релиза. Рабочий UPDATE-контейнер/OTA payload ещё не создан, точные handlers всех трёх путей и возможность OEM-подписи не подтверждены, установка на телевизоре не проверена. До прохождения проверок разрешён аудит и подготовка пакетов; прошивка не запускается автоматически.


## 6.4. CleanYourTV и минимальный профиль RAM/CPU/GPU

### Официальный лаунчер

Использовать официальный проект [Gathin23/cleanyourtv](https://github.com/Gathin23/cleanyourtv), не стороннюю замену и не самодельный launcher:
- Package ID: `com.gathin.tvhome`; HOME Activity: `com.gathin.tvhome/.MainActivity`.
- Исходник CleanYourTV 3.6: `minSdk 26` (Android 8+), `targetSdk 34`; TESLA S906 работает на Android 10 / API 29, поэтому проходит минимальный SDK-порог.
- Нативный Java launcher, около 575 KB в release build; R8/minify и resource shrinking включены.
- В README upstream прямо указано: нет INTERNET permission, video, blur или фоновых служб. Launcher не должен выполнять сетевой polling.
- На ТВ держать его обычным user app в `/data/app`, не переносить в `system/priv-app`; обновлять только совместимой подписью. Не force-uninstall существующий экземпляр при `INSTALL_FAILED_UPDATE_INCOMPATIBLE`.

Factory system/vendor образ содержит `com.google.android.tvlauncher`, но не содержит CleanYourTV. Поэтому на чистом образе CleanYourTV надо сначала собрать/установить из официального проекта; для in-place UPDATE сохранить существующее приложение и `/data`.

### Запуск после заставки

Цепочка должна быть: TESLA logo → штатная Android TV boot animation → `com.gathin.tvhome/.MainActivity` как default HOME. Отдельный boot receiver, постоянный autostart service или `open_on_start_choice` не нужны: Android запускает выбранный HOME через PackageManager. `boot_to_live_tv`, `power_on_home`, `power_on_home_always` и дополнительные HomeKeyService/InputKeyService по умолчанию выключены.

Перед отключением `com.google.android.tvlauncher` новый launcher сначала устанавливается и запускается, затем задаётся HOME, проверяется `cmd package resolve-activity` и активное окно. Штатный лаунчер отключается только через upstream `launcher/build-and-install` / `tools/disable` Home guard; при неудаче Home автоматически откатывается. Не использовать `pm uninstall` для системного HOME.

### Профиль темы по эталонному экрану

Внешний ThemeProvider `content://com.gathin.tvhome.theme/config.json` используется для раскладки без пересборки APK. Конфигурация `firmware-overlay/tvhome-theme/config.json` задаёт:
- `dock_apps[0]` и `library_apps[0]` — `com.booster.ram.ramcleaner`: только optional Package ID preference; APK в прошивке/ZIP нет.
- `dock_row = false`, `fill_dock = true`, `columns = 6`, `always_show_names = true`: единая сетка шесть колонок с названиями.
- `animations = true`, `reduced_motion = true`, `advanced_effects = false`: быстрый короткий фокус без сложных lift/zoom.
- `glass_style = glass`, `app_glow = true`, `glow_style = radial`, `ambient_glow = true`: стеклянная подсветка с мягким свечением цветом приложения.
- `show_greeting = true`, `header_white = true`: приветствие над часами, яркая дата.
- `icon_only_buttons = false`, `icon_only_inputs = false`: подписи Inputs/Wi-Fi/Settings видимы.
- `wifi_status_color = true`, `wifi_status_warnings = true`: зелёный онлайн, оранжевый Wi-Fi без интернета, красный офлайн.
- `uniform_tiles = false`, `module_cards = false`: используются оригинальные изображения/banner приложений.
- `wallpaper = false`, `show_stats = false`; фон чёрный, Live TV/Inputs и Wi-Fi/Settings остаются.
- Сохранить резервную копию прежнего theme JSON и проверить ThemeProvider read-back.

App Library и tile menu включены в MINIMAL GLASS для управления пользовательскими ярлыками; module cards, add-ons, screensaver и remote-key helpers не включать без необходимости. Key helper включать только если физическая кнопка действительно не работает без него, поскольку accessibility key filtering на части ТВ ухудшает repeat кнопок громкости.

### RAM Cleaner — только самостоятельная установка владельцем

RAM Cleaner (`com.booster.ram.ramcleaner`) не входит в firmware, system/product/vendor, CleanYourTV APK или provisioning ZIP. Старый APK payload и документ `RAM_CLEANER_PAYLOAD.md` устарели и исключены из актуальной сборки. CleanYourTV содержит только optional package preference в `dock_apps`/`library_apps`. Владелец устанавливает или удаляет приложение самостоятельно; если оно установлено, ярлык появляется первым, если отсутствует — пропускается. Provisioner не выполняет install/update/enable/restore/uninstall. Не выдавать приложению root, device-admin или accessibility privileges.

### Использование upstream CleanYourTV workflow

Использовать готовые инструменты upstream, не писать замену:
- `launcher/build-and-install.ps1` / `launcher/build-and-install.sh` — сборка release, установка, проверка запуска, передача HOME и rollback при неудаче.
- `tools/disable.ps1` / `tools/disable.sh` — обратимое отключение через `pm disable-user`, backup package state и Home guard; ничего не uninstall.
- `tools/restore.ps1` / `tools/restore.sh` — вернуть исходные package states и владельца HOME.
- `tools/bench.py` — latency, cold start, return-to-home, jank, launcher PSS и idle CPU; `tools/trace.py` + `trace_report.py` — Perfetto для поиска горячих участков.

Близкий upstream пример `examples/panasonic-4ktv-0su` использует SW4H / MediaTek m7332 / Android 10 и показывает рабочий Home handover. Это близкая платформа, не точное доказательство для каждого Tesla SKU. В этом примере `com.google.android.tungsten.setupwraith` владеет сохранённой Wi-Fi сетью: сначала проверить `dumpsys wifi` и `cname=`; если сеть принадлежит setupwraith, оставить его включённым или забыть/переподключить сеть перед отключением. Не отключать его вслепую — ТВ потеряет Wi-Fi и ADB.

Близкий `examples/skyworth-swtv-20sa-pro` дополнительно предупреждает: `fusion.android.tv.demo` может принимать физическую кнопку INPUT на части SW4H, а `com.smartdevice.tvworkwithalexa` на некоторых вариантах связан с HDMI/AV. Пользовательский выбор удалить Retail Demo/EPOP/DailyPlay сохраняется, но до удаления проверить физическую INPUT кнопку, HDMI/AV и все TV inputs; при необходимости переназначить кнопку без постоянного helper и оставить критическую OEM-службу.

### Замер минимальной нагрузки

До/после на одном телевизоре и одинаковом сценарии выполнить upstream `tools/bench.py` на stock и CleanYourTV; зафиксировать `cold_start_ms`, `return_to_home_ms`, `jank_pct`, `pss_mb`, `idle_launcher_cpu_pct`, `idle_cpu_pct`. Если меняется рендеринг/навигация — сделать 5 Perfetto runs через `tools/trace.py` для сценариев `home`, `cold`, `nav`.

Цели принятия: меньше launcher PSS/idle CPU и jank не выше базового; Home открывается быстрее или не медленнее; после нескольких cold boots остаются рабочими Live TV, tuner, HDMI/CEC, Bluetooth, USB, audio/DTS, 4K60/HDR, Play Store и Settings. Не заявлять проценты экономии до реальных замеров.

### MEMC/MJC — включение по умолчанию только при подтверждённой аппаратной поддержке

Желаемый default: реальная аппаратная motion interpolation через штатный TV/PQ pipeline. Включать только после read-only подтверждения capability на точной Tesla 9K53G/55G7A и восстановления штатного setter/API. В сохранённом MEMC аудите найдены MJC UI/API symbols и уровни Off/Low/Mid/High, но runtime capability getters и синтез промежуточных кадров на физическом ТВ не проверены. Factory Menu item MEMC LD run led не подтверждён как control интерполяции и должен оставаться без изменений. Не записывать случайные settings/sysfs/PQ/NVRAM значения и не показывать фиктивное состояние MEMC Вкл. См. firmware-overlay/MEMC_DEFAULT_POLICY_RU.md.

**Статус provisioning build — PASS (2026-12-07):**
- GitHub Actions run #19: `47880151246`; commit `20ef876c879cdae23e014cf550b8d837b5401a70`; все 11 рабочих шагов завершились success: upstream unit tests, lint, release APK, package/HOME/Leanback manifest checks, config validation, PowerShell syntax, ZIP packaging и upload.
- CleanYourTV release APK: 589,193 bytes; package `com.gathin.tvhome`; SHA-256 `1d20115bfc444f83867fe56c96c1f715bd31797729543a10ed5d5a779e99372b`.
- RAM Cleaner APK в новом CleanYourTV provisioning ZIP отсутствует; его устанавливает владелец самостоятельно.
- Provisioning ZIP: 480,098 bytes; SHA-256 `436f91bca4e9bd19476fb5f5d55dde89fcbb16663e2e46c9383c289c2f6a3f7b`; внутренний ZIP прошёл `unzip -t`, ошибки архива отсутствуют.
- GitHub Actions artifact ID `16087306425`, run URL: https://github.com/l3xtownbeats/TESLA-55BUS906-UPDATE-/actions/runs/47880151246/artifacts/16087306425.

Это **отдельный provisioning ZIP для CleanYourTV + темы; RAM Cleaner в него не входит**, а не flashable firmware BIN. APK ещё не установлены на физический Tesla S906; HOME handover, отключение стокового HOME, визуальная раскладка, пульт, Live TV/HDMI/audio/4K/HDR, Play Store и реальные RAM/CPU/GPU замеры требуют теста на телевизоре. System/vendor APK removal, repack и безопасный OTA/USB UPDATE остаются незавершёнными.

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
