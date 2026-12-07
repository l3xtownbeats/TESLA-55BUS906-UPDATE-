# TESLA 55S906BUS — порядок приложений главного экрана

## Эталон пользователя

Файл-образец: TESLA-55BUS906/Screenshot_2026-11-28_222216.png

Требуемый вид:
- RAM Cleaner (com.booster.ram.ramcleaner) — первая плитка, строка 1 / колонка 1;
- обычная сетка без отдельной нижней полосы Dock;
- 6 колонок;
- названия приложений видны под плитками;
- верхняя строка с часами, приветствием, «Источники», Wi-Fi и «Настройки» не отключается.

## Проверенный механизм

Активный Home component в дампе телевизора: com.gathin.tvhome/.MainActivity.
Публичный исходник CleanYourTV 3.6 документирует overlay config.json в external files каталоге приложения. ThemeProvider поддерживает запись config.json и theme_revision через content://com.gathin.tvhome.theme.

Ключи конфигурации:
- dock_apps задаёт приоритетный порядок приложений;
- dock_row=false выводит dock_apps в начале единой сетки;
- columns=6 задаёт шесть колонок;
- always_show_names=true оставляет видимыми подписи плиток.

## Применение

В каталоге tvhome-theme добавлен APPLY_TESLA_HOME_THEME.ps1 и Windows CMD-обёртка. Скрипт проверяет наличие com.gathin.tvhome и ThemeProvider; сохраняет читаемый внешний config.json; пишет новую тему и theme_revision; читает JSON обратно и перезапускает существующий лаунчер. Если RAM Cleaner отсутствует, скрипт устанавливает предоставленный APK как обычное пользовательское приложение; если он уже установлен, пакет и данные не перезаписываются. Скрипт не устанавливает другой launcher и не меняет Android HOME default.

## Ограничения

В stock update image найден com.google.android.tvlauncher, а com.gathin.tvhome в извлечённых system/vendor не обнаружен. Но live audit ранее зафиксировал com.gathin.tvhome/.MainActivity как активный HOME layer. Это указывает на возможную установку CleanYourTV в data, но не доказывает её сохранение после factory reset или прошивки. Поэтому ADB provisioning применим только при наличии этого пакета и provider.

Изменение dock_apps может сделать прежний ручной order.txt несовместимым с новым списком. RAM Cleaner гарантированно получает первый приоритет; полный прежний порядок остальных приложений не выводится из скриншота.

При смене theme signature CleanYourTV очищает некоторые пользовательские значения: columns, animations, advanced effects, rows below dock, wallpaper choice, dock opacity и clock format. Тема задаёт columns=6 и видимые подписи; остальные указанные предпочтения могут вернуться к built-in defaults.

## Статус

- APK RAM Cleaner помещён в overlay и успешно прошёл ZIP, package identity, minSdk и подпись проверки.
- Конфигурация первой плитки сформирована.
- Добавлен ADB provisioning script для существующей CleanYourTV установки.
- Custom firmware image ещё не собран и не готов к прошивке; подписи, update verifier, repack и runtime TV validation остаются нерешёнными.
