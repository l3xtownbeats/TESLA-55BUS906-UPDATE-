# TESLA 55S906BUS — аудит исходной прошивки

Дата: 2026-12-07  
Ветка проверки: `lite-firmware-audit`

## Архив и контейнер

- Multipart RAR5: 37 томов, 001–037.
- `7z t`: **Everything is Ok** — проверка архива и частей прошла.
- Извлечённый файл: `MstarUpgrade_no_tvcertificatetvconfig_20220601.bin`, 2,583,703,552 байта.
- SHA-256 BIN: `7d78ed17b02a2a422502877e245bd65ceb4b4de6fb65a40bc95e8676f1ee18dd`.
- MStar header: Device `SW4H`; Build Time `2022-06-01 02:17:43`; Build path `/home/SDF_DISK/PublisherBuild/9602_Q/CODE_1`.
- `unixtract` извлёк boot, recovery, MBOOT, DTBO, OP-TEE, firmware, `super`, `vbmeta`, `vbmeta_system`, `userdata` и другие разделы.
- Содержимое `userdata` полностью не исследовано: sparse decode вернул `Invalid magic`.

## Dynamic partitions

- `super.bin`: 2,150,629,376 байт; SHA-256 `81ac1e6040c46875407b67301d236792ccf7c492134497814d209c0461c18fa2`.
- `lpdump`: metadata version 10.0, 2 metadata slots.
- Logical `system`: 3,450,832 sectors; распакованный `system.img`: 1,766,825,984 байта.
- Logical `vendor`: 364,584 sectors; распакованный `vendor.img`: 186,667,008 байт.
- `lpunpack` завершился успешно; APK inventory получен для доступных system/vendor файловых систем.

## Цепочка проверки подписи и восстановления

Read-only проверка `BOOT_SECURITY_AUDIT.txt` подтвердила:
- В образе присутствуют отдельные `MBOOT` и `MBOOTBAK`; MBOOT содержит secure-boot функции и строки `SecureBootCmd`, `do_verify_sha256`, `do_rsa`, `GetSignature`, `validate_vbmeta_public_key`, чтение/запись rollback index и RSA/SHA verification.
- `vbmeta.bin` имеет AVB0 header и алгоритм `SHA256_RSA4096`; fingerprint встроенного публичного ключа SHA-1: `2597c218aae470a130f61162feaae70afd97f011`.
- `avbtool` смог проверить подпись структуры vbmeta встроенным ключом, но проверка descriptors завершилась ошибкой; это **не подтверждает OEM trust** и не предоставляет private signing key.
- MStar update script содержит операции чтения/создания/записи `tvcertificate` и `tvconfig`; TV configuration включает board/model, PQ/AQ, EDID, TCON, panel gamma, Dolby/DTS и другие заводские параметры.

Следствие: нельзя перепаковывать и публиковать изменённый system/vendor/super как готовый UPDATE без подтверждённого OEM signing path, private key/доверенного verifier и испытанного recovery. Никакого Secure Boot/AVB bypass не применять.

## Предварительный аудит занятого места в system

Повторный read-only CI run `47885858264` подтвердил:
- `system.img`: 1,766,825,984 bytes; filesystem определяется как Linux ext2/ext4-compatible; SHA-256 `79065fb71d028000c6b7c7317e130d683ab7d9975445448e5caa4ee370e8fae5`.
- `e2fsck -fn` завершился без ошибок: 2,885/2,912 inodes; 423,236/424,528 blocks занято; свободно 1,292 blocks = 5,292,032 bytes (~5.05 MiB, 0.30%).
- Крупнейшие каталоги по read-only `du`: `system/product` 671 MiB; `system/app` 447 MiB; `system/lib` 141 MiB; `system/framework` 127 MiB; `system/apex` 85 MiB; `system/fonts` 73 MiB; `system/priv-app` 73 MiB.

Таким образом, система почти полностью занимает доступные блоки своего read-only раздела. Большой вклад дают не только APK, но и framework, библиотеки, fonts, APEX и ресурсы. Удалять нужно только подтверждённые ненужные приложения и их собственные каталоги; не затрагивать shared libraries, codecs, Google Play dependencies и OEM TV stack.

Исторический полный package inventory run #21 содержит 104 обычных APK + 9 resource overlay APK; 112 уникальных Package ID с двумя вариантами `com.mediatek.wwtv.setupwizard`. Тот inventory подтверждает имена и paths, но не размеры файлов. Run #28 корректно смонтировал system и получил directory usage, но до APK scan остановился на `du`: команда завершилась с ненулевым кодом при обходе отдельных файловых записей, а `pipefail` прервал шаг. Ошибка `aapt` в run #28 не была достигнута. Run #30 добавляет fail-soft обработку `aapt`, а run #31 дополнительно перехватывает частичные ошибки `du` и запрашивает directory size до уровня каталогов приложений. Отдельные размеры и суммарная экономия будут зафиксированы после успешного run #31.

Матрица целевых удалений и protected keep-list: `firmware-overlay/APK_CLEANUP_MATRIX_RU.md`.

## Размеры MStar-разделов и поведение update-script

Read-only разбор `_script.bin` показал размеры целевых разделов eMMC и команды записи:
- `3rd_a`: `mmc create 0x7800000` — 120 MiB; в BIN присутствует payload 125,829,120 bytes.
- `3rd_rw`: `0x9600000` — 150 MiB; payload 157,286,400 bytes.
- `tvservice`: `0x8C00000` — 140 MiB; payload 146,800,640 bytes.
- `upgrade`: `0xC800000` — 200 MiB; payload 209,715,200 bytes.
- `linux_rootfs_a`: `0x5500000` — 85 MiB; payload 89,128,960 bytes.
- `swconfig`: `0x6400000` — 100 MiB; payload 104,857,600 bytes.
- `cache`: target allocation 100 MiB, but the extracted BIN chunk is only 73,804 bytes. Script performs `mmc erase.p cache` and does not issue `mmc write.p cache`; this does not represent a 100 MiB firmware payload.

Эти значения не означают, что разделы лишние. Их файловые системы/форматы и обращения из MBOOT/Android ещё проверяются отдельным read-only job `Inspect large opaque MStar partitions`. `tvservice`, `linux_rootfs_a`, `upgrade`, `swconfig`, `3rd_a` и `3rd_rw` нельзя вырезать только на основании размера: сначала нужен полный listing и анализ boot/update references.

## Измеренный размер APK и кандидаты на очистку

Последующий полный byte-level inventory (Actions run `47889764926`, artifact `16095222396`) зафиксировал 114 APK files: 111 в system и 3 vendor overlays; суммарно 1,188,038,113 bytes (1,133.00 MiB). После сверки с фактическим решением владельца группа очистки разделена точно: 29 целей статического аудита — 517,165,075 bytes (493.21 MiB); 4 цели после функциональных испытаний — 8,940,872 bytes (8.53 MiB); всего утверждено 33 APK — 526,105,947 bytes (501.73 MiB). Ещё 11 inventory-записей (111,503,855 bytes) не утверждены и остаются в системе. Это сумма исходных APK, не гарантированное уменьшение финального BIN/RAR.

Полная ведомость package/path/size: `APK_SIZE_TRIM_ESTIMATE_RU.md`. Политика удаления, hold-list и protected keep-list: `APK_CLEANUP_MATRIX_RU.md`. Физическое удаление и перепаковка ещё не выполнялись.

### Дополнительный UPDATE-блокер: очистка userdata

Read-only разбор `_script.bin` выявил команду `mmc erase.p userdata` без последующей записи исходного userdata. Полный заводской USB BIN по этой процедуре очищает пользовательский раздел. Для UPDATE поверх установленной системы требуется отдельный проверенный update-script без erase userdata; нельзя использовать полный BIN как data-preserving update.

## Заводской HOME и TV stack

Обнаружены:
- Google TV Launcher: `com.google.android.tvlauncher`, `system/product/priv-app/TVLauncher/TVLauncher.apk`;
- OEM Live TV: `com.smartdevice.livetv`;
- MediaTek TV Input: `com.mediatek.tvinput`;
- TV Input arbitrator: `com.mediatek.tvinputservice.arbitratorservice`.

В извлечённых заводских `system`/`vendor` разделах не обнаружены:
- CleanYourTV: `com.gathin.tvhome`;
- RAM Cleaner: `com.booster.ram.ramcleaner`.

Ранее полученный снимок телевизора показывал активный Home component `com.gathin.tvhome/.MainActivity`. Владелец дополнительно подтвердил текущее состояние: CleanYourTV уже установлен и используется как HOME, а Android TV Home уже отключён. Это состояние нельзя повторно «настраивать» или сбрасывать: не переустанавливать CleanYourTV, не переназначать HOME и не включать обратно Android TV Home. Factory system/vendor образ действительно не содержит CleanYourTV; это отдельное пользовательское приложение в `/data/app`. При будущей чистой установке его наличие должно решаться отдельным provisioning только по явному сценарию владельца, а текущая цель — сохранить уже работающий HOME без изменений.

## RAM Cleaner — только необязательная пользовательская установка

- Заводские `system`/`vendor` разделы не содержат `com.booster.ram.ramcleaner`.
- Исторический APK payload и старый отчёт его подписи больше не являются частью актуальной ветки. Их нельзя использовать при сборке или установке.
- В актуальном provisioning ZIP RAM Cleaner APK отсутствует; пакет не входит в firmware, system/product/vendor или ZIP.
- Профиль задаёт пустые `dock_apps`/`library_apps`, чтобы стереть встроенные избранные пины CleanYourTV upstream; динамическая Leanback discovery показывает все совместимые установленные приложения, а не только избранные.
- Provisioner выполняет только read-only `pm path` и `pm list packages --user` для проверки установленного набора приложений активного пользователя. Он не устанавливает, не обновляет, не включает, не восстанавливает и не удаляет RAM Cleaner.
- RAM Cleaner добавляется первым только если владелец уже установил его самостоятельно и в прежней теме уже существовали списки ярлыков; если пакета или прежнего списка нет, новая запись не создаётся.

## Главный экран по эталону

Эталон: `TESLA-55BUS906/Screenshot_2026-11-28_222216.png`.

Подготовлена конфигурация для совместимого CleanYourTV v3.6.0:
- Не закреплять приложения по умолчанию; сохранять только ярлыки реально установленных приложений пользователя;
- `dock_row=false`: общая сетка, без отдельной нижней полосы;
- `fill_dock=true`;
- `columns=6`;
- `always_show_names=true`.

Windows provisioner сохраняет доступный внешний `config.json`, объединяет существующие JSON keys, пишет тему и revision через ThemeProvider, проверяет конфигурацию чтением и назначает CleanYourTV default HOME. Он не заменяет APK лаунчера, не force-stop'ит его и отказывается продолжать, если CleanYourTV/ThemeProvider отсутствуют. На реальном телевизоре provisioner ещё не запускался.

## Оставшиеся блокеры

- Изменение theme signature может сбросить приватные настройки CleanYourTV: animations, advanced effects, wallpaper choice, dock opacity, clock format и связанные preferences. Резервируется внешний JSON, но не приватные SharedPreferences.
- Если предыдущий внешний профиль содержал app lists, они фильтруются по установленным пакетам и сохраняют порядок; RAM Cleaner добавляется первым только если он уже установлен. HOME и состояние Android TV Home остаются без изменений.
- `userdata` не извлечён для анализа CleanYourTV и текущих данных пользователя.
- Проверка AVB должна оцениваться с OEM trust key / цепочкой доверия, а не только по успешному разбору embedded vbmeta key. Требуется подтвердить secure boot, подпись OTA и update verifier.
- В update scripts найдены операции с `tvcertificate` и `tvconfig`; перепаковка без понимания этих операций опасна.

## Статус прошивки

**Исходные 37 томов проверены, MStar container и logical partitions извлечены. Это не готовая Lite-прошивка.** Изменённые system/vendor images не собраны, package не перепакован и не подписан. Не прошивать этот архив после модификаций до завершения AVB/update-verifier, проверки board/panel/region и штатного механизма восстановления.

---

# Дополнение: повторный полный аудит 2026-12-08 (Actions run #43)

Этот раздел дополняет первоначальный отчёт от 2026-12-07; ранние исторические сведения выше не заменяют более свежие измерения.

## Повторная проверка исходных томов

- Обнаружено ровно 37 уникальных томов RAR5, последовательность 001–037.
- part022.rar — корректный том №022; нормализатор CI отобразил его как MstarUpgrade_no_tvcertificatetvconfig_20220601.part022.rar.
- 7z t завершился Everything is Ok.
- Общий размер томов: 922 300 157 байт.
- Извлечённый BIN: 2 583 703 552 байта, SHA-256 совпал с эталоном 7d78ed17b02a2a422502877e245bd65ceb4b4de6fb65a40bc95e8676f1ee18dd.

## Повторные фактические размеры logical partitions

- super.bin: 2 150 629 376 байт; SHA-256 81ac1e6040c46875407b67301d236792ccf7c492134497814d209c0461c18fa2.
- system.img: 1 766 825 984 байта; SHA-256 79065fb71d028000c6b7c7317e130d683ab7d9975445448e5caa4ee370e8fae5.
- vendor.img: 186 667 008 байт.
- lpdump: metadata version 10.0, два metadata slots, logical system и vendor отмечены readonly.
- system и vendor прошли read-only filesystem checks.

## Дополнительный security finding

В vbmeta.bin найден AVB алгоритм SHA256_RSA4096, rollback index 0 и chain descriptors для recovery, vbmeta_system, oem. Проверка встроенной структуры vbmeta с embedded public key прошла, но полная avbtool verify_image завершилась ошибкой: не указан ожидаемый chain partition recovery. vbmeta_system.bin (4096 байт) не распознан как валидный AVB image. Это не подтверждает OEM acceptance модифицированного образа.

В MStar update script явно присутствуют mmc rmgpt, создание разделов и mmc erase.p userdata. Он не является безопасным сценарием обновления поверх пользовательской системы.

## Прямые конфигурационные ссылки на три staging-кандидата

Повторный package reference scan обнаружил:
- com.netflix.ninja → system/system/etc/sysconfig/netflix.xml;
- com.amazon.amazonvideo.livingroom → vendor/etc/hot-key-info.ini;
- com.google.android.youtube.tv → vendor/etc/hot-key-info.ini.

Следствие: три пакета не должны удаляться даже из одноразовой staging-копии, пока эти OEM-конфигурационные ссылки не разобраны и не доказана безопасная обработка hotkey/Netflix config. Удаление их из production firmware не разрешено независимо от этого staging review.

## Важное уточнение по TV configuration

Установочный сценарий читает текущие разделы tvcertificate и tvconfig с телевизора в RAM, затем меняет GPT и восстанавливает их на созданные разделы. Это объясняет, почему эти данные не присутствуют как самостоятельные полные payload images в исходном BIN. Содержимое factory_a и других manufacturing/calibration partitions нельзя публиковать или заменять данными другого аппарата.

## MEMC/FRC — расширенные статические признаки

Извлечённый MStar container содержит отдельный payload frc.bin размером 577 552 байта. tvservice.bin содержит общие FRC/PQ symbols и текстовые FRC table descriptions для 120/240-Hz output paths. В строковом/символьном исследовании libutopia.so также есть MEMC-specific names и диагностические строки: MDrv_FRC_IsByPass_MEMC, MDrv_FRC_ByPass_Enable, MDrv_PQ_GetDelayTimeByMemc, MEMC frame-buffer metadata, MEMC_FIRSTFRAMEOUT, MemcPerFrame.

В собственных APK TESLA обнаружены MJC UI и native settings APIs, включая g_video__vid_mjc_*, MediaTek MEMC levels Off/Low/Mid/High и Oceanus PictureManager MJC APIs. В MediaTek Factory HIDL есть read-only candidate methods get_frc_device_info и get_frc_connect_status.

Но это всё ещё не доказывает активный hardware motion interpolation на конкретной плате 9K53G/55G7A. Общие library strings могут относиться к другим SoC/project configurations; FRC timing/output tables не равны ME/MC motion interpolation; наличие ExtFrc HIDL type не доказывает физический внешний FRC chip. Runtime getters с самого ТВ пока не выполнены, а M7332 public R2 HAL в открытой родственной BSP содержит no-op Chip not support implementations. Не переносить M7621/M7642 register/mailbox code.

Текущий MEMC статус: MJC UI/API и MEMC-aware software paths обнаружены; реальный аппаратный MEMC backend и его доступность на этой ревизии не подтверждены. Factory Menu MEMC LD run led, PQ/NVRAM, sysfs и registers не менять.

## После run #43: политика разработки

- Все APK и связанные OAT/VDEX, overlays и permission XML сохраняются в production image.
- Три staging кандидата блокируются обнаруженными прямыми ссылками.
- Изменения пакетов возможны только через явную обратимую post-boot ADB policy после проверки точного устройства и API/fingerprint; не встраивать boot-time uninstall/disable hooks.
- Текущий CleanYourTV HOME и отключённое состояние Android TV Home остаются без изменений; RAM Cleaner остаётся необязательным приложением владельца.

## Следующая итерация

Actions run #44 расширяет read-only разбор opaque partitions: повторяет извлечение ext filesystem от root (только чтение), отдельно инвентаризирует frc.bin, а factory_a.bin исследует только по файловой метаинформации без публикации содержимого. Результат этого нового job пока не следует считать завершённым до статуса success.

## Итоговый release gate

NO-GO / NOT FLASHABLE. Исходный BIN проверен; подписанный изменённый BIN и data-preserving USB UPDATE не созданы. Не использовать штатный MStar script и не прошивать неподписанные/непроверенные system, super, vbmeta, boot/recovery, MBOOT или factory payload. Выпуск возможен только после подтверждения OEM signing/update verifier, безопасного установщика без GPT/userdata erase, резервного копирования/восстановления и функциональных тестов на запасной плате той же ревизии.

---

# Дополнение: повторный полный аудит №44 — 2026-12-08

**GitHub Actions:** TESLA S906 firmware audit, run #44, result SUCCESS. Все шаги от проверки томов до инвентаризации, dependency scan, board/panel/certificate audit и публикации отчёта прошли успешно. Артефакт: TESLA-S906-firmware-audit, report-only ZIP; сам исходный BIN в артефакт не включён.

## 1. Контроль исходника и разделов

- 37 RAR5 томов, последовательность 001–037, 7z test = Everything is Ok.
- part022.rar нормализован как том №022; пропуска нет.
- BIN: 2 583 703 552 байта; SHA-256 `7d78ed17b02a2a422502877e245bd65ceb4b4de6fb65a40bc95e8676f1ee18dd`.
- super.bin: 2 150 629 376 байт; SHA-256 `81ac1e6040c46875407b67301d236792ccf7c492134497814d209c0461c18fa2`.
- system.img: 1 766 825 984 байта; SHA-256 `79065fb71d028000c6b7c7317e130d683ab7d9975445448e5caa4ee370e8fae5`.
- vendor.img: 186 667 008 байт; SHA-256 `25ff3e6d352a88d20b78d117b915a1a510d7dabfd8de320b5c61bea2805cdc68`.
- e2fsck read-only checks прошли все пять стадий для system и vendor; системный ext4 не показал ошибок.
- system image почти полностью занят: 2885/2912 файлов, 423236/424528 блоков; свободно ориентировочно 1292 блока по 4 KiB (около 5 MiB). Vendor: 868/896 файлов, 44695/44832 блоков.

## 2. FRC firmware: новый доказательный материал

- Отдельный payload `frc.bin`: 577 552 байта; SHA-256 `8d0d8b6fdd33f3c9df87e7d53ddfadb17d349189f7b1d3b2252dbdad7d4f543d`.
- Внутри найдены строки `_MApi_MBX_Panel3DType_Parser`, `MDrv_SysInfo_GetFrcRate`, сообщения `[FRC-R2] Init/Fail/Success`, `MApi_MBX_SendMsg`, `PanelMaxVfreq` и panel 3D enums.
- FRC payload содержит режимные маркеры `PANEL_3D_TYPE_ACTIVE_120HZ_LR`, `PANEL_3D_TYPE_ACTIVE_240HZ_LLRR`, `PANEL_3D_TYPE_PASSIVE_60HZ`, `PANEL_3D_TYPE_OFF` и `PANEL_3D_TYPE_NOT_SUPPORT`.
- `tvservice.bin`: 146 800 640 байт; SHA-256 `d07ad6fb9bf0bced0fd1d71bd370fb187e4b0b1b309f1d0e7fa94ff3f8b12ce8`. Статические строки показывают FRC/PQ/HDMI/HAL symbols, включая `MDrv_FRC_IsByPass_MEMC`, `MDrv_FRC_ByPass_Enable`, `MDrv_PQ_GetDelayTimeByMemc`, `MDrv_FRC_IPM_Init`, `MDrv_FRC_OPM_Init`, `MDrv_FRC_SetMemoryAddress`, FRCM framebuffer and timing symbols.

**Интерпретация без завышения выводов:** FRC-R2 payload явно участвует в панели/3D/FRC messaging и поддерживает таблицы panel timing/3D. Это не доказательство motion estimation/motion compensation (MEMC). Наличие общих функций с MEMC в `tvservice`/`libutopia` не доказывает, что ME/MC hardware path активен на M7332/9K53G/55G7A. Runtime FRC getters на реальном ТВ не вызывались; регистры и Factory Menu не менялись.

## 3. swconfig и сохранение заводских конфигураций

- `swconfig.bin`: 104 857 600 байт; SHA-256 `c8be8123ed4d16b97520f7c9dd970cbab80f18b21d237fa8a49a8f0c6f96983b`.
- ext4 metadata показывает `Filesystem state: clean`; root содержит `skydata/Config` и `swconfig_version.ini`.
- В конфигурационной базе присутствуют три разных профиля: `C55G3AXX9K53T00D10`, `C55U20XX9K53T00D10`, `S75U20XX9K56T00D00`. Одного совпадения подстроки 9K53 недостаточно, чтобы выбрать профиль для TESLA 55S906BUS.
- Все три профиля показывают `NetflixSupport = Yes`; это общий профильный capability flag, а не доказательство установленного Netflix APK на конкретном ТВ. Не менять эту настройку и не вырезать Netflix Launch/Observer/другие OEM bridge-компоненты на основании одного факта, что пользователь удалил приложение.
- `swconfig_version.ini` перечисляет критические внешние файлы/разделы: `/vendor/tvcertificate/hashkey.sign`; `/vendor/tvconfig/config/board.ini`; AQ/audio profiles; Dolby DAP/DTS tuning; EDID 3D и 4K/HDR наборы; IR configuration; overscan; TCON20/RT6919; panel gamma; PQ Main/Main_Text/Main_Color/Main_TMO and version INIs.
- В `vendor.img` соответствующие `tvconfig` и `tvcertificate` представлены как mount points, без самодостаточного содержимого этих разделов в самом vendor image. Это согласуется со штатным installer, который читает реальные tvconfig/tvcertificate с текущего телевизора перед пересозданием GPT.

**Следствие:** `tvconfig`, `tvcertificate`, `hashkey.sign`, AQ/PQ/EDID/IR/TCON/gamma/audio assets и panel calibration — аппаратно-специфические инварианты. Не удалять, не подменять файлами из соседнего профиля и не генерировать заново. Точный swconfig profile, соответствующий PID `Q1S55G7AXX9K53G020_V0104`, board `9K53G_55G7A_V001_20200921` и panel `7694-55G7A0-TB01_V003_20200813`, пока не доказан.

## 4. Ограничение извлечения tvservice

`tvservice.bin` опознаётся как ext4 (146 800 640 байт), но `debugfs rdump /` в run #44 вернул `EXT2 directory corrupted while dumping`. Это **ошибка чтения/извлечения debugfs**, не доказанная порча раздела: read-only e2fsck для tvservice в run #44 ещё не выполнялся. Следующий аудит добавил `e2fsck -fn`, root inode `stat` и чтение каталогов по одному уровню без записи и без ремонта. До получения этого результата не делать вывод о целостности tvservice filesystem.

`factory_a.bin` имеет размер 5 242 880 байт и SHA-256 `c036cbb7553a909f8b8877d4461924307f27ecb66cff928eeeafd569c3887e29`; payload намеренно не извлекался и не печатался, поскольку это может содержать manufacturing/calibration данные.

## 5. APK inventory and package references

- Повторно подтверждено: 114 APK файлов, 113 уникальных Package ID; анализ dependency кандидатов охватил 48 Package IDs.
- Прямые конфигурационные ссылки включают `com.netflix.ninja` в `system/system/etc/sysconfig/netflix.xml`, `com.amazon.amazonvideo.livingroom` и `com.google.android.youtube.tv` в `vendor/etc/hot-key-info.ini`. Также в whitelist/permission/sysconfig файлах есть другие ожидаемые ссылки, включая Katniss, TTS, TalkBack, Dynamic System Updates и backup providers.
- Отсутствие прямого текстового reference не доказывает отсутствие JNI/reflection/Binder/RPC/dynamic-intent зависимости; удаление APK из production image не одобрено.
- Katniss (`com.google.android.katniss`) — крупный компонент: 91 permissions, 51 services, 37 receivers, 9 providers. В текущей политике он защищён для сохранения внутреннего поиска/voice search; TTS, TalkBack и `com.android.dynsystem` также защищены.
- `com.smartdevice.duplebluetooth` соответствует OEM Bluetooth Audio app в `system/app/BluetoothAudio`; он не входит в текущую ADB disable policy и не трогается. Bluetooth platform stack/services остаются защищёнными.

## 6. Последующие CI улучшения

- Политика ADB требует API 29, TESLA brand, model identity и точный factory fingerprint; default — dry-run; `pm enable`/restore автоматически не вызывается.
- В текущей политике четыре поэтапных обратимых отключения только после условий: PAI после первичной настройки; PartnerSetup и OneTimeInitializer после завершения настройки; SpeedChannels только после полного Live TV/tuner/EPG теста. Katniss, TTS, TalkBack, Dynamic System Updates защищены; backup transports должны уже быть включены и не включаются автоматически.
- Read-only ADB diagnostics фиксирует `InstalledForUser`, `RemovedForUser`, `DisabledForUser` и отдельный `removed-packages.csv`, чтобы не восстанавливать уже удалённые пользователем приложения.
- Staging dependency gate использует три состояния: BLOCKED, CLEAN или hard ERROR. Прямые package references приводят к отчёту BLOCKED без копирования и writable mount system.img; malformed/missing/inconsistent report hard-fails. Любой lab staging output обозначается NOT FLASHABLE.
- YAML workflow validation оптимизирована sparse checkout только `.github/workflows/`; run #76 завершился SUCCESS.

## 7. Итоговый release gate — без изменений

**NO-GO / NOT FLASHABLE.** Run #44 подтвердил структуру исходного BIN и уточнил состав opaque/FRC/config данных, но не решил OEM signing и safe update path. Не создан модифицированный BIN, `super.img`, USB UPDATE или подписанный образ. Штатный MStar script не использовать: он удаляет/recreates GPT и делает `mmc erase.p userdata`. До выпуска требуются подтверждённый OEM signing/update verifier, data-preserving updater без userdata erase, резервирование/restore tvconfig+tvcertificate, запасная плата той же ревизии для функционального и power-loss теста.
