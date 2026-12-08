param(
    [string]$Serial
)

$ErrorActionPreference = "Stop"
$CleanYourTVPackage = "com.gathin.tvhome"
$AndroidTVHomePackage = "com.google.android.tvlauncher"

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

    $userText = (Invoke-Adb -AdbArgs @("shell", "am get-current-user")) -join ""
    if ($userText -notmatch '^\d+$') {
        throw "Could not determine current Android user: $userText"
    }
    $user = $userText.Trim()

    $properties = [ordered]@{}
    $propertyNames = @(
        "ro.product.brand",
        "ro.product.model",
        "ro.product.device",
        "ro.hardware",
        "ro.build.version.release",
        "ro.build.version.sdk",
        "ro.build.version.incremental"
    )
    foreach ($name in $propertyNames) {
        $properties[$name] = ((Invoke-Adb -AdbArgs @("shell", "getprop $name")) -join "").Trim()
    }

    $home = (Invoke-Adb -AdbArgs @("shell", "cmd package resolve-activity --brief --user $user -a android.intent.action.MAIN -c android.intent.category.HOME")) -join [Environment]::NewLine

    # Compare PackageManager's normal list with -u (including packages uninstalled for this Android user).
    $installedPackageLines = Invoke-Adb -AdbArgs @("shell", "pm list packages -f --user $user")
    $packageLines = Invoke-Adb -AdbArgs @("shell", "pm list packages -u -f --user $user")
    $disabledLines = Invoke-Adb -AdbArgs @("shell", "pm list packages -d --user $user")
    $thirdPartyLines = Invoke-Adb -AdbArgs @("shell", "pm list packages -u -3 --user $user")

    $installedForUser = @{}
    foreach ($line in $installedPackageLines) {
        if ($line -match '^package:(.+)=(\S+)$') {
            $installedForUser[$Matches[2]] = $true
        } elseif ($line -match '^package:(\S+)$') {
            $installedForUser[$Matches[1]] = $true
        }
    }

    $disabled = @{}
    foreach ($line in $disabledLines) {
        if ($line -match '^package:(\S+)$') { $disabled[$Matches[1]] = $true }
    }

    $thirdParty = @{}
    foreach ($line in $thirdPartyLines) {
        if ($line -match '^package:(\S+)$') { $thirdParty[$Matches[1]] = $true }
    }

    $packages = @()
    foreach ($line in $packageLines) {
        if ($line -match '^package:(.+)=(\S+)$') {
            $apkPath = $Matches[1]
            $packageName = $Matches[2]
            $isInstalledForUser = [bool]$installedForUser.ContainsKey($packageName)
            $scope = if ($thirdParty.ContainsKey($packageName)) { "ThirdParty" } else { "SystemOrPreload" }
            $packages += [pscustomobject]@{
                Package = $packageName
                Scope = $scope
                InstalledForUser = $isInstalledForUser
                RemovedForUser = (-not $isInstalledForUser)
                DisabledForUser = [bool]$disabled.ContainsKey($packageName)
                ApkPath = $apkPath
                IsCleanYourTV = ($packageName -eq $CleanYourTVPackage)
                IsAndroidTVHome = ($packageName -eq $AndroidTVHomePackage)
            }
        }
    }

$memText = Invoke-Adb -AdbArgs @("shell", "cat /proc/meminfo")
    $memory = [ordered]@{}
    foreach ($line in $memText) {
        if ($line -match '^(MemTotal|MemAvailable|MemFree|SwapTotal|SwapFree):\s+(\d+)\s+kB') {
            $memory[$Matches[1] + "_kB"] = [int64]$Matches[2]
        }
    }
    $disk = (Invoke-Adb -AdbArgs @("shell", "df -h /data")) -join [Environment]::NewLine

    $packageMap = @{}
    foreach ($p in $packages) { $packageMap[$p.Package] = $p }
    $removedForUser = @($packages | Where-Object { $_.RemovedForUser })
    $installedCount = @($packages | Where-Object { $_.InstalledForUser }).Count
    $cleanInstalled = $packageMap.ContainsKey($CleanYourTVPackage) -and $packageMap[$CleanYourTVPackage].InstalledForUser
    $stockInstalled = $packageMap.ContainsKey($AndroidTVHomePackage) -and $packageMap[$AndroidTVHomePackage].InstalledForUser
    $cleanDisabled = if ($cleanInstalled) { [bool]$packageMap[$CleanYourTVPackage].DisabledForUser } else { $null }
    $stockDisabled = if ($stockInstalled) { [bool]$packageMap[$AndroidTVHomePackage].DisabledForUser } else { $null }

    $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
    $outDir = Join-Path $PSScriptRoot "TESLA-S906-ReadOnly-Audit-$stamp"
    New-Item -ItemType Directory -Force -Path $outDir | Out-Null

    $report = [ordered]@{
        GeneratedAtUtc = [DateTime]::UtcNow.ToString("o")
        AndroidUser = $user
        DeviceProperties = $properties
        CurrentHomeResolver = $home.Trim()
        CleanYourTVInstalled = $cleanInstalled
        CleanYourTVDisabled = $cleanDisabled
        AndroidTVHomeInstalled = $stockInstalled
        AndroidTVHomeDisabled = $stockDisabled
        PackageCount = $packages.Count
        InstalledPackageCountForUser = $installedCount
        RemovedPackageCountForUser = $removedForUser.Count
        RemovedPackageIdsForUser = @($removedForUser | Select-Object -ExpandProperty Package)
        ThirdPartyPackageCount = @($packages | Where-Object Scope -eq "ThirdParty").Count
        DisabledPackageCount = @($packages | Where-Object { $_.InstalledForUser -and $_.DisabledForUser }).Count
        Memory = $memory
        DataFilesystem = $disk
        ReadOnly = $true
        DeviceSerialSaved = $false
        NoAppDataOrAccountsCollected = $true
        PackageStateSnapshotOnly = $true
    }

        $json = $report | ConvertTo-Json -Depth 10
    [System.IO.File]::WriteAllText((Join-Path $outDir "report.json"), $json, (New-Object System.Text.UTF8Encoding($false)))
    $packages | Sort-Object Scope, Package | Export-Csv -LiteralPath (Join-Path $outDir "packages.csv") -NoTypeInformation -Encoding UTF8
    $packages | Sort-Object Scope, Package | Format-Table -AutoSize | Out-String -Width 240 |
        Set-Content -LiteralPath (Join-Path $outDir "packages.txt") -Encoding UTF8
    $removedForUser | Sort-Object Package | Export-Csv -LiteralPath (Join-Path $outDir "removed-packages.csv") -NoTypeInformation -Encoding UTF8
        [System.IO.File]::WriteAllText((Join-Path $outDir "data-filesystem.txt"), $disk, (New-Object System.Text.UTF8Encoding($false)))

    Write-Host "READ-ONLY AUDIT COMPLETE."
    Write-Host "Output folder: $outDir"
    Write-Host "Registered packages: $($packages.Count)"
    Write-Host "Installed for current user: $installedCount"
    Write-Host "Removed for current user (not to be restored): $($removedForUser.Count)"
    Write-Host "Third-party packages: $($report.ThirdPartyPackageCount)"
    Write-Host "Disabled packages: $($report.DisabledPackageCount)"
    Write-Host "CleanYourTV installed: $cleanInstalled"
    Write-Host "Current HOME: $($home.Trim())"
    Write-Host "Android TV Home installed: $stockInstalled; disabled: $stockDisabled"
    Write-Host "No APKs, settings, HOME assignments, package states or user data were changed."
} catch {
    Write-Error $_
    exit 1
}
