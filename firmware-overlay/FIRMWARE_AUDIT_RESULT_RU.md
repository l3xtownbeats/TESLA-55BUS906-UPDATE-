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

Последующий полный byte-level inventory (Actions run `47889764926`, artifact `16095222396`) зафиксировал 114 APK files: 111 в system и 3 vendor overlays; суммарно 1,188,038,113 bytes (1,133.00 MiB). Из них 33 кандидата на физическое удаление после reverse-dependency audit занимают 571,856,650 bytes (545.36 MiB); ещё 11 кандидатов после функциональных испытаний — 65,753,152 bytes (62.71 MiB). Общая потенциальная сумма APK — 608.07 MiB исходных файлов, не гарантированное уменьшение финального BIN/RAR.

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
