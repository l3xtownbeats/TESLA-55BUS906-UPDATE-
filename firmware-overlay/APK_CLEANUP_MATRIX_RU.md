> **Решение владельца:** очистка всех 33 перечисленных приложений разрешена. Это не отменяет fail-closed технические проверки. 29 пакетов допускаются только к статическому аудиту и staging-копии; четыре пакета остаются функционально заблокированными до испытаний на точном телевизоре.
>
> **Production firmware:** исходный BIN и production system.img не изменяются этим workflow. Staging-копия — LAB ONLY / НЕ ПРОШИВАТЬ.
>
# TESLA S906 Lite MAX — матрица APK очистки
Исходный BIN SHA-256: `7d78ed17b02a2a422502877e245bd65ceb4b4de6fb65a40bc95e8676f1ee18dd`.

## Техническое правило
Физическое удаление из staging-копии выполняется только при точном совпадении package/path/size/SHA-256, нулевых прямых ссылках в system+vendor и сохранении protected package set. Любая неопределённость блокирует удаление.

## Функционально заблокированы
- `com.android.providers.userdictionary`
- `com.smartdevice.dtv.icast`
- `com.mstar.android.tv.disclaimercustomization`
- `com.smartdevice.duplebluetooth`

## Обязательное сохранение
CleanYourTV включён как основной HOME; оригинальный Android TV Launcher остаётся отключённым. Сохраняются все функции boot, display, audio, remote, Wi-Fi/Bluetooth/Ethernet, HDMI/CEC, USB, Live TV/tuner, Play Store/Services, Settings search, recovery, AVB, OEM certificates и заводская калибровка. Исходный BIN, GPT, userdata, bootloader, recovery, vbmeta, MBOOT/MBOOTBAK, PQ/AQ, EDID, TCON и panel calibration не изменяются.

Полный перечень 29 статически проверяемых пакетов — `trim-safe-package-ids.txt`; полный список 33 owner-approved ID — `owner_approved_remove` в manifest. Наличие разрешения не гарантирует, что аудит завершится CLEAN.
