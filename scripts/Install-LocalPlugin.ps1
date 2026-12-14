[CmdletBinding()]
param(
    [ValidateSet('Install','Update','Uninstall','Status')][string]$Mode = 'Install',
    [switch]$DryRun,
    [string]$InstallRoot
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
if ($PSVersionTable.PSVersion.Major -lt 7) { throw 'PowerShell 7+ is required.' }

$repo = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../dist/codex/plugins/security-auditor'))
$homeDir = [Environment]::GetFolderPath([Environment+SpecialFolder]::UserProfile)
if (-not $InstallRoot) { $InstallRoot = Join-Path $homeDir '.codex/security-auditor-local' }
$InstallRoot = [IO.Path]::GetFullPath($InstallRoot)
$marker = Join-Path $InstallRoot '.security-auditor-owned.json'
$bundle = Join-Path $InstallRoot 'plugins/security-auditor'
$marketFile = Join-Path $InstallRoot '.agents/plugins/marketplace.json'
$pluginId = 'security-auditor@security-auditor-local'
$dirs = @('.codex-plugin','skills','rules','schemas','roles','references')
$roles = @('inventory-coordinator','inventory','map','scheduler','file-scanner','discovery','authentication','injection','xss','files','network','configuration','mobile','ai','privacy','resilience','investigator','verifier','inspector')

function Assert-NoLinks([string]$Path, [bool]$Recurse = $false) {
    $cur = [IO.Path]::GetFullPath($Path)
    while ($cur) {
        if (Test-Path -LiteralPath $cur) {
            $item = Get-Item -LiteralPath $cur -Force
            if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Linked path forbidden: $cur" }
        }
        $next = [IO.Path]::GetDirectoryName($cur)
        if (-not $next -or $next -eq $cur) { break }
        $cur = $next
    }
    if ($Recurse -and (Test-Path -LiteralPath $Path -PathType Container)) {
        foreach ($item in (Get-ChildItem -LiteralPath $Path -Recurse -Force)) {
            if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Linked asset forbidden: $($item.FullName)" }
        }
    }
}
function Assert-Owned {
    if (Test-Path -LiteralPath $InstallRoot) {
        Assert-NoLinks $InstallRoot $true
        if (-not (Test-Path -LiteralPath $marker -PathType Leaf)) {
            throw "Unowned InstallRoot; refusing collision: $InstallRoot"
        }
        $data = Get-Content -LiteralPath $marker -Raw | ConvertFrom-Json
        if ($data.name -cne 'security-auditor' -or $data.marketplace -cne 'security-auditor-local') {
            throw "Ownership mismatch: $marker"
        }
    } else { Assert-NoLinks $InstallRoot }
}
function Assert-Package([string]$path) {
    Assert-NoLinks $path
    foreach ($dir in $dirs) {
        Assert-NoLinks (Join-Path $path $dir) $true
        if (-not (Test-Path -LiteralPath (Join-Path $path $dir) -PathType Container)) { throw "Missing package directory $dir" }
    }
    $manifest = Get-Content -LiteralPath (Join-Path $path '.codex-plugin/plugin.json') -Raw | ConvertFrom-Json
    if ($manifest.name -cne 'security-auditor' -or $manifest.skills -cne './skills/') { throw 'Invalid package manifest.' }
    foreach ($file in @('skills/security-audit/SKILL.md','skills/security-scanner/SKILL.md','references/root-guardrails.md','references/source-locations.md',
        'references/root-fast-workflow.md','references/execution-profiles.md','references/fast-candidates-history.md','rules/discovery-threat-map.md','schemas/discovery-results.lines.md',
        'references/root-full-workflow.md','references/run-coordination.md','references/file-priority.md','references/scheduler-plan.md',
        'references/root-history-workflow.md','references/root-inventory-workflow.md','references/file-scanner-evidence.md',
        'references/platform-delegation.md','references/source-reading.md',
        'rules/security-code-audit-checklist.md','rules/sec-to-cwe.md','rules/file-priority-signals.md','rules/file-eligibility.md',
        'schemas/surface-inventory.lines.md','schemas/inventory-coordinator-results.lines.md','schemas/finder-results.lines.md','schemas/file-scanner-results.lines.md','schemas/threat-model.lines.md',
        'schemas/investigation.lines.md','schemas/verification.lines.md',
        'roles/01-authentication.md','roles/10-resilience.md','roles/verifier.md')) {
        if (-not (Test-Path -LiteralPath (Join-Path $path $file) -PathType Leaf)) { throw "Missing package asset $file" }
    }
    foreach ($publicSkill in @('security-audit','security-scanner')) {
        $skillText = Get-Content -LiteralPath (Join-Path $path "skills/$publicSkill/SKILL.md") -Raw
        if (-not ($skillText -match "(?m)^name: $publicSkill\r?$")) { throw "Invalid public Skill $publicSkill" }
    }
    foreach ($role in $roles) {
        $file = Join-Path $path "skills/security-internal-$role/SKILL.md"
        if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { throw "Missing internal Skill $role" }
        $content = Get-Content -LiteralPath $file -Raw
        if (-not ($content -match "(?m)^name: security-internal-$role\r?$") -or
            -not ($content -match '(?m)^description:') -or
            -not ($content -match '(?m)^# security-internal-')) { throw "Incomplete internal Skill $role" }
    }
    $inventoryProtocol = Get-Content -LiteralPath (Join-Path $path 'schemas/surface-inventory.lines.md') -Raw
    $coordinatorProtocol = Get-Content -LiteralPath (Join-Path $path 'schemas/inventory-coordinator-results.lines.md') -Raw
    foreach ($token in @('STATUS partial','USED_BATCHES','ENTRIES','HTTP_ENTRIES','BOUNDARIES','SURFACE Snnnn','PENDING','LIMIT')) {
        if (-not $coordinatorProtocol.Contains($token)) { throw "Invalid Inventory Coordinator line protocol: missing $token" }
    }
    $finderProtocol = Get-Content -LiteralPath (Join-Path $path 'schemas/finder-results.lines.md') -Raw
    $locationProtocol = Get-Content -LiteralPath (Join-Path $path 'references/source-locations.md') -Raw
    foreach ($token in @('F<TAB>','E<TAB>','B<TAB>','FOR=','END','MORE<TAB>')) {
        if (-not $inventoryProtocol.Contains($token)) { throw "Invalid Inventory line protocol: missing $token" }
    }
    $fileScannerProtocol = Get-Content -LiteralPath (Join-Path $path 'schemas/file-scanner-results.lines.md') -Raw
    foreach ($token in @('CHECK SEC-XXX COMPLETE','OUTCOME','USED FINDERS','END complete')) {
        if (-not $fileScannerProtocol.Contains($token)) { throw "Invalid File Scanner line protocol: missing $token" }
    }
    foreach ($name in @('threat-model','investigation','verification')) {
        $protocol = Get-Content -LiteralPath (Join-Path $path "schemas/$name.lines.md") -Raw
        if (-not ($protocol.Contains('STATUS') -or $protocol.Contains('NO_PRIORITIES'))) {
            throw "Invalid $name line protocol"
        }
    }
}
function Get-PackageFingerprint([string]$path) {
    if (-not (Test-Path -LiteralPath $path -PathType Container)) { return '' }
    $items = [Collections.Generic.List[string]]::new()
    foreach ($dir in $dirs) {
        $root = Join-Path $path $dir
        if (-not (Test-Path -LiteralPath $root -PathType Container)) { return '' }
        foreach ($item in (Get-ChildItem -LiteralPath $root -Recurse -File -Force | Sort-Object FullName)) {
            $name = $item.FullName.Substring($path.Length).Replace('\','/')
            $hash = (Get-FileHash -LiteralPath $item.FullName -Algorithm SHA256).Hash
            $items.Add("$name $hash")
        }
    }
    return ($items -join [Environment]::NewLine)
}
function Invoke-Codex([string[]]$CommandArgs) {
    # Native stderr may contain warnings even when --json writes valid JSON to stdout.
    # Do not merge streams: a warning before the JSON makes ConvertFrom-Json fail.
    $stderrFile = Join-Path ([IO.Path]::GetTempPath()) ('security-auditor-codex-' + [guid]::NewGuid().ToString('N') + '.stderr')
    try {
        $out = & $script:codex @CommandArgs 2> $stderrFile
        $exitCode = $LASTEXITCODE
        $stderr = if (Test-Path -LiteralPath $stderrFile -PathType Leaf) {
            # Get-Content -Raw can return $null when stderr is empty.
            [IO.File]::ReadAllText($stderrFile).Trim()
        } else { '' }
        if ($exitCode -ne 0) {
            throw "codex $($CommandArgs -join ' ') failed (exit=$exitCode, exe=$script:codex). stdout: $($out | Out-String); stderr: $stderr"
        }
        if ($stderr) { Write-Warning "codex $($CommandArgs -join ' '): $stderr" }
        return ([string]($out | Out-String)).Trim()
    } finally {
        if (Test-Path -LiteralPath $stderrFile) { Remove-Item -LiteralPath $stderrFile -Force }
    }
}
function Invoke-CodexJson([string[]]$CommandArgs) {
    # Empty stdout is a valid process result, but not valid JSON; preserve a string.
    $stdout = [string](Invoke-Codex -CommandArgs $CommandArgs)
    try {
        if ([string]::IsNullOrWhiteSpace($stdout)) { throw 'empty stdout (expected JSON)' }
        return ConvertFrom-Json -InputObject $stdout -ErrorAction Stop
    } catch {
        $preview = if ($stdout.Length -gt 240) { $stdout.Substring(0,240) + '...' } else { $stdout }
        throw "codex $($CommandArgs -join ' ') returned invalid JSON on stdout: $($_.Exception.Message). stdout prefix: $preview"
    }
}
function Get-Installed {
    $obj = Invoke-CodexJson -CommandArgs @('plugin','list','--json')
    foreach ($item in @($obj.installed)) {
        if ($item.pluginId -ceq $pluginId -or
            ($item.name -ceq 'security-auditor' -and $item.marketplaceName -ceq 'security-auditor-local')) {
            return $item
        }
    }
    return $null
}
function Test-OwnMarketplaceRegistration {
    $catalog = Invoke-CodexJson -CommandArgs @('plugin','marketplace','list','--json')
    foreach ($entry in @($catalog.marketplaces)) {
        if ($null -eq $entry -or $entry.name -cne 'security-auditor-local') { continue }
        if (-not $entry.root) { throw 'Marketplace registration has no root; refusing to modify it.' }
        $actual = [IO.Path]::TrimEndingDirectorySeparator([IO.Path]::GetFullPath([string]$entry.root))
        $expected = [IO.Path]::TrimEndingDirectorySeparator($InstallRoot)
        $comparison = if ($IsWindows) { [StringComparison]::OrdinalIgnoreCase } else { [StringComparison]::Ordinal }
        if (-not [string]::Equals($actual,$expected,$comparison)) {
            throw "Marketplace name collision: security-auditor-local belongs to $actual, not $expected"
        }
        return $true
    }
    return $false
}
function Write-Marketplace {
    $entry = [ordered]@{
        name = 'security-auditor-local'
        interface = @{displayName = 'SecurityAuditor Local'}
        plugins = @(@{
            name = 'security-auditor'
            source = @{source='local';path='./plugins/security-auditor'}
            policy = @{installation='AVAILABLE';authentication='ON_INSTALL'}
            category = 'Productivity'
        })
    }
    New-Item -ItemType Directory -Force -Path (Split-Path $marketFile -Parent) | Out-Null
    [IO.File]::WriteAllText($marketFile, (($entry | ConvertTo-Json -Depth 12) + [Environment]::NewLine),
        [Text.UTF8Encoding]::new($false))
}
function Warn-OldRoles {
    $old = Join-Path $homeDir '.codex/agents'
    if (Test-Path -LiteralPath $old -PathType Container) {
        $legacy = @(Get-ChildItem -LiteralPath $old -Filter 'security_*.toml' -File)
        if ($legacy.Count -gt 0) { Write-Warning "Legacy roles remain in $old; remove manually if no longer needed." }
    }
}
Assert-Owned
$packageExists = Test-Path -LiteralPath (Join-Path $bundle '.codex-plugin/plugin.json') -PathType Leaf
if ((Test-Path -LiteralPath $bundle) -and -not $packageExists) { throw "Conflicting/incomplete package path: $bundle" }
if ($Mode -eq 'Status') {
    $packageValid = $false
    $packageIssue = $null
    if ($packageExists) {
        try { Assert-Package $bundle; $packageValid = $true }
        catch { $packageIssue = $_.Exception.Message }
    }
    $command = Get-Command codex -ErrorAction SilentlyContinue
    if (-not $command) { Write-Output 'BLOCKED: Codex CLI not found.'; return }
    $script:codex = $command.Source
    $installed = Get-Installed
    [pscustomobject]@{PluginId=$pluginId;PackagePresent=$packageExists;PackageValid=$packageValid;PackageIssue=$packageIssue;InstalledInCodex=($null -ne $installed);PluginEnabled=($null -ne $installed -and $installed.enabled -eq $true);MarketplaceRegistered=(Test-OwnMarketplaceRegistration);InstallRoot=$InstallRoot}
    Warn-OldRoles
    return
}
if ($Mode -eq 'Uninstall') {
    if (-not (Test-Path -LiteralPath $InstallRoot)) { Write-Output 'Not installed.'; return }
    if ($DryRun) { Write-Output "DryRun: unregister $pluginId; remove owned paths inside $InstallRoot"; return }
    $command = Get-Command codex -ErrorAction SilentlyContinue
    if (-not $command) { throw 'Codex CLI required for safe deregistration.' }
    $script:codex = $command.Source
    $registered = Test-OwnMarketplaceRegistration
    if (Get-Installed) { $null = Invoke-Codex -CommandArgs @('plugin','remove',$pluginId,'--json') }
    if ($registered) { $null = Invoke-Codex -CommandArgs @('plugin','marketplace','remove','security-auditor-local','--json') }
    foreach ($path in @($bundle,$marketFile,$marker)) {
        if (Test-Path -LiteralPath $path) { Remove-Item -LiteralPath $path -Recurse -Force }
    }
    foreach ($dir in @((Join-Path $InstallRoot 'plugins'),(Join-Path $InstallRoot '.agents/plugins'),
        (Join-Path $InstallRoot '.agents'),$InstallRoot)) {
        if ((Test-Path -LiteralPath $dir -PathType Container) -and
            @(Get-ChildItem -LiteralPath $dir -Force).Count -eq 0) { Remove-Item -LiteralPath $dir -Force }
    }
    Write-Output 'SecurityAuditor uninstalled. Other plugins and legacy agents unchanged.'
    return
}
& (Join-Path $PSScriptRoot 'Build-Plugins.ps1') -Platform Codex
Assert-Package $repo
if ($Mode -eq 'Update' -and -not $packageExists) { throw 'Nothing to update; use -Mode Install.' }
$same = $packageExists -and ((Get-PackageFingerprint $bundle) -ceq (Get-PackageFingerprint $repo))
if ($Mode -eq 'Install' -and $packageExists -and -not $same) {
    throw 'Different installed version exists; use -Mode Update.'
}
if ($DryRun) {
    Write-Output "DryRun: $Mode from $repo to $bundle via local marketplace, native Codex CLI, verified installed Skill."
    return
}
$command = Get-Command codex -ErrorAction SilentlyContinue
if (-not $command) { throw 'Codex CLI not found. Install a version with plugin marketplace/add/list support.' }
$script:codex = $command.Source
$marketplaceWasRegistered = Test-OwnMarketplaceRegistration
$installedBefore = Get-Installed
$wasInstalled = $null -ne $installedBefore
# Update always refreshes the Codex-installed copy, even if our owned bundle is identical.
if ($same -and $wasInstalled -and $Mode -ne 'Update') {
    if ($installedBefore.enabled -eq $false) { throw "Plugin $pluginId is installed but disabled; enable it through Codex /plugins." }
    Write-Output "Already installed: $pluginId"; Warn-OldRoles; return
}
$stage = Join-Path $InstallRoot ('.stage-' + [guid]::NewGuid().ToString('N'))
$backup = Join-Path $InstallRoot ('.backup-' + [guid]::NewGuid().ToString('N'))
$hadMarket = Test-Path -LiteralPath $marketFile
$movedOld = $false
$installedNew = $false
$registeredByRun = $false
try {
    New-Item -ItemType Directory -Force -Path $InstallRoot | Out-Null
    Assert-NoLinks $InstallRoot
    if (-not (Test-Path -LiteralPath $marker)) {
        [IO.File]::WriteAllText($marker, '{"name":"security-auditor","marketplace":"security-auditor-local"}')
    }
    New-Item -ItemType Directory -Path $stage | Out-Null
    foreach ($dir in $dirs) { Copy-Item -LiteralPath (Join-Path $repo $dir) -Destination $stage -Recurse }
    Assert-Package $stage
    if ($packageExists) { Move-Item -LiteralPath $bundle -Destination $backup; $movedOld=$true }
    New-Item -ItemType Directory -Force -Path (Split-Path $bundle -Parent) | Out-Null
    Move-Item -LiteralPath $stage -Destination $bundle
    Write-Marketplace
    if (-not $marketplaceWasRegistered) {
        $null = Invoke-Codex -CommandArgs @('plugin','marketplace','add',$InstallRoot,'--json')
        $registeredByRun = $true
    }
    if ($wasInstalled) { $null = Invoke-Codex -CommandArgs @('plugin','remove',$pluginId,'--json') }
    $added = Invoke-CodexJson -CommandArgs @('plugin','add',$pluginId,'--json')
    $installedNew=$true
    $installedAfter = Get-Installed
    if (-not $installedAfter) { throw 'Plugin missing from codex plugin list --json after install.' }
    if ($installedAfter.enabled -eq $false) { throw 'Codex reports this plugin as disabled; enable it through /plugins.' }
    if (-not $added.installedPath) { throw 'Codex did not report an installedPath; cannot verify the installed package.' }
    $loadedPackage = [IO.Path]::GetFullPath([string]$added.installedPath)
    Assert-Package $loadedPackage
    if ((Get-PackageFingerprint $loadedPackage) -cne (Get-PackageFingerprint $repo)) {
        throw "Codex installed package differs from the current checkout: $loadedPackage"
    }
    if ($movedOld) { Remove-Item -LiteralPath $backup -Recurse -Force }
    Write-Output "Verified Codex installation: $pluginId"
    Write-Output "Marketplace: $InstallRoot"
    Write-Output 'Restart Codex or open a new session to use $security-scanner (or $security-audit).'
    Warn-OldRoles
} catch {
    $reason = $_.Exception.Message
    try {
        if ($installedNew) { $null = Invoke-Codex -CommandArgs @('plugin','remove',$pluginId,'--json') }
        if (Test-Path -LiteralPath $bundle) { Remove-Item -LiteralPath $bundle -Recurse -Force }
        if ($movedOld) { Move-Item -LiteralPath $backup -Destination $bundle }
        if (-not $hadMarket -and (Test-Path -LiteralPath $marketFile)) {
            if ($registeredByRun) { $null = Invoke-Codex -CommandArgs @('plugin','marketplace','remove','security-auditor-local','--json') }
            Remove-Item -LiteralPath $marketFile
        }
        if ($wasInstalled -and $movedOld) {
            if (-not (Test-OwnMarketplaceRegistration)) {
                $null = Invoke-Codex -CommandArgs @('plugin','marketplace','add',$InstallRoot,'--json')
            }
            $null = Invoke-Codex -CommandArgs @('plugin','add',$pluginId,'--json')
        }
    } catch {
        throw "Install failure: $reason; rollback failed: $($_.Exception.Message); backup $backup"
    } finally {
        if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
    }
    throw "Install/Update BLOCKED (old package restored if present): $reason"
}
