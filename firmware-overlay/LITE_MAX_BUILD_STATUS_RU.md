# TESLA S906 LITE MAX — журнал сборки и фактический статус

Дата: 2026-12-08  
Ветка: lite-firmware-audit  
Последний commit тестов provisioning: f273600b9cd645ff26c7f7a636ce388e17edcc90  
Исходный BIN SHA-256: 7d78ed17b02a2a422502877e245bd65ceb4b4de6fb65a40bc95e8676f1ee18dd

## Выполнено в этом цикле

1. Переработан APPLY_TESLA_S906_LITE_DEFAULTS.ps1:
   - режим по умолчанию — DRY RUN;
   - запись возможна только с явным -Apply;
   - проверяются ровно одно ADB-устройство, Android API 29, бренд TESLA, модель S906-family и точный factory fingerprint;
   - перед изменением трёх animation scale сохраняется JSON backup;
   - каждое изменение проверяется read-back;
   - при ошибке выполняется попытка полного отката трёх значений;
   - добавлен -RestoreFrom с проверкой ADB serial и fingerprint исходного backup.
2. В пакет включён существующий APPLY_APPROVED_APP_DISABLE_POLICY.ps1 и app-disable-policy.json. Он не удаляет APK; отдельные обратимые отключения доступны только с явным -Apply и подтверждающими флагами этапа настройки / проверки Live TV.
3. Добавлены русская инструкция, статические регрессионные тесты и GitHub Actions workflow сборки.
4. Обновлён существующий policy CI: provisioning tests и PowerShell AST parse выполняются вместе с проверкой политики установки.
5. Собран ZIP-артефакт с меткой NOT FLASHABLE.

## Проверки — PASS

- 10/10 Python regression tests: PASS (включая тесты обратимого управления пакетами и защиту core services).
- PowerShell AST parse: PASS.
- install-mode validator: PASS.
- GitHub Actions workflow YAML validation: PASS.
- ZIP integrity test: PASS.
- Lite MAX policy validation workflow #31: PASS (run 48033362764).
- Provisioning package workflow #7: PASS (run 48033368554).
- Workflow YAML validation #81: PASS (run 48033368641).

## Артефакт

Имя: TESLA-S906-LITE-MAX-provisioning-NOT-FLASHABLE  
Artifact ID: 16154949498  
Размер загруженного artifact ZIP: 12,649 bytes  
SHA-256 digest загруженного artifact ZIP: aff200a5df8c3ac1e786c779ce264954f77db7c6a32ed50d07f1ec1a1c4198c9  
Workflow run: https://github.com/l3xtownbeats/TESLA-55BUS906-UPDATE-/actions/runs/48033787237

Состав: безопасный post-boot ADB helper для animation scales, обратимый helper управления состоянием отдельных пакетов, JSON политики, инструкция и контракт режимов установки.

## Что НЕ сделано

- Новый MStar BIN / USB UPDATE не собран.
- Никакой system/vendor/boot/super раздел не изменялся.
- Никакой раздел телевизора не прошивался; ADB к телевизору в этом цикле не подключался.
- Это provisioning package, а не firmware update. Его нельзя прошивать через USB recovery.
- MEMC/FRC разработка пропущена по указанию владельца.

## Блокер настоящего firmware UPDATE

Штатный MStar update script удаляет GPT, пересоздаёт userdata и стирает userdata; он не подходит для обновления поверх системы с сохранением данных. Для модифицированного logical system/super не подтверждены OEM-подписывание и принятие payload текущей цепочкой Secure Boot/AVB/update verifier. OEM private signing key или подтверждённый официальный custom signing path не обнаружен. Также нет подтверждённого recovery/rollback на запасной плате той же ревизии.

Поэтому выпуск flashable BIN остаётся NO-GO. Обходить подпись, Secure Boot, AVB или rollback protection нельзя. До появления официального подписывающего/обновляющего пути нельзя честно назвать этот артефакт обновлённой прошивкой.


## Дополнительное исправление безопасности — 2026-12-08

При повторной проверке дерева проекта обнаружены два устаревших helper-файла, которые могли отключить `com.android.dynsystem` без проверки модели и без явного подтверждения:
- `firmware-overlay/DISABLE_DYN_SYSTEM.sh`
- `firmware-overlay/DISABLE_DYN_SYSTEM.cmd`

Это противоречило политике защиты системных компонентов. Оба файла переведены в fail-closed режим: теперь они выводят BLOCKED и завершаются с кодом 2, не вызывая ADB и не меняя состояние устройства. Компонент Dynamic System Updates оставлен защищённым. Это исправление исходников; на телевизоре команды не запускались.
