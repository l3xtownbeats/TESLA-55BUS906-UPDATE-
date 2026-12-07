# TESLA S906 — CleanYourTV MINIMAL GLASS

## Целевая загрузка

TESLA logo → штатная заставка Android TV → CleanYourTV (com.gathin.tvhome) как основной HOME. Родной Android TV Home остаётся резервом до успешной проверки HOME handover, cold boot и rollback. Не изменять TESLA boot logo или Android TV boot animation.

## Состав provisioning ZIP

- CleanYourTV/CleanYourTV.apk — release, собранный GitHub Actions из официального upstream Gathin23/cleanyourtv. Package com.gathin.tvhome, HOME Activity com.gathin.tvhome/.MainActivity.
- CleanYourTV/LICENSE и FONT-LICENSE-OFL.txt.
- tvhome-theme/config.json — профиль MINIMAL GLASS на шесть колонок без заранее заданных приложений и ярлыков.
- APPLY_TESLA_HOME_THEME.ps1 — резервная копия прежней темы, применение нового профиля и проверка ThemeProvider/HOME.

RAM Cleaner APK в ZIP отсутствует. Скрипт не устанавливает, не обновляет, не включает и не восстанавливает RAM Cleaner; приложение устанавливает и удаляет только владелец.

## Визуальный профиль MINIMAL GLASS

- columns=6, dock_row=false, rows_below_dock=0: шесть плиток в строке, единая сетка без отдельной Dock-полосы.
- animations=true, reduced_motion=true, advanced_effects=false: быстрый отклик и короткое плавное движение фокуса без bounce/entrance/lift/zoom.
- glass_style=glass, app_glow=true, glow_style=radial: стеклянная поверхность выделения с цветом активного приложения и мягким радиальным свечением.
- ambient_glow=true: мягкий радиальный цветной фон под активной областью.
- wallpaper=false, фон #000000, sky_intensity=0: нет фоновых картинок и ротации.
- show_greeting=true, header_white=true: приветствие над часами, дата ярче.
- icon_only_buttons=false, icon_only_inputs=false: видимые подписи «Источники», Wi-Fi и «Настройки».
- wifi_status_color=true, wifi_status_warnings=true: зелёный — интернет есть; оранжевый — Wi-Fi подключён без интернета; красный — соединения нет.
- uniform_tiles=false, module_cards=false: используются собственные artwork/banner приложений, без одинаковых цветных плиток.
- tile_menu=true, App Library включена, чтобы владелец мог менять порядок и набор ярлыков.

## RAM Cleaner — самостоятельная установка владельцем

Package ID: com.booster.ram.ramcleaner. Профиль не задаёт список приложений по умолчанию. Скрипт сохраняет существующие dock_apps/library_apps в исходном порядке и исключает пакеты, отсутствующие у активного Android-пользователя. RAM Cleaner добавляется первым только если он уже установлен и прежний список ярлыков существует. Если списка или пакета нет, новая запись не создаётся. APK в ZIP отсутствует; installer не выполняет adb install/pm enable и не восстанавливает удалённые приложения.

## Порядок применения

1. Для безопасного stock-launcher handover выполнить официальный upstream launcher/build-and-install.ps1 / .sh из CleanYourTV.
2. Запустить APPLY_TESLA_HOME_THEME.ps1. Он устанавливает только CleanYourTV, если приложение отсутствует; прежний CleanYourTV APK не заменяет и резервирует предыдущий theme JSON.
3. Скрипт применяет MINIMAL GLASS, сверяет прежние app lists с pm list packages активного пользователя, сохраняет порядок оставшихся пакетов и не возвращает удалённые приложения. Затем проверяет read-back ThemeProvider и назначение HOME. Сам скрипт не отключает Google TV Launcher; guarded handover выполняет upstream installer.
4. Перезагрузить телевизор и проверить TESLA → Android TV → CleanYourTV, Wi-Fi status, фокус плиток, подписи кнопок, D-pad, OK, Inputs, Settings, Live TV, HDMI/CEC, DTS, 4K60/HDR и возврат из приложений.

## Ограничения

- Provisioning ZIP не является flashable firmware BIN и не меняет system/vendor partitions.
- Визуальные эффекты нужно проверить на физическом TESLA S906. Реальные RAM/CPU/GPU savings не заявляются без измерений.
