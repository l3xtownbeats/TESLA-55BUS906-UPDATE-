# TESLA S906 — CleanYourTV MINIMAL GLASS

## Целевая загрузка

TESLA logo → штатная заставка Android TV → CleanYourTV (com.gathin.tvhome) как основной HOME. Родной Android TV Home остаётся резервом до успешной проверки HOME handover, cold boot и rollback. Не изменять TESLA boot logo или Android TV boot animation.

## Состав provisioning ZIP

- CleanYourTV APK в архив не включён: на целевом TESLA он уже установлен и используется как HOME. Пакет сохраняет существующую копию, её подпись, данные и настройки.
- CleanYourTV/LICENSE и FONT-LICENSE-OFL.txt.
- tvhome-theme/config.json — профиль MINIMAL GLASS на шесть колонок без заранее заданных приложений и ярлыков.
- APPLY_TESLA_HOME_THEME.ps1 — резервная копия прежней темы, проверка текущего HOME и статуса Android TV Home, применение только внешнего профиля через ThemeProvider. Не устанавливает APK и не меняет HOME.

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

## Сначала — диагностика установленной системы

В архив добавлен read-only комплект `DIAGNOSE_TESLA_S906_READ_ONLY.cmd/.ps1`. Запусти его до применения темы. Он сохраняет список установленных/отключённых пакетов, путь APK, текущий HOME, версию Android, RAM и свободное место в /data. Он не меняет настройки и не сохраняет ADB serial, учётные записи, Wi-Fi или пользовательские файлы. Отчёт создаётся в отдельной папке рядом со скриптом. Перед отправкой открой CSV/JSON и проверь содержимое.

## Порядок применения

1. CleanYourTV уже должен быть установлен и выбран основным HOME; Android TV Home остаётся в текущем отключённом состоянии.
2. Запустить APPLY_TESLA_HOME_THEME.ps1. Он проверяет наличие CleanYourTV, текущий HOME и отключённое состояние Android TV Home. Если CleanYourTV отсутствует или не является текущим HOME, скрипт остановится без установки APK и без изменения лаунчеров.
3. Скрипт применяет только MINIMAL GLASS. Пустые `dock_apps`/`library_apps` убирают upstream избранные ярлыки; CleanYourTV автоматически обнаруживает установленные Leanback-приложения. Удалённые приложения не возвращаются. Скрипт читает HOME до и после записи, но не назначает его заново и не включает/отключает Android TV Home.
4. После применения перезагрузить телевизор обычным способом и проверить TESLA → CleanYourTV, наличие оставшихся приложений, фокус D-pad, OK, Inputs, Settings, Live TV, HDMI/CEC, DTS, 4K60/HDR и возврат из приложений.

## Ограничения

- Provisioning ZIP не является flashable firmware BIN и не меняет system/vendor partitions.
- Визуальные эффекты нужно проверить на физическом TESLA S906. Реальные RAM/CPU/GPU savings не заявляются без измерений.
