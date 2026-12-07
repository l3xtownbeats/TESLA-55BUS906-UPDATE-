# TESLA S906 — RAM Cleaner первой плиткой

Цель — повторить эталон `Screenshot_2026-11-28_222216.png`: «Очистка памяти» первой плиткой в верхнем левом углу, шесть колонок, подписи под плитками, общая сетка без отдельного Dock.

## Что делает сценарий

`APPLY_TESLA_HOME_THEME.ps1`:
- проверяет ADB и установленный `com.gathin.tvhome` с ThemeProvider;
- если RAM Cleaner отсутствует, устанавливает приложенный проверенный APK как обычное приложение; существующий пакет/данные не перезаписывает;
- сохраняет существующий внешний `config.json` в `backup` и объединяет прежние keys и приложения с требуемой раскладкой;
- пишет конфигурацию и theme revision через ThemeProvider, читает её обратно и проверяет;
- назначает CleanYourTV домашним экраном Android и проверяет разрешение HOME intent;
- не заменяет APK лаунчера и не force-stop'ит его, чтобы не оборвать вспомогательные службы пульта.

## Запуск

1. Включить ADB debugging на телевизоре.
2. Подключить USB или выполнить `adb connect TV_IP:5555`.
3. Установить Android SDK Platform-Tools и добавить `adb` в PATH.
4. Запустить `APPLY_TESLA_HOME_THEME.cmd` или:
   `powershell -ExecutionPolicy Bypass -File .\APPLY_TESLA_HOME_THEME.ps1`
5. Если подключено несколько устройств, передать `-Serial DEVICE_ID`. Для перезагрузки после настройки добавить `-Reboot`.

## Важные ограничения

- Factory system/vendor image содержит `com.google.android.tvlauncher`, но не содержит `com.gathin.tvhome`. CleanYourTV из снимка установлен отдельно; на чистой прошивке его наличие не гарантировано. При отсутствии пакета сценарий прекращает работу, не подменяя Google TV Launcher.
- Смена theme signature может сбросить часть закрытых пользовательских настроек CleanYourTV. Старый внешний JSON резервируется; приватные SharedPreferences не резервируются.
- Смена `dock_apps` может сбросить старый ручной порядок `order.txt`. RAM Cleaner будет первым, порядок остальных плиток после этого определяет лаунчер.
- Реальный тест на устройстве ещё не выполнен. Успешная запись и read-back не заменяют визуальную проверку.

## Тема

```json
{
  "dock_apps": ["com.booster.ram.ramcleaner"],
  "dock_row": false,
  "fill_dock": true,
  "columns": 6,
  "always_show_names": true
}
```
