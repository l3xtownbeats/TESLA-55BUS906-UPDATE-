# TESLA 55S906BUS — матрица APK очистки LITE MAX

**Основание:** точный заводской BIN владельца, SHA-256 `7d78ed17b02a2a422502877e245bd65ceb4b4de6fb65a40bc95e8676f1ee18dd`.

## Утверждённый состав

| Статус | Пакетов | Исходный объём APK | Дальнейшее действие |
|---|---:|---:|---|
| Статический аудит | 29 | 517 165 075 bytes / 493.21 MiB | При нуле прямых ссылок допускаются к физическому удалению только в staging-копии |
| Функциональный барьер | 4 | 8 940 872 bytes / 8.53 MiB | Сохранить до испытаний на точном ТВ |
| **Всего разрешено владельцем** | **33** | **526 105 947 bytes / 501.73 MiB** | Не означает разрешение production flash |

### 29 целей статического аудита

Список является точной копией manifest и `trim-safe-package-ids.txt`. Не добавлять приложения по размеру или по собственному усмотрению:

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

### 4 цели после функциональных испытаний

- `com.android.providers.userdictionary` — Gboard, словарь и автокоррекция.
- `com.smartdevice.dtv.icast` — OEM iCasting / передача контента.
- `com.mstar.android.tv.disclaimercustomization` — проверить OEM disclaimer/setup и региональные тексты.
- `com.smartdevice.duplebluetooth` — проверить Bluetooth audio и маршрутизацию.

Эти 4 пакета сейчас защищены от staged removal и не входят в 29-пакетный список.

## Не утверждено

11 остальных measured inventory entries сохранены в manifest как `review_hold_not_approved_for_removal` (111 503 855 bytes). Их размер и присутствие в APK inventory не являются согласием на удаление. Оставить их без изменений.

## Fail-closed правило

Удаление 29 целей изолировано в одноразовой копии logical system. Перед копированием и удалением необходимы:
1. точная проверка исходного BIN SHA-256;
2. совпадение package ID, пути, размера и SHA-256 каждого APK;
3. read-only проверка system + vendor;
4. ноль прямых статических ссылок на все цели;
5. сохранение protected packages и целостности ext4 после удаления.

Любая прямая ссылка, ошибочный хэш, неизвестный путь или отсутствующий защищённый пакет = BLOCKED. Исходный BIN и установленная система не меняются.

## Сохраняемые функции

Android framework/ART, SystemUI, Package Manager, Permission Controller, Play Store/Services, WebView, сеть, Wi-Fi, Bluetooth framework/HAL, Live TV/tuner, TVInput/arbitrator, hotkey, HDMI/CEC/ARC, USB, codecs, MediaCodec/OMX/Codec2, Mali/GPU/HWC, SurfaceFlinger, Audio HAL/DSP, DTS/Dolby, Widevine/DRM/HDCP, recovery, Secure Boot/AVB, OEM certificates, PQ/AQ, EDID, TCON, panel calibration и заводские данные не входят в список удаления.

CleanYourTV остаётся текущим HOME; исходное состояние Android TV Launcher не менять. RAM Cleaner не добавлять в образ и не переустанавливать.

**Любой результат staging — LAB ONLY / NOT FLASHABLE / НЕ прошивается.** Сумма APK не равна гарантированной экономии BIN, RAM или GPU memory.
