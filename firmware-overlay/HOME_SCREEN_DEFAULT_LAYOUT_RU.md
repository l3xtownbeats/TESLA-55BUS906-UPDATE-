# TESLA 55S906BUS — порядок приложений главного экрана

## Эталон пользователя

Файл-образец:
`TESLA-55BUS906/Screenshot_2026-11-28_222216.png`

Требуемая позиция:
- приложение: `com.booster.ram.ramcleaner`;
- подпись: «Очистка памяти»;
- строка 1, колонка 1 — самая верхняя левая плитка;
- сетка 6 колонок, как на эталонном снимке;
- это обычная плитка сетки, не отдельная нижняя панель.

## Найденный механизм лаунчера

Аудит телевизора фиксирует активный Home component:
`com.gathin.tvhome/.MainActivity`.

Найден публичный исходный проект с тем же package ID:
https://github.com/Gathin23/cleanyourtv

В исходнике CleanYourTV:
- `Config.java` читает optional overlay `config.json` из `/sdcard/Android/data/com.gathin.tvhome/files/`;
- `dock_apps` задаёт приоритетный порядок приложений;
- `dock_row=false` делает эти приложения первыми плитками обычной сетки;
- `fill_dock=true` заполняет свободные места сетки следующими приложениями;
- `columns=6` поддерживается и соответствует эталонному экрану;
- `Order.java` хранит пользовательский ручной порядок в приватном `order.txt`. Сохранённый порядок привязан к прежнему списку `dock_apps`; при изменении этого списка старый order игнорируется.

Исходники механизмов:
- https://github.com/Gathin23/cleanyourtv/blob/main/launcher/app/src/main/java/com/gathin/tvhome/Config.java
- https://github.com/Gathin23/cleanyourtv/blob/main/launcher/app/src/main/java/com/gathin/tvhome/Order.java
- https://github.com/Gathin23/cleanyourtv/blob/main/launcher/app/src/main/java/com/gathin/tvhome/AppAdapter.java
- https://github.com/Gathin23/cleanyourtv/blob/main/launcher/app/src/main/res/values/config.xml

Релиз CleanYourTV 3.6 (versionCode 15) опубликован в исходном репозитории 20 ноября 2026 года; пользовательский снимок датирован 28 ноября 2026 года. Это временно согласуется с возможным совпадением версии, но не доказывает, что в ТВ установлена именно эта сборка.

## Подготовленная конфигурация

`tvhome-theme/config.json` содержит только:
```json
{
  "dock_apps": ["com.booster.ram.ramcleaner"],
  "dock_row": false,
  "fill_dock": true,
  "columns": 6
}
```

Эффект на совместимом CleanYourTV:
1. RAM Cleaner сортируется перед остальными плитками.
2. Он отображается обычной плиткой в верхней левой позиции.
3. Следующие приложения остаются видимыми; они заполняют свободные места.
4. Скрытия TV/HDMI/Live TV приложений эта конфигурация не задаёт.

## Важные ограничения интеграции

1. Нужно сравнить фактический APK из устройства/системного образа с исходником CleanYourTV и проверить наличие этой версии механизма. Одинаковый package ID сам по себе не доказывает бинарную совместимость.
2. В обновлённом workflow выполняются `lpdump`/`lpunpack` и поиск APK `com.gathin.tvhome` внутри логических разделов. Если лаунчер не найден в system/product/vendor, он может быть пользовательской установкой в /data; нельзя автоматически заменять его системным APK.
3. Создание или изменение внешнего `config.json` меняет theme signature. В CleanYourTV это может сбросить сохранённые значения columns, animations, advanced_effects, rows_below_dock, wallpaper_choice, dock_opacity и clock_format. В этой конфигурации явно задано `columns=6`, но остальные настройки нельзя считать сохранёнными. Поэтому не применять overlay к существующему профилю до резервного копирования его настроек.
4. Не перезаписывать APK лаунчера, не менять подпись и не очищать app data без подтверждения совпадения версии/сертификата и проверенного способа возврата.
5. Непосредственная проверка на реальном ТВ ещё не выполнена: нет подключённого ADB-устройства.

## Статус

- Требуемый порядок и конфигурация сформированы.
- APK RAM Cleaner уже помещён в overlay как обычное приложение.
- Конфигурация главного экрана пока является подготовленным provisioning payload, а не утверждением, что плитка уже автоматически применена при загрузке firmware.
- До релиза нужны извлечение и сравнение launcher APK, способ доставки config.json на первом запуске и проверка сохранения остальных TV-функций.
