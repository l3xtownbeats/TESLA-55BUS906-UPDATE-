# TESLA 55S906BUS — политика сохранения полной функциональности

## Цель сборки

Облегчённая прошивка должна сохранять штатные возможности TESLA TV 55S906BUS (плата 9K53G / 55G7A, Android 10 / MT9602). Очистка допускается только для подтверждённого рекламного, демонстрационного или дублирующего ПО. Экономия размера не является основанием для потери функции.

## Обязательные функциональные группы

| Функция | Что сохраняется |
|---|---|
| Эфирное / кабельное ТВ | Live TV, MediaTek TV Input, arbitrator, tuner, scan/channel database, EPG и региональные TV-конфигурации |
| HDMI / AV / CEC | HDMI input, AV input, CEC, ARC/eARC-пути и связанные HAL/services |
| Видео | 4K UHD 60 Hz, HDR, декодеры, MediaCodec/OMX, GPU/Mali/HWC, SurfaceFlinger |
| Изображение | FRC/MEMC, PQ/AQ, EDID, TCON, gamma, panel timing/calibration и заводские режимы изображения |
| Звук | Audio HAL/DSP, DTS/Dolby, обработка звука, Bluetooth audio и маршрутизация |
| Сеть | Wi-Fi, Ethernet, Bluetooth, сетевой монитор и OEM network services |
| Передача контента | Google Cast, OEM Cast/iCasting до идентификации, DLNA и остальные обнаруженные протоколы |
| Управление | штатный ИК/Bluetooth-пульт, hotkey dispatcher, управление с телефона, companion-device pairing |
| Голос и доступность | Google/Katniss voice search, TTS, TalkBack и Gboard |
| Локальное воспроизведение | OEM Local Media player и все системные кодеки; USB media path |
| Онлайн-сервисы | Netflix и его OEM launch/observer integration, Prime Video, YouTube, Play Store/GMS и Widevine/HDCP |
| Настройка | TV Settings, Setup Wizard, Wi-Fi/account provisioning, OEM MyApp, partner first-run setup |
| Восстановление | MBOOT/MBOOTBAK, vbmeta, recovery, MStar update path, сертификаты и заводские ключи |
| Идентичность панели | tvconfig/tvcertificate, board/model/panel configs, NVRAM, MAC/serial и factory data |

## Удержать в образе до аппаратных испытаний

Следующие пакеты не удалять в первом функционально-полном выпуске:

- Голос/доступность: `com.google.android.katniss`, `com.google.android.tts`, `com.google.android.marvin.talkback`.
- Cast/сопряжение/управление: `com.smartdevice.dtv.icast`, `com.google.android.apps.mediashell`, `com.google.android.tv.remote.service`, `com.android.companiondevicemanager`.
- OEM TV и воспроизведение: `com.smartdevice.livetv`, `com.tianci.localmedia`, `com.smartdevice.myapp`, `com.smartdevice.duplebluetooth`.
- DRM/стриминг: `com.netflix.ninja`, `com.mstar.netflixobserver`, `com.mediatek.partner.netflix`, Prime Video, YouTube / YouTube Music и Google video components.
- Setup/сертификация/служебные функции: `com.mstar.android.tv.disclaimercustomization`, `android.autoinstalls.config.SW`, Google Partner Setup, One Time Initializer, `com.google.android.sss.authbridge`.
- Ввод/резервное копирование: Gboard, User Dictionary Provider, Local Transport и Shared Storage Backup.
- Домашний экран/откат: штатный Google TV Launcher, оба customizer, Swaiot Home TV до завершения теста CleanYourTV cold boot и rollback.
- Звук/атмосфера/дополнительные режимы: Bluetooth Audio Utility, Google Backdrop/Ambient и остальные OEM-службы неизвестного назначения.

Это hold-list, а не утверждение, что каждый пакет обязательно нужен во всех режимах. Снимать hold можно только после проверки manifest/native references и соответствующего сценария на физическом телевизоре.

## Минимальный список на удаление в первом staging-проходе

Файл `trim-safe-package-ids.txt` содержит только очевидные рекламные/рекомендательные/демонстрационные пакеты:

- Facebook Watch — `com.facebook.katana`.
- Daily Play — `com.smartdevice.recommendation`.
- ARC Recommendation — `com.smartdevice.acr.recommendation`.
- Retail Display Demo — `fusion.android.tv.demo`.

Даже эти четыре пакета staged-remove только при отсутствии прямых package references в оставшейся системе. Если найдено обращение, сборка блокируется. Отсутствие текстовых ссылок само по себе не доказывает отсутствие динамической зависимости.

Oceanus Demo / Market (`com.sky.market`) пока сохраняется: до подтверждения замены OEM App Market удалять его нельзя.

## Ранее запрошенные дополнительные удаления

CastPlay/iCasting и Vendor Disclaimer остаются в прошивке до идентификации функции и тестов. Cast/iCasting может обслуживать передачу изображения; disclaimer может быть связан с региональной/сертификационной конфигурацией. Удалять их только по названию небезопасно.

Все 11 пакетов группы functional-tests остаются на месте до тестов доступности, remote, Cast, Bluetooth pairing, Gboard, setup и recovery. Они не входят в первый trim list.

## Dynamic System Updates

`com.android.dynsystem` сохраняется в системном образе. Для выполнения отдельного пользовательского распоряжения предусмотрен обратимый ADB disable/enable. Это не удаляет APK, не уменьшает образ и не заменяет штатный MStar UPDATE.

## Release gate

Никакой изменённый system image не объявляется готовым UPDATE до:

1. byte-exact инвентаризации и хэшей;
2. статического reverse-dependency / native-string review;
3. проверки ext4 и Android super metadata;
4. подтверждения OEM signing/update-verifier compatibility;
5. доказанного пути без стирания userdata;
6. физического теста Live TV, тюнера, HDMI/CEC/ARC, 4K60/HDR, MEMC/FRC, аудио/DTS, Bluetooth, Wi-Fi, Cast/DLNA, USB playback, Google voice/search, Play Store, Netflix/DRM, phone remote, setup, cold boot и recovery.

**Результат:** приоритет — полная функциональность и стабильность. Никаких безусловных удалений функциональных компонентов ради цифры экономии.
