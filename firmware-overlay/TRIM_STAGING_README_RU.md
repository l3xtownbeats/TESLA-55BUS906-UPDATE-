# TESLA 55S906BUS — офлайн APK dependency audit и staging-копия

**LAB ONLY / НЕ ПРОШИВАТЬ / NOT FLASHABLE.** Исходный BIN и исходный logical system image не изменяются. Любые изменения допускаются только в отдельной копии после обязательных проверок.

## Утверждённая область удаления

Владелец утвердил целевое удаление 33 приложений. Это разрешение на очистку, а не технический допуск к немедленному удалению всех пакетов. Точный перечень Package ID находится в `owner_approved_remove` файла `apk-cleanup-manifest.json`.

**Три пакета — после успешного read-only dependency audit (нулевые прямые ссылки, точные package/path/size/SHA-256):**
- Netflix — `com.netflix.ninja`
- Prime Video — `com.amazon.amazonvideo.livingroom`
- YouTube TV — `com.google.android.youtube.tv`

**Ещё три пакета — только после функциональных испытаний на точной модели/ревизии ТВ; до этого staging-удаление заблокировано:**
- iCasting TV / возможный CastPlay TV — `com.smartdevice.dtv.icast` (сначала проверить, что Google Cast/MediaShell и необходимые функции трансляции работают без OEM-клиента)
- Vendor Disclaimer Customization — `com.mstar.android.tv.disclaimercustomization` (проверить региональные/сертификационные экраны; не трогать tvcertificate/tvconfig)
- Bluetooth Audio — `com.smartdevice.duplebluetooth` (проверить сопряжение, Bluetooth-пульт и Bluetooth-аудио; системный Bluetooth framework/HAL сохранить)

Наличие явного разрешения владельца не отменяет технические release gates. Файл `trim-safe-package-ids.txt` намеренно содержит только первые три пакета, которые допускаются к лабораторному staging после статического аудита. Дополнительные три отражены как owner-approved, но test-gated; staging script не удаляет их автоматически.

## Что делает workflow

1. Проверяет 37 томов RAR5, тест архива и SHA-256 исходного MStar BIN.
2. Извлекает logical system/vendor для read-only анализа.
3. Проверяет package identity, путь, размер и SHA-256 пакетов из staging allow-list.
4. Проверяет protected Android TV/OEM/Google/MediaTek пакеты.
5. Сканирует system и vendor на прямые текстовые, бинарные и DEX-ссылки.
6. При ссылках, несовпадении размера/хэша, отсутствии protected package или неоднозначном layout — блокирует staging.
7. Только при успешном аудите создаёт отдельную копию system.img и удаляет из неё только пакеты из staging allow-list.
8. Повторно проверяет ext4, отсутствие целевых пакетов и сохранность protected keep-list.

## Что не подтверждено

Нулевой статический результат не исключает JNI/reflection/binder/RPC/dynamic intent/runtime dependencies. Нужны функциональные испытания на самом телевизоре. Не выполняются пересборка super/MStar BIN, AVB signing, USB UPDATE, запись разделов или проверка OEM update verifier.

## Сохранность

Не удалять и не изменять Android Bluetooth framework/HAL, Google MediaShell, Widevine/HDCP, OEM Crypto, сертификаты, tvcertificate, tvconfig, MBOOT/MBOOTBAK, vbmeta, recovery, FRC, PQ/AQ, EDID, TCON, панельную калибровку, аудиоконфигурацию, HDMI/CEC или tuner stack.

CleanYourTV (`com.gathin.tvhome`) остаётся включённым основным HOME; его автозапуск после холодного старта и перезагрузки должен быть проверен. Оригинальный Android TV Launcher уже отключён владельцем и должен оставаться отключённым; его APK и зависимости сохраняются, если отдельный аудит не докажет безопасность удаления. Эта процедура не изменяет текущую HOME-конфигурацию или пользовательский список приложений.

## Выпуск

OEM signing/update verifier, восстановление, power-loss recovery и функциональные испытания не подтверждены. Штатный MStar script не используется, поскольку он изменяет GPT и userdata.

**USB UPDATE / recovery image не выпущен. Текущий firmware status: NO-GO / NOT FLASHABLE.**
