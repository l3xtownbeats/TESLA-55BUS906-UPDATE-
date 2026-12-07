[CmdletBinding()]
param(
    [string]$Serial,
    [switch]$Apply,
    [switch]$ConfirmInitialSetupComplete,
    [switch]$ConfirmLiveTvPassed
)

$ErrorActionPreference = "Stop"
$DisableBase = @(
    "com.google.android.tts",
    "com.google.android.marvin.talkback",
    "com.google.android.katniss"
)
$DisableAfterSetup = @(
    "android.autoinstalls.config.SW",
    "com.google.android.partnersetup",
    "com.google.android.onetimeinitializer"
)
$DisableAfterLiveTv = @("com.smartdevice.speedchannels")
$KeepEnabled = @(
    "com.android.localtransport",
    "com.android.sharedstoragebackup"
)

function Invoke-Adb {
    param([string[]]$AdbArgs)
    $out = & adb -s $script:Device @AdbArgs 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "adb $($AdbArgs -join ' ') failed: $($out -join ' ')"
    }
    return @($out | ForEach-Object { "$_" })
}

if (-not (Get-Command adb -ErrorAction SilentlyContinue)) {
    throw "adb is not installed or not present in PATH."
}

$connected = @(& adb devices 2>&1 | Select-Object -Skip 1 | Where-Object { $_ -match '^\S+\s+device$' })
if ($Serial) {
    $match = @($connected | Where-Object { $_ -match ("^" + [regex]::Escape($Serial) + "\s+device$") })
    if ($match.Count -ne 1) { throw "The requested serial is not connected and authorized: $Serial" }
    $script:Device = $Serial
} else {
    if ($connected.Count -ne 1) { throw "Expected exactly one authorized ADB device; found $($connected.Count). Pass -Serial when needed." }
    $script:Device = ($connected[0] -split '\s+')[0]
}

$api = (Invoke-Adb @("shell","getprop","ro.build.version.sdk") | Select-Object -First 1).Trim()
if ($api -ne "29") { throw "Safety stop: expected Android 10 / API 29, detected '$api'. No package state changed." }
$model = (Invoke-Adb @("shell","getprop","ro.product.model") | Select-Object -First 1).Trim()
Write-Host "Target: $model / serial $script:Device / API $api"
if ($model -and $model -notmatch '55S906|9K53G|55G7A') {
    throw "Safety stop: model '$model' does not match the TESLA S906 target allowlist."
}

function Get-PackageState {
    param([string]$Package)
    $path = Invoke-Adb @("shell","pm","path",$Package)
    if (-not ($path -match '^package:')) { return "MISSING" }
    $disabled = Invoke-Adb @("shell","pm","list","packages","-d",$Package)
    if ($disabled -match ("package:" + [regex]::Escape($Package))) { return "DISABLED" }
    $enabled = Invoke-Adb @("shell","pm","list","packages","-e",$Package)
    if ($enabled -match ("package:" + [regex]::Escape($Package))) { return "ENABLED" }
    return "UNKNOWN"
}

foreach ($p in $KeepEnabled) {
    $state = Get-PackageState $p
    if ($state -eq "MISSING") { Write-Warning "Keep-enabled package not found: $p"; continue }
    if ($state -ne "ENABLED" -and $Apply) {
        Invoke-Adb @("shell","pm","enable","--user","0",$p) | Out-Null
        $state = Get-PackageState $p
    }
    if ($state -ne "ENABLED") { throw "Backup transport must remain enabled: $p ($state)" }
    Write-Host "KEEP ENABLED  $p"
}

$plan = @()
$plan += $DisableBase
if ($ConfirmInitialSetupComplete) { $plan += $DisableAfterSetup }
else { foreach ($p in $DisableAfterSetup) { Write-Host "DEFER (initial setup not confirmed)  $p" } }
if ($ConfirmLiveTvPassed) { $plan += $DisableAfterLiveTv }
else { foreach ($p in $DisableAfterLiveTv) { Write-Host "DEFER (Live TV tests not confirmed)  $p" } }

foreach ($p in $plan) {
    $state = Get-PackageState $p
    if ($state -eq "MISSING") { Write-Warning "Package not found; skipped: $p"; continue }
    if (-not $Apply) {
        Write-Host "DRY RUN: would disable  $p  (current: $state)"
        continue
    }
    if ($state -ne "DISABLED") {
        Invoke-Adb @("shell","pm","disable-user","--user","0",$p) | Out-Null
    }
    $after = Get-PackageState $p
    if ($after -ne "DISABLED") { throw "Read-back failed; expected disabled state for $p, got $after" }
    Write-Host "DISABLED (verified)  $p"
}

if (-not $Apply) {
    Write-Host "Audit only. No package state was changed. Add -Apply to perform the listed reversible changes."
} else {
    Write-Host "Completed. Rollback any package with: adb -s $script:Device shell pm enable --user 0 PACKAGE_ID"
}
