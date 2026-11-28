param(
    [string] $Remote = "origin",
    [string] $Branch = "main",
    [switch] $DryRun
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

function Invoke-Git {
    param([Parameter(Mandatory = $true)][string[]] $Arguments)
    $output = & git @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "git $($Arguments -join ' ') failed with exit code $LASTEXITCODE."
    }
    return $output
}

if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw "git was not found in PATH." }
Push-Location $PSScriptRoot
try {
    if (Invoke-Git -Arguments @("status", "--porcelain")) {
        throw "Working tree is not clean. Commit or stash changes before publishing."
    }

    Write-Host "Fetching '$Remote'..."
    Invoke-Git -Arguments @("fetch", "--prune", "--tags", $Remote) | Out-Null
    $remoteRef = "refs/remotes/$Remote/$Branch"
    $remoteHead = (Invoke-Git -Arguments @("rev-parse", "--verify", $remoteRef)).Trim()

    if (-not $DryRun) {
        & git show-ref --verify --quiet "refs/heads/$Branch"
        if ($LASTEXITCODE -eq 0) {
            Invoke-Git -Arguments @("switch", $Branch) | Out-Null
        } elseif ($LASTEXITCODE -eq 1) {
            Invoke-Git -Arguments @("switch", "--track", "-c", $Branch, "$Remote/$Branch") | Out-Null
        } else { throw "Unable to inspect local branch '$Branch'." }
        Invoke-Git -Arguments @("pull", "--ff-only", $Remote, $Branch) | Out-Null
        $remoteHead = (Invoke-Git -Arguments @("rev-parse", "--verify", $remoteRef)).Trim()
        if ((Invoke-Git -Arguments @("rev-parse", "HEAD")).Trim() -ne $remoteHead) {
            throw "Local '$Branch' differs from '$Remote/$Branch'. Push or reconcile changes explicitly first."
        }
        if (Invoke-Git -Arguments @("status", "--porcelain")) {
            throw "Working tree became dirty after updating '$Branch'."
        }
    }

    $versionDocument = (Invoke-Git -Arguments @("show", "$($remoteHead):version.json") | Out-String) | ConvertFrom-Json
    $configured = [string] $versionDocument.version
    if ($configured -cnotmatch '^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$') {
        throw "version.json must contain a canonical MAJOR.MINOR.PATCH version."
    }
    $latest = Invoke-Git -Arguments @("tag", "--list", "v*") |
        Where-Object { $_ -cmatch '^v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$' } |
        ForEach-Object { [version] $_.Substring(1) } |
        Sort-Object | Select-Object -Last 1

    $next = [version] $configured
    if ($latest -and $next -le $latest) {
        $next = [version]::new($latest.Major, $latest.Minor, ($latest.Build + 1))
    }
    $nextVersion = $next.ToString(3)
    $nextTag = "v$nextVersion"

    if (Invoke-Git -Arguments @("tag", "--list", $nextTag)) { throw "Tag '$nextTag' already exists locally." }
    if (Invoke-Git -Arguments @("ls-remote", "--tags", $Remote, "refs/tags/$nextTag")) {
        throw "Tag '$nextTag' already exists on '$Remote'."
    }

    Write-Host "Configured version: $configured"
    Write-Host "Next version tag:   $nextTag"
    if ($DryRun) {
        Write-Host "Dry run: no version commit, tag or push."
        return
    }

    $versionCommit = $false
    $createdTag = $false
    $releaseHead = $remoteHead
    try {
        if ($configured -cne $nextVersion) {
            $versionDocument.version = $nextVersion
            $json = ($versionDocument | ConvertTo-Json -Depth 10) + [Environment]::NewLine
            [IO.File]::WriteAllText((Join-Path $PSScriptRoot "version.json"), $json, [Text.UTF8Encoding]::new($false))
            Invoke-Git -Arguments @("add", "--", "version.json") | Out-Null
            Invoke-Git -Arguments @("commit", "-m", "Bump version to $nextVersion", "--", "version.json") | Out-Null
            $versionCommit = $true
            $releaseHead = (Invoke-Git -Arguments @("rev-parse", "HEAD")).Trim()
        }
        Invoke-Git -Arguments @("tag", "-a", $nextTag, "-m", "Release $nextTag", $releaseHead) | Out-Null
        $createdTag = $true
        Invoke-Git -Arguments @("push", "--atomic", $Remote, "HEAD:refs/heads/$Branch", "refs/tags/$nextTag") | Out-Null
    }
    catch {
        # A network failure may occur after the server accepted the push.
        # Only roll back our local changes after positively checking remote state.
        $failure = $_
        $remoteTag = & git ls-remote --tags $Remote "refs/tags/$nextTag"
        $tagQueryOk = $LASTEXITCODE -eq 0
        $remoteBranch = & git ls-remote --heads $Remote "refs/heads/$Branch"
        $branchQueryOk = $LASTEXITCODE -eq 0
        if ($tagQueryOk -and $branchQueryOk -and -not $remoteTag -and
            ($remoteBranch -match "^$remoteHead\s")) {
            if ($createdTag) { Invoke-Git -Arguments @("tag", "-d", $nextTag) | Out-Null }
            if ($versionCommit -and (Invoke-Git -Arguments @("rev-parse", "HEAD")).Trim() -eq $releaseHead) {
                Invoke-Git -Arguments @("reset", "--keep", $remoteHead) | Out-Null
            }
        } else {
            Write-Warning "Remote state changed or could not be verified. Local state retained; inspect before retrying."
        }
        throw $failure
    }
    Write-Host "Pushed '$nextTag'. GitHub Actions will build and publish both marketplaces."
}
finally {
    Pop-Location
}
