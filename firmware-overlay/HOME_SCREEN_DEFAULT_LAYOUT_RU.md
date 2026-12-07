# TESLA 55S906BUS — основной домашний экран Lite MAX

## Целевая схема запуска

После включения телевизора сохраняется штатный порядок:

1. Фирменный логотип TESLA.
2. Штатная заставка Android TV.
3. **CleanYourTV (com.gathin.tvhome/.MainActivity) — основной HOME, автоматически открывается после заставки.**

Родной Android TV Home (com.google.android.tvlauncher) не должен становиться видимым главным экраном. Его APK не удалять из factory recovery basis; отключать только после успешной передачи HOME и нескольких проверенных cold boot/reboot с доступным способом отката. TESLA boot logo и Android TV boot animation не заменять и не вырезать ради имитации ускорения.

## Официальный лаунчер

Источник: https://github.com/Gathin23/cleanyourtv

Проверенные исходники upstream:
- package ID: com.gathin.tvhome;
- HOME activity: com.gathin.tvhome/.MainActivity;
- версия исходника: 3.6;
- minSdk 26, поэтому Android 10 / API 29 проходит минимальный SDK-порог;
- release build — около 575 KB, R8/minify и shrinkResources включены;
- upstream README заявляет отсутствие INTERNET permission, видеофонов и фоновых служб.

GitHub Actions в этой ветке собирает release APK непосредственно из официального upstream source, проверяет package ID и HOME/LEANBACK intent filters, размер до 576 KB и включает APK в provisioning ZIP как CleanYourTV/CleanYourTV.apk. Наличие файла в ZIP не означает, что он уже установлен на телевизоре.

Для полного guarded handover и отключения stock launcher использовать официальный upstream workflow launcher/build-and-install.ps1 / .sh из репозитория CleanYourTV. Он ставит launcher, проверяет запуск и Home resolver и применяет Home guard/rollback. Не отключать com.google.android.tvlauncher вручную до проверки.

## Эталон главного экрана и первая плитка

Эталон: TESLA-55BUS906/Screenshot_2026-11-28_222216.png.

- RAM Cleaner MOD v2.0 — обычное приложение, не лаунчер; первая плитка верхнего левого угла (строка 1, колонка 1).
- Подтверждённый package ID RAM Cleaner: com.booster.ram.ramcleaner.
- APK источник: https://github.com/l3xtownbeats/RAM-Cleaner-7/blob/main/RAM%2BCleaner%2Bv2.0%2B%5BMOD%5D.apk
- APK размер 45 814 байт; SHA-256 d128a09aad56b30e96dc86e508ea4e7212ba79320777149aa720b92ea4cbe275.
- Сетка: шесть колонок, подписи видны под плитками, единая сетка без отдельной Dock-полосы.
- Верхняя область CleanYourTV: приветствие/часы/дата, «Источники», Wi-Fi и «Настройки».
- Live TV в Inputs: com.smartdevice.livetv; весь OEM TV/input/HDMI stack сохраняется.

## Низкоресурсная тема

Файл: firmware-overlay/tvhome-theme/config.json; ThemeProvider: content://com.gathin.tvhome.theme/config.json.

Конфигурация:
- dock_apps: com.booster.ram.ramcleaner первой записью;
- dock_row=false, fill_dock=true, columns=6, always_show_names=true;
- reduced_motion=true, animations=true, advanced_effects=false;
- ambient_glow=false, app_glow=false, clock_glow=false;
- wallpaper=false, clock_wallpaper=false, show_stats=false;
- dock_band=false, fade_rows=false, glass_style=rim;
- live_tv_package=com.smartdevice.livetv;
- приветствие, Inputs и network pills остаются включёнными.

reduced_motion=true — это короткая, спокойная навигационная анимация upstream (до 90 мс / пять кадров), а не полное выключение любого движения. Базовые animations=true оставлены включёнными, advanced_effects=false выключает tile lift/zoom и сложные эффекты. Wallpaper, ambient/app/clock glow, Dock band, fade_rows и live stats выключены; glass_style=rim оставляет только тонкий контур фокуса. Кнопки Inputs/Wi-Fi/Settings и часы остаются.

## Установка и применение

1. Для безопасного stock-launcher handover выполнить официальный upstream launcher/build-and-install.ps1 (Windows) / launcher/build-and-install.sh (Linux) из CleanYourTV. Он проверяет запуск, HOME resolver, известный stock launcher и rollback.
2. Извлечь provisioning ZIP, содержащий CleanYourTV/CleanYourTV.apk, RAMCleaner/RAMCleaner.apk и tvhome-theme/.
3. Запустить APPLY_TESLA_HOME_THEME.ps1. Скрипт проверяет ADB/current user, устанавливает CleanYourTV только если пакет отсутствует, не заменяет существующий APK, устанавливает RAM Cleaner как обычное /data/app только при первом provisioning, сохраняет старый theme JSON, пишет конфигурацию и проверяет её read-back.
4. Скрипт назначает com.gathin.tvhome/.MainActivity как HOME и проверяет запуск. Сам он не отключает stock launcher; для полной guarded передачи использовать upstream installer.
5. Проверить холодный запуск: TESLA → Android TV → CleanYourTV. Затем проверить D-pad, OK, HOME, INFO/Settings, Inputs, Live TV, HDMI/CEC, Wi-Fi, Bluetooth, USB, DTS, 4K60/HDR, Play Store и возврат из приложений.

RAM Cleaner не запускается в фоне и не получает root/accessibility/device-admin privileges. Он остаётся полностью удаляемым через Android Settings → Apps → Uninstall. Повторный запуск provisioner уважает marker пользовательского удаления и не устанавливает приложение снова.

## Ограничения / статус

- Factory system/vendor образ содержит com.google.android.tvlauncher, но не содержит CleanYourTV или RAM Cleaner; их нужно установить отдельно в пользовательскую область.
- Существующая CleanYourTV установка не перезаписывается автоматически: signer/data/preferences должны сохраняться.
- Текущий RAM Cleaner APK использует generic AOSP testkey; signer установленной на Tesla копии не снят. При несовпадении подписи не удалять существующую копию силой.
- ThemeProvider read-back и workflow validation не заменяют реальный запуск и визуальную проверку на Tesla.
- Provisioning ZIP не является flashable firmware BIN и не меняет system/vendor partitions.
