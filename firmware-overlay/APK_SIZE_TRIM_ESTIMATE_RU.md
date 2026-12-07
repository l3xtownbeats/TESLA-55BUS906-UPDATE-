> **ВАЖНО: это историческая оценка потенциальных APK-кандидатов, не план разрешённого удаления.** В текущей политике физическое удаление APK не утверждено: `owner_approved_remove=[]`, `remove_after_dependency_audit=[]`, `remove_after_functional_tests=[]`. Три пакета, уже удалённые владельцем с работающего телевизора, проходят только read-only проверку зависимостей. Суммы ниже не являются обещанной экономией, не означают уменьшение system.img и не разрешают сборку/прошивку.

# TESLA S906 — измеренный аудит размеров APK и план очистки

Дата: 2026-12-08  
Устройство/исходник: TESLA 55S906BUS / 9K53G / 55G7A; Android 10 API 29.  
Исходный MStar BIN SHA-256: `7d78ed17b02a2a422502877e245bd65ceb4b4de6fb65a40bc95e8676f1ee18dd`.  
Источник: read-only GitHub Actions firmware audit, run `47889764926`, artifact `16095222396`; файлы `APK_PACKAGE_INVENTORY.txt` и `PARTITION_CONTENT_INVENTORY.txt`.

## Главный результат

В аудите найдено **114 APK-файлов: 111 в system и 3 vendor overlays**, общий суммарный размер — **1,188,038,113 bytes (1133.00 MiB / 1.106 GiB)**. В списке один Package ID может соответствовать нескольким APK-файлам; обнаружены два варианта `com.mediatek.wwtv.setupwizard`.

| Группа | Число APK | Сумма исходных APK | Решение |
|---|---:|---:|---|
| Удаление после reverse-dependency audit | 33 | 571,856,650 bytes (545.36 MiB) | Целевые рекламные/партнёрские, развлекательные и дублирующие приложения |
| Удаление после функциональных испытаний | 11 | 65,753,152 bytes (62.71 MiB) | TTS, TalkBack, CastPlay/iCasting, phone remote и резервные функции |
| Обратимое отключение | 2 | 5,509,105 bytes (5.25 MiB) | APK остаются в образе; размер UPDATE не уменьшается |
| Отключение после первичной настройки | 2 | 1,352,819 bytes (1.29 MiB) | Только после проверки настроек и владельца Wi-Fi |

**Потенциальный объём APK, подлежащих физическому удалению после всех проверок: 637,609,802 bytes (608.07 MiB).** Это верхняя оценка по сумме исходных APK-файлов, а не гарантированное уменьшение готового RAR/BIN на те же мегабайты. Disable-only пакеты в эту цифру не входят.

## Самые крупные кандидаты

| Package ID | Размер |
|---|---:|
| `com.security.SwaiotTV` — SwaiotHomeTV | 84.34 MiB |
| `com.netflix.ninja` — Netflix | 79.01 MiB |
| `com.amazon.amazonvideo.livingroom` — Prime Video | 73.18 MiB |
| `com.qjy.browser` — QJY Browser | 60.29 MiB |
| `com.smartdevice.epopplayer` — E-POP | 45.73 MiB |
| `com.google.android.katniss` — Google / voice search | 44.15 MiB |
| `com.google.android.youtube.tv` — YouTube TV | 41.07 MiB |
| `com.google.android.videos` — Play Movies | 16.74 MiB |
| `com.google.android.play.games` — Play Games | 15.99 MiB |
| `com.Smartdevice.emanual` — E-Manual | 11.76 MiB |
| `com.smartdevice.tvworkwithalexa` — TV Work With Alexa | 9.59 MiB |
| `com.sky.market` — OceanusDemo / Market | 8.09 MiB |

## Пакеты-кандидаты

### Удалить после reverse-dependency audit

Итого: **571,856,650 bytes (545.36 MiB)**, пакетов: 33. Перед удалением сверить AndroidManifest, services/receivers/providers, shared UID, overlay и текстовые ссылки в init/vendor configuration. Не удалять библиотеку или весь каталог только по совпадению имени.

| Package ID | APK bytes | MiB | Путь в исходном образе |
|---|---:|---:|---|
| `com.security.SwaiotTV` | 88,439,091 | 84.34 | `system/app/SwaiotHome/SwaiotHome.apk` |
| `com.netflix.ninja` | 82,846,151 | 79.01 | `system/app/Netflix/Netflix.apk` |
| `com.amazon.amazonvideo.livingroom` | 76,735,768 | 73.18 | `system/app/PrimeVideo/PrimeVideo.apk` |
| `com.qjy.browser` | 63,217,109 | 60.29 | `system/app/QJYBrowser/QJYBrowser.apk` |
| `com.smartdevice.epopplayer` | 47,947,783 | 45.73 | `system/app/EPOP/EPOP.apk` |
| `com.google.android.katniss` | 46,295,376 | 44.15 | `system/product/priv-app/Katniss/Katniss.apk` |
| `com.google.android.youtube.tv` | 43,061,032 | 41.07 | `system/product/app/YouTubeLeanback/YouTubeLeanback.apk` |
| `com.google.android.videos` | 17,549,388 | 16.74 | `system/product/app/VideosPano/VideosPano.apk` |
| `com.google.android.play.games` | 16,768,650 | 15.99 | `system/product/app/PlayGamesPano/PlayGamesPano.apk` |
| `com.Smartdevice.emanual` | 12,330,389 | 11.76 | `system/app/EManual/EManual.apk` |
| `com.smartdevice.tvworkwithalexa` | 10,058,858 | 9.59 | `system/app/TVWorkWithAlexa/TVWorkWithAlexa.apk` |
| `com.sky.market` | 8,479,029 | 8.09 | `system/app/OceanusDemo/OceanusDemo.apk` |
| `com.smartdevice.recommendation` | 7,425,566 | 7.08 | `system/app/DailyPlay/DailyPlay.apk` |
| `fusion.android.tv.demo` | 7,167,222 | 6.84 | `system/product/priv-app/RetailDisplay/RetailDisplay.apk` |
| `com.google.android.tvrecommendations` | 6,377,493 | 6.08 | `system/product/priv-app/TVRecommendations/TVRecommendations.apk` |
| `com.google.android.backdrop` | 5,604,083 | 5.34 | `system/product/priv-app/Backdrop/Backdrop.apk` |
| `com.android.deskclock` | 4,614,702 | 4.40 | `system/product/app/DeskClock/DeskClock.apk` |
| `com.tianci.localmedia` | 4,438,335 | 4.23 | `system/product/app/SkyLocalMedia/SkyLocalMedia.apk` |
| `com.mediatek.partner.netflix` | 3,376,489 | 3.22 | `system/product/app/NetflixLaunchService/NetflixLaunchService.apk` |
| `com.smartdevice.duplebluetooth` | 3,248,075 | 3.10 | `system/app/BluetoothAudio/BluetoothAudio.apk` |
| `com.google.android.syncadapters.calendar` | 2,934,347 | 2.80 | `system/product/app/GoogleCalendarSyncAdapter/GoogleCalendarSyncAdapter.apk` |
| `com.google.android.tv.bugreportsender` | 2,734,709 | 2.61 | `system/product/app/BugReportSender/BugReportSender.apk` |
| `com.facebook.katana` | 2,529,178 | 2.41 | `system/app/FacebookWatch/FacebookWatch.apk` |
| `com.liskovsoft.leankeyboard` | 2,364,134 | 2.25 | `system/app/LeanKeyKeyboard/LeanKeyKeyboard.apk` |
| `com.smartdevice.acr.recommendation` | 1,316,958 | 1.26 | `system/app/AcrRecommendation/AcrRecommendation.apk` |
| `com.mstar.netflixobserver` | 1,166,368 | 1.11 | `system/product/app/MNetflixObserver/MNetflixObserver.apk` |
| `com.android.printspooler` | 851,786 | 0.81 | `system/app/PrintSpooler/PrintSpooler.apk` |
| `com.google.android.youtube.tvmusic` | 709,789 | 0.68 | `system/product/app/YouTubeMusicTVPrebuilt/YouTubeMusicTVPrebuilt.apk` |
| `com.google.android.feedback` | 699,514 | 0.67 | `system/product/priv-app/GoogleFeedback/GoogleFeedback.apk` |
| `com.google.android.sss.authbridge` | 473,434 | 0.45 | `system/product/priv-app/SssAuthbridgePrebuilt/SssAuthbridgePrebuilt.apk` |
| `com.android.dreams.basic` | 49,895 | 0.05 | `system/app/BasicDreams/BasicDreams.apk` |
| `com.android.htmlviewer` | 25,055 | 0.02 | `system/app/HTMLViewer/HTMLViewer.apk` |
| `com.android.wallpaperbackup` | 20,894 | 0.02 | `system/app/WallpaperBackup/WallpaperBackup.apk` |


### Удалить только после функциональных испытаний

Итого: **65,753,152 bytes (62.71 MiB)**, пакетов: 11. Проверить соответствующие функции на реальном телевизоре: озвучивание/доступность, управление с телефона, Cast, Bluetooth pairing, Gboard, первичную настройку и восстановление.

| Package ID | APK bytes | MiB | Путь в исходном образе |
|---|---:|---:|---|
| `com.google.android.tts` | 30,105,941 | 28.71 | `system/product/app/GoogleTTS/GoogleTTS.apk` |
| `com.google.android.marvin.talkback` | 24,971,428 | 23.81 | `system/product/app/talkback/talkback.apk` |
| `com.smartdevice.dtv.icast` | 5,626,102 | 5.37 | `system/app/iCasting_TV/iCasting_TV.apk` |
| `com.google.android.tv.remote.service` | 3,716,629 | 3.54 | `system/product/priv-app/AtvRemoteService/AtvRemoteService.apk` |
| `com.smartdevice.myapp` | 1,149,708 | 1.10 | `system/app/MyApp/MyApp.apk` |
| `com.android.companiondevicemanager` | 54,031 | 0.05 | `system/app/CompanionDeviceManager/CompanionDeviceManager.apk` |
| `com.mstar.android.tv.disclaimercustomization` | 33,513 | 0.03 | `system/product/app/VendorDisclaimer/VendorDisclaimer.apk` |
| `com.android.providers.userdictionary` | 33,182 | 0.03 | `system/priv-app/UserDictionaryProvider/UserDictionaryProvider.apk` |
| `com.android.localtransport` | 29,086 | 0.03 | `system/priv-app/LocalTransport/LocalTransport.apk` |
| `com.android.sharedstoragebackup` | 20,894 | 0.02 | `system/priv-app/SharedStorageBackup/SharedStorageBackup.apk` |
| `android.autoinstalls.config.SW` | 12,638 | 0.01 | `system/app/PAI/PAI.apk` |


### Отключить обратимо; APK не удалять

Итого: **5,509,105 bytes (5.25 MiB)**, пакетов: 2. Отключение не освобождает место внутри firmware image. `com.android.dynsystem` нельзя физически удалять до доказательства, что MStar UPDATE и recovery не зависят от него.

| Package ID | APK bytes | MiB | Путь в исходном образе |
|---|---:|---:|---|
| `com.smartdevice.speedchannels` | 5,471,734 | 5.22 | `system/app/SpeedChannels/SpeedChannels.apk` |
| `com.android.dynsystem` | 37,371 | 0.04 | `system/priv-app/DynamicSystemInstallationService/DynamicSystemInstallationService.apk` |


### Отключить после первичной настройки

Итого: **1,352,819 bytes (1.29 MiB)**, пакетов: 2. Не трогать до завершения setup. Особенно не отключать `com.google.android.tungsten.setupwraith`: отдельно проверить владельца сохранённой Wi-Fi сети.

| Package ID | APK bytes | MiB | Путь в исходном образе |
|---|---:|---:|---|
| `com.google.android.partnersetup` | 1,189,123 | 1.13 | `system/product/priv-app/GooglePartnerSetup/GooglePartnerSetup.apk` |
| `com.google.android.onetimeinitializer` | 163,696 | 0.16 | `system/product/priv-app/GoogleOneTimeInitializer/GoogleOneTimeInitializer.apk` |



## Отдельная дублирующая конфигурация Live TV Setup Wizard

В исходном inventory два APK с одинаковым Package ID `com.mediatek.wwtv.setupwizard`:

| Путь | Размер |
|---|---:|
| `system/priv-app/LiveTVSetupWizard/LiveTVSetupWizard.apk` | 15,757,459 bytes (15.03 MiB) |
| `system/priv-app/LiveTVSetupWizard_Panasonic/LiveTVSetupWizard_Panasonic.apk` | 15,765,651 bytes (15.04 MiB) |

Не удалять один вариант наугад. Сначала сопоставить panel/region identifiers `55G7A`, build, setup flows и реальные resolver paths; потенциальная экономия от исключения одного варианта — до **15.03 MiB**.

## Что сохраняется обязательно

- `com.android.tv.settings`, SystemUI, Permission Controller, Package Installer, Android framework/providers.
- Play Store, Play Services/GSF, WebView и Trichrome Library.
- Live TV, MediaTek TV Input/arbitrator, TV agent, TV hotkey dispatcher, Network monitor, OEM factory services.
- Bluetooth framework, codecs, Mali/GPU/HWC, SurfaceFlinger, MediaCodec/OMX, 4K/HDR, Audio HAL/DSP, DTS, HDMI/CEC, tuner.
- Widevine, HDCP, OEM Crypto, сертификаты и ключи, MBOOT/MBOOTBAK, vbmeta, recovery, update scripts, partition table, FRC, PQ/AQ, EDID, TCON, panel calibration, NVRAM, MAC/serial.
- Stock Google TV Launcher до успешного CleanYourTV HOME handover, cold boot и rollback.
- RAM Cleaner не включать в образ, system/app или ZIP; только пользовательская самостоятельная установка.

## Физический footprint каталогов приложений

В `PARTITION_CONTENT_INVENTORY.txt` также сохранён `du -x -h -d 4` для реального распакованного system-раздела. Для 43 из 44 кандидатных package directories есть строка размера каталога; сумма округлённых значений составляет примерно **679.76 MiB**. Этот показатель включает находящиеся рядом `oat`/compiled artifacts и другие файлы package directory, поэтому он выше суммы самих APK (**608.07 MiB**). Каталог `PAI` для `android.autoinstalls.config.SW` в top-200 списке отдельно не попал; сам APK — 12,638 bytes.

Крупнейшие каталоги по этому read-only `du`-снимку:

| Каталог | Directory usage |
|---|---:|
| `system/app/SwaiotHome` | 112 MiB |
| `system/app/Netflix` | 79 MiB |
| `system/app/PrimeVideo` | 74 MiB |
| `system/app/QJYBrowser` | 61 MiB |
| `system/app/EPOP` | 46 MiB |
| `system/product/app/YouTubeLeanback` | 46 MiB |
| `system/product/priv-app/Katniss` | 45 MiB |
| `system/product/app/GoogleTTS` | 33 MiB |
| `system/product/app/talkback` | 30 MiB |
| `system/product/app/VideosPano` | 26 MiB |
| `system/app/TVWorkWithAlexa` | 20 MiB |
| `system/product/app/GoogleCalendarSyncAdapter` | 5.1 MiB |
| `system/product/app/PlayGamesPano` | 17 MiB |

Значение ~679.8 MiB — округлённая оценка размера каталогов, не контрольная сумма и не точное число удаляемых блоков ext4. Для release-сборки нужен повторный byte-exact `du -B1`/file listing до и после trim, затем `e2fsck`, shrink/repack и измерение реально полученного MStar BIN/RAR.


## Дополнительные кандидаты на уменьшение raw MStar BIN — только repack optimization

В отдельном read-only partition audit обнаружено примерно **339.72 MiB** свободных ext4 blocks / хвостового padding в нескольких MStar partition images. Это **не перечень удаляемых функций** и не обещание уменьшения скачиваемого RAR: свободные блоки уже хорошо сжимаются RAR, а updater сейчас загружает файлы фиксированными длинами и использует конкретные offsets.

| Раздел | Размер payload | Свободные блоки / padding | Что внутри / решение |
|---|---:|---:|---|
| 3rd_rw.bin | 157,286,400 bytes | 36,706 из 38,400 ext4 blocks = 150,347,776 bytes (143.38 MiB) | Root содержит каталоги DLNA, FreeviewPlayReference, Dolby Audio, DSM-CC, Intertrust Marlin, MPEG-DASH, MSS, upgrade и WPF browser; listed data около 124 KiB, ext4 journal 4 MiB. Сервисы сохранить; возможен только проверенный sparse/short-image repack без изменения eMMC partition и runtime capacity. |
| swconfig.bin | 104,857,600 bytes | 24,149 из 25,600 ext4 blocks = 98,914,304 bytes (94.33 MiB) | Внутри swconfig_version.ini и model configs C55G3AXX9K53T00D10, C55U20XX9K53T00D10, S75U20XX9K56T00D00. Все board/panel configs сохранить; возможен только container/image repack при той же доступной ёмкости. |
| linux_rootfs_a.bin | 89,128,960 bytes | SquashFS FSSIZE 40,334,870 bytes; trailing padding 48,794,090 bytes (46.53 MiB) | Не удалять Linux rootfs; только проверить, можно ли исключить padding из filepartload/write length с пересчётом всех offsets. |
| 3rd_a.bin | 125,829,120 bytes | SquashFS FSSIZE 113,123,284 bytes; trailing padding 12,705,836 bytes (12.12 MiB) | SquashFS с 1,043 inodes; сохранить весь runtime content, изучить только trailing padding. |
| tvservice.bin | 146,800,640 bytes | 11,098 из 35,840 ext4 blocks = 45,457,408 bytes (43.35 MiB) | ext4 superblock readable, но root directory не распаковывается (corrupted directory report); не shrink/delete, пока не восстановлен полный read-only listing и не выяснена функция. |

Суммарные **339.72 MiB** — верхняя теоретическая сумма free/padding bytes в raw extracted partition images. Она не включает содержимое 3rd_rw/swconfig, которое требуется runtime. Не уменьшать физический размер этих eMMC partitions. Даже trim ext4/SquashFS файлов без корректного обновления MStar filepartload/mmc write.p offsets, lengths и подписанных metadata недопустим.

## Почему это ещё не готовый UPDATE

1. Удаление APK из ext4 само по себе **не уменьшает размер выделенного system logical partition**. После удаления потребуется корректная пересборка ext4, Android `super` metadata/extents и MStar container с повторной проверкой offsets и размеров.
2. MBOOT содержит Secure Boot / RSA / SHA verification; AVB `vbmeta` использует `SHA256_RSA4096`. OEM private signing key в доступных материалах отсутствует. Изменение system/super без корректной подписи не становится безопасным прошивочным пакетом.
3. В MStar `_script.bin` есть команда `mmc erase.p userdata` без последующей записи исходного userdata. Штатный UPDATE по этому сценарию стирает пользовательский раздел. Не обещать сохранение установленных приложений/Wi-Fi/аккаунтов; перед любым экспериментом нужен полный проверенный backup и путь восстановления.
4. Размеры `3rd_a`, `3rd_rw`, `tvservice`, `linux_rootfs_a`, `swconfig` и `upgrade` нельзя объявлять балластом: эти разделы содержат неизвестные/неполностью распакованные компоненты и должны быть классифицированы отдельно. `cache` в контейнере — всего 73,804 bytes, хотя целевая eMMC allocation равна 100 MiB; это не 100 MiB удаляемого payload.
5. Никакой physical delete/flash не запускался. Этот документ — measured trim plan, контрольные размеры и безопасные release gates.

## Следующий production этап

- Получить полный listing файлов/ELF/init scripts всех opaque MStar partitions.
- Выполнить package-level reverse-dependency scan для каждого APK из таблиц.
- Создать staged trimmed `system.img` и проверить ext4/fsck, AVB descriptor changes, lpdump/lpunpack round-trip и MStar BIN offsets **без публикации как flashable**.
- Подтвердить OEM signing/update-verifier, recovery и backup/restore на тестовом телевизоре.
