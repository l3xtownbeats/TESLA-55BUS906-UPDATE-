# TESLA 55S906BUS — офлайн APK dependency audit и staging-копия

**LAB ONLY / НЕ ПРОШИВАТЬ / NOT FLASHABLE.** Исходный BIN и исходный logical system image не изменяются. Физическое удаление разрешено только в одноразовой staging-копии после fail-closed проверок.

## Точное разрешение владельца: 33 APK

| Этап | Пакетов | Исходный размер APK | Условие |
|---|---:|---:|---|
| Статический аудит и staging-кандидаты | 29 | 517 165 075 bytes (493.21 MiB) | Ноль прямых ссылок + точное совпадение package/path/size/SHA-256 |
| Только после функциональных испытаний | 4 | 8 940 872 bytes (8.53 MiB) | Испытания на TESLA 55S906BUS / 9K53G / 55G7A |
| **Всего утверждено** | **33** | **526 105 947 bytes (501.73 MiB)** | Не означает разрешение прошивки |

Размеры относятся к исходным APK. Они не равны гарантированной экономии BIN, объёму свободного места в logical system или освобождённой RAM.

### 29 Package ID статического аудита

В том же составе они записаны в `trim-safe-package-ids.txt`; изменение набора без отдельного согласования запрещено:

```text
com.google.android.play.games
com.google.android.videos
com.amazon.amazonvideo.livingroom
com.smartdevice.epopplayer
com.liskovsoft.leankeyboard
com.smartdevice.tvworkwithalexa
com.smartdevice.recommendation
com.netflix.ninja
com.mstar.netflixobserver
com.mediatek.partner.netflix
com.qjy.browser
com.security.SwaiotTV
com.Smartdevice.emanual
com.google.android.youtube.tv
com.smartdevice.acr.recommendation
com.sky.market
fusion.android.tv.demo
com.facebook.katana
com.android.dreams.basic
com.google.android.backdrop
com.android.htmlviewer
com.android.wallpaperbackup
com.android.printspooler
com.google.android.syncadapters.calendar
com.android.deskclock
com.google.android.tvrecommendations
com.google.android.tv.bugreportsender
com.google.android.feedback
com.google.android.sss.authbridge
```

### 4 Package ID функционального барьера

- User Dictionary Provider — `com.android.providers.userdictionary`
- iCasting TV — `com.smartdevice.dtv.icast`
- Vendor Disclaimer Customization — `com.mstar.android.tv.disclaimercustomization`
- Bluetooth Audio — `com.smartdevice.duplebluetooth`

Они не входят в текущий 29-пакетный staging allow-list. Не удалять их до соответствующего теста на самом телевизоре.

## Что не утверждено

Ещё 11 записей APK inventory сохранены в manifest в `measured_apk_size_audit.review_hold_not_approved_for_removal` (111 503 855 bytes). Это не цели очистки. В частности, оставить голосовой поиск/TTS/TalkBack, телефонный remote, локальный медиаплеер, companion pairing, PAI и резервные компоненты до отдельного решения владельца.

## Что делает workflow

1. Проверяет 37 томов RAR5 и SHA-256 исходного MStar BIN.
2. Извлекает logical system/vendor для read-only анализа.
3. Сканирует все 29 целей и их прямые ссылки в system/vendor.
4. При любой ссылке, несовпадении хэша/размера, неизвестном пути или отсутствии защищённого пакета блокирует staging.
5. Только при полностью чистом аудите создаёт одноразовую копию `staging/system_trimmed.img` и удаляет из неё 29 утверждённых пакетов.
6. Повторно проверяет ext4, отсутствие целевых пакетов и сохранность protected keep-list.

## Защищённые функции

CleanYourTV (`com.gathin.tvhome`) остаётся включённым основным HOME; оригинальный Android TV Launcher остаётся отключённым. Не удалять Android Framework, SystemUI, Package Manager, MStar/MediaTek HAL/drivers, tuner/Live TV, HDMI/CEC, Wi-Fi, Bluetooth framework/HAL, audio, codecs, DRM/HDCP, Google Play/Services, Settings search, Recovery, AVB, OEM certificates, PQ/AQ, EDID, TCON, panel calibration или компоненты восстановления. При любой неопределённости соответствующий пакет остаётся.

11 неподтверждённых inventory-записей не добавлять в staging allow-list. Функциональные 4 APK сохранять до испытаний. Удаление приложений само по себе не доказывает прирост RAM/CPU/GPU; фоновые процессы и автозапуск оцениваются отдельно на реальном ТВ.

## Ограничения

Статический анализ не доказывает отсутствие JNI/reflection/binder/RPC/runtime-зависимостей. Нужны функциональные испытания на самом ТВ. Workflow не пересобирает super/MStar BIN, не подписывает AVB/MStar, не создаёт USB UPDATE и не прошивает устройство.

**Результат workflow — лабораторная staging-копия, NOT FLASHABLE. Исходный BIN и system.img не изменяются.**
