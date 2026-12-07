# TESLA S906 — RAM Cleaner первой плиткой

Цель — повторить эталон `Screenshot_2026-11-28_222216.png`: «Очистка памяти» первой плиткой в верхнем левом углу, шесть колонок, подписи под плитками, общая сетка без отдельного Dock.

## Что делает сценарий

`APPLY_TESLA_HOME_THEME.ps1`:
- проверяет ADB и установленный `com.gathin.tvhome` с ThemeProvider;
- при первом запуске устанавливает RAM Cleaner как обычное приложение в `/data/app`, записывает persistent marker; после ручного удаления не восстанавливает приложение при повторном запуске; системную копию `/system`/`product`/`vendor` отвергает;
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


## Удаление RAM Cleaner

После установки его можно полностью удалить в Android Settings → Apps → RAM Cleaner → Uninstall. Provisioner хранит marker первичной установки во внешнем каталоге CleanYourTV; после ручного удаления повторный запуск не восстанавливает приложение. Если приложения нет, CleanYourTV пропускает pinned favorite без пустой или неработающей плитки.

## Анимации 0.5×

Однократно запусти `APPLY_TESLA_S906_LITE_DEFAULTS.ps1` из provisioning ZIP. Он задаёт и проверяет `window_animation_scale`, `transition_animation_scale`, `animator_duration_scale` = `0.5`. Значения не навязываются при каждом старте и остаются редактируемыми в Developer options.
