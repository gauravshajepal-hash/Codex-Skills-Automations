param(
    [string]$RepoRoot,
    [switch]$OnPush
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Write-Info {
    param([string]$Message)
    Write-Host "[airlock-bootstrap] $Message"
}

function Get-GitHubRemoteUrl {
    param([string]$Root)
    try {
        $url = git -C $Root remote get-url origin 2>$null
        if (-not $url) { return $null }
        return "$url".Trim()
    } catch {
        return $null
    }
}

function Copy-Tree {
    param(
        [string]$Source,
        [string]$Destination
    )
    Get-ChildItem -LiteralPath $Source -Force -Recurse | ForEach-Object {
        $relative = $_.FullName.Substring($Source.Length).TrimStart('\')
        $target = Join-Path $Destination $relative
        if ($_.PSIsContainer) {
            New-Item -ItemType Directory -Path $target -Force | Out-Null
        } else {
            $parent = Split-Path -Path $target -Parent
            New-Item -ItemType Directory -Path $parent -Force | Out-Null
            Copy-Item -LiteralPath $_.FullName -Destination $target -Force
        }
    }
}

if (-not $RepoRoot) {
    try {
        $RepoRoot = (git rev-parse --show-toplevel 2>$null).Trim()
    } catch {
        exit 0
    }
}

if (-not $RepoRoot -or -not (Test-Path -LiteralPath $RepoRoot)) {
    exit 0
}

$originUrl = Get-GitHubRemoteUrl -Root $RepoRoot
if (-not $originUrl) {
    exit 0
}

if ($originUrl -notmatch 'github\.com[:/]' -and $originUrl -notmatch 'github\.com/') {
    exit 0
}

$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { "C:\Users\gaura\.codex" }
$templateRoot = Join-Path $codexHome "templates\airlock-template"
$templateAirlock = Join-Path $templateRoot ".airlock"
$repoAirlock = Join-Path $RepoRoot ".airlock"
$workflowPath = Join-Path $repoAirlock "workflows\main.yml"

if (-not (Test-Path -LiteralPath $templateAirlock)) {
    Write-Info "Template root not found at $templateAirlock"
    exit 0
}

$created = $false
if (-not (Test-Path -LiteralPath $workflowPath)) {
    Write-Info "Scaffolding .airlock into $RepoRoot"
    New-Item -ItemType Directory -Path $repoAirlock -Force | Out-Null
    Copy-Tree -Source $templateAirlock -Destination $repoAirlock
    $created = $true
}

if ($created) {
    $airlockCommand = Get-Command airlock -ErrorAction SilentlyContinue
    if ($airlockCommand) {
        Write-Info "Repo workflow was scaffolded. Commit the new .airlock files, then run 'airlock init' on a supported machine to activate the local gate."
    } else {
        Write-Info "Repo workflow was scaffolded. Airlock CLI is not installed on this machine. Commit the new .airlock files, then run 'airlock init' on a supported machine to activate the local gate."
    }

    if ($OnPush) {
        Write-Info "Aborting this push once so you can review and commit the new .airlock files."
        exit 2
    }
}

exit 0
