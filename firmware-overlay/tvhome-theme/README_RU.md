# TESLA S906 — CleanYourTV HOME + RAM Cleaner первая плитка

## Целевая загрузка

TESLA logo → штатная заставка Android TV → **CleanYourTV (com.gathin.tvhome) как основной HOME**. Родной Android TV Home не должен появляться после заставки. Не изменять TESLA boot logo или Android TV boot animation.

## Состав provisioning ZIP

- CleanYourTV/CleanYourTV.apk — release, собранный GitHub Actions из официального upstream Gathin23/cleanyourtv. Package com.gathin.tvhome, HOME Activity com.gathin.tvhome/.MainActivity, upstream source v3.6, minSdk 26.
- RAMCleaner/RAMCleaner.apk — точный RAM Cleaner MOD v2.0 из RAM-Cleaner-7, package com.booster.ram.ramcleaner; обычное пользовательское приложение.
- tvhome-theme/config.json — шесть колонок, подписи видны, RAM Cleaner первой плиткой, низкая анимационная/графическая нагрузка.
- APPLY_TESLA_HOME_THEME.ps1 — установка отсутствующих user apps, backup предыдущего theme JSON, применение темы и HOME read-back проверки.

## Низкоресурсная тема

- reduced_motion=true, animations=true: upstream ограничивает перемещение фокуса 90 мс / пятью кадрами, убирает bounce/entrance и ненужное затухание; это сохраняет плавную навигацию без тяжёлых эффектов.
- advanced_effects=false: выключает tile lift/zoom и сложные эффекты.
- wallpaper=false, ambient_glow=false, app_glow=false, clock_glow=false, clock_wallpaper=false: нет фоновых изображений, ротации обоев и цветных glow layers.
- dock_band=false, fade_rows=false, glass_style=rim: нет полупрозрачной Dock-полосы и дополнительного hardware layer для fade rows; фокус обозначается тонким контуром.
- show_stats=false: нет постоянного обновления строки CPU/RAM/storage на HOME.
- dock_row=false, columns=6, always_show_names=true: единая сетка по эталонному экрану.
- Inputs использует com.smartdevice.livetv; системные TV input/HDMI компоненты сохраняются.

## Порядок применения

1. Для безопасного stock-launcher handover выполнить официальный upstream launcher/build-and-install.ps1 (Windows) / launcher/build-and-install.sh (Linux) из CleanYourTV. Он проверяет запуск, HOME resolver, известный stock launcher и rollback. Не использовать самодельное массовое отключение.
2. Запустить APPLY_TESLA_HOME_THEME.ps1. Он проверяет/ставит CleanYourTV только если пакета нет, не перезаписывает существующий APK, seed'ит RAM Cleaner как /data/app лишь при первом запуске, затем применяет theme и проверяет HOME.
3. Перезагрузить телевизор и увидеть последовательность TESLA → Android TV → CleanYourTV. Визуально проверить первую плитку RAM Cleaner и все TV/remote сценарии.

Скрипт темы не отключает Google TV Launcher сам: это делает upstream Home-guard installer после проверки. Stock launcher не удалять физически; сохранить безопасный путь восстановления.

## RAM Cleaner MOD v2.0

- Первая плитка верхнего левого угла; не Home app и не boot auto-start.
- Установка только в /data/app, не в system/app, system/priv-app или product/app.
- Не добавлять privileged permission allowlist для REAL_GET_TASKS; не менять подпись и не выдавать root/accessibility/device-admin.
- Если пользователь удалит приложение вручную, marker не позволит provisioning script установить его снова без очистки внешних данных CleanYourTV.

## Запуск PowerShell

    powershell -ExecutionPolicy Bypass -File .\APPLY_TESLA_HOME_THEME.ps1
    powershell -ExecutionPolicy Bypass -File .\APPLY_TESLA_HOME_THEME.ps1 -Reboot

## Статус

GitHub Actions builds and checks the official CleanYourTV APK and creates the provisioning ZIP. Runtime installation, Home takeover, TV functionality and resource measurements on the physical TESLA S906 still need to pass. Provisioning ZIP is not a flashable system image.
