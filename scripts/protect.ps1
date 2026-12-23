# Add the safety layers to a git repository: hooks, then GitHub branch rules.
#   protect.ps1 -Repo <path> [-Checks check,test] [-SkipBranchRules]
param(
    [Parameter(Mandatory)][string]$Repo,
    [string[]]$Checks = @(),
    [switch]$SkipBranchRules
)
$ErrorActionPreference = 'Stop'
$Repo = (Resolve-Path $Repo).Path
$templates = Join-Path (Split-Path $PSScriptRoot -Parent) 'templates\githooks'

$hooksPath = git -C $Repo config core.hooksPath
if ($hooksPath -and $hooksPath -ne '.githooks') {
    throw "This repo uses core.hooksPath=$hooksPath. Add the checks from $templates to that folder."
}
$defaultHooks = Join-Path (git -C $Repo rev-parse --absolute-git-dir) 'hooks'
$custom = Get-ChildItem $defaultHooks -File -ErrorAction SilentlyContinue | Where-Object Extension -ne '.sample'
if (-not $hooksPath -and $custom) {
    throw "This repo has its own hooks ($($custom.Name -join ', ')). Merge them with $templates by hand."
}

$target = Join-Path $Repo '.githooks'
New-Item -ItemType Directory -Force $target | Out-Null
foreach ($hook in Get-ChildItem $templates -File) {
    $destination = Join-Path $target $hook.Name
    if (-not (Test-Path $destination)) { Copy-Item $hook.FullName $destination }
}
# The hooks are shell scripts: keep LF line endings on every machine.
$attributes = Join-Path $target '.gitattributes'
if (-not (Test-Path $attributes)) { [IO.File]::WriteAllText($attributes, "* text eol=lf`n") }
git -C $Repo config core.hooksPath .githooks
git -C $Repo add .githooks
git -C $Repo update-index --chmod=+x .githooks/pre-commit .githooks/pre-push
Write-Host "hooks installed. Commit .githooks. In each new clone, run this script again."
if (-not (Get-Command gitleaks -ErrorAction SilentlyContinue)) {
    Write-Warning 'gitleaks is not on PATH: commits will fail until it is'
}

if ($SkipBranchRules) { return }
Push-Location $Repo
try {
    $info = gh repo view --json nameWithOwner,defaultBranchRef | ConvertFrom-Json
    if ($LASTEXITCODE) { throw 'no GitHub repository found; use -SkipBranchRules' }
    $rules = @{
        required_status_checks        = $null
        enforce_admins                = $true
        required_pull_request_reviews = @{ required_approving_review_count = 0 }
        restrictions                  = $null
    }
    if ($Checks) { $rules.required_status_checks = @{ strict = $false; contexts = @($Checks) } }
    $file = New-TemporaryFile
    [IO.File]::WriteAllText($file, ($rules | ConvertTo-Json -Depth 5))
    gh api -X PUT "repos/$($info.nameWithOwner)/branches/$($info.defaultBranchRef.name)/protection" --input "$file" --silent
    $failed = $LASTEXITCODE
    Remove-Item $file
    if ($failed) { throw 'GitHub refused the branch rules' }
    Write-Host "branch rules set on $($info.nameWithOwner). Required checks: $($Checks -join ', ')"
} finally {
    Pop-Location
}
