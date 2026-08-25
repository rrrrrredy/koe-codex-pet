[CmdletBinding()]
param(
    [string]$CodexHome,
    [switch]$Force
)

$repoRoot = Split-Path -Parent $PSScriptRoot
$sourcePet = Join-Path $repoRoot 'pet\koe'

if (-not $CodexHome) {
    if ($env:CODEX_HOME) {
        $CodexHome = $env:CODEX_HOME
    }
    else {
        $CodexHome = Join-Path $env:USERPROFILE '.codex'
    }
}

$sourcePet = [System.IO.Path]::GetFullPath($sourcePet)
$CodexHome = [System.IO.Path]::GetFullPath($CodexHome)
$targetPet = Join-Path $CodexHome 'pets\koe'

foreach ($required in @('pet.json', 'spritesheet.webp')) {
    $requiredPath = Join-Path $sourcePet $required
    if (-not (Test-Path -LiteralPath $requiredPath -PathType Leaf)) {
        throw "Missing required file: $requiredPath"
    }
}

if ((Test-Path -LiteralPath $targetPet) -and -not $Force) {
    throw "Target already exists: $targetPet. Re-run with -Force to update it."
}

New-Item -ItemType Directory -Path $targetPet -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $sourcePet 'pet.json') -Destination $targetPet -Force
Copy-Item -LiteralPath (Join-Path $sourcePet 'spritesheet.webp') -Destination $targetPet -Force

Write-Host "Installed Koe to $targetPet"
Write-Host 'Open Codex Settings > Pets, refresh, and choose Koe.'
