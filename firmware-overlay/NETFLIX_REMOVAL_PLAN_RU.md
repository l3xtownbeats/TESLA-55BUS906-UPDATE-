> **РАЗРЕШЕНИЕ ВЛАДЕЛЬЦА ПОЛУЧЕНО.** Все три Netflix-specific APK входят в утверждённые 29 целей статического аудита общего manifest. Это разрешение допускает только read-only dependency scan и, при нуле прямых ссылок и точных SHA/path checks, staged removal в одноразовой копии system.img. Заводской BIN и production system.img не изменяются; это не разрешение на прошивку.

# TESLA S906 Lite — полное удаление Netflix

## Netflix-компоненты factory image

| Package ID | Раздел и путь | Требуемое действие |
|---|---|---|
| `com.netflix.ninja` | `system/app/Netflix/Netflix.apk` | Удалить Netflix client |
| `com.mstar.netflixobserver` | `system/product/app/MNetflixObserver/MNetflixObserver.apk` | Удалить Netflix Observer и его receivers/services |
| `com.mediatek.partner.netflix` | `system/product/app/NetflixLaunchService/NetflixLaunchService.apk` | Удалить Netflix Launch Service и его hooks |

## Обязательный аудит зависимостей

Workflow извлекает для каждого найденного APK SHA-256, badging, permissions, manifest activities/services/receivers/providers и package-specific strings. Отдельно проверяет `com.mediatek.hotkey.dispatcher`, который может обрабатывать горячие клавиши и другие функции пульта: сам dispatcher удалять нельзя без отдельного доказательства, что он полностью Netflix-only. Также ищутся упоминания Netflix package IDs в XML/RC/config files system, product и vendor.

Все три перечисленных Netflix-specific APK относятся к owner-approved static-audit scope. Их staged removal разрешён только после того, как read-only сканер не найдёт ни одной прямой ссылки в system/vendor и подтвердит package ID, физический путь, размер и SHA-256. Удалять можно только точные APK-каталоги и доказанные package-specific записи. Не удалять общий `com.mediatek.hotkey.dispatcher`, TVInput, HDMI/CEC или другие общие функции.

## Что обязательно сохранить

- Widevine DRM libraries, DRM framework и OEM crypto services;
- HDCP keys, device certificates, secure storage, NVRAM и индивидуальные ключи устройства;
- MediaCodec/OMX и аппаратные декодеры;
- SurfaceFlinger, HWC/gralloc, Mali driver и MediaTek video pipeline;
- Google Play Services/WebView и сеть, пока не доказано, что они не нужны другим приложениям;
- MediaTek TV/input/audio/HDMI/CEC stack.

## Статус

Идентификаторы и физические пути трёх Netflix-пакетов закреплены в manifest. Их суммарный размер исходных APK — 87,389,008 bytes (83.34 MiB). Сейчас они входят в 29-пакетный статический аудит; при любой найденной прямой ссылке удаление блокируется. Удаление выполняется только из одноразовой offline staging-копии, если scan CLEAN. OEM signing/update verifier, сохранение userdata и recovery остаются отдельными блокерами. Staging image и provisioning ZIP не являются прошивкой.
