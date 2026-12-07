param(
    [string]$Serial,
    [switch]$Reboot
)

$ErrorActionPreference = "Stop"
$Package = "com.gathin.tvhome"
$CleanerPackage = "com.booster.ram.ramcleaner"
$Provider = "content://com.gathin.tvhome.theme"
$ConfigPath = Join-Path $PSScriptRoot "config.json"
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
    # No app IDs are seeded by this profile; removed OEM apps must stay absent.
    if ($template.dock_row -ne $false -or [int]$template.columns -ne 6 -or
        $template.always_show_names -ne $true -or $template.reduced_motion -ne $true -or
        $template.animations -ne $true -or $template.advanced_effects -ne $false -or
        $template.ambient_glow -ne $true -or $template.app_glow -ne $true -or
        $template.glass_style -ne "glass" -or $template.header_white -ne $true -or
        $template.show_greeting -ne $true -or $template.icon_only_buttons -ne $false -or
        $template.icon_only_inputs -ne $false -or $template.wifi_status_color -ne $true -or
        $template.wifi_status_warnings -ne $true -or $template.uniform_tiles -ne $false -or
        $template.wallpaper -ne $false -or $template.show_stats -ne $false -or
        $template.live_tv_package -ne "com.smartdevice.livetv") {
        throw "Theme does not match the requested TESLA MINIMAL GLASS profile. No changes were made."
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

    # RAM Cleaner is optional and user-managed. Never install, update, enable, restore or remove it.
    # Only inspect whether its package currently exists so the script can report the optional tile state.
    $cleanerPath = Invoke-Adb -AdbArgs @("shell", "pm path $CleanerPackage")
    $cleanerText = $cleanerPath -join [Environment]::NewLine
    if ($cleanerText -match "package:") {
        Write-Host "Optional RAM Cleaner is already installed; its APK, signature, data and enabled state remain untouched."
    } else {
        Write-Host "Optional RAM Cleaner is absent. No APK is included and no installation will be attempted."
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

    # Query the installed set for the active Android user. Never repopulate deleted OEM apps.
    $installedPackages = @{}
    $packageLines = Invoke-Adb -AdbArgs @("shell", "pm list packages --user $user")
    foreach ($line in $packageLines) {
        if ($line -match '^package:(\S+)
    $theme["dock_row"] = $false
    $theme["fill_dock"] = $true
    $theme["columns"] = 6
    $theme["rows_below_dock"] = 0
    $theme["always_show_names"] = $true
    $theme["reduced_motion"] = $true
    $theme["animations"] = $true
    $theme["advanced_effects"] = $false
    $theme["module_cards"] = $false
    $theme["dock_title"] = $false
    $theme["background_color"] = "#000000"
    $theme["sky_intensity"] = 0
    $theme["cinematic_home"] = $false
    $theme["wallpaper"] = $false
    $theme["wallpaper_rotation_minutes"] = 0
    $theme["wallpaper_dim"] = 0
    $theme["ambient_glow"] = $true
    $theme["app_glow"] = $true
    $theme["dock_even_padding"] = $false
    $theme["dock_glass"] = $false
    $theme["dock_band"] = $false
    $theme["dock_opacity"] = 100
    $theme["focus_overshoot"] = $false
    $theme["glow_style"] = "radial"
    $theme["glass_style"] = "glass"
    $theme["header_white"] = $true
    $theme["show_greeting"] = $true
    $theme["icon_only_buttons"] = $false
    $theme["icon_only_inputs"] = $false
    $theme["top_menu"] = $false
    $theme["wifi_status_color"] = $true
    $theme["wifi_status_warnings"] = $true
    $theme["uniform_tiles"] = $false
    $theme["app_library"] = $true
    $theme["library_button"] = $true
    $theme["show_library_pill"] = $false
    $theme["tile_menu"] = $true
    $theme["show_stats"] = $false
    $theme["live_tv_package"] = "com.smartdevice.livetv"
    $theme["show_inputs_pill"] = $true
    $theme["show_network_pill"] = $true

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
        foreach ($key in @("dock_apps", "library_apps")) {
            if ($theme.ContainsKey($key)) {
                $expectedApps = @($theme[$key])
                $actualApps = @($verified.$key)
                if (($expectedApps -join "|") -ne ($actualApps -join "|")) {
                    throw "Read-back mismatch for $key; refusing to claim the app list was preserved."
                }
            } elseif ($verified.PSObject.Properties.Name -contains $key) {
                throw "Unexpected $key was created although no app list existed before provisioning."
            }
        }
        if ($verified.columns -ne 6 -or $verified.rows_below_dock -ne 0 -or
            $verified.dock_row -ne $false -or $verified.always_show_names -ne $true -or
            $verified.reduced_motion -ne $true -or $verified.animations -ne $true -or
            $verified.advanced_effects -ne $false -or $verified.module_cards -ne $false -or
            $verified.ambient_glow -ne $true -or $verified.app_glow -ne $true -or
            $verified.glass_style -ne "glass" -or $verified.header_white -ne $true -or
            $verified.show_greeting -ne $true -or $verified.icon_only_buttons -ne $false -or
            $verified.icon_only_inputs -ne $false -or $verified.wifi_status_color -ne $true -or
            $verified.wifi_status_warnings -ne $true -or $verified.uniform_tiles -ne $false -or
            $verified.wallpaper -ne $false -or $verified.show_stats -ne $false -or
            $verified.live_tv_package -ne "com.smartdevice.livetv") {
            throw "Theme write completed, but MINIMAL GLASS read-back validation failed."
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
    Write-Host "Grid: six columns, installed-app artwork/banner tiles and visible app names."
    Write-Host "MINIMAL GLASS: fast reduced motion, app-colour glow, glass focus, greeting and bright date."
    Write-Host "Wi-Fi status: green online, orange connected without internet, red offline."
    Write-Host "Removed apps are not re-added. Existing installed-app lists retain their order; unavailable packages are pruned."
    Write-Host "RAM Cleaner is optional. This script never installs or restores it."
    if ($cleanerText -match "package:") {
        Write-Host "Optional RAM Cleaner was already installed; its shortcut is first only in app lists that already exist."
    } else {
        Write-Host "Optional RAM Cleaner is absent; no shortcut is added."
    }
    Write-Host "CleanYourTV is the selected HOME. This theme provisioner does not disable the stock launcher; use the official upstream Home-guard installer for guarded handover and rollback."
    Write-Warning "The theme signature update can reset selected CleanYourTV preferences. The prior external config.json was backed up; private launcher preferences are not backed up by this script."
    Write-Host "No default streaming-app package IDs are configured. Deleted OEM apps are not reinstalled or pinned."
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
) { $installedPackages[$Matches[1]] = $true }
    }
    $cleanerInstalled = $installedPackages.ContainsKey($CleanerPackage)
    foreach ($key in @("dock_apps", "library_apps")) {
        if ($theme.ContainsKey($key)) {
            $oldApps = @($theme[$key])
            if ($oldApps | Where-Object { $_ -isnot [string] }) { throw "Existing $key is not a list of package names; refusing to discard it." }
            $keptApps = @($oldApps | Where-Object { $_ -ne $CleanerPackage -and $installedPackages.ContainsKey($_) })
            if ($cleanerInstalled) { $theme[$key] = @($CleanerPackage) + $keptApps }
            else { $theme[$key] = $keptApps }
        } elseif ($cleanerInstalled) {
            $theme[$key] = @($CleanerPackage)
        }
    }
    $theme["dock_row"] = $false
    $theme["fill_dock"] = $true
    $theme["columns"] = 6
    $theme["rows_below_dock"] = 0
    $theme["always_show_names"] = $true
    $theme["reduced_motion"] = $true
    $theme["animations"] = $true
    $theme["advanced_effects"] = $false
    $theme["module_cards"] = $false
    $theme["dock_title"] = $false
    $theme["background_color"] = "#000000"
    $theme["sky_intensity"] = 0
    $theme["cinematic_home"] = $false
    $theme["wallpaper"] = $false
    $theme["wallpaper_rotation_minutes"] = 0
    $theme["wallpaper_dim"] = 0
    $theme["ambient_glow"] = $true
    $theme["app_glow"] = $true
    $theme["dock_even_padding"] = $false
    $theme["dock_glass"] = $false
    $theme["dock_band"] = $false
    $theme["dock_opacity"] = 100
    $theme["focus_overshoot"] = $false
    $theme["glow_style"] = "radial"
    $theme["glass_style"] = "glass"
    $theme["header_white"] = $true
    $theme["show_greeting"] = $true
    $theme["icon_only_buttons"] = $false
    $theme["icon_only_inputs"] = $false
    $theme["top_menu"] = $false
    $theme["wifi_status_color"] = $true
    $theme["wifi_status_warnings"] = $true
    $theme["uniform_tiles"] = $false
    $theme["app_library"] = $true
    $theme["library_button"] = $true
    $theme["show_library_pill"] = $false
    $theme["tile_menu"] = $true
    $theme["show_stats"] = $false
    $theme["live_tv_package"] = "com.smartdevice.livetv"
    $theme["show_inputs_pill"] = $true
    $theme["show_network_pill"] = $true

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
        $expectedFirst = @()
        if ($cleanerText -match "package:") { $expectedFirst += $CleanerPackage }
        $dockPrefix = @($verified.dock_apps | Select-Object -First $expectedFirst.Count)
        $libraryPrefix = @($verified.library_apps | Select-Object -First $expectedFirst.Count)
        if (($dockPrefix -join "|") -ne ($expectedFirst -join "|") -or
            ($libraryPrefix -join "|") -ne ($expectedFirst -join "|") -or
            $verified.columns -ne 6 -or $verified.rows_below_dock -ne 0 -or
            $verified.dock_row -ne $false -or $verified.always_show_names -ne $true -or
            $verified.reduced_motion -ne $true -or $verified.animations -ne $true -or
            $verified.advanced_effects -ne $false -or $verified.module_cards -ne $false -or
            $verified.ambient_glow -ne $true -or $verified.app_glow -ne $true -or
            $verified.glass_style -ne "glass" -or $verified.header_white -ne $true -or
            $verified.show_greeting -ne $true -or $verified.icon_only_buttons -ne $false -or
            $verified.icon_only_inputs -ne $false -or $verified.wifi_status_color -ne $true -or
            $verified.wifi_status_warnings -ne $true -or $verified.uniform_tiles -ne $false -or
            $verified.wallpaper -ne $false -or $verified.show_stats -ne $false -or
            $verified.live_tv_package -ne "com.smartdevice.livetv") {
            throw "Theme write completed, but MINIMAL GLASS read-back validation failed."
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
    Write-Host "Grid: six columns, app artwork/banner tiles and visible app names."
    Write-Host "MINIMAL GLASS: fast reduced motion, app-colour glow, glass focus, greeting and bright date."
    Write-Host "Wi-Fi status: green online, orange connected without internet, red offline."
    Write-Host "RAM Cleaner is optional. This script never installs or restores it."
    if ($cleanerText -match "package:") {
        Write-Host "Optional RAM Cleaner is installed; its package preference places it first on Home."
    } else {
        Write-Host "Optional RAM Cleaner is absent; its tile is skipped. Install it yourself when needed."
    }
    Write-Host "CleanYourTV is the selected HOME. This theme provisioner does not disable the stock launcher; use the official upstream Home-guard installer for guarded handover and rollback."
    Write-Warning "The theme signature update can reset selected CleanYourTV preferences. The prior external config.json was backed up; private launcher preferences are not backed up by this script."
    Write-Warning "Changing dock_apps invalidates CleanYourTV's old manual tile order. Netflix, YouTube and Prime Video are prioritized; RAM Cleaner is first only when already installed."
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
