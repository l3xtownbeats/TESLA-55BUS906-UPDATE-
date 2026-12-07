param(
    [string]$Serial
)

$ErrorActionPreference = "Stop"
$Package = "com.gathin.tvhome"
$CleanerPackage = "com.booster.ram.ramcleaner"
$Provider = "content://com.gathin.tvhome.theme"
$ConfigPath = Join-Path $PSScriptRoot "config.json"
$CleanerApk = Join-Path $PSScriptRoot "..\RAMCleaner\RAMCleaner.apk"
$RemoteConfig = "/data/local/tmp/tesla-s906-home-config.json"
$RemoteRevision = "/data/local/tmp/tesla-s906-home-theme-revision"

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
    if (-not (Test-Path -LiteralPath $ConfigPath)) {
        throw "config.json is missing beside this script."
    }

    $theme = Get-Content -LiteralPath $ConfigPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($theme.dock_apps.Count -lt 1 -or $theme.dock_apps[0] -ne $CleanerPackage) {
        throw "RAM Cleaner is not first in dock_apps. No changes were made."
    }
    if ($theme.dock_row -ne $false -or [int]$theme.columns -ne 6 -or $theme.always_show_names -ne $true) {
        throw "Theme does not match the requested six-column reference layout. No changes were made."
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

    # Do not overwrite an existing RAM Cleaner installation. Install the audited APK only if absent.
    $cleanerPath = Invoke-Adb -AdbArgs @("shell", "pm path $CleanerPackage")
    if (-not (($cleanerPath -join [Environment]::NewLine) -match "package:")) {
        if (-not (Test-Path -LiteralPath $CleanerApk)) {
            throw "RAM Cleaner is absent on the TV and its APK is missing from this provisioning package."
        }
        Write-Host "RAM Cleaner is not installed; installing the validated APK as a normal user app."
        Invoke-Adb -AdbArgs @("install", "-r", $CleanerApk) | Out-Host
        $cleanerPath = Invoke-Adb -AdbArgs @("shell", "pm path $CleanerPackage")
        if (-not (($cleanerPath -join [Environment]::NewLine) -match "package:")) {
            throw "RAM Cleaner installation did not appear in Package Manager."
        }
    } else {
        Write-Host "RAM Cleaner is already installed; its APK and app data will not be overwritten."
    }

    $packagePath = Invoke-Adb -AdbArgs @("shell", "pm path $Package")
    if (-not (($packagePath -join [Environment]::NewLine) -match "package:")) {
        throw "$Package is not installed. This script will not replace the launcher or install another APK."
    }

    $packageDump = (Invoke-Adb -AdbArgs @("shell", "dumpsys package $Package")) -join [Environment]::NewLine
    if ($packageDump -notmatch [regex]::Escape("com.gathin.tvhome.theme")) {
        throw "The installed app does not expose the expected CleanYourTV ThemeProvider. No theme files were changed."
    }
    $version = [regex]::Match($packageDump, 'versionName=([^\s]+)')
    if ($version.Success -and $version.Groups[1].Value -ne "3.6") {
        Write-Warning "Detected launcher version $($version.Groups[1].Value), not source version 3.6. Provider exists; visually verify the result."
    }

    $backupDir = Join-Path $PSScriptRoot "backup"
    New-Item -ItemType Directory -Force -Path $backupDir | Out-Null
    $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
    try {
        $oldConfig = Invoke-Adb -AdbArgs @("shell", "content read --uri $Provider/config.json")
        $oldText = ($oldConfig -join [Environment]::NewLine).Trim()
        if ($oldText) {
            $backupPath = Join-Path $backupDir "config-before-$stamp.json"
            [System.IO.File]::WriteAllText($backupPath, $oldText, (New-Object System.Text.UTF8Encoding($false)))
            Write-Host "Previous theme backed up: $backupPath"
        }
    } catch {
        Write-Host "No readable previous theme file; continuing without an external-config backup."
    }

    Invoke-Adb -AdbArgs @("push", $ConfigPath, $RemoteConfig) | Out-Null
    Invoke-Adb -AdbArgs @("shell", "content write --uri $Provider/config.json < $RemoteConfig") | Out-Null

    $revision = "TESLA-S906-LITE-$stamp-$([guid]::NewGuid().ToString('N').Substring(0,8))"
    $localRevision = Join-Path $env:TEMP "tesla-s906-home-theme-revision.txt"
    [System.IO.File]::WriteAllText($localRevision, $revision, (New-Object System.Text.UTF8Encoding($false)))
    Invoke-Adb -AdbArgs @("push", $localRevision, $RemoteRevision) | Out-Null
    Invoke-Adb -AdbArgs @("shell", "content write --uri $Provider/theme_revision < $RemoteRevision") | Out-Null

    $readBack = Invoke-Adb -AdbArgs @("shell", "content read --uri $Provider/config.json")
    $verified = ($readBack -join [Environment]::NewLine) | ConvertFrom-Json
    if ($verified.dock_apps[0] -ne $CleanerPackage -or $verified.columns -ne 6 -or $verified.dock_row -ne $false -or $verified.always_show_names -ne $true) {
        throw "Theme write completed, but read-back validation failed."
    }

    Invoke-Adb -AdbArgs @("shell", "am force-stop $Package") | Out-Null
    $start = Invoke-Adb -AdbArgs @("shell", "am start -n $Package/.MainActivity")
    Invoke-Adb -AdbArgs @("shell", "rm -f $RemoteConfig $RemoteRevision") | Out-Null
    Remove-Item -LiteralPath $localRevision -Force -ErrorAction SilentlyContinue

    if (($start -join [Environment]::NewLine) -match "(?i)Error:") {
        Write-Warning "Config is saved, but Home did not report a clean restart. Press Home or reboot the TV."
    } else {
        Write-Host "CleanYourTV restarted."
    }
    Write-Host "Theme written and read back successfully."
    Write-Host "Expected first tile: Очистка памяти (row 1, column 1)."
    Write-Host "Grid: six columns, visible app labels, one plain grid."
    Write-Host "No launcher APK was replaced; HOME default and Google TV were not changed."
    Write-Host "Visually confirm the top-left tile on the TV."
} catch {
    Write-Error $_
    exit 1
}
