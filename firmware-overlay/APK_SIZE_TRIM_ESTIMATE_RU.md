# TESLA S906 — измеренный APK footprint и точная политика очистки

Дата инвентаризации: 2026-12-08.  
Устройство: TESLA 55S906BUS / 9K53G / 55G7A; Android 10 API 29.  
Точный исходный MStar BIN SHA-256: `7d78ed17b02a2a422502877e245bd65ceb4b4de6fb65a40bc95e8676f1ee18dd`.  
Источник: read-only firmware inventory, workflow run `47889764926`, artifact `16095222396`.

## Контрольные итоги

Inventory содержит **114 APK файлов** (111 в system и 3 vendor overlays), суммарно **1,188,038,113 bytes**. Суммы ниже — исходные размеры APK; это не равнозначно уменьшению BIN/RAR, свободному месту в ext4 или приросту RAM.

| Группа | Пакетов | Размер исходных APK | Решение |
|---|---:|---:|---|
| Владелец разрешил: статический аудит | 29 | 517,165,075 bytes (493.21 MiB) | Staged removal только после нуля прямых ссылок и проверки SHA-256 |
| Владелец разрешил: functional-test gate | 4 | 8,940,872 bytes (8.53 MiB) | Не удалять до функциональных тестов на точном ТВ |
| **Все утверждённые цели** | **33** | **526,105,947 bytes (501.73 MiB)** | Не разрешает прошивку |
| Inventory hold, не утверждено | 11 | 111,503,855 bytes (106.33 MiB) | Оставить в системе |
| Обратимое disable-only inventory | 2 | 5,509,105 bytes (5.25 MiB) | Не уменьшает system image |
| Disable after first setup | 2 | 1,352,819 bytes (1.29 MiB) | Только после проверки настройки |

## 29 целей статического аудита

| Package ID | Исходный APK, bytes |
|---|---:|
| `com.google.android.play.games` | 16,768,650 |
| `com.google.android.videos` | 17,549,388 |
| `com.amazon.amazonvideo.livingroom` | 76,735,768 |
| `com.smartdevice.epopplayer` | 47,947,783 |
| `com.liskovsoft.leankeyboard` | 2,364,134 |
| `com.smartdevice.tvworkwithalexa` | 10,058,858 |
| `com.smartdevice.recommendation` | 7,425,566 |
| `com.netflix.ninja` | 82,846,151 |
| `com.mstar.netflixobserver` | 1,166,368 |
| `com.mediatek.partner.netflix` | 3,376,489 |
| `com.qjy.browser` | 63,217,109 |
| `com.security.SwaiotTV` | 88,439,091 |
| `com.Smartdevice.emanual` | 12,330,389 |
| `com.google.android.youtube.tv` | 43,061,032 |
| `com.smartdevice.acr.recommendation` | 1,316,958 |
| `com.sky.market` | 8,479,029 |
| `fusion.android.tv.demo` | 7,167,222 |
| `com.facebook.katana` | 2,529,178 |
| `com.android.dreams.basic` | 49,895 |
| `com.google.android.backdrop` | 5,604,083 |
| `com.android.htmlviewer` | 25,055 |
| `com.android.wallpaperbackup` | 20,894 |
| `com.android.printspooler` | 851,786 |
| `com.google.android.syncadapters.calendar` | 2,934,347 |
| `com.android.deskclock` | 4,614,702 |
| `com.google.android.tvrecommendations` | 6,377,493 |
| `com.google.android.tv.bugreportsender` | 2,734,709 |
| `com.google.android.feedback` | 699,514 |
| `com.google.android.sss.authbridge` | 473,434 |

**Итого: 517,165,075 bytes / 493.21 MiB.** Для staged removal требуется совпадение package ID, source path, file size, SHA-256 и нулевой прямой reference scan в system/vendor. Любое несовпадение блокирует все изменения.

## 4 функциональных тестовых барьера

| Package ID | Исходный APK, bytes | Тест |
|---|---:|---|
| `com.android.providers.userdictionary` | 33,182 | Gboard/input/autocorrect |
| `com.smartdevice.dtv.icast` | 5,626,102 | OEM Cast/iCasting |
| `com.mstar.android.tv.disclaimercustomization` | 33,513 | OEM disclaimer/setup |
| `com.smartdevice.duplebluetooth` | 3,248,075 | Bluetooth audio/pairing |

Итого: **8,940,872 bytes / 8.53 MiB**. Эти пакеты не входят в текущий 29-пакетный staging allow-list.

## 11 записей inventory без разрешения на удаление

`com.google.android.youtube.tvmusic`, `com.tianci.localmedia`, `com.google.android.katniss`, `com.google.android.tts`, `com.google.android.marvin.talkback`, `com.google.android.tv.remote.service`, `com.android.localtransport`, `com.android.sharedstoragebackup`, `com.android.companiondevicemanager`, `com.smartdevice.myapp`, `android.autoinstalls.config.SW`.

Их объединённый APK footprint — 111,503,855 bytes. Они остаются установленными; это не скрытый резервный список для удаления.

## Что не следует выводить из этих чисел

- Сумма APK не равна точному уменьшению BIN или RAR после ext4 repack.
- Удаление APK не освобождает GPU carveout/CMA и не гарантирует прирост свободной RAM.
- Реальное снижение RAM/CPU зависит от процессов, autostart, services и фоновой активности; это требует измерения на работающем телевизоре.
- Не удалять библиотеки, HAL, firmware, codecs, TVInput, DRM, сертификаты и конфигурации только потому, что рядом удаляется APK.

## Обязательное сохранение

Android framework/ART, SystemUI, Settings, Package Manager, PermissionController, Google Play/Services/GSF, WebView/Trichrome, Wi-Fi/Bluetooth/Ethernet, tuner/Live TV/TVInput, HDMI/CEC/ARC, USB, MediaCodec/OMX/Codec2, Mali/GPU/HWC, SurfaceFlinger, Audio HAL/DSP, DTS/Dolby, Widevine/DRM/HDCP, MBOOT/MBOOTBAK, OP-TEE, boot/recovery, AVB/vbmeta, OEM crypto/certificates, GPT, super metadata, vendor, factory data, tvcertificate/tvconfig, NVRAM, PQ/AQ, EDID, TCON, gamma, panel timing/calibration и FRC/MEMC.

CleanYourTV и текущая HOME-конфигурация сохраняются. RAM Cleaner не добавляется в system image и не переустанавливается.

## Отдельная неопределённость: два setup wizard APK

Read-only inventory содержит два пути с package ID `com.mediatek.wwtv.setupwizard`:
- `system/priv-app/LiveTVSetupWizard/LiveTVSetupWizard.apk`
- `system/priv-app/LiveTVSetupWizard_Panasonic/LiveTVSetupWizard_Panasonic.apk`

Не удалять один вариант без подтверждения реально используемого panel/region setup flow.

## Статус выпуска

Оригинальный BIN и установленная система не изменены. Offline audit/staging не является flashable firmware. Изменённый system/super требует OEM-approved подписи и принятия Secure Boot/AVB. Штатный MStar update script содержит разрушительные операции с GPT/userdata; безопасный update path с сохранением данных не доказан.

**Текущий статус: NO-GO / NOT FLASHABLE.** Эти измерения задают точный объём согласованного APK cleanup, а не утверждение, что новая прошивка уже собрана.
