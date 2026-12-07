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

- RAM Cleaner — необязательное обычное приложение. Ярлык добавляется первым только если приложение уже установлено и прежний пользовательский список ярлыков существует; никаких ярлыков по умолчанию профиль не навязывает.
- Package ID: `com.booster.ram.ramcleaner`; в теме хранится только preference ярлыка.
- APK, URL загрузки и APK payload не включаются в прошивку или provisioning ZIP. Установка/удаление выполняется только владельцем.
- Сетка: шесть колонок, подписи видны под плитками, единая сетка без отдельной Dock-полосы.
- Верхняя область CleanYourTV: приветствие/часы/дата, «Источники», Wi-Fi и «Настройки».
- Live TV в Inputs: com.smartdevice.livetv; весь OEM TV/input/HDMI stack сохраняется.

## MINIMAL GLASS — тема по умолчанию

Файл: firmware-overlay/tvhome-theme/config.json; ThemeProvider: content://com.gathin.tvhome.theme/config.json.

- Шесть колонок, единая сетка без dock band; подписи приложений видны.
- Быстрое короткое движение фокуса: animations=true, reduced_motion=true; advanced_effects=false исключает тяжёлые lift/zoom.
- Стеклянный фокус: glass_style=glass; мягкое радиальное свечение цвета приложения: app_glow=true, glow_style=radial, ambient_glow=true.
- Приветствие над часами и более яркая дата: show_greeting=true, header_white=true.
- Подписанные кнопки: icon_only_buttons=false, icon_only_inputs=false.
- Wi-Fi status: wifi_status_color=true, wifi_status_warnings=true — зелёный при интернете, оранжевый при подключённом Wi-Fi без интернета, красный при отключении.
- Собственные изображения/banner приложений: uniform_tiles=false, module_cards=false.
- Чёрный фон, без wallpaper/rotation, без статистики CPU/RAM.
- App Library и tile menu доступны; можно менять порядок установленных приложений.
- Профиль не закрепляет Netflix, YouTube, Prime Video или другие OEM-приложения. В нём нет списка ярлыков по умолчанию; существующие пользовательские списки сохраняются, отсутствующие пакеты отфильтровываются. RAM Cleaner добавляется первым только при уже установленном приложении.

## Установка и применение

1. Для безопасного stock-launcher handover выполнить официальный upstream launcher/build-and-install.ps1 (Windows) / launcher/build-and-install.sh (Linux) из CleanYourTV. Он проверяет запуск, HOME resolver, известный stock launcher и rollback.
2. Извлечь provisioning ZIP, содержащий CleanYourTV/CleanYourTV.apk, лицензии и tvhome-theme/; RAM Cleaner APK в нём отсутствует.
3. Запустить APPLY_TESLA_HOME_THEME.ps1. Скрипт устанавливает только CleanYourTV (если отсутствует), не перезаписывает существующий APK, резервирует прежний theme JSON, применяет MINIMAL GLASS и проверяет read-back. RAM Cleaner не устанавливается и не обновляется.
4. Скрипт назначает com.gathin.tvhome/.MainActivity как HOME и проверяет запуск. Сам он не отключает stock launcher; для полной guarded передачи использовать upstream installer.
5. Проверить холодный запуск: TESLA → Android TV → CleanYourTV. Затем проверить D-pad, OK, HOME, INFO/Settings, Inputs, Live TV, HDMI/CEC, Wi-Fi, Bluetooth, USB, DTS, 4K60/HDR, Play Store и возврат из приложений.

RAM Cleaner устанавливается и удаляется только самим владельцем через обычный Android package manager. Provisioner не содержит его APK и не устанавливает/не восстанавливает удалённое приложение.

## Ограничения / статус

- Factory system/vendor образ содержит com.google.android.tvlauncher, но не содержит CleanYourTV или RAM Cleaner; их нужно установить отдельно в пользовательскую область.
- Существующая CleanYourTV установка не перезаписывается автоматически: signer/data/preferences должны сохраняться.
- RAM Cleaner в provisioner отсутствует; обновление вручную установленной копии требует обычной проверки подписи Package Manager.
- ThemeProvider read-back и workflow validation не заменяют реальный запуск и визуальную проверку на Tesla.
- Provisioning ZIP не является flashable firmware BIN и не меняет system/vendor partitions.
