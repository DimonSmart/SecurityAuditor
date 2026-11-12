[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($PSVersionTable.PSVersion.Major -lt 7) {
    throw 'PowerShell 7 or newer is required. Run this file with pwsh.'
}

$pluginName = 'security-auditor'
$marketplaceName = 'security-auditor-local'
$marketplaceDisplayName = 'SecurityAuditor Local Dev'
$relativePluginPath = './.codex/plugins/security-auditor'
$repoRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$sourceManifestPath = Join-Path $repoRoot '.codex-plugin\plugin.json'
$sourcePackageDirectories = @(
    (Join-Path $repoRoot '.codex-plugin'),
    (Join-Path $repoRoot 'skills')
)

if (-not (Test-Path -LiteralPath $sourceManifestPath -PathType Leaf)) {
    throw "Plugin manifest not found: $sourceManifestPath"
}
if (-not (Test-Path -LiteralPath $sourcePackageDirectories[1] -PathType Container)) {
    throw "Plugin skills directory not found: $($sourcePackageDirectories[1])"
}

$pluginManifest = Get-Content -LiteralPath $sourceManifestPath -Raw | ConvertFrom-Json
if ($pluginManifest.name -cne $pluginName -or $pluginManifest.skills -cne './skills/') {
    throw "The local manifest must name '$pluginName' and package './skills/'."
}

function Assert-PathIsWithin {
    param(
        [Parameter(Mandatory)] [string] $Path,
        [Parameter(Mandatory)] [string] $Parent
    )

    $fullPath = [System.IO.Path]::GetFullPath($Path).TrimEnd([char[]]@('\', '/'))
    $parentPrefix = [System.IO.Path]::GetFullPath($Parent).TrimEnd([char[]]@('\', '/')) + [System.IO.Path]::DirectorySeparatorChar
    if (-not $fullPath.StartsWith($parentPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Refusing to use a path outside the local marketplace: $fullPath"
    }
}

function Assert-NoReparsePoint {
    param([Parameter(Mandatory)] [string] $Path)

    if (Test-Path -LiteralPath $Path) {
        $item = Get-Item -LiteralPath $Path -Force
        if (($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw "Refusing to use a link in the local install path: $Path"
        }
    }
}

foreach ($sourceDirectory in $sourcePackageDirectories) {
    Assert-NoReparsePoint -Path $sourceDirectory
    $sourceLink = Get-ChildItem -LiteralPath $sourceDirectory -Force -Recurse | Where-Object {
        ($_.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0
    } | Select-Object -First 1
    if ($null -ne $sourceLink) {
        throw "The plugin package contains a link and cannot be copied safely: $($sourceLink.FullName)"
    }
}

$profileRoot = [System.Environment]::GetFolderPath([System.Environment+SpecialFolder]::UserProfile)
if ([string]::IsNullOrWhiteSpace($profileRoot)) {
    throw 'The current user profile directory could not be resolved.'
}

$agentsRoot = Join-Path $profileRoot '.agents'
Assert-NoReparsePoint -Path $agentsRoot
$marketplaceRoot = Join-Path $agentsRoot 'plugins'
$marketplaceFile = Join-Path $marketplaceRoot 'marketplace.json'
$pluginsRoot = Join-Path $marketplaceRoot '.codex\plugins'
$pluginInstallPath = Join-Path $pluginsRoot $pluginName
Assert-PathIsWithin -Path $pluginInstallPath -Parent $marketplaceRoot

New-Item -ItemType Directory -Force -Path $marketplaceRoot | Out-Null
New-Item -ItemType Directory -Force -Path $pluginsRoot | Out-Null
foreach ($managedDirectory in @($agentsRoot, $marketplaceRoot, $pluginsRoot)) {
    Assert-NoReparsePoint -Path $managedDirectory
}
Assert-NoReparsePoint -Path $marketplaceFile

$marketplace = [ordered]@{
    name = $marketplaceName
    interface = [ordered]@{ displayName = $marketplaceDisplayName }
    plugins = @()
}

if (Test-Path -LiteralPath $marketplaceFile) {
    if (-not (Test-Path -LiteralPath $marketplaceFile -PathType Leaf)) {
        throw "The marketplace path is not a file: $marketplaceFile"
    }

    $marketplace = Get-Content -LiteralPath $marketplaceFile -Raw | ConvertFrom-Json -AsHashtable
    if ([string]::IsNullOrWhiteSpace($marketplace['name'])) {
        throw "The existing marketplace has no top-level name: $marketplaceFile"
    }

    foreach ($existingPlugin in @($marketplace['plugins'])) {
        if ($null -eq $existingPlugin -or $existingPlugin['name'] -cne $pluginName) {
            continue
        }

        $existingSource = $existingPlugin['source']
        if ($existingSource -is [System.Collections.IDictionary]) {
            $existingSourceType = $existingSource['source']
            $existingSourcePath = $existingSource['path']
        }
        else {
            $existingSourceType = 'local'
            $existingSourcePath = [string]$existingSource
        }
        if (($existingSourceType -and $existingSourceType -cne 'local') -or $existingSourcePath -cne $relativePluginPath) {
            throw "A different source already uses '$pluginName' in the personal marketplace."
        }
    }
}

$pluginEntry = [ordered]@{
    name = $pluginName
    source = [ordered]@{
        source = 'local'
        path = $relativePluginPath
    }
    policy = [ordered]@{
        installation = 'INSTALLED_BY_DEFAULT'
        authentication = 'ON_INSTALL'
    }
    category = 'Productivity'
}

$updatedPlugins = [System.Collections.Generic.List[object]]::new()
foreach ($existingPlugin in @($marketplace['plugins'])) {
    if ($null -ne $existingPlugin -and $existingPlugin['name'] -cne $pluginName) {
        $updatedPlugins.Add($existingPlugin)
    }
}
$updatedPlugins.Add($pluginEntry)
$marketplace['plugins'] = @($updatedPlugins.ToArray())

if (Test-Path -LiteralPath $pluginInstallPath) {
    $installedItem = Get-Item -LiteralPath $pluginInstallPath -Force
    if (($installedItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or -not $installedItem.PSIsContainer) {
        throw "The plugin destination is not a regular directory: $pluginInstallPath"
    }
    $installedLink = Get-ChildItem -LiteralPath $pluginInstallPath -Force -Recurse | Where-Object {
        ($_.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0
    } | Select-Object -First 1
    if ($null -ne $installedLink) {
        throw "The plugin destination contains a link: $($installedLink.FullName)"
    }
    $installedManifestPath = Join-Path $pluginInstallPath '.codex-plugin\plugin.json'
    if (-not (Test-Path -LiteralPath $installedManifestPath -PathType Leaf)) {
        throw "The plugin destination already exists but has no SecurityAuditor manifest: $pluginInstallPath"
    }
    $installedManifest = Get-Content -LiteralPath $installedManifestPath -Raw | ConvertFrom-Json
    if ($installedManifest.name -cne $pluginName) {
        throw "The plugin destination belongs to another plugin: $pluginInstallPath"
    }
}

New-Item -ItemType Directory -Force -Path $pluginInstallPath | Out-Null
foreach ($sourceDirectory in $sourcePackageDirectories) {
    $packageDirectoryName = Split-Path -Leaf $sourceDirectory
    $destinationDirectory = Join-Path $pluginInstallPath $packageDirectoryName
    Assert-PathIsWithin -Path $destinationDirectory -Parent $pluginInstallPath
    if (Test-Path -LiteralPath $destinationDirectory) {
        $destinationItem = Get-Item -LiteralPath $destinationDirectory -Force
        if (-not $destinationItem.PSIsContainer -or ($destinationItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw "The managed package path is not a regular directory: $destinationDirectory"
        }
        Remove-Item -LiteralPath $destinationDirectory -Recurse -Force
    }
    New-Item -ItemType Directory -Force -Path $destinationDirectory | Out-Null
    Get-ChildItem -LiteralPath $sourceDirectory -Force | Copy-Item -Destination $destinationDirectory -Recurse -Force
}

$marketplaceJson = ConvertTo-Json -InputObject $marketplace -Depth 20
$marketplaceTempFile = "$marketplaceFile.$([guid]::NewGuid().ToString('N')).tmp"
Assert-PathIsWithin -Path $marketplaceTempFile -Parent $marketplaceRoot
[System.IO.File]::WriteAllText($marketplaceTempFile, $marketplaceJson + [System.Environment]::NewLine, [System.Text.UTF8Encoding]::new($false))
Move-Item -LiteralPath $marketplaceTempFile -Destination $marketplaceFile -Force

Write-Host "Installed local plugin source at: $pluginInstallPath"
Write-Host "Personal marketplace: $($marketplace['name'])"
Write-Host 'Restart Codex to load the refreshed local plugin.'
Write-Host 'If it is not installed automatically, install security-auditor from the personal marketplace in Plugins.'
Write-Host 'Open the SecurityAuditor repository as the workspace so its project-level .codex/agents roles are available.'
