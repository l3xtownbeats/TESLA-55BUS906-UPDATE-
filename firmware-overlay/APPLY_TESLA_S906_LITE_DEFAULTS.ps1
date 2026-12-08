[CmdletBinding()]
param(
    [string]$Serial,
    [switch]$Apply,
    [string]$RestoreFrom
)

$ErrorActionPreference = "Stop"
$Settings = @(
    "window_animation_scale",
    "transition_animation_scale",
    "animator_duration_scale"
)
$TargetValue = "0.5"
$ExpectedFingerprint = "Tesla/SW4H_Tesla/SW4H:10/QTG3.200617.002/20220523:user/release-keys"

function Invoke-Adb {
    param([string[]]$AdbArgs)
    $output = & adb -s $script:SelectedSerial @AdbArgs 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "ADB failed ($LASTEXITCODE): $($output -join [Environment]::NewLine)"
    }
    return @($output | ForEach-Object { "$_" })
}

function Get-GlobalSetting {
    param([string]$Name)
    return (Invoke-Adb @("shell", "settings", "get", "global", $Name) | Select-Object -First 1).Trim()
}

try {
    if (-not (Get-Command adb -ErrorAction SilentlyContinue)) {
        throw "adb is missing. Install Android SDK Platform-Tools and add adb to PATH."
    }

    $devices = @(& adb devices 2>&1 | Select-Object -Skip 1 | Where-Object { $_ -match '^\S+\s+device$' })
    if ($Serial) {
        $match = @($devices | Where-Object { $_ -match ("^" + [regex]::Escape($Serial) + "\s+device$") })
        if ($match.Count -ne 1) { throw "ADB device '$Serial' is not connected and authorized." }
        $script:SelectedSerial = $Serial
    } else {
        if ($devices.Count -ne 1) {
            throw "Expected exactly one authorized ADB device; found $($devices.Count). Pass -Serial if needed."
        }
        $script:SelectedSerial = ($devices[0] -split '\s+')[0]
    }

    $api = (Invoke-Adb @("shell", "getprop", "ro.build.version.sdk") | Select-Object -First 1).Trim()
    $brand = (Invoke-Adb @("shell", "getprop", "ro.product.brand") | Select-Object -First 1).Trim()
    $model = (Invoke-Adb @("shell", "getprop", "ro.product.model") | Select-Object -First 1).Trim()
    $fingerprint = (Invoke-Adb @("shell", "getprop", "ro.build.fingerprint") | Select-Object -First 1).Trim()

    if ($api -ne "29") { throw "Safety stop: expected Android 10 / API 29; detected '$api'." }
    if ($brand -notmatch '^(?i:TESLA)$') { throw "Safety stop: expected TESLA brand; detected '$brand'." }
    if ($model -notmatch '(?i:S906|55G7A|9K53G|SW4H)') { throw "Safety stop: model does not match S906 family; detected '$model'." }
    if ($fingerprint -cne $ExpectedFingerprint) { throw "Safety stop: factory fingerprint mismatch; detected '$fingerprint'." }

    Write-Host "Verified target: $brand $model / API $api / serial $script:SelectedSerial"
    Write-Host "Factory fingerprint verified."

    if ($RestoreFrom) {
        if (-not (Test-Path -LiteralPath $RestoreFrom -PathType Leaf)) { throw "Backup file not found: $RestoreFrom" }
        $backup = Get-Content -LiteralPath $RestoreFrom -Raw | ConvertFrom-Json
        if ($backup.serial -ne $script:SelectedSerial -or $backup.fingerprint -cne $ExpectedFingerprint) {
            throw "Backup identity does not match the connected TV. Restore refused."
        }
        foreach ($key in $Settings) {
            $value = [string]$backup.settings.$key
            if ([string]::IsNullOrWhiteSpace($value) -or $value -eq "null") {
                throw "Backup is missing a valid value for $key. Restore refused."
            }
        }
        foreach ($key in $Settings) {
            $value = [string]$backup.settings.$key
            Invoke-Adb @("shell", "settings", "put", "global", $key, $value) | Out-Null
            $actual = Get-GlobalSetting $key
            if ($actual -ne $value) { throw "Restore read-back failed for ${key}: expected '$value', got '$actual'." }
            Write-Host "RESTORED $key = $actual"
        }
        Write-Host "Restore completed and verified."
        exit 0
    }

    $before = [ordered]@{}
    foreach ($key in $Settings) {
        $value = Get-GlobalSetting $key
        if ([string]::IsNullOrWhiteSpace($value) -or $value -eq "null") {
            throw "Cannot safely back up $key (received '$value'). No settings changed."
        }
        $before[$key] = $value
        Write-Host "$key current: $value"
    }

    if (-not $Apply) {
        Write-Host "DRY RUN ONLY. No settings changed. Add -Apply to save a backup and set all three scales to $TargetValue."
        exit 0
    }

    $backupPath = Join-Path (Get-Location) ("TESLA_S906_animation_backup_{0}.json" -f (Get-Date -Format "yyyyMMdd_HHmmss"))
    $backupObject = [ordered]@{
        schema_version = 1
        serial = $script:SelectedSerial
        brand = $brand
        model = $model
        fingerprint = $fingerprint
        saved_at = (Get-Date).ToString("o")
        settings = $before
    }
    $backupObject | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $backupPath -Encoding UTF8
    Write-Host "Backup saved before changes: $backupPath"

    try {
        foreach ($key in $Settings) {
            Invoke-Adb @("shell", "settings", "put", "global", $key, $TargetValue) | Out-Null
            $actual = Get-GlobalSetting $key
            if ($actual -ne $TargetValue) { throw "Read-back failed for ${key}: expected '$TargetValue', got '$actual'." }
            Write-Host "APPLIED $key = $actual"
        }
    } catch {
        Write-Warning "Apply failed. Rolling back all three settings from the backup."
        foreach ($key in $Settings) {
            $value = [string]$before[$key]
            Invoke-Adb @("shell", "settings", "put", "global", $key, $value) | Out-Null
            $actual = Get-GlobalSetting $key
            if ($actual -ne $value) { Write-Warning "Rollback verification failed for ${key}: expected '$value', got '$actual'." }
        }
        throw
    }

    Write-Host "All three animation scales are now $TargetValue. Backup: $backupPath"
    Write-Host "To restore: .\APPLY_TESLA_S906_LITE_DEFAULTS.ps1 -Serial $script:SelectedSerial -RestoreFrom '$backupPath'"
} catch {
    Write-Error $_
    exit 1
}
