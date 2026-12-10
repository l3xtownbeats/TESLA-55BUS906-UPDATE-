# Tesla S906 / SW4H — журнал анализа загрузчика и получения root

**Дата записи:** 2026-12-10  
**Цель:** исследование возможности получить root на собственном устройстве Tesla S906 (SW4H, Android 10) без повреждения загрузочной цепочки.  
**Репозиторий исходной прошивки:** https://github.com/l3xtownbeats/TESLA-55BUS906-UPDATE-  
**Файл журнала:** `SW4H_ROOT_ANALYSIS_LOG.md`

## 1. Базовая конфигурация устройства

Подтверждённые ранее параметры:

- Модель: Tesla S906; код устройства: SW4H.
- Build fingerprint: `Tesla/SW4H_Tesla/SW4H:10/QTG3.200617.002/20220523:user/release-keys`.
- Android 10, API 29.
- Ядро: `4.19.79+`; сборка `#1 SMP PREEMPT Tue May 31 22:19:42 CST 2022`.
- Userspace: 32-bit; `uname` сообщает `armv8l`.
- SELinux: Enforcing (предыдущая диагностика).
- `/proc/kallsyms`: доступ запрещён (предыдущая диагностика).

Повторные проверки уже установленных параметров Android не требуются, если не появятся новые основания.

## 2. Источник прошивки и извлечение

Источник: публичный репозиторий GitHub выше. В нём размещены 37 томов RAR5 прошивки `MstarUpgrade_no_tvcertificatetvconfig_20220601`, включая нестандартно названный `part022.rar`.

Предыдущая проверка полного многотомного архива официальным RARLAB RAR 7.23 завершилась сообщением **All OK**. Полный файл BIN ранее не помещался в доступное рабочее пространство (размер около 2.58 GB при ограничении временного диска 2.0 GB).

В этой сессии обход ограничения выполнен иначе: BIN не распаковывался целиком. Из архива потоково прочитан участок до смещения `0x9726000`, после чего целевые ранние образы извлечены по смещениям, указанным в собственном USB Upgrade Script внутри BIN.

В начале BIN найден текстовый заголовок:
- Device: `SW4H`
- Build path: `/home/SDF_DISK/PublisherBuild/9602_Q/CODE_1`
- Build time: `2022-06-01 02:17:43`

### 2.1. Смещения из скрипта обновления

| Раздел | Смещение в BIN | Размер | Результат |
|---|---:|---:|---|
| MBOOT | `0x6438000` | `0x2EB5B7` (3,061,175 B) | Извлечён |
| vbmeta | `0x6724000` | `0x2000` (8,192 B) | Извлечён |
| recovery | `0x6726000` | `0x1C00000` (29,360,128 B) | Извлечён |
| boot | `0x8326000` | `0x1400000` (20,971,520 B) | Извлечён |
| MBOOTBAK | `0xAA847000` | `0x2EB5B7` | Пока не извлечён; расположен за пределом потоково прочитанного участка |

Скрипт также содержит команды записи MBOOT в раздел `MBOOT` и резервной копии в `MBOOTBAK`. Эти команды были только проанализированы; запись в устройство не выполнялась.

## 3. Извлечённые бинарные файлы и SHA-256

| Файл | Размер (байт) | SHA-256 |
|---|---:|---|
| `MBOOT.bin` | 3,061,175 | `d1fbd2ae542dc995310539979bdca6e6f828290fd01e6e504526d717f43325cc` |
| `boot.img` | 20,971,520 | `c0464b157f147ef516361c238e33bd08d1b22e0bd0919e796e9547b48a98a786` |
| `vbmeta.img` | 8,192 | `bcc95367492a2edc8016d9ea62c0e3ef2a2494031b097c55d1e0aa3726024138` |
| `recovery.img` | 29,360,128 | `68f6e0a012425a3073d844dc1a8a51f0de4588987c9eef9b11e63e049ca1bafc` |

Примечание по хранению: эти извлечённые файлы находились в рабочей сессии Firecrawl в `/tmp/sw4h`. Сами бинарники в GitHub-репозиторий не загружались; в репозиторий добавляется только этот журнал и контрольные суммы. Для последующего анализа нужно повторно извлечь файлы из проверенных томов либо перенести бинарники в устойчивое хранилище.

## 4. Результаты статического анализа MBOOT

### 4.1. Реализация Fastboot присутствует

В MBOOT обнаружены строки и кодовые маркеры Fastboot, в том числе:

- `getvar:`, `download:`, `flash:`, `erase:`;
- `get_unlock_ability`;
- `unlock` и `unlock_critical`;
- `secure` и `unlocked`;
- сообщения `device locked, forbid to write flash` и `critical locked, forbid to write flash`;
- строка входа `enter fastboot mode`.

Это подтверждает наличие Fastboot-реализации и связанной с разблокировкой логики в бинарнике MBOOT. **Это не подтверждает**, что разблокировка разрешена на конкретном экземпляре устройства, что устройство сейчас unlocked, или что команда разблокировки завершится успешно. Фактический ответ устройства на Fastboot-запросы пока не получен.

### 4.2. Secure Boot и связанные функции

В MBOOT найдены символические строки/имена функций:

- `Secure_Drv_Init`, `LoadCustomerKeyBank`, `do_Secure_Init`;
- `do_SecureBootCmd`, `GetPublicKeyN`, `GetPublicKeyE`, `GetSignature`;
- `validate_vbmeta_public_key`;
- `avb_load_info_from_rpmb`, `read_rollback_index`, `write_rollback_index`, `write_device_state`;
- `avb_load_boot_image`.

Также обнаружены строки `Security=OPTEE SECURITY_BOOT`, сообщения AVB 2.0 и варианты verified boot state Orange/Green/Red, включая сообщение об остановке системы при Red. Наличие этих функций показывает, что проверка подписей, AVB и состояния устройства встроена в загрузчик. По одним строкам нельзя установить все ветви исполнения, содержимое RPMB или текущий режим устройства.

### 4.3. Ключевой банк MStar

Стандартный метод `qdvbp/mstar-tools/extract_keys.py` ориентирован на структуру Customer Key Bank с типичным смещением `0x168e00` и размером `0x450`. В извлечённом SW4H MBOOT по `0x168e00` находится исполняемый ARM-код, а строка `Mstar.Key.Bank` в образе не найдена. Следовательно, стандартное смещение/сигнатура для этого MBOOT неприменимы без дальнейшего реверс-инжиниринга.

Найденная строка `mstarkeymagic` по смещению `0x27CECD` относится к строкам U-Boot/командного окружения; её нельзя считать доказательством наличия Customer Key Bank.

**Вывод:** RSA/AES ключи из Customer Key Bank пока не извлечены. Нельзя считать опубликованный общий скрипт извлечения ключей успешно применённым к SW4H.

## 5. Результаты разбора vbmeta / AVB

Извлечённый `vbmeta.img` имеет:

- magic: `AVB0`;
- AVB header version: `1.0`;
- authentication block size: `0x240`;
- auxiliary block size: `0x1480`;
- algorithm field: `2` (записано числовое значение заголовка; криптографическая проверка подписи в этой сессии не выполнялась);
- rollback index в основном заголовке: `0`;
- flags: `0`;
- rollback index location в основном заголовке: `0`.

Найденные дескрипторы:

| Тип | Раздел | Rollback location / параметры |
|---|---|---|
| Chain partition | `recovery` | rollback location 5; embedded public key length 1032 |
| Chain partition | `vbmeta_system` | rollback location 2; embedded public key length 1032 |
| Chain partition | `oem` | rollback location 11; embedded public key length 1032 |
| Hash descriptor | `boot` | SHA-256; image size 18,903,040; salt 32 B; digest 32 B |
| Hash descriptor | `dtbo` | SHA-256; image size 743; salt 32 B; digest 32 B |
| Property descriptor | vendor OS version | `10` |
| Property descriptor | boot OS version | `10` |

SHA-256 1032-байтового ключевого блока верхнего vbmeta, считанного из auxiliary block по смещению `0x1060`, записан как:
`7728e30f50bfa5cea165f473175a08803f6a8346642b5aa10913e9d9e6defef6`.

Эта сумма идентифицирует извлечённый блок, но сама по себе не доказывает доверенность ключа или валидность подписи. Проверка AVB-подписи и сопоставление с ключами дочерних разделов не завершены.

## 6. Что не выполнено и не должно считаться подтверждённым

- Полный `MstarUpgrade_no_tvcertificatetvconfig_20220601.bin` по-прежнему не собран в один файл.
- `MBOOTBAK` из прошивки ещё не извлечён.
- Не извлечён/не проанализирован полный Customer Key Bank; стандартное смещение не подходит.
- Не получен фактический ответ Fastboot `get_unlock_ability`, `secure`, `unlocked`.
- Не подтверждена успешная штатная разблокировка загрузчика.
- Не проверено принятие альтернативного ключа AVB.
- Не создан и не загружен модифицированный boot-образ.
- Root-доступ не получен и не подтверждён.

Никакие разделы устройства не прошивались и не изменялись в ходе этой работы.

## 7. Следующие приоритетные задачи

1. Сохранить извлечённые `MBOOT.bin`, `boot.img`, `vbmeta.img`, `recovery.img` в устойчивом хранилище; извлечь `MBOOTBAK` по смещению `0xAA847000`.
2. Выполнить реверс-инжиниринг функций `get_unlock_ability`, `unlock`, `unlock_critical`, `validate_vbmeta_public_key` и `write_device_state`, чтобы понять, что требуется для штатного разблокирования.
3. Только read-only способом получить реальные Fastboot-переменные `secure`, `unlocked`, `get_unlock_ability` и доступность соответствующего режима на устройстве.
4. Установить фактическую схему AVB: проверить подпись верхнего vbmeta, дочерние vbmeta и rollback state; выяснить роль OP-TEE/RPMB.
5. Если штатная разблокировка доступна, оценивать root через отдельный, обратимый boot-образ после резервного копирования исходного boot и проверки восстановления. Не изменять MBOOT, MBOOTBAK, vbmeta или RPMB без отдельного подтверждённого плана восстановления.

## 8. Текущий статус проекта

**Статус: анализ загрузчика продвинут; root не получен.**

Главный прогресс этой записи — извлечены и хэшированы четыре ключевых бинарных образа без необходимости полного распаковывания 2.58-GB BIN. Подтверждено наличие Fastboot-команд разблокировки и AVB 2.0 в MBOOT, но реальное разрешение unlock и возможность запуска модифицированного boot остаются неизвестными.

---
*Журнал ведёт историю доказанных результатов. Гипотезы и неподтверждённые состояния явно помечаются и не считаются готовым root.*


## 9. Анализ пользовательского архива system.zip (10.12.2026)

Получен из личной библиотеки ChatGPT файл `system.zip`.

- Размер ZIP: 123,286,230 байт.
- SHA-256: `def812d8dd03b8910607a7fa874a226c0b73ee97c2e83e9a0eef483a0bbaa18d`.
- Содержимое: 1,323 записи; суммарный распакованный размер 294,784,549 байт.
- Верхний уровень архива: `bin/`, `etc/`, `framework/`, `lib/`, `product/` и `recovery-from-boot.p`.
- Это снимок системной части Android (system/product), а не полный набор разделов прошивки: каталога `vendor/`, корневого `init.rc`, `fstab*`, отдельного `vendor_boot.img` и полного корневого образа в архиве нет.
- ELF-файлы `bin/init`, `bin/run-as`, `bin/toybox` определены как 32-bit ARM, Android API 29; например, Build ID `bin/init`: `57a517c85e26bb13a23a027cb321c229`.

### 9.1. Проверка su и SELinux

- Файлов `su`, `daemonsu`, Magisk, SuperSU или аналогичных root-менеджеров по именам в архиве не найдено.
- В `etc/selinux/plat_sepolicy.cil` присутствуют декларации `(type su)` (строка 3053) и `(type su_exec)` (строка 3055), а в `etc/selinux/plat_file_contexts` есть метка для предполагаемого пути `/system/xbin/su` (строка 328).
- При этом CIL содержит ограничение `(neverallow domain su_exec (file (execute execute_no_trans)))` (строка 7384); в доступной платформенной и product CIL не найдено директив `permissive`.
- В политике домен `su` включён в набор `domain`, но не включён в `coredomain`; отдельные правила запуска `su` из доступного CIL не обнаружены. Сам факт декларации типа `su` не является root-доступом.
- `service.adb.root`, `ro.adb.secure`, `ro.debuggable` и `ro.secure` присутствуют только как имена свойств в `plat_property_contexts`; значения build properties в архиве отсутствуют. Поэтому фактический режим ADB root по этому ZIP определить нельзя.
- В архиве отсутствуют runtime-значения и метаданные владельца/контекста устройства; отсутствие файла `su` относится только к содержимому данного архива.

### 9.2. Системные службы и привилегии

- В `etc/init/` обнаружены обычные Android-службы (включая `adbd`-связанные и системные компоненты), но отсутствуют vendor init-скрипты MStar/MediaTek, которые нужны для анализа реальных сервисных процессов TV.
- В `etc/permissions/privapp-permissions-mediatek.xml` перечислены привилегии для `com.mediatek.wwtv.tvcenter`, включая `MOUNT_UNMOUNT_FILESYSTEMS` и `WRITE_SECURE_SETTINGS`. Это разрешения привилегированного системного пакета, а не доказательство исполнения с UID 0.
- В доступной политике нет permissive-директив. SELinux остаётся ограничивающим; проверка фактической runtime-политики на телевизоре не заменяется анализом этого ZIP.

### 9.3. Новая перспективная поверхность MStar HIDL

В `lib/vendor.mediatek.tv.mtktvapi@1.0.so` найдены интерфейсные методы:
- `upgrade_start`, `upgrade_start_download_firmware`, `upgrade_trigger`, `upgrade_start_reboot_upgrade`;
- `upgrade_check_update`, `upgrade_get_firmware_info`, `upgrade_query_upgrade_result`;
- `oad_start_flash`, `oad_start_download`, `oad_set_auto_download`.

В `lib/vendor.mediatek.tv.mtkdmservice@1.0.so` найдены HIDL-интерфейсы управления монтированием устройств/томов/ISO. Эти библиотеки являются HIDL-интерфейсными прокси/обвязкой и не содержат доказанной реализации vendor-сервиса или доказательства обхода авторизации. Это **приоритетная область для дальнейшей read-only проверки** по реализации сервиса, его init-скрипту и SELinux service_contexts.

### 9.4. Вывод и недостающие файлы

Архив `system.zip` полезен и проверен. Он не содержит готового root-механизма; найденный `su` — только SELinux-тип/метка, а не исполняемый файл. Самая перспективная новая зацепка — vendor HIDL-интерфейс обновления и управления разделами, но доступная часть содержит только интерфейсные библиотеки.

Для завершения проверки нужны именно vendor-сторона и реальные конфигурации запуска:
1. `vendor.img` или раздел `vendor` / `vendor_a`;
2. `vendor/etc/init/*.rc` и `vendor/etc/vintf/manifest*.xml`;
3. `vendor/etc/selinux/vendor_sepolicy.cil`, `vendor_file_contexts`, `vendor_service_contexts`;
4. реализация службы `IMtkTvApi` и `IMtkDmCommon` (обычно vendor executable / HAL service), а не только клиентская HIDL-библиотека.

**Статус после анализа system.zip: root не получен; разделы устройства не изменялись.** Следующий этап — read-only анализ vendor-сервиса обновления/монтирования и его проверок полномочий.


## 10. Анализ дополнительного архива system 2.7z (10.12.2026)

Архив скачан из GitHub raw и успешно проверен 7-Zip (Everything is Ok).

- Путь: system 2.7z
- Размер: 696,734 байта.
- SHA-256: b88b3a8c35ba23dcfc8b8771420448f9ac9ffc9bf186c921477988e191808964.
- Содержимое: 10 файлов, 3 каталога; распакованный размер 3,383,722 байта.
- Это не полный system/vendor-раздел, а небольшой набор vendor HAL-библиотек и сертификат.

### 10.1. Состав

- vendor.mediatek.tv.mtktvapi@1.0.so — 2,283,612 B
- vendor.mediatek.tv.mtkdmservice@1.0.so — 215,772 B
- vendor.mediatek.tv.mtkmtalservice@1.0.so — 263,196 B
- vendor.mediatek.tv.mtkrm@1.0.so — 148,996 B
- vendor.mediatek.tv.cmpb@1.0.so — 244,148 B
- vendor.mediatek.tv.Mm.Mm.mtktvfapicustom@1.0.so — 97,552 B
- vendor.mediatek.tv.mtktvapicustom@1.0.so — 93,264 B
- libavservices_minijail_vendor.so — 15,332 B
- libmtkmtalservice_hwbinder_vendor.so — 20,272 B
- vendor/google_mediatek/security/releasekey.x509.pem — 1,578 B

Все восемь ELF-библиотек — 32-bit ARM EABI5, динамические shared objects, stripped. Это согласуется с 32-битным userspace устройства.

### 10.2. Интерфейс обновления ТВ

В vendor.mediatek.tv.mtktvapi@1.0.so обнаружены HIDL-обработчики/интерфейсные символы, относящиеся к:
- upgrade_start
- upgrade_trigger
- upgrade_set
- oad_start_flash
- set_pkg_pathname
- oad_get_datainfo
- oad_stop_download
- oad_clear_version

Это подтверждает наличие в API телевизионной платформы интерфейсов запуска обновления и OAD-flash. Библиотека содержит сгенерированные HIDL Bp/Bn/transport-обвязки; найденные BnHw функции — диспетчеризация Binder/HIDL-вызовов, а не доказанная реализация привилегированной операции. В этом архиве нет исполняемого файла самого vendor-сервиса, его init rc, VINTF manifest или SELinux service_contexts. Поэтому пока неизвестны:
- какой процесс реализует IMtkTvApi;
- под каким UID/domain он работает;
- кто имеет право вызывать методы;
- какие проверки подписи/пакета выполняются перед записью;
- можно ли вызвать методы из непривилегированного приложения.

### 10.3. Интерфейс управления устройствами и томами

В vendor.mediatek.tv.mtkdmservice@1.0.so обнаружены методы IMtkDmCommon, включая:
- mtk_hidl_dm_mount_volume, mtk_hidl_dm_mount_volume_ex;
- mtk_hidl_dm_umount_volume, mtk_hidl_dm_umount_device;
- mtk_hidl_dm_mount_iso, mtk_hidl_dm_mount_iso_ex, mtk_hidl_dm_umount_iso;
- mtk_hidl_dm_format_volume, mtk_hidl_dm_parted_disk;
- mtk_hidl_dm_check_volume;
- mtk_hidl_dm_get_device_list, mtk_hidl_dm_get_device_content, mtk_hidl_dm_get_mount_point;
- mtk_hidl_dm_set_sys_property.

Это интерфейсные методы HIDL для операций с томами/устройствами. Наличие названий методов не доказывает, что они доступны обычному приложению или что можно произвольно монтировать/форматировать разделы. Требуется исследовать реализацию сервиса и политики доступа; никаких вызовов, форматирования или записи на устройство не выполнялось.

### 10.4. Minijail и сертификат

- libavservices_minijail_vendor.so зависит от libminijail.so; экспортирует SetUpMinijail и WritePolicyToPipe, использует minijail_enter, minijail_no_new_privs, minijail_use_seccomp_filter. Это подтверждает наличие механизма sandbox/seccomp для соответствующего AV service, но не показывает, какие именно процессы и правила применяются без конфигурации сервиса и policy-файлов.
- releasekey.x509.pem: self-signed сертификат MediaTek Android TV. Subject/Issuer: C=TW, ST=TW, L=TW, O=MediaTek Inc., OU=Home Entertainment BU, CN=MediaTek Android TV. SHA-256 fingerprint сертификата: F3:C7:CB:27:3F:C0:E3:5E:2B:35:E4:2D:30:48:2E:D0:1F:E3:1C:81:7A:6D:BA:31:1D:A2:08:8E:52:8D:30:93. Не установлено, что этот сертификат является AVB root key или ключом подписи конкретной прошивки; сопоставление с vbmeta-ключом не выполнялось.

### 10.5. SHA-256 извлечённых файлов

- libavservices_minijail_vendor.so: 364245e219d099ea7b35eed20b63bfa8c9f0ddf0f160367a3dc50e67b7957b10
- libmtkmtalservice_hwbinder_vendor.so: 6b800319b2e2389126ae4ae7b1f65eda547b4aa8dad2f1d2ea2f51c846b53b85
- vendor.mediatek.tv.cmpb@1.0.so: 94f35efeb7944b18717f315509382090476e8c96429cfc9f66618fab526c2c1a
- vendor.mediatek.tv.Mm.Mm.mtktvfapicustom@1.0.so: 1ae0c2b62f267d1100cb591ba24c7acb7d94050587e0e6406a590ac608accf04
- vendor.mediatek.tv.mtkdmservice@1.0.so: c2bfafa042d7a77cdc2cbaee7110ced686cb5034748395493a392cc2f3f02d82
- vendor.mediatek.tv.mtkmtalservice@1.0.so: f4c42f68475e06caac581d883e1787744975ca645581569082123a4afa2df059
- vendor.mediatek.tv.mtkrm@1.0.so: 46953223b22ce8fa68d86806182698f4c04706411b0559ed84d8919c7123c14a
- vendor.mediatek.tv.mtktvapi@1.0.so: 6afa8c30c680897d073c62b60973b5b96dd17b8548c2d3edda1805c6354466fc
- vendor.mediatek.tv.mtktvapicustom@1.0.so: aec51cf537925715631c23ad3bd9f70c8bd2bd9ca1cd821e8dc9461684291140
- releasekey.x509.pem: 7cf58a67b1f7c2c6a021356a03e7c589a0f68789d4ae13bc125a4930ecfd9123

### 10.6. Итог и приоритет

Архив проверен и распакован. Это полезная добавка к system.zip, но он не содержит готового root, полного vendor-раздела или исполняемого сервиса обновления. Наиболее перспективная задача — найти реализацию HIDL-сервисов IMtkTvApi и IMtkDmCommon, а также их init/VINTF/SELinux-конфигурацию, чтобы определить UID/domain и ограничения Binder-вызовов. Пока root не получен; разделы устройства не изменялись.


## 11. Анализ дополнительного архива system 3.7z (10.12.2026)

Архив скачан из GitHub raw, протестирован 7-Zip и распакован. Проверка завершилась Everything is Ok.

- Размер архива: 30,823 байта.
- SHA-256 архива: 16b616b761ddc6c76b3362ce061f01189852c60a9924eac87e54b85589623071.
- Git blob SHA: 4b7932f277d0eb0f69e2adfbb3941e66b2f0ef06.
- В архиве ровно 2 файла, суммарно 106,920 байт.
- Оба файла — 32-bit ARM EABI5 ELF shared libraries, stripped.

### 11.1. Состав и SHA-256

- android.hardware.oemlock@1.0.so — 70,296 B — SHA-256 a462b59c24cd397710dac220c7b2ef933b6b5858274d33eb7f0a1ec95b10625c
- oemnetd_aidl_interface-cpp.so — 36,624 B — SHA-256 32e3e869648203eba099d614dec325d43d67d8da5fc23a5711da7e4ec5f30284

### 11.2. OEM unlock HIDL API — важная находка

В android.hardware.oemlock@1.0.so подтверждён стандартный Android HIDL IOemLock V1.0 интерфейс с методами:
- isOemUnlockAllowedByDevice()
- setOemUnlockAllowedByDevice(bool)
- isOemUnlockAllowedByCarrier()
- setOemUnlockAllowedByCarrier(bool, signature)
- getService() и registerAsService()

Также присутствуют BpHwOemLock client proxy и BnHwOemLock Binder transaction dispatch wrappers.

Критически важно: этот файл — библиотека интерфейса HIDL (client/server transport stubs), а не реализация OEM lock HAL. Он не содержит подтверждённой логики изменения состояния bootloader, проверки carrier signature или записи состояния в RPMB. Наличие метода setOemUnlockAllowedByDevice не означает, что он доступен приложению или что его вызов разрешит unlock.

Связь с ранее найденным MBOOT:
- MBOOT содержит fastboot-команды get_unlock_ability, unlock и unlock_critical.
- MBOOT содержит обработку device_state и команду set_device_state; help-строка указывает значения lock=1, unlock=0.
- AVB/RPMB и защита записи для locked state присутствуют в MBOOT.
- Теперь подтверждено, что в системном ПО также имеется стандартный OEM lock API, предназначенный для согласования разрешения OEM unlock с bootloader.

Это делает OEM unlock HAL конкретной целью дальнейшего анализа, но фактическое разрешение unlock на данном телевизоре ещё не установлено.

### 11.3. oemnetd AIDL interface

oemnetd_aidl_interface-cpp.so содержит интерфейс com.android.internal.net.IOemNetd и unsolicited event listener. В клиентской обвязке подтверждены методы:
- isAlive()
- registerOemUnsolicitedEventListener()

В этой библиотеке не обнаружены интерфейсные методы записи разделов, изменения OEM lock или запуска shell. Это Binder/AIDL interface library, а не реализация самого oemnetd.

### 11.4. Зависимости и границы доказанного

android.hardware.oemlock@1.0.so зависит от libhidlbase, libhidltransport, libhwbinder, liblog, libutils, libcutils, libc++ и libc. Отдельная реализация HAL, её init rc, VINTF manifest и SELinux hwservice_contexts в архив не входят.

Следующие необходимые артефакты:
- бинарник реализации android.hardware.oemlock@1.0-service (название условное, точное имя нужно найти в vendor image);
- соответствующий vendor/etc/init/*.rc;
- vendor/etc/vintf/manifest*.xml;
- vendor/etc/selinux/vendor_hwservice_contexts и vendor policy;
- данные реализации HAL, показывающие backend хранения состояния (RPMB/secure info/TEE).

### 11.5. Вывод

Архив system 3.7z содержит не root-инструменты, а две интерфейсные библиотеки. Самая ценная находка — OEM lock HIDL API, который логически связан с уже исследованным MBOOT Fastboot/AVB unlock path. Это подтверждает наличие программного интерфейса управления OEM unlock в образе ПО, но не подтверждает, что функция включена или доступна на конкретном устройстве. Никаких вызовов HAL, изменений состояния, разблокировки или записи в разделы не выполнялось. ROOT не получен.

## 12. Повторный разбор уже предоставленного Download.zip и vendor-аудита (10.12.2026)

Архив повторно извлечён из публичного репозитория без запроса повторной загрузки от пользователя.

- Download.zip: 1,494,243 байта.
- SHA-256: 46867e1990c2172aa86c1ca12a5e2c3986e22f0a5b5e336a23f8d102f4eaa3f9.
- Внутри есть два набора аудита: SW4H_TOTAL_SCAN и SW4H_MAXIMUM_AUDIT.
- В SW4H_MAXIMUM_AUDIT_20261208_233437.tar.gz найдены ранее не разобранные отчёты 121_VENDOR_FILE_LIST.txt (42,923 байта), 126_INIT_FILE_LIST.txt (3,722 байта) и 131_INIT_CONFIG.txt (6,036 байт). Это уже предоставленные данные; повторный запрос файлов не нужен.

### 12.1. Подтверждённая vendor-сторона

121_VENDOR_FILE_LIST.txt подтверждает наличие путей:
- /vendor/lib/vendor.mediatek.tv.mtktvfactory@1.0.so;
- /vendor/lib/vendor.mediatek.tv.mtktvfactory@1.0-imp.so;
- /vendor/lib/vendor.mediatek.tv.mtktvapi@1.0.so и -cwrapper.so;
- /vendor/lib/vendor.mediatek.tv.mtkdmservice@1.0_vendor.so;
- /vendor/lib/vendor.mediatek.tv.mtkmtalservice@1.0.so;
- /vendor/lib/vendor.mediatek.tv.mtkrm@1.0_vendor.so;
- /vendor/etc/init/vendor.mediatek.tv.mtktvfactory@1.0-service.rc;
- /vendor/etc/init/vendor.mediatek.tv.mtktvapi@1.0-service.rc;
- /vendor/etc/init/vendor.mediatek.tv.mtkdmservice@1.0-service.rc;
- /vendor/etc/init/factory_svc.rc;
- /vendor/etc/selinux/vendor_hwservice_contexts;
- /vendor/etc/selinux/vendor_sepolicy.cil;
- /vendor/etc/vintf/manifest.xml.

Задача поиска vendor HAL-исполнителей и конфигураций частично закрыта на уровне инвентаризации: теперь известны точные имена нескольких сервисов, их библиотек, init-файлов, SELinux policy/context-файлов и VINTF manifest. Содержимое самих ELF-служб, manifest и vendor policy ещё не извлечено и не реверсировано.

### 12.2. Новый высокоприоритетный кандидат: root factory services

Отчёт 106_PROCESSES.txt фиксирует работающие процессы:
- vendor.mediatek.tv.mtktvfactory@1.0-service — UID root;
- factory_svc — UID root;
- vendor.mediatek.tv.mtktvapi@1.0-service — UID system;
- vendor.mediatek.tv.mtkdmservice@1.0-service — UID system;
- vendor.mediatek.tv.mtkmtalservice@1.0-service — UID system;
- vendor.mediatek.tv.mtkrm@1.0-service — UID system.

131_INIT_CONFIG.txt содержит точное объявление:

    service factory_svc /factory/bin/factory_svc
        class core
        user root
        group system drmrpc root shell
        seclabel u:r:factory_service:s0

Это подтверждает наличие работающей root-службы Factory и её SELinux-домена factory_service. Также подтверждён root-процесс MediaTek TV Factory HIDL service. Это новая приоритетная поверхность для статического исследования интерфейсов, команд, Binder/HIDL методов и проверок полномочий. Сам факт работы процесса от root не доказывает уязвимость или возможность получить shell/root из приложения. Никаких команд этим службам не отправлялось.

### 12.3. Конфигурация MStar и OEM property

В /vendor/etc/init/init.fusion.rc найдена реакция:

    on property:ro.vendor.mtk.oem.lock=1
        setprop ro.oem.key1 ${ro.vendor.mtk.oem.key}

Это доказывает наличие vendor property hook для OEM key/config. Нельзя автоматически трактовать ro.vendor.mtk.oem.lock=1 как разрешение разблокировки Android bootloader: в доступном фрагменте это только передача OEM key в ro.oem.key1. Связь с Fastboot get_unlock_ability и RPMB ещё не установлена.

### 12.4. OEM LOCK HAL: уточнение по фактической инвентаризации

В инвентаризации /vendor и списке vendor init-файлов не найдено имя реализации android.hardware.oemlock@1.0-service или другого явно названного OEM LOCK service. Это согласуется с тем, что system 3.7z содержал только интерфейсную библиотеку android.hardware.oemlock@1.0.so, а не service implementation.

Ограничение доказательства: отчёт — это список доступных/обнаруженных файлов, а не полный дамп каждого раздела. Поэтому вывод: «OEM LOCK service не обнаружен в предоставленной vendor-инвентаризации», а не абсолютное доказательство отсутствия реализации во всех разделах.

### 12.5. OEM partition и доступ к ней

- /oem в аудите отвечает Permission denied.
- 122_OEM_FILE_LIST.txt в Maximum Audit пустой (0 байт).
- /sys/class/block/mmcblk0p31 присутствует в отчёте sysfs, но отчёт не содержит читаемых значений start / size для вычисления границ раздела.
- Следовательно, точные смещение/размер OEM из этого аудита пока не получены. Не угадывать offset и не вырезать раздел наугад.

### 12.6. Полный RAR набор и MBOOTBAK

- Все 37 RAR5 томов скачаны в исследовательское окружение; нестандартный part022.rar сопоставлен ожидаемому имени.
- Официальный RAR 7.23 проверил набор: All OK.
- Потоковая распаковка без сохранения полного BIN подтвердила полный размер полезной нагрузки: 2,583,703,552 байта.
- Ранее предполагаемое смещение MBOOTBAK (0xAA847000) выходит за конец этого update BIN. Поэтому MBOOTBAK нельзя вырезать из данного файла обновления по этому смещению; его наличие в отдельном разделе устройства подтверждено картой разделов, но образ backup bootloader в update payload не найден.

### 12.7. Обновлённый приоритет дальнейшей работы

1. Получить из firmware payload точные бинарники vendor.mediatek.tv.mtktvfactory@1.0-service, factory_svc и связанные mtktvfactory реализации; провести статический анализ экспортируемых HIDL/Binder интерфейсов и входных проверок.
2. Извлечь фактические factory_svc.rc, vendor.mediatek.tv.mtktvfactory@1.0-service.rc, vendor_hwservice_contexts, vendor_sepolicy.cil и manifest.xml из firmware payload, сопоставить UID/domain и разрешённые вызовы.
3. Исследовать OEM-раздел только после получения проверенных start / size из partition table/update metadata или доверенного источника.
4. Продолжить MBOOT unlock-handler reverse engineering; не считать ro.vendor.mtk.oem.lock доказательством bootloader unlock.
5. Не прошивать и не менять MBOOT, vbmeta, RPMB или OEM без подтверждённой резервной копии и плана восстановления.

Итог: получена новая и более конкретная зацепка — root Factory HIDL service и root factory_svc, а также точные vendor init/SELinux/VINTF пути. Это заметно сужает дальнейший поиск. ROOT по-прежнему не получен; разделы устройства не изменялись.


## 13. Разбор VENDORS.7z, etc2.zip и повторная проверка Factory/OEM (10.12.2026)

### 13.1. Новые архивы проверены

- `VENDORS.7z`: 15,725,804 байта; архив успешно распакован и проверен.
- `etc2.zip`: 676,013 байт; ZIP успешно прочитан.
- В `VENDORS.7z` находятся главным образом VNDK-29/VNDK-SP-29 и интерфейсные библиотеки HIDL/AIDL. В нём **не обнаружены** реальные Factory implementation-файлы `vendor.mediatek.tv.mtktvfactory@1.0-imp.so`, `libfactory_api.so`, бинарник `factory_svc`, vendor init rc и vendor SELinux policy.
- `etc2.zip` содержит стандартные system init fragments и CA/OTA certificates; vendor Factory implementation и vendor policy там также отсутствуют.
- Ранее полученные `product.7z`, `etc.7z`, `selinux.7z`, `bin.7z`, `system 2.7z`, `system 3.7z` повторно сверены по именам: полный SkyFactory APK и root Factory executable в этих архивах не обнаружены.

### 13.2. Подтверждённая Factory поверхность

Из `SW4H_MAXIMUM_AUDIT/REPORT_20261208_233437` и `SW4H_TOTAL_SCAN/REPORT_20261208_233759`:

- Процесс `vendor.mediatek.tv.mtktvfactory@1.0-service` работает с UID `root`.
- Процесс `factory_svc` работает с UID `root`.
- Также UID root имеет `MtkRmInitServer`; дочерний `[MtkRmServer]` виден в process list.
- `factory_svc.rc` задаёт:
  
      service factory_svc /factory/bin/factory_svc
          class core
          user root
          group system drmrpc root shell
          seclabel u:r:factory_service:s0

- Vendor inventory фиксирует implementation-библиотеки и связанные файлы:
  - `/vendor/lib/libfactory_api.so` — 24,212 байт;
  - `/vendor/lib/vendor.mediatek.tv.mtktvfactory@1.0-imp.so` — 221,592 байта;
  - `/vendor/lib/vendor.mediatek.tv.mtktvfactory@1.0.so` — 701,312 байт;
  - `/vendor/etc/init/vendor.mediatek.tv.mtktvfactory@1.0-service.rc`;
  - `/vendor/etc/selinux/vendor_sepolicy.cil`;
  - `/vendor/etc/selinux/vendor_hwservice_contexts`;
  - `/vendor/etc/vintf/manifest.xml`.
- В опубликованном `VENDORS.7z` перечисленные implementation-файлы не включены. Инвентаризация подтверждает их наличие на устройстве, но не предоставляет байты для реверс-инжиниринга.
- Раздел `factory_a` существует как `/dev/block/mmcblk0p35`; sysfs-отчёт не содержит читаемых значений `start` и `size`. Не вычислять offset наугад.

### 13.3. SkyFactory — новый важный системный компонент

Package Manager audit подтверждает:

- Пакет: `com.smartdevice.factory`.
- APK path: `/system/product/app/SkyFactory/SkyFactory.apk`.
- Version: `1.2.1`, versionCode `1020001`, targetSdk 29.
- UID: `1000`, shared UID `android.uid.system`.
- Активный компонент: `com.smartdevice.factory/.service.SkyFactoryService`; Activity Manager показывает работающий ServiceRecord.
- В package inventory также присутствуют `SkyFactory`, `FilesDialog`, `InstallAPPActivity`, `USBToRs232Receiver`, `CheckAndBurnPanelService`, `SkyHotelCommandService` и Factory broadcast actions.
- SkyFactory APK отсутствует в опубликованных `product.7z` и других уже исследованных архивах. Поэтому код Java/DEX, exported flags, permission guards, intent handlers и native calls пока не разобраны.

### 13.4. OEM Unlock — проверка прав приложения

- В platform SELinux CIL клиент `hal_oemlock_client` назначен `system_server`; для `untrusted_app*` явно запрещён `find` для `hal_oemlock_hwservice`.
- В доступном platform VINTF manifest не обнаружена регистрация OEM Lock service; в vendor file inventory также не найдено явно названного OEM Lock service implementation.
- `android.hardware.oemlock@1.0.so` из предыдущего архива остаётся только HIDL interface/client wrapper, не implementation.
- Package Manager показывает OEM unlock permissions как системные permission definitions, но в effective install permissions shared UID `android.uid.system` не найдено `MANAGE_USER_OEM_UNLOCK_STATE`, `MANAGE_CARRIER_OEM_UNLOCK_STATE` или `READ_OEM_UNLOCK_STATE`. Нельзя приписывать эти разрешения SkyFactory только из-за UID 1000.
- Следовательно, SkyFactory — ценный Factory/privileged app для анализа, но пока нет доказательства, что он способен менять bootloader unlock state.

### 13.5. Вывод и следующий приоритет

Самая перспективная ветка теперь конкретна: SkyFactory (UID 1000) ↔ Factory HAL (root) ↔ `factory_svc` (root) ↔ `libfactory_api.so` / `mtktvfactory@1.0-imp.so`. Следующий статический этап требует самих APK/ELF/SELinux bytes, а не очередного просмотра уже известных интерфейсных заглушек.

Нужные точные файлы, отсутствующие в опубликованных архивах:
1. `/system/product/app/SkyFactory/SkyFactory.apk`;
2. `/factory/bin/factory_svc`;
3. `/vendor/lib/libfactory_api.so`;
4. `/vendor/lib/vendor.mediatek.tv.mtktvfactory@1.0-imp.so`;
5. `/vendor/lib/vendor.mediatek.tv.mtktvfactory@1.0.so`;
6. `/vendor/etc/init/factory_svc.rc` и `vendor.mediatek.tv.mtktvfactory@1.0-service.rc`;
7. `/vendor/etc/selinux/vendor_sepolicy.cil`, `vendor_hwservice_contexts`, `vendor_file_contexts`;
8. `/vendor/etc/vintf/manifest.xml`.

Статус: обнаружена конкретная системная Factory-цепочка с root-процессами и системным Factory APK; уязвимость/путь повышения привилегий пока не доказаны. ROOT не получен, разделы устройства не изменялись.


## 14. Дополнительная корреляция Factory процессов и logcat (10.12.2026)

- В live Package Manager dump `com.smartdevice.factory` подтверждён как участник shared UID `android.uid.system/1000`; APK path — `/system/product/app/SkyFactory/SkyFactory.apk`, version 1.2.1, targetSdk 29.
- В ActivityManager зарегистрирован `com.smartdevice.factory/.service.SkyFactoryService`; ServiceRecord показывает запущенный сервис, но на момент снимка `binder=null`, `requested=false`, `hasBound=false`. Это не доказывает доступность Binder-интерфейса внешним приложениям.
- Logcat фиксирует вызовы из SkyFactory:
  - `SkyFactory.onCreate` запускает сервис и выполняет bind;
  - `FunctionManager$44.onSetValue` инициирует startActivity;
  - ActivityManager перезапускает `SkyFactoryService` после смерти процесса.
  Содержимое конкретной команды/параметров в этих строках не раскрыто.
- Effective install permissions shared UID `android.uid.system` не содержат `MANAGE_USER_OEM_UNLOCK_STATE`, `MANAGE_CARRIER_OEM_UNLOCK_STATE` или `READ_OEM_UNLOCK_STATE`. Строки с этими permission names в другом участке package dump — определения permission либо grant другого пакета; они не являются доказательством OEM unlock прав SkyFactory.
- `/vendor/bin/MtkRmInitServer` присутствует в vendor inventory, размер 20,448 байт; process dump подтверждает его запуск с UID root и дочерний `[MtkRmServer]`. Это отдельная приоритетная точка статического анализа наряду с Factory HAL.
- В logcat не найдено явных сообщений с именами `factory_svc`, `mtktvfactory`, `MtkRmInitServer`, `adb_enable` или OEM unlock. Отсутствие совпадений в данном logcat не означает отсутствия команд в бинарниках.

Приоритет статического анализа после получения байтов: (1) `SkyFactory.apk` DEX/manifest; (2) `/factory/bin/factory_svc`; (3) `mtktvfactory@1.0-imp.so` + `libfactory_api.so`; (4) `MtkRmInitServer` и `libMtkRmClient.so`; (5) vendor SELinux/VINTF/init. Ни один из этих implementation targets нельзя заменить анализом HIDL интерфейсной обвязки.
