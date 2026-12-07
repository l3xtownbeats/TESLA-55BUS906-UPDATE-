param(
    [string]$Serial,
    [switch]$Reboot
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

    $template = Get-Content -LiteralPath $ConfigPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if (@($template.dock_apps).Count -lt 1 -or $template.dock_apps[0] -ne $CleanerPackage) {
        throw "RAM Cleaner is not first in dock_apps. No changes were made."
    }
    if ($template.dock_row -ne $false -or [int]$template.columns -ne 6 -or $template.always_show_names -ne $true) {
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

    $userText = (Invoke-Adb -AdbArgs @("shell", "am get-current-user")) -join ""
    if ($userText -notmatch '^\d+$') {
        throw "Could not determine current Android user: $userText"
    }
    $user = $userText.Trim()

    $packagePath = Invoke-Adb -AdbArgs @("shell", "pm path $Package")
    if (-not (($packagePath -join [Environment]::NewLine) -match "package:")) {
        throw "$Package is not installed. This script will not replace or install another launcher."
    }

    $packageDump = (Invoke-Adb -AdbArgs @("shell", "dumpsys package $Package")) -join [Environment]::NewLine
    if ($packageDump -notmatch [regex]::Escape("com.gathin.tvhome.theme") -or $packageDump -notmatch "ThemeProvider") {
        throw "The installed app does not expose the expected CleanYourTV ThemeProvider. No theme files were changed."
    }
    $version = [regex]::Match($packageDump, 'versionName=([^\s]+)')
    if ($version.Success -and $version.Groups[1].Value -ne "3.6") {
        Write-Warning "Detected launcher version $($version.Groups[1].Value), not source version 3.6. Provider exists; continue only after confirming compatibility."
    }

    # Do not overwrite an existing RAM Cleaner installation or its data.
    $cleanerPath = Invoke-Adb -AdbArgs @("shell", "pm path $CleanerPackage")
    if (-not (($cleanerPath -join [Environment]::NewLine) -match "package:")) {
        if (-not (Test-Path -LiteralPath $CleanerApk)) {
            throw "RAM Cleaner is absent on the TV and its APK is missing from this provisioning package."
        }
        Write-Host "RAM Cleaner is absent; installing the validated APK as a normal app."
        Invoke-Adb -AdbArgs @("install", "-r", $CleanerApk) | Out-Host
        $cleanerPath = Invoke-Adb -AdbArgs @("shell", "pm path $CleanerPackage")
        if (-not (($cleanerPath -join [Environment]::NewLine) -match "package:")) {
            throw "RAM Cleaner installation did not appear in Package Manager."
        }
    } else {
        Write-Host "RAM Cleaner is already installed; its APK and app data will not be overwritten."
    }
    Invoke-Adb -AdbArgs @("shell", "pm enable --user $user $CleanerPackage") | Out-Null

    # Read and merge the existing theme. Only the layout keys below are changed.
    $backupDir = Join-Path $PSScriptRoot "backup"
    New-Item -ItemType Directory -Force -Path $backupDir | Out-Null
    $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
    $theme = @{}
    try {
        $oldConfig = Invoke-Adb -AdbArgs @("shell", "content read --uri $Provider/config.json")
        $oldText = ($oldConfig -join [Environment]::NewLine).Trim()
        if ($oldText) {
            $oldObject = $oldText | ConvertFrom-Json
            if ($null -eq $oldObject -or $oldObject -is [string] -or $oldObject -is [array]) {
                throw "Existing config.json root is not a JSON object; refusing to overwrite it."
            }
            $oldObject.PSObject.Properties | ForEach-Object { $theme[$_.Name] = $_.Value }
            $backupPath = Join-Path $backupDir "config-before-$stamp.json"
            [System.IO.File]::WriteAllText($backupPath, $oldText, (New-Object System.Text.UTF8Encoding($false)))
            Write-Host "Previous external theme backed up: $backupPath"
        }
    } catch {
        $message = $_.Exception.Message
        if ($message -match '(?i)FileNotFoundException|No such file|not found') {
            Write-Host "No previous external config.json; starting from the supplied Tesla theme."
        } else {
            throw "Could not safely read the previous theme; refusing to replace it. $message"
        }
    }

    $oldDock = @()
    if ($theme.ContainsKey("dock_apps")) {
        $oldDock = @($theme["dock_apps"])
        if ($oldDock | Where-Object { $_ -isnot [string] }) {
            throw "Existing dock_apps is not a list of package names; refusing to discard it."
        }
    }
    $theme["dock_apps"] = @($CleanerPackage) + @($oldDock | Where-Object { $_ -ne $CleanerPackage })
    $theme["dock_row"] = $false
    $theme["fill_dock"] = $true
    $theme["columns"] = 6
    $theme["always_show_names"] = $true

    $json = $theme | ConvertTo-Json -Depth 50
    $localConfig = Join-Path $env:TEMP "tesla-s906-home-config-$stamp.json"
    [System.IO.File]::WriteAllText($localConfig, $json, (New-Object System.Text.UTF8Encoding($false)))
    $revision = "TESLA-S906-LITE-$stamp-$([guid]::NewGuid().ToString('N').Substring(0,8))"
    $localRevision = Join-Path $env:TEMP "tesla-s906-home-revision-$stamp.txt"
    [System.IO.File]::WriteAllText($localRevision, $revision, (New-Object System.Text.UTF8Encoding($false)))

    try {
        Invoke-Adb -AdbArgs @("push", $localConfig, $RemoteConfig) | Out-Null
        Invoke-Adb -AdbArgs @("shell", "content write --uri $Provider/config.json < $RemoteConfig") | Out-Null
        Invoke-Adb -AdbArgs @("push", $localRevision, $RemoteRevision) | Out-Null
        Invoke-Adb -AdbArgs @("shell", "content write --uri $Provider/theme_revision < $RemoteRevision") | Out-Null

        $readBack = Invoke-Adb -AdbArgs @("shell", "content read --uri $Provider/config.json")
        $verified = ($readBack -join [Environment]::NewLine) | ConvertFrom-Json
        if ($verified.dock_apps[0] -ne $CleanerPackage -or $verified.columns -ne 6 -or
            $verified.dock_row -ne $false -or $verified.always_show_names -ne $true) {
            throw "Theme write completed, but read-back validation failed."
        }
    } finally {
        Invoke-Adb -AdbArgs @("shell", "rm -f $RemoteConfig $RemoteRevision") | Out-Null
        Remove-Item -LiteralPath $localConfig, $localRevision -Force -ErrorAction SilentlyContinue
    }

    # Android 10 PackageManagerShellCommand supports setting the HOME role holder.
    Invoke-Adb -AdbArgs @("shell", "cmd package set-home-activity --user $user $Package") | Out-Null
    $home = Invoke-Adb -AdbArgs @("shell", "cmd package resolve-activity --brief --user $user -a android.intent.action.MAIN -c android.intent.category.HOME")
    if (($home -join [Environment]::NewLine) -notmatch [regex]::Escape($Package)) {
        throw "Theme is saved, but CleanYourTV did not become the resolved default HOME: $($home -join ' ')"
    }

    Write-Host "Theme written and read back successfully."
    Write-Host "Verified default HOME: $Package"
    Write-Host "Expected first tile: Очистка памяти (row 1, column 1)."
    Write-Host "Grid: six columns, visible app labels, one plain grid."
    Write-Host "No launcher APK was replaced; Google TV Launcher remains available as fallback."
    Write-Warning "The theme signature update can reset selected CleanYourTV preferences. The prior external config.json was backed up; private launcher preferences are not backed up by this script."
    Write-Warning "Changing dock_apps invalidates CleanYourTV's old manual tile order. RAM Cleaner is first; other apps follow launcher sorting."
    Write-Host "The launcher was not force-stopped, preserving its running remote-control helper services."
    if ($Reboot) {
        Write-Host "Rebooting so Home reads the updated configuration."
        Invoke-Adb -AdbArgs @("reboot") | Out-Null
    } else {
        Write-Host "Configuration is saved. Reboot the TV normally to load the new layout."
    }
} catch {
    Write-Error $_
    exit 1
}
