# TESLA 55S906BUS — матрица сохранения функциональности LITE MAX

## База и принцип

Единственная база — оригинальный BIN `MstarUpgrade_no_tvcertificatetvconfig_20220601.bin`, SHA-256 `7d78ed17b02a2a422502877e245bd65ceb4b4de6fb65a40bc95e8676f1ee18dd`. Android 10 / MT9602 / MStar M7332 остаются неизменными. Цель — убрать только ровно 33 указанных владельцем APK, не заменяя ОС, kernel, vendor HAL, драйверы и заводской TV-тракт.

Разрешение на удаление APK не означает разрешение отключить или удалить связанные системные функции. При неизвестной зависимости пакет/служба остаётся.

## Обязательные функции и компоненты, которые сохраняются

| Подсистема | Сохраняется |
|---|---|
| Загрузка и безопасность | MBOOT/MBOOTBAK, OP-TEE, boot, recovery, DTBO, vbmeta, GPT, super metadata, AVB/Secure Boot, rollback controls, OEM crypto/certificates |
| Android core | Framework, ART, SystemUI, Settings, Package Manager, PermissionController, providers, permissions, installation/update components |
| Сеть | Wi-Fi, Ethernet, DHCP, network stack, Bluetooth framework/HAL/firmware, OEM network/firewall services |
| Live TV | Live TV app/service, tuner, MediaTek TVInput, arbitrator, TV agent, channel database, EPG, regional and board configuration |
| HDMI / AV | HDMI inputs, AV inputs, CEC, ARC/eARC, hotkey dispatcher and remote key routing |
| Видео / GPU | Mali-G52, HWC, SurfaceFlinger, MediaCodec, OMX/Codec2, decoders, 4K60, HDR and video pipeline |
| Изображение | FRC/MEMC, PQ/AQ, EDID, TCON, gamma, panel timing, factory calibration and NVRAM |
| Звук | Audio HAL/DSP, DTS/Dolby, codecs, audio routing and Bluetooth framework |
| DRM | Widevine, DRM, HDCP, OEM crypto, secure storage and certificates |
| Приложения / аккаунты | Play Store, Play Services/GSF and required WebView/Trichrome dependencies |
| Домашний экран | Existing CleanYourTV (`com.gathin.tvhome`) stays enabled and primary HOME; Android TV Launcher stays in its current disabled state |
| Восстановление | Factory data, tvcertificate/tvconfig, MAC/serial, recovery path and user data remain untouched |

## Разрешённые 29 APK — только после чистого статического аудита

Эти пакеты разрешены владельцем для staged removal. CI обязан подтвердить точную идентичность APK, path/size/SHA-256 и отсутствие прямых ссылок в system + vendor. Удаляются только каталоги соответствующих APK в одноразовой staging-копии:

- `com.google.android.play.games`
- `com.google.android.videos`
- `com.amazon.amazonvideo.livingroom`
- `com.smartdevice.epopplayer`
- `com.liskovsoft.leankeyboard`
- `com.smartdevice.tvworkwithalexa`
- `com.smartdevice.recommendation`
- `com.netflix.ninja`
- `com.mstar.netflixobserver`
- `com.mediatek.partner.netflix`
- `com.qjy.browser`
- `com.security.SwaiotTV`
- `com.Smartdevice.emanual`
- `com.google.android.youtube.tv`
- `com.smartdevice.acr.recommendation`
- `com.sky.market`
- `fusion.android.tv.demo`
- `com.facebook.katana`
- `com.android.dreams.basic`
- `com.google.android.backdrop`
- `com.android.htmlviewer`
- `com.android.wallpaperbackup`
- `com.android.printspooler`
- `com.google.android.syncadapters.calendar`
- `com.android.deskclock`
- `com.google.android.tvrecommendations`
- `com.google.android.tv.bugreportsender`
- `com.google.android.feedback`
- `com.google.android.sss.authbridge`

Важно: удаление приложений Netflix, Prime Video, YouTube TV и связанных с ними launch/observer APK не означает удаление Widevine/HDCP, common codecs, MediaCodec, audio/video HAL или общих TVInput/network components. Эти компоненты сохраняются.

## Четыре APK — после функциональных испытаний на этом телевизоре

- `com.android.providers.userdictionary` — проверить Gboard, ввод и автокоррекцию.
- `com.smartdevice.dtv.icast` — проверить OEM Cast/iCasting и передачу контента.
- `com.mstar.android.tv.disclaimercustomization` — проверить disclaimer/setup, региональные сообщения и соответствие.
- `com.smartdevice.duplebluetooth` — проверить Bluetooth pairing, A2DP/audio routing и синхронизацию звука.

До выполнения сценариев эти четыре APK остаются в образе. Статический аудит не заменяет проверку на физическом устройстве.

## Что не разрешено удалять (11 inventory hold)

Следующие inventory-записи не входят в разрешённые 33 и должны остаться:
- `com.google.android.youtube.tvmusic`
- `com.tianci.localmedia`
- `com.google.android.katniss`
- `com.google.android.tts`
- `com.google.android.marvin.talkback`
- `com.google.android.tv.remote.service`
- `com.android.localtransport`
- `com.android.sharedstoragebackup`
- `com.android.companiondevicemanager`
- `com.smartdevice.myapp`
- `android.autoinstalls.config.SW`

Также не добавлять к удалению никакие другие APK или файлы, не одобренные владельцем.

## Существующие настройки и ограничения

- CleanYourTV уже выбран основным HOME; не сбрасывать его данные и не переназначать HOME.
- Android TV Launcher уже отключён; не включать обратно.
- RAM Cleaner остаётся в том состоянии, в котором его установил владелец; не включать в прошивку, не форсировать установку/обновление.
- Не менять MEMC/FRC, Factory Menu, PQ/AQ, EDID, Overscan, TCON, gamma/timing, NVRAM или panel calibration.
- Не менять governor, scheduler, LMK, thermal policy, SurfaceFlinger, MediaCodec, GPU carveout/CMA или zRAM без измерений и плана отката.
- Не использовать агрессивный task-killer; не переносить swap на eMMC.
- Не стирать userdata и не менять GPT.

## Результат

Цель — полная штатная функциональность при минимальном APK-наборе. Текущая offline staging-сборка не прошивается. OEM signing/update-verifier, сохранение userdata и recovery остаются обязательными блокерами релиза.
