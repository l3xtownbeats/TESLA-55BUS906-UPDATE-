# TESLA S906 LITE MAX — безопасный post-boot provisioning

**Это не прошивка и не USB UPDATE. NOT FLASHABLE.** Пакет не содержит BIN, system.img, vendor.img, bootloader или файлов для записи разделов.

## Назначение

Применить три обратимые пользовательские настройки Android 10 после загрузки штатной системы:

- window_animation_scale = 0.5
- transition_animation_scale = 0.5
- animator_duration_scale = 0.5

Настройки не меняют системные разделы, APK, HOME resolver, CleanYourTV, драйверы, tuner, HDMI/CEC, DRM или калибровки.

## Запуск

1. Распаковать архив на Windows PC.
2. Установить Android SDK Platform-Tools и включить USB debugging на телевизоре.
3. Подключить телевизор по USB и подтвердить ADB authorization на экране ТВ.
4. Открыть PowerShell в папке пакета.
5. Сначала выполнить dry-run:

   powershell -ExecutionPolicy Bypass -File .\APPLY_TESLA_S906_LITE_DEFAULTS.ps1

6. Для фактического применения выполнить явно:

   powershell -ExecutionPolicy Bypass -File .\APPLY_TESLA_S906_LITE_DEFAULTS.ps1 -Apply

Скрипт требует ровно одно авторизованное ADB-устройство, Android API 29, бренд TESLA, модель S906-family и точный подтверждённый fingerprint. При несовпадении он останавливается.

Перед записью скрипт сохраняет исходные значения в JSON-файл с ADB serial и fingerprint. После каждого изменения выполняет read-back. При частичной ошибке пытается вернуть все три исходных значения и проверяет результат.

## Откат

Использовать созданный JSON backup:

   powershell -ExecutionPolicy Bypass -File .\APPLY_TESLA_S906_LITE_DEFAULTS.ps1 -RestoreFrom ".\TESLA_S906_animation_backup_YYYYMMDD_HHMMSS.json"

Восстановление разрешается только на том же ADB serial и при совпадающем fingerprint.

## Дополнительный обратимый контроль пакетов (отдельный запуск)

В комплект также входит APPLY_APPROVED_APP_DISABLE_POLICY.ps1 и app-disable-policy.json. Это не удаление APK и не изменение прошивки: скрипт может только обратимо отключать отдельные пользовательские пакеты через Android Package Manager.

- Без -Apply выполняется только dry-run.
- Partner Auto Install / Google Partner Setup / One Time Initializer доступны только с явным флагом -ConfirmInitialSetupComplete.
- SpeedChannels доступен только с -ConfirmLiveTvPassed после фактической проверки Live TV, тюнера, списка каналов, EPG и воспроизведения.
- Ни один пакет не удаляется физически; откат выполняется командой pm enable PACKAGE_ID.
- Katniss, TTS, TalkBack, dynsystem и backup transports остаются защищёнными.

Не передавать эти флаги, если соответствующие условия ещё не выполнены. Скрипт не возвращает и не переустанавливает удалённые приложения.

## Границы

- По умолчанию ничего не меняется: без -Apply выполняется только проверка.
- Нет автозапуска при загрузке.
- Нет удаления, установки или отключения приложений.
- Нет команд fastboot, recovery, dd, flash, erase, partition или OTA.
- Пакет не меняет исходный firmware BIN.
- Успешный запуск provisioning не означает, что создана или установлена новая прошивка.

Полный firmware UPDATE остаётся заблокированным до доказательства OEM-подписи и штатного принятия модифицированного payload, а также безопасного recovery/rollback. Этот пакет не обходит Secure Boot или AVB.
