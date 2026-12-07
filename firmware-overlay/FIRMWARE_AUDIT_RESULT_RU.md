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

## Заводской HOME и TV stack

Обнаружены:
- Google TV Launcher: `com.google.android.tvlauncher`, `system/product/priv-app/TVLauncher/TVLauncher.apk`;
- OEM Live TV: `com.smartdevice.livetv`;
- MediaTek TV Input: `com.mediatek.tvinput`;
- TV Input arbitrator: `com.mediatek.tvinputservice.arbitratorservice`.

В извлечённых заводских `system`/`vendor` разделах не обнаружены:
- CleanYourTV: `com.gathin.tvhome`;
- RAM Cleaner: `com.booster.ram.ramcleaner`.

Снимок реального телевизора ранее показывал активный Home component `com.gathin.tvhome/.MainActivity`. Это доказывает, что CleanYourTV был установлен отдельно от проверенного factory system/vendor образа. Цель Lite MAX: собрать официальный CleanYourTV из upstream, установить его как обычное приложение в `/data/app` и назначить основным HOME; после заставки Android TV должен открываться CleanYourTV. `com.google.android.tvlauncher` можно отключать только после успешного Home handover и холодных загрузок, сохраняя recovery/restore path. Чистая установка сама по себе CleanYourTV не содержит, поэтому нужен provisioning этап.

## RAM Cleaner

Отдельная проверка GitHub Actions завершилась успешно:
- package: `com.booster.ram.ramcleaner`, label «Очистка памяти»;
- размер: 45,814 байт;
- SHA-256: `d128a09aad56b30e96dc86e508ea4e7212ba79320777149aa720b92ea4cbe275`;
- minSdk 16, targetSdk 30; Leanback launchable activity присутствует;
- ZIP integrity и APK signature verification пройдены.
- APK хранится в overlay как обычное приложение, не `system/priv-app`. Привилегированные разрешения не добавляются.

Сертификат APK — generic AOSP testkey. Подпись текущей копии RAM Cleaner на телевизоре не снята, поэтому обновление существующей установки поверх неё запрещено до сравнения сертификатов.

## Главный экран по эталону

Эталон: `TESLA-55BUS906/Screenshot_2026-11-28_222216.png`.

Подготовлена конфигурация для совместимого CleanYourTV v3.6.0:
- RAM Cleaner — первый элемент `dock_apps`;
- `dock_row=false`: общая сетка, без отдельной нижней полосы;
- `fill_dock=true`;
- `columns=6`;
- `always_show_names=true`.

Windows provisioner сохраняет доступный внешний `config.json`, объединяет существующие JSON keys, пишет тему и revision через ThemeProvider, проверяет конфигурацию чтением и назначает CleanYourTV default HOME. Он не заменяет APK лаунчера, не force-stop'ит его и отказывается продолжать, если CleanYourTV/ThemeProvider отсутствуют. На реальном телевизоре provisioner ещё не запускался.

## Оставшиеся блокеры

- Изменение theme signature может сбросить приватные настройки CleanYourTV: animations, advanced effects, wallpaper choice, dock opacity, clock format и связанные preferences. Резервируется внешний JSON, но не приватные SharedPreferences.
- Изменение `dock_apps` делает старый ручной `order.txt` несовместимым. Cleaner будет первым; ручной порядок остальных плиток не реконструируется.
- `userdata` не извлечён для анализа CleanYourTV и текущих данных пользователя.
- Проверка AVB должна оцениваться с OEM trust key / цепочкой доверия, а не только по успешному разбору embedded vbmeta key. Требуется подтвердить secure boot, подпись OTA и update verifier.
- В update scripts найдены операции с `tvcertificate` и `tvconfig`; перепаковка без понимания этих операций опасна.

## Статус прошивки

**Исходные 37 томов проверены, MStar container и logical partitions извлечены. Это не готовая Lite-прошивка.** Изменённые system/vendor images не собраны, package не перепакован и не подписан. Не прошивать этот архив после модификаций до завершения AVB/update-verifier, проверки board/panel/region и штатного механизма восстановления.
