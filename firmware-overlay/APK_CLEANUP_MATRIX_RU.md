> **ВАЖНО — актуальное ограничение от 2026-12-08:** историческая таблица кандидатов ниже не является разрешением на физическое удаление APK из production firmware. Для реального обновления все APK, каталоги, OAT/VDEX, overlays и permission XML сохраняются, кроме отдельно утверждённой обратимой ADB-политики. Пакеты Netflix Observer, Netflix Launch Service, OEM-плееры, Cast/iCasting, Bluetooth Audio, Katniss, Voice Search, TTS, TalkBack и все остальные кандидаты остаются в образе/на проверке.
>
> **Разделение production и лабораторного staging:** отдельный workflow `.github/workflows/tesla-s906-read-only-audit.yml` имеет ограниченное разрешение только на создание одноразовой копии `staging/system_trimmed.img`, в которой могут быть удалены ровно три APK-каталога: `com.netflix.ninja`, `com.amazon.amazonvideo.livingroom`, `com.google.android.youtube.tv`. Исходный BIN и исходный `system.img` остаются неизменными. Эта staging-копия **НЕ является production firmware и НЕ прошивается**. При прямых статических ссылках, несовпадении хэшей или отсутствии protected packages workflow должен остановиться.
>
> **АКТУАЛЬНОЕ РЕШЕНИЕ ВЛАДЕЛЬЦА (2026-12-08):** физическое удаление APK из выпускаемой firmware приостановлено. Применяется только обратимая ADB-политика из `app-disable-policy.json`: 7 пакетов отключаются поэтапно после проверок, `com.android.localtransport` и `com.android.sharedstoragebackup` остаются включёнными. Таблицы ниже — исторический аудит кандидатов, НЕ входной список для production-сборки. Список `trim-safe-package-ids.txt` ограничивает только отдельный offline staging-copy workflow и не разрешает удаление пакетов из полного BIN/UPDATE.
>
# TESLA S906 Lite MAX — матрица очистки заводского APK-инвентаря

Дата аудита исходного пакета: 2026-12-07  
Исходный MStar BIN SHA-256: `7d78ed17b02a2a422502877e245bd65ceb4b4de6fb65a40bc95e8676f1ee18dd`  
Источник Package ID/path: артефакт `TESLA-S906-firmware-audit`, workflow run #21, ветка `lite-firmware-audit`.  
Статус: **историческая матрица кандидатов и read-only review scope; это не разрешение на удаление и не изменённый/подписанный firmware image.**
Машиночитаемый read-only список области проверки: `firmware-overlay/apk-cleanup-manifest.json`. Утверждённая обратимая схема отключения 9 компонентов: `firmware-overlay/app-disable-policy.json`.

## Правило

Удалять нужно физически из исходной файловой системы `system`/`product` только после того, как:
1. пакет подтверждён в APK inventory;
2. проверены manifest, providers, receivers, services, shared UID, привилегии, overlay и reverse dependencies;
3. пакет не требуется Android TV, Live TV, Settings, HDMI/CEC, Bluetooth, audio, DRM/HDCP, обновлению или восстановлению;
4. сформирован список удалённых файлов с SHA-256 и размером;
5. сохранён исходный образ для отката и выполнен повторный тест зависимостей.

Простая команда `pm uninstall --user 0` или `pm disable-user` не удаляет APK из заводского `system/product` и не уменьшает размер firmware image. Не удалять целые разделы или библиотеки по названию приложения.

## Целевые удаления из системного образа

Все Package ID в этой таблице присутствуют в опубликованном заводском APK inventory. Колонка «путь» указывает исходный APK-каталог, а не команду удаления.

| Назначение | Package ID | Исходный путь в образе | Решение |
|---|---|---|---|
| Facebook Watch | `com.facebook.katana` | `system/app/FacebookWatch` | УДАЛИТЬ |
| Prime Video | `com.amazon.amazonvideo.livingroom` | `system/app/PrimeVideo` | УДАЛИТЬ |
| Google Play Games | `com.google.android.play.games` | `system/product/app/PlayGamesPano` | УДАЛИТЬ |
| Google Play Movies | `com.google.android.videos` | `system/product/app/VideosPano` | УДАЛИТЬ |
| YouTube TV | `com.google.android.youtube.tv` | `system/product/app/YouTubeLeanback` | УДАЛИТЬ; владелец сможет поставить из Play Store |
| YouTube Music | `com.google.android.youtube.tvmusic` | `system/product/app/YouTubeMusicTVPrebuilt` | УДАЛИТЬ |
| E-POP | `com.smartdevice.epopplayer` | `system/app/EPOP` | УДАЛИТЬ |
| Daily Play | `com.smartdevice.recommendation` | `system/app/DailyPlay` | УДАЛИТЬ |
| QJY Browser | `com.qjy.browser` | `system/app/QJYBrowser` | УДАЛИТЬ |
| E-Manual | `com.Smartdevice.emanual` | `system/app/EManual` | УДАЛИТЬ |
| Sky Local Media / OEM-плеер | `com.tianci.localmedia` | `system/product/app/SkyLocalMedia` | УДАЛИТЬ; MediaProvider и аппаратные codecs оставить |
| Netflix | `com.netflix.ninja` | `system/app/Netflix` | УДАЛИТЬ |
| Netflix Observer | `com.mstar.netflixobserver` | `system/product/app/MNetflixObserver` | УДАЛИТЬ |
| Netflix Launch Service | `com.mediatek.partner.netflix` | `system/product/app/NetflixLaunchService` | УДАЛИТЬ |
| Google Voice Search / Katniss | `com.google.android.katniss` | `system/product/priv-app/Katniss` | УДАЛИТЬ после проверки, что внутренний поиск Settings остаётся рабочим |
| Google Text-to-Speech | `com.google.android.tts` | `system/product/app/GoogleTTS` | УДАЛИТЬ после проверки озвучивания/доступности |
| TalkBack | `com.google.android.marvin.talkback` | `system/product/app/talkback` | УДАЛИТЬ, если экранное чтение не используется |
| Android TV Remote Service | `com.google.android.tv.remote.service` | `system/product/priv-app/AtvRemoteService` | УДАЛИТЬ после проверки, что управление ТВ с телефона не нужно |
| Alexa integration | `com.smartdevice.tvworkwithalexa` | `system/app/TVWorkWithAlexa` | УДАЛИТЬ; отдельно проверить, что INPUT/HDMI/AV не зависят от OEM-сервиса |
| Swaiot Home TV | `com.security.SwaiotTV` | `system/app/SwaiotHome` | УДАЛИТЬ |
| Oceanus Demo / Market | `com.sky.market` | `system/app/OceanusDemo` | УДАЛИТЬ |
| Retail Demo | `fusion.android.tv.demo` | `system/product/priv-app/RetailDisplay` | УДАЛИТЬ после проверки физической кнопки INPUT и режима восстановления |
| ARC Recommendation | `com.smartdevice.acr.recommendation` | `system/app/AcrRecommendation` | УДАЛИТЬ |
| Bluetooth Audio utility (не Bluetooth framework) | `com.smartdevice.duplebluetooth` | `system/app/BluetoothAudio` | УДАЛИТЬ только это приложение; `com.android.bluetooth`, HAL и BT stack сохранить |
| Basic Dreams | `com.android.dreams.basic` | `system/app/BasicDreams` | УДАЛИТЬ |
| Google Backdrop / Ambient | `com.google.android.backdrop` | `system/product/priv-app/Backdrop` | УДАЛИТЬ, если Ambient Mode не нужен |
| HTML Viewer | `com.android.htmlviewer` | `system/app/HTMLViewer` | УДАЛИТЬ; Android WebView и Trichrome сохранить |
| Print Spooler | `com.android.printspooler` | `system/app/PrintSpooler` | УДАЛИТЬ |
| Wallpaper Backup | `com.android.wallpaperbackup` | `system/app/WallpaperBackup` | УДАЛИТЬ |
| Calendar Sync Adapter | `com.google.android.syncadapters.calendar` | `system/product/app/GoogleCalendarSyncAdapter` | УДАЛИТЬ; Calendar Provider оставить |
| Local Backup Transport | `com.android.localtransport` | `system/priv-app/LocalTransport` | УДАЛИТЬ, если локальное резервное копирование не используется |
| Shared Storage Backup | `com.android.sharedstoragebackup` | `system/priv-app/SharedStorageBackup` | УДАЛИТЬ, если резервное копирование не используется |
| User Dictionary Provider | `com.android.providers.userdictionary` | `system/priv-app/UserDictionaryProvider` | УДАЛИТЬ только после теста Gboard, автокоррекции и пользовательского ввода |
| Google TV Recommendations | `com.google.android.tvrecommendations` | `system/product/priv-app/TVRecommendations` | УДАЛИТЬ; `com.android.settings.intelligence` оставить для внутреннего поиска |
| BugReportSender | `com.google.android.tv.bugreportsender` | `system/product/app/BugReportSender` | УДАЛИТЬ |
| Second Screen Setup Auth Bridge | `com.google.android.sss.authbridge` | `system/product/priv-app/SssAuthbridgePrebuilt` | УДАЛИТЬ, если соответствующая функция второго экрана не используется |
| DeskClock | `com.android.deskclock` | `system/product/app/DeskClock` | УДАЛИТЬ; часы главного экрана CleanYourTV не зависят от приложения часов |
| LeanKey Keyboard Pro | `com.liskovsoft.leankeyboard` | `system/app/LeanKeyKeyboard` | УДАЛИТЬ; оставить Gboard `com.google.android.inputmethod.latin` |
| iCasting TV (вероятный CastPlay TV) | `com.smartdevice.dtv.icast` | `system/app/iCasting_TV` | ПРОВЕРИТЬ label и экран приложения; удалить, если это указанное владельцем CastPlay TV |
| Google Feedback / Market feedback | `com.google.android.feedback` | `system/product/priv-app/GoogleFeedback` | УДАЛИТЬ |

**Примечания к точности названий.**
- Отдельный пакет `com.google.android.music` в инвентаре не обнаружен; найден YouTube Music `com.google.android.youtube.tvmusic`, он включён в удаление.
- Отдельный DemonNow Pro в заводском APK inventory не обнаружен. `userdata` не было полностью извлечено, поэтому установить, находится ли он в пользовательской области телевизора, пока нельзя.
- `CastPlay TV` не встретился под таким именем. Инвентарь содержит `com.smartdevice.dtv.icast` из каталога `iCasting_TV`; удалять его можно только после подтверждения, что это именно нужная владельцу плитка.
- RAM Cleaner `com.booster.ram.ramcleaner` в заводском system/vendor inventory отсутствует и не включается в firmware или provisioning ZIP. Он остаётся необязательным package preference в CleanYourTV; приложение устанавливает/удаляет владелец.

## Отключение, а не физическое удаление

| Package ID | Решение | Почему |
|---|---|---|
| `com.smartdevice.speedchannels` | ОТКЛЮЧИТЬ обратимо; удаление APK только после dependency audit | OEM-служба может иметь связи с Launcher/TV input |
| `com.android.dynsystem` | ОСТАВИТЬ ВКЛЮЧЁННЫМ | Не входит в утверждённые 9 отключаемых компонентов; сохранить штатный Dynamic System Updates и update/recovery stack |

## Hold / проверка перед окончательным решением

| Package ID | Путь | Требование |
|---|---|---|
| `com.android.companiondevicemanager` | `system/app/CompanionDeviceManager` | Проверить Bluetooth pairing, пульт и устройства; затем удалить, если не используется |
| `com.smartdevice.myapp` | `system/app/MyApp` | Проверить OEM receivers/services, factory shortcuts и vendor calls |
| `com.mstar.android.tv.disclaimercustomization` | `system/product/app/VendorDisclaimer` | Удалить после проверки, что нет связи с региональными/сертификационными экранами и tvcertificate |
| `android.autoinstalls.config.SW` | `system/app/PAI` | Проверить first-boot / partner auto-install; убрать после завершения первоначальной настройки, если пакет не нужен |
| `com.google.android.onetimeinitializer` | `system/product/priv-app/GoogleOneTimeInitializer` | Отключить после успешной первоначальной настройки |
| `com.google.android.partnersetup` | `system/product/priv-app/GooglePartnerSetup` | Отключить после успешной первоначальной настройки |
| `com.google.android.tungsten.setupwraith` | `system/product/priv-app/SetupWraithPrebuilt` | Пока сохранить: проверить владельца сохранённой Wi-Fi сети, не потерять сеть/ADB |

## Protected keep-list — не удалять

- **Android core:** `com.android.tv.settings`, `com.android.systemui`, permission controller, settings/media/TV/downloads/contacts/calendar/external storage providers, Package Installer, Shell, Input Devices, Network Stack, KeyChain, cert installer, Secure Element.
- **Google Play and search:** `com.android.vending`, `com.google.android.gms`, `com.google.android.gsf`, Google Ext Services/Shared, `com.android.settings.intelligence` (внутренний поиск Settings), WebView, Trichrome, Gboard, TV framework stubs.
- **TV / OEM:** `com.smartdevice.livetv`, `com.mediatek.tvinput`, `com.mediatek.tvinputservice.arbitratorservice`, `com.mediatek.tv.agent`, `com.mediatek.network`, `com.mediatek.hotkey.dispatcher`, `com.mediatek.OledFuctionService`, `com.smartdevice.factory`, `com.smartdevice.firewall`.
- **HOME rollback:** `com.google.android.tvlauncher` и оба launcher customizer сохранять, пока CleanYourTV не назначен HOME и не прошёл cold-boot / rollback tests. После успешной передачи HOME можно отключать stock launcher; физически удалять его в первом образе не требуется.
- **Google Cast:** `com.google.android.apps.mediashell` оставить, пока не доказано, что Cast не нужен.
- **Hardware/media/security:** Bluetooth framework, Mali/GPU/HWC, SurfaceFlinger, MediaCodec/OMX, 4K/HDR, Widevine, HDCP, OEM Crypto, Audio HAL/DSP, DTS, HDMI/CEC, tuner/TV input, PQ/AQ, EDID, TCON, gamma, panel calibration, NVRAM, MAC/serial, certificates, MBOOT/MBOOTBAK, vbmeta, recovery, update scripts и partition table.

## Размеры и ожидаемая экономия


### Измеренные размеры APK — аудит 2026-12-07

Полная таблица package IDs, paths и точных размеров из run `47889764926` вынесена в `firmware-overlay/APK_SIZE_TRIM_ESTIMATE_RU.md`.

- Инвентарь: 114 APK файлов (111 system + 3 vendor overlays), суммарно 1,188,038,113 bytes (1,133.00 MiB).
- `remove_after_dependency_audit`: 33 APK, 571,856,650 bytes (545.36 MiB).
- `remove_after_functional_tests`: 11 APK, 65,753,152 bytes (62.71 MiB).
- Верхняя сумма после обеих стадий: 637,609,802 bytes (608.07 MiB) исходного размера APK.
- По округлённому `du -h` размер 43 каталогов этих кандидатов — около 679.76 MiB, так как сюда входят OAT/другие файлы рядом с APK. Это ориентир каталожного footprint, не точная экономия.
- `disable_only` и `disable_after_first_setup` не уменьшают firmware image, пока APK остаются в system/product.

Это потенциальная экономия сырого APK-пayload. Фактическое уменьшение MStar BIN/RAR будет измерено только после удаления из копии файловой системы, shrink/repack ext4 + super и повторной упаковки. Никакой package из таблиц пока физически не удалён.

## Другие крупные разделы MStar — аудит содержимого обязателен

`unixtract` извлёк следующие отдельные бинарные разделы. Размеры ниже — размеры извлечённых файлов, не доказательство занимаемого файлами пространства или возможности удаления.

| Раздел | Размер | Текущее решение |
|---|---:|---|
| `super.bin` | 2,150,629,376 bytes | Содержит Android `system` и `vendor`; не удалять |
| `3rd_rw.bin` | 157,286,400 bytes | ext4: 36,706/38,400 free blocks (143.38 MiB); содержит DLNA, FreeviewPlayReference, Dolby Audio, Intertrust Marlin, MPEG-DASH, upgrade, WPF browser. Сервисы сохранить; возможен только проверенный short/sparse repack с той же eMMC allocation |
| `tvservice.bin` | 146,800,640 bytes | ext4 superblock readable, 11,098/35,840 free blocks (43.35 MiB), но root directory не распаковывается. Сохранить до полного восстановления списка файлов и проверки TV service/input/tuner |
| `3rd_a.bin` | 125,829,120 bytes | SquashFS FSSIZE 113,123,284 bytes (107.88 MiB); 12.12 MiB trailing padding. Содержимое/сервисы сохранить; исследовать только tail repack |
| `cache.bin` | 73,804 bytes in MStar container; target partition 100 MiB | Script содержит `mmc erase.p cache`, но не `mmc write.p cache`; не считать 100 MiB целевым файлом UPDATE и не удалять chunk без повторной проверки offsets/script |
| `swconfig.bin` | 104,857,600 bytes | ext4: 24,149/25,600 free blocks (94.33 MiB); содержит swconfig_version.ini и модели C55G3AXX9K53T00D10/C55U20XX9K53T00D10/S75U20XX9K56T00D00. Config сохранить; рассматривать только проверенный image repack |
| `upgrade.bin` | 209,715,200 bytes | Сохранить: раздел может участвовать в MStar UPDATE/recovery |
| `linux_rootfs_a.bin` | 89,128,960 bytes | SquashFS FSSIZE 40,334,870 bytes (38.47 MiB); 46.53 MiB trailing padding. Linux runtime сохранить; исследовать только tail repack |
| `recovery.bin` | 29,360,128 bytes | Сохранить |
| `boot.bin` | 20,971,520 bytes | Сохранить |
| `metadata.bin` | 16,777,216 bytes | Сохранить; Android metadata/partition state |
| `dtbo.bin` | 8,388,608 bytes | Сохранить; device-tree overlays |
| `factory_a.bin` | 5,242,880 bytes | Сохранить; factory data/identity/config |
| `optee.bin` | 2,188,784 bytes | Сохранить; trusted execution environment |
| `frc.bin` | 577,552 bytes | Сохранить; video frame-rate conversion path, не трогать при проверке MEMC |
| `RTPM.bin` | 65,536 bytes | Сохранить до идентификации |
| `armfw.bin` | 62,560 bytes | Сохранить до идентификации |
| `_mmc_boot.bin` | 212,992 bytes | Сохранить; boot chain |
| `MBOOT.bin` / `MBOOTBAK.bin` | по 3,061,175 bytes | Сохранить; bootloader / recovery |
| `vbmeta.bin` / `vbmeta_system.bin` | 8,192 / 4,096 bytes | Сохранить; AVB verification |


Проверка `_script.bin` уточняет `cache`: MStar создаёт целевой eMMC-раздел размером `0x6400000` (100 MiB), загружает из BIN фрагмент `0x1204c` (73 804 bytes), затем выполняет `mmc erase.p cache` без последующего `mmc write.p cache`. Следовательно, 100 MiB — allocation на устройстве, а не размер данных в UPDATE; удаление этого небольшого фрагмента без перестройки всех последующих file offsets недопустимо.

Перед любым уменьшением `3rd_a`, `3rd_rw`, `linux_rootfs_a`, `tvservice`, `swconfig`, `upgrade` и `cache` необходимо определить формат, извлечь список файлов/сервисов read-only, разобрать команды из MStar update script и проверить обращения из MBOOT/Android. Пока эти разделы не классифицированы, они не включаются в список удалений.

Суммарные free ext4 blocks / trailing padding по `3rd_rw`, `swconfig`, `linux_rootfs_a`, `3rd_a` и `tvservice` — примерно **339.72 MiB raw-image slack**. Это только потенциальная экономия размера извлечённых partition images при корректном repack; не равна экономии скачиваемого RAR, не является удаляемым содержимым и не разрешает уменьшать eMMC allocation или менять write length без подтверждённого update-script/AVB пути.

## Release gate

Заводской BIN — MStar `SW4H`, содержит `MBOOT`, `MBOOTBAK`, `vbmeta`, `vbmeta_system`, `tvconfig`, `tvcertificate` и динамические system/vendor partitions. Read-only аудит обнаружил Secure Boot / RSA / SHA / AVB verification symbols; `vbmeta` использует `SHA256_RSA4096` с fingerprint встроенного публичного ключа `2597c218aae470a130f61162feaae70afd97f011`. Проверка встроенной подписи структуры vbmeta прошла, но проверка descriptors завершилась ошибкой; это не доказывает OEM trust. Подтверждённого OEM private signing key в ветке нет.



Не изменять ради экономии `tvcertificate`, `tvconfig`, MBOOT, vbmeta, recovery, FRC, PQ/AQ, EDID, TCON, gamma, panel timing, audio calibration, DRM/HDCP или пользовательские ключи.


## Утверждённая схема обратимого отключения (9 компонентов)

| Компонент | Package ID | Решение |
|---|---|---|
| Google Text-to-Speech | `com.google.android.tts` | Отключить обратимо после проверки загрузки |
| TalkBack | `com.google.android.marvin.talkback` | Отключить обратимо после проверки загрузки |
| Local Backup Transport | `com.android.localtransport` | Оставить включённым |
| Shared Storage Backup | `com.android.sharedstoragebackup` | Оставить включённым |
| Partner Auto Install | `android.autoinstalls.config.SW` | Отключить после первоначальной настройки |
| SpeedChannels | `com.smartdevice.speedchannels` | Отключить только после полного теста Live TV |
| Google Partner Setup | `com.google.android.partnersetup` | Отключить после первоначальной настройки и перезагрузки |
| Google One Time Initializer | `com.google.android.onetimeinitializer` | Отключить после первоначальной настройки и перезагрузки |
| Katniss | `com.google.android.katniss` | Отключить, APK сохранить |

**Критически важно:** все девять APK остаются в прошивке. Backup transports остаются включёнными. Отключение выполняется отдельно через ADB, обратимо командой `pm enable <package>`; это не часть установки UPDATE. SpeedChannels блокируется до успешного тестирования Live TV. Не добавлять автоматическое отключение в init/OTA/boot scripts.
