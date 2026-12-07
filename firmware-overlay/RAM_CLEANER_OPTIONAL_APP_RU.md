# RAM Cleaner — необязательное приложение TESLA S906

RAM Cleaner не входит в прошивку, CleanYourTV APK или provisioning ZIP. Владелец устанавливает и удаляет его самостоятельно.

- Package ID: com.booster.ram.ramcleaner.
- В профиле по умолчанию нет `dock_apps`/`library_apps` и нет жёстко заданных ярлыков. Если прежние списки существуют, сохраняется порядок установленных приложений.
- Если владелец самостоятельно установил RAM Cleaner и Android видит его launcher activity, CleanYourTV помещает его первым.
- Если пакет отсутствует или удалён, CleanYourTV пропускает ярлык без пустой плитки.
- Скрипт темы не выполняет adb install, pm enable, не создаёт marker и не восстанавливает удалённую копию.
- Не включать APK в system/app, system/priv-app, product/app, vendor/app или любой OTA/provisioning payload.
