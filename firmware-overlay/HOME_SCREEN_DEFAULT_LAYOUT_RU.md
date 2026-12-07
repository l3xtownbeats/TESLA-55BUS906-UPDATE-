# TESLA 55S906BUS — главный экран Lite по эталону

## Требование пользователя

Источник: `TESLA-55BUS906/Screenshot_2026-11-28_222216.png`.

После настройки RAM Cleaner (`com.booster.ram.ramcleaner`, «Очистка памяти») должен быть первой плиткой: строка 1, колонка 1. Сетка — шесть колонок, подписи видны под приложениями. Верхняя строка с часами, приветствием, «Источники», Wi-Fi и «Настройки» сохраняется.

## Фактический состав прошивки

Дамп телевизора фиксирует запущенный Home component `com.gathin.tvhome/.MainActivity`. Но аудит factory system/vendor выявил:
- штатный Google TV Launcher `com.google.android.tvlauncher` по пути `system/product/priv-app/TVLauncher/TVLauncher.apk`;
- CleanYourTV `com.gathin.tvhome` в factory system/vendor не найден;
- RAM Cleaner `com.booster.ram.ramcleaner` в factory system/vendor не найден.

Следовательно, CleanYourTV на референсном экране был установлен отдельно. Его не гарантирует чистая перепрошивка. Google TV Launcher остаётся безопасным fallback и автоматически не заменяется.

## Подтверждённые настройки CleanYourTV v3.6.0

В исходнике CleanYourTV обнаружен theme overlay:
`/sdcard/Android/data/com.gathin.tvhome/files/config.json`, доступный через `content://com.gathin.tvhome.theme/config.json`.

```json
{
  "dock_apps": ["com.booster.ram.ramcleaner"],
  "dock_row": false,
  "fill_dock": true,
  "columns": 6,
  "always_show_names": true
}
```

Эта конфигурация поднимает RAM Cleaner перед остальными плитками и делает его частью обычной сетки.

## Windows provisioner

Файл: `tvhome-theme/APPLY_TESLA_HOME_THEME.ps1`.

Сценарий:
1. Проверяет ADB, активного пользователя, CleanYourTV и его ThemeProvider.
2. Если RAM Cleaner отсутствует, устанавливает APK как обычное пользовательское приложение; если он уже установлен, не заменяет APK или данные.
3. Сохраняет существующий внешний JSON в `tvhome-theme/backup`, объединяет keys и прежние dock apps.
4. Закрепляет Cleaner первым, включает 6 колонок, подписи и обычную сетку.
5. Пишет config/revision, читает JSON обратно и проверяет.
6. Назначает CleanYourTV default HOME через Android PackageManager и проверяет HOME resolve.
7. Не force-stop'ит лаунчер. Не перезапускает службы пульта. Опциональный `-Reboot` перезагружает телевизор для перечитывания темы.

Запуск:
```powershell
powershell -ExecutionPolicy Bypass -File .\APPLY_TESLA_HOME_THEME.ps1
powershell -ExecutionPolicy Bypass -File .\APPLY_TESLA_HOME_THEME.ps1 -Reboot
```

## Ограничения

- Provisioner применим только к уже установленному CleanYourTV с совместимым ThemeProvider. Он не вшивает CleanYourTV в чистую заводскую прошивку и не заменяет Google TV.
- Смена theme signature может сбросить приватные CleanYourTV preferences. Внешний JSON резервируется, SharedPreferences — нет.
- Изменение `dock_apps` делает старый ручной `order.txt` несовместимым. Позиция Cleaner будет первой; дальнейший порядок задаётся сортировкой CleanYourTV.
- Физический ADB/runtime тест на TESLA пока не выполнен. Запись и read-back должны быть дополнены визуальной проверкой после запуска на телевизоре.
- Образ Lite не собран и не готов к прошивке; AVB/secure boot/update verifier ещё не подтверждены.

## Статус

APK Cleaner статически проверен; payload, theme config и Windows provisioner подготовлены. Runtime на ТВ и системная прошивка ещё не проверены/не собраны.


## RAM Cleaner — первичная установка и полное удаление

APK лежит в provisioning ZIP, не в system/product. Provisioner устанавливает его как обычное приложение в `/data/app`, затем записывает marker `ram-cleaner-seeded` в external files каталоге CleanYourTV. После удаления через Android Settings → Apps → RAM Cleaner → Uninstall повторный запуск provisioner не устанавливает его снова. CleanYourTV пропускает отсутствующий пакет из списка первых плиток; ручное удаление не оставляет сломанную плитку. Если Cleaner уже существует как system/product/vendor APK, сценарий останавливается, поскольку такую копию нельзя полностью удалить как обычное приложение.
