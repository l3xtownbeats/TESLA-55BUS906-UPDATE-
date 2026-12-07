param(
    [string]$Serial
)

$ErrorActionPreference = "Stop"
$Settings = @(
    "window_animation_scale",
    "transition_animation_scale",
    "animator_duration_scale"
)

function Invoke-Adb {
    param([string[]]$AdbArgs)
    $output = & adb -s $script:SelectedSerial @AdbArgs 2>&1
    $code = $LASTEXITCODE
    if ($code -ne 0) {
        throw "ADB failed ($code): $($output -join [Environment]::NewLine)"
    }
    return $output
}

try {
    if (-not (Get-Command adb -ErrorAction SilentlyContinue)) {
        throw "adb is missing. Install Android SDK Platform-Tools and add adb to PATH."
    }

    $devices = @(& adb devices 2>&1 | Select-Object -Skip 1 | Where-Object { $_ -match '^\S+\s+device$' })
    if ($Serial) {
        if (-not ($devices | Where-Object { $_ -match ("^" + [regex]::Escape($Serial) + "\s+device$") })) {
            throw "ADB device '$Serial' is not connected and authorized."
        }
        $script:SelectedSerial = $Serial
    } else {
        if ($devices.Count -eq 0) {
            throw "No authorized TV found. Connect by USB or run adb connect TV_IP:5555, then retry."
        }
        if ($devices.Count -gt 1) {
            throw "Multiple ADB devices found. Rerun with -Serial DEVICE_ID."
        }
        $script:SelectedSerial = ($devices[0] -split '\s+')[0]
    }

    $api = (Invoke-Adb -AdbArgs @("shell", "getprop ro.build.version.sdk") | Select-Object -First 1).Trim()
    if ($api -ne "29") {
        throw "Expected Android 10 / API 29; detected API $api. No settings were changed."
    }

    foreach ($key in $Settings) {
        $old = (Invoke-Adb -AdbArgs @("shell", "settings get global $key") | Select-Object -First 1).Trim()
        Write-Host "$key before: $old"
        Invoke-Adb -AdbArgs @("shell", "settings put global $key 0.5") | Out-Null
        $new = (Invoke-Adb -AdbArgs @("shell", "settings get global $key") | Select-Object -First 1).Trim()
        if ($new -ne "0.5") {
            throw "Read-back failed for $key; expected 0.5, received '$new'."
        }
        Write-Host "$key after: $new"
    }

    Write-Host "All three animation scales are now 0.5x."
    Write-Host "Applied once only. Change them any time in Developer options; this script does not run at boot."
} catch {
    Write-Error $_
    exit 1
}
