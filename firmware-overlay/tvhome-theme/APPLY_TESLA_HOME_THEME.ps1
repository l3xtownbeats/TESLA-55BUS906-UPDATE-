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
$LauncherApk = Join-Path $PSScriptRoot "..\CleanYourTV\CleanYourTV.apk"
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
    if ($template.dock_row -ne $false -or [int]$template.columns -ne 6 -or $template.always_show_names -ne $true -or
        $template.reduced_motion -ne $true -or $template.animations -ne $true -or
        $template.advanced_effects -ne $false -or $template.ambient_glow -ne $false -or
        $template.wallpaper -ne $false -or $template.show_stats -ne $false -or
        $template.app_glow -ne $false -or $template.clock_glow -ne $false -or
        $template.clock_wallpaper -ne $false -or $template.dock_band -ne $false -or
        $template.fade_rows -ne $false -or $template.glass_style -ne "rim" -or
        $template.live_tv_package -ne "com.smartdevice.livetv") {
        throw "Theme does not match the requested six-column low-resource Tesla layout. No changes were made."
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
        if (-not (Test-Path -LiteralPath $LauncherApk)) {
            throw "$Package is not installed and CleanYourTV.apk is missing. Build the official launcher from https://github.com/Gathin23/cleanyourtv or include the verified upstream APK in this provisioning ZIP."
        }
        Write-Host "CleanYourTV is absent. Installing the official upstream build as a normal user app."
        Invoke-Adb -AdbArgs @("install", "-r", $LauncherApk) | Out-Host
        $packagePath = Invoke-Adb -AdbArgs @("shell", "pm path $Package")
        if (-not (($packagePath -join [Environment]::NewLine) -match "package:/data/app/")) {
            throw "CleanYourTV did not install as a normal /data/app package. No stock launcher was disabled."
        }
    }

    $packageDump = (Invoke-Adb -AdbArgs @("shell", "dumpsys package $Package")) -join [Environment]::NewLine
    if ($packageDump -notmatch [regex]::Escape("com.gathin.tvhome.theme") -or $packageDump -notmatch "ThemeProvider") {
        throw "The installed app does not expose the expected CleanYourTV ThemeProvider. No theme files were changed."
    }
    $version = [regex]::Match($packageDump, 'versionName=([^\s]+)')
    if ($version.Success -and $version.Groups[1].Value -ne "3.6") {
        Write-Warning "Detected launcher version $($version.Groups[1].Value), not source version 3.6. Provider exists; continue only after confirming compatibility."
    }

    # RAM Cleaner must remain a fully removable /data/app package. A persistent marker prevents
    # a later manual uninstall from being undone by running this provisioner again.
    $CleanerMarkerDir = "/sdcard/Android/data/com.gathin.tvhome/files"
    $CleanerMarker = "$CleanerMarkerDir/ram-cleaner-seeded"
    $cleanerPath = Invoke-Adb -AdbArgs @("shell", "pm path $CleanerPackage")
    $cleanerText = $cleanerPath -join [Environment]::NewLine
    $cleanerInstalledForUser = $false

    if ($cleanerText -match "package:/system/|package:/product/|package:/vendor/") {
        throw "RAM Cleaner is installed from system/product/vendor. This copy is not fully user-removable; remove it from the image before provisioning."
    } elseif ($cleanerText -match "package:/data/app/") {
        Write-Host "RAM Cleaner is already a normal user app; its APK and data will not be overwritten."
        Invoke-Adb -AdbArgs @("shell", "mkdir -p $CleanerMarkerDir && echo seeded > $CleanerMarker") | Out-Null
        $cleanerInstalledForUser = $true
    } elseif ($cleanerText -match "package:") {
        throw "RAM Cleaner is installed from an unexpected path: $cleanerText"
    } else {
        $seeded = (Invoke-Adb -AdbArgs @("shell", "if [ -f $CleanerMarker ]; then echo 1; else echo 0; fi") | Select-Object -First 1).Trim()
        if ($seeded -eq "1") {
            Write-Host "RAM Cleaner was provisioned before and is now absent; respecting the user's uninstall choice."
        } else {
            if (-not (Test-Path -LiteralPath $CleanerApk)) {
                throw "RAM Cleaner is absent on the TV and its APK is missing from this provisioning package."
            }
            Write-Host "First provisioning run: installing RAM Cleaner as a normal user app."
            Invoke-Adb -AdbArgs @("install", "-r", $CleanerApk) | Out-Host
            $cleanerPath = Invoke-Adb -AdbArgs @("shell", "pm path $CleanerPackage")
            $cleanerText = $cleanerPath -join [Environment]::NewLine
            if ($cleanerText -notmatch "package:/data/app/") {
                throw "RAM Cleaner did not install as a normal /data/app package: $cleanerText"
            }
            Invoke-Adb -AdbArgs @("shell", "mkdir -p $CleanerMarkerDir && echo seeded > $CleanerMarker") | Out-Null
            $cleanerInstalledForUser = $true
        }
    }

    if ($cleanerInstalledForUser) {
        Invoke-Adb -AdbArgs @("shell", "pm enable --user $user $CleanerPackage") | Out-Null
    } else {
        Write-Host "RAM Cleaner remains uninstalled by user choice; launcher favorite will be skipped."
    }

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
    $theme["reduced_motion"] = $true
    $theme["animations"] = $true
    $theme["advanced_effects"] = $false
    $theme["ambient_glow"] = $false
    $theme["wallpaper"] = $false
    $theme["show_stats"] = $false
    $theme["live_tv_package"] = "com.smartdevice.livetv"
    $theme["show_greeting"] = $true
    $theme["show_inputs_pill"] = $true
    $theme["show_network_pill"] = $true
    $theme["app_glow"] = $false
    $theme["clock_glow"] = $false
    $theme["clock_wallpaper"] = $false
    $theme["dock_band"] = $false
    $theme["fade_rows"] = $false
    $theme["glass_style"] = "rim"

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
            $verified.dock_row -ne $false -or $verified.always_show_names -ne $true -or
            $verified.reduced_motion -ne $true -or $verified.animations -ne $true -or
            $verified.advanced_effects -ne $false -or $verified.ambient_glow -ne $false -or
            $verified.wallpaper -ne $false -or $verified.show_stats -ne $false -or
            $verified.app_glow -ne $false -or $verified.clock_glow -ne $false -or
            $verified.clock_wallpaper -ne $false -or $verified.dock_band -ne $false -or
            $verified.fade_rows -ne $false -or $verified.glass_style -ne "rim" -or
            $verified.live_tv_package -ne "com.smartdevice.livetv") {
            throw "Theme write completed, but low-resource layout read-back validation failed."
        }
    } finally {
        Invoke-Adb -AdbArgs @("shell", "rm -f $RemoteConfig $RemoteRevision") | Out-Null
        Remove-Item -LiteralPath $localConfig, $localRevision -Force -ErrorAction SilentlyContinue
    }

    # Start and verify the actual HOME Activity before assigning it. The upstream installer
    # owns the full stock-launcher handover/Home guard; this theme provisioner never disables it.
    $start = Invoke-Adb -AdbArgs @("shell", "am start -W -n $Package/.MainActivity")
    $startText = $start -join [Environment]::NewLine
    if ($startText -notmatch "Status:\s*ok" -or $startText -match "(?im)^Error") {
        throw "CleanYourTV HOME Activity did not start successfully: $startText"
    }

    Invoke-Adb -AdbArgs @("shell", "cmd package set-home-activity --user $user $Package/.MainActivity") | Out-Null
    $home = Invoke-Adb -AdbArgs @("shell", "cmd package resolve-activity --brief --user $user -a android.intent.action.MAIN -c android.intent.category.HOME")
    if (($home -join [Environment]::NewLine) -notmatch [regex]::Escape("$Package/")) {
        throw "Theme is saved, but CleanYourTV did not become the resolved default HOME: $($home -join ' ')"
    }

    Write-Host "Theme written and read back successfully."
    Write-Host "Verified default HOME: $Package"
    Write-Host "Expected first tile: Очистка памяти (row 1, column 1)."
    Write-Host "Grid: six columns, visible app labels, one plain grid."
    Write-Host "CleanYourTV is the selected HOME. This theme provisioner does not disable the stock launcher; use the official upstream Home-guard installer for guarded handover and rollback."
    Write-Host "Low-resource theme: reduced motion, no wallpaper, no ambient glow, no live stats, no advanced effects."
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
