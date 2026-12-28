# Link the skills into each agent's user folder and write the global instruction files.
# Safe to run again. It never replaces a file or folder that it did not create.
$ErrorActionPreference = 'Stop'
$repo = Split-Path $PSScriptRoot -Parent
$skills = Get-ChildItem (Join-Path $repo 'skills') -Directory
$utf8 = New-Object System.Text.UTF8Encoding($false)
$marker = '<!-- managed by harness: edit global/AGENTS.md, then run scripts/sync.ps1 -->'

# Codex reads a policy file, not the frontmatter flag.
foreach ($s in $skills) {
    $text = [IO.File]::ReadAllText((Join-Path $s.FullName 'SKILL.md'))
    $policy = Join-Path $s.FullName 'agents\openai.yaml'
    if ($text -match '(?m)^disable-model-invocation:\s*true') {
        New-Item -ItemType Directory -Force (Split-Path $policy) | Out-Null
        [IO.File]::WriteAllText($policy, "policy:`n  allow_implicit_invocation: false`n", $utf8)
    } elseif (Test-Path $policy) {
        Remove-Item $policy
    }
}

# Claude Code reads ~/.claude/skills, Codex reads ~/.agents/skills, Antigravity reads ~/.gemini/config/skills.
foreach ($root in @("$HOME\.claude\skills", "$HOME\.agents\skills", "$HOME\.gemini\config\skills")) {
    New-Item -ItemType Directory -Force $root | Out-Null
    foreach ($item in Get-ChildItem $root -Force) {
        if ($item.LinkType -eq 'Junction' -and "$($item.Target)".StartsWith("$repo\skills\") -and -not (Test-Path (Join-Path $repo "skills\$($item.Name)"))) {
            [IO.Directory]::Delete($item.FullName)   # removes the link only
            Write-Host "removed $($item.FullName)"
        }
    }
    foreach ($s in $skills) {
        $link = Join-Path $root $s.Name
        $existing = Get-Item $link -Force -ErrorAction SilentlyContinue
        if (-not $existing) {
            New-Item -ItemType Junction -Path $link -Target $s.FullName | Out-Null
        } elseif (-not ($existing.LinkType -eq 'Junction' -and "$($existing.Target)" -eq $s.FullName)) {
            Write-Warning "skipped $link : it exists and is not our link"
        }
    }
    Write-Host "$($skills.Count) skills -> $root"
}

function Write-Managed($path, $body) {
    if ((Test-Path $path) -and -not ([IO.File]::ReadAllText($path)).StartsWith($marker)) {
        Write-Warning "skipped $path : it has your own content"
        return
    }
    New-Item -ItemType Directory -Force (Split-Path $path) | Out-Null
    [IO.File]::WriteAllText($path, "$marker`n$body", $utf8)
    Write-Host "wrote $path"
}

$global = Join-Path $repo 'global\AGENTS.md'
Write-Managed "$HOME\.claude\CLAUDE.md" ("@" + ($global -replace '\\', '/') + "`n")
$body = [IO.File]::ReadAllText($global)
Write-Managed "$HOME\.codex\AGENTS.md" $body
Write-Managed "$HOME\.gemini\AGENTS.md" $body

python (Join-Path $PSScriptRoot 'sync_configs.py')
if ($LASTEXITCODE -ne 0) {
    throw "sync_configs.py failed with exit code $LASTEXITCODE"
}
