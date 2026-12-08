# TESLA 55S906BUS — офлайн APK dependency audit и staging-копия

**LAB ONLY / НЕ ПРОШИВАТЬ / NOT FLASHABLE.** Исходный BIN и исходный logical system image не изменяются. Физическое удаление разрешено только в отдельной копии после fail-closed проверок.

## Разрешение владельца
Владелец утвердил очистку всех 33 приложений. 29 приложений имеют закреплённые inventory/path/size/SHA-256 записи и направлены на read-only аудит прямых зависимостей. Ещё четыре остаются заблокированными до функциональных испытаний на точной модели:
- User Dictionary Provider — `com.android.providers.userdictionary`
- iCasting TV — `com.smartdevice.dtv.icast`
- Vendor Disclaimer Customization — `com.mstar.android.tv.disclaimercustomization`
- Bluetooth Audio — `com.smartdevice.duplebluetooth`

29 Package ID для статического аудита и возможного удаления только из staging-копии перечислены в `trim-safe-package-ids.txt`. Удаление выполняется только если сканирование system+vendor завершится нулём прямых ссылок, а APK identity/path/size/SHA-256 совпадут. Любая ссылка или несоответствие блокирует всю операцию.

## Что делает workflow
1. Проверяет 37 томов RAR5 и SHA-256 исходного MStar BIN.
2. Извлекает logical system/vendor для read-only анализа.
3. Сканирует все 29 целей и их прямые ссылки в system/vendor.
4. При любой ссылке, несовпадении хэша/размера, неизвестном пути или отсутствии защищённого пакета блокирует staging.
5. Только при полностью чистом аудите создаёт одноразовую копию system.img и удаляет из неё 29 утверждённых пакетов.
6. Повторно проверяет ext4, отсутствие целевых пакетов и сохранность protected keep-list.

## Защищённые функции
CleanYourTV (`com.gathin.tvhome`) остаётся включённым основным HOME; оригинальный Android TV Launcher остаётся отключённым. Не удалять Android Framework, SystemUI, Package Manager, MStar/MediaTek HAL/drivers, tuner/Live TV, HDMI/CEC, Wi-Fi, Bluetooth framework/HAL, audio, codecs, DRM/HDCP, Google Play/Services, Settings search, Recovery, AVB, OEM certificates, PQ/AQ, EDID, TCON, panel calibration или компоненты восстановления. При любой неопределённости соответствующий пакет остаётся.

## Ограничения
Статический анализ не доказывает отсутствие JNI/reflection/binder/RPC/runtime-зависимостей. Нужны функциональные испытания на самом ТВ. Workflow не пересобирает super/MStar BIN, не подписывает AVB/MStar, не создаёт USB UPDATE и не прошивает устройство.

**Результат workflow — лабораторная staging-копия, NOT FLASHABLE. Исходный BIN и system.img неизменны.**
