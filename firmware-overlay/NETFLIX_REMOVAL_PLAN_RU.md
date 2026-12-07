> **ИСТОРИЧЕСКИЙ ПЛАН / НЕ РАЗРЕШЕНИЕ НА УДАЛЕНИЕ.** Владелец сообщил, что Netflix уже удалён с работающего телевизора. Это не даёт разрешения физически удалять Netflix APK, Observer или Launch Service из заводского BIN. Физическое удаление APK в текущей ветке приостановлено; все три компонента остаются в исходном образе до отдельного решения, полного dependency audit, функциональных испытаний и прохождения OEM signing/update gates.

# TESLA S906 Lite — полное удаление Netflix

## Netflix-компоненты factory image

| Package ID | Раздел и путь | Требуемое действие |
|---|---|---|
| `com.netflix.ninja` | `system/app/Netflix/Netflix.apk` | Удалить Netflix client |
| `com.mstar.netflixobserver` | `system/product/app/MNetflixObserver/MNetflixObserver.apk` | Удалить Netflix Observer и его receivers/services |
| `com.mediatek.partner.netflix` | `system/product/app/NetflixLaunchService/NetflixLaunchService.apk` | Удалить Netflix Launch Service и его hooks |

## Обязательный аудит зависимостей

Workflow извлекает для каждого найденного APK SHA-256, badging, permissions, manifest activities/services/receivers/providers и package-specific strings. Отдельно проверяет `com.mediatek.hotkey.dispatcher`, который может обрабатывать горячие клавиши и другие функции пульта: сам dispatcher удалять нельзя без отдельного доказательства, что он полностью Netflix-only. Также ищутся упоминания Netflix package IDs в XML/RC/config files system, product и vendor.

Удалять из Lite нужно три Netflix-specific APK/пакета и только подтверждённые записи их запуска/рекомендаций/hotkey. Не оставлять Netflix-specific observer/launch service в образе.

## Что обязательно сохранить

- Widevine DRM libraries, DRM framework и OEM crypto services;
- HDCP keys, device certificates, secure storage, NVRAM и индивидуальные ключи устройства;
- MediaCodec/OMX и аппаратные декодеры;
- SurfaceFlinger, HWC/gralloc, Mali driver и MediaTek video pipeline;
- Google Play Services/WebView и сеть, пока не доказано, что они не нужны другим приложениям;
- MediaTek TV/input/audio/HDMI/CEC stack.

## Статус

Идентификаторы и физические пути трёх Netflix-пакетов подтверждены по APK inventory. Следующий шаг — дождаться отчёта manifest/reference audit и сверить все package hooks. Изменённые system/product images не собраны и не перепакованы; OTA/MStar signature/update verifier ещё не подтверждены. Не считать текущий branch или provisioning ZIP готовой прошивкой.
