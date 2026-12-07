# TESLA S906 — требование MEMC/MJC по умолчанию

## Пользовательское требование

Желаемый результат: включённая по умолчанию настоящая аппаратная MEMC/MJC обработка движения через штатный TV video/PQ pipeline, а не программный overlay или Android screen filter.

## Текущее подтверждённое состояние

- Официальная спецификация TESLA 55S906BUS указывает нативную частоту панели 60 Hz. MEMC среди заявленных функций изображения не перечислена: https://tesla.info/wp-content/uploads/2021/04/Tesla-TV-55S906BUS-specifications-ENG-1.pdf
- В официальном перечне MT9602 указаны 4K video decode и AI-PQ, но отдельная функция MEMC не специфицирована: https://www.mediatek.com/products/pentonic/mt9602
- Родственная, но не идентичная плата Skyworth 9K54B-55G7A / MT9602_G7A указывает MEMC: No. Это отрицательный аналог, не прямое доказательство для Tesla 9K53G/55G7A: https://www.scribd.com/document/782358819/Manual-Service-9K54B-2
- В установленных Tesla APK dumps найдены MJC UI-классы, уровни Off/Low/Mid/High, Oceanus PictureManager MJC methods и MediaTek Factory FRC query symbols. Runtime results/capability values ещё не подтверждены на физическом телевизоре.
- Значение tv_picture_advance_video_mjc_effect=0 в сохранённом отчёте — это только значение Android setting, а не доказательство аппаратной поддержки.

## Правило включения

Установщик прошивки не должен безусловно записывать MJC settings или Factory Menu. Разрешить включение только после read-only проверки на точной TESLA 9K53G/55G7A:

1. Проверить реальные capability getters: hasMemc, isSupportMJC, getIsFrcEnable, getFrcflag, getFrcflag_native и доступную FRC device info/status.
2. Установить фактическую MJC API сигнатуру и поддерживаемые значения из установленного firmware, без угадывания enum integers.
3. Подтвердить, что backend является motion-estimation / motion-compensation интерполяцией, а не только cadence/FRC timing, film mode, LED/local dimming или scaler.
4. Только если устройство сообщает поддержку и setter path документирован, активировать штатный MJC effect через TV Settings/Oceanus/PQ; подтвердить read-back и появление промежуточных кадров в контролируемом видео-тесте.
5. Если capability false/unknown, оставить аппаратные настройки без изменений и зафиксировать MEMC как unavailable/unverified. Не показывать ложное «MEMC Вкл.».

## Запреты

- Не переключать Factory Menu item MEMC LD run led: по текущему аудиту это не подтверждено как frame-interpolation control.
- Не угадывать settings put, setprop vendor.mtk.mjc, sysfs, NVRAM, PQ COM/UART или Factory HIDL setter/transaction IDs.
- Не вызывать MDrv_FRC_ByPass_Enable и другие неизвестные Utopia FRC setters.
- Не переносить MEMC/R2 HAL с другой MStar SoC.
- Не запускать software optical flow постоянно на Cortex-A53/Mali-G52.
- Не менять panel timing, T-CON, refresh rate, PQ/AQ, EDID или calibration ради попытки включить MEMC.

## Ожидаемый результат

При подтверждённой аппаратной поддержке — MJC включён по штатному vendor пути, с безопасным начальным уровнем из реально объявленного enum; режим можно отключить пользователем. Если поддержка не подтверждается, прошивка сохраняет исходные настройки без необратимых записей. Встроенный YouTube, Android playback и HDMI Xbox проверяются раздельно.
