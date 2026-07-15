param(
    [string]$OutputDirectory = "$PSScriptRoot\..\release",
    [switch]$SkipPythonWheels,
    [switch]$SkipNodeModules
)

$ErrorActionPreference = "Stop"
$root = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot ".."))
$releaseRoot = [System.IO.Path]::GetFullPath($OutputDirectory)
$stage = Join-Path $releaseRoot "po-pulse-offline"
$zip = Join-Path $releaseRoot "po-pulse-offline.zip"

Write-Host "[1/5] Frontend build"
Push-Location $root
try {
    & npm.cmd run build
    if ($LASTEXITCODE -ne 0) { throw "Frontend build failed" }
} finally {
    Pop-Location
}

if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
New-Item -ItemType Directory -Path $stage -Force | Out-Null

Write-Host "[2/5] Copy application"
$copyItems = @(
    ".python-version", ".env.example", "package.json", "package-lock.json",
    "README.md", "docs", "backend", "frontend", "scripts", "start-all.bat",
    "start-backend.bat", "start-frontend.bat", "install-offline.bat"
)
foreach ($item in $copyItems) {
    $source = Join-Path $root $item
    if (Test-Path -LiteralPath $source) {
        Copy-Item -LiteralPath $source -Destination $stage -Recurse -Force
    }
}

Get-ChildItem -LiteralPath $stage -Recurse -Directory -Force |
    Where-Object { $_.Name -in @(".vinext", "dist", ".deps", "__pycache__", ".pytest_cache") } |
    Sort-Object FullName -Descending |
    Remove-Item -Recurse -Force
Copy-Item -LiteralPath (Join-Path $root "frontend\dist") -Destination (Join-Path $stage "frontend\dist") -Recurse -Force

if (-not $SkipNodeModules) {
    Write-Host "[3/5] Copy Node.js offline dependencies"
    Copy-Item -LiteralPath (Join-Path $root "node_modules") -Destination (Join-Path $stage "node_modules") -Recurse -Force
} else {
    Write-Host "[3/5] Node.js dependencies skipped"
}

if (-not $SkipPythonWheels) {
    Write-Host "[4/5] Download Python 3.11 wheels"
    $wheels = Join-Path $stage "wheels"
    New-Item -ItemType Directory -Path $wheels -Force | Out-Null
    & py -3.11 -m pip download -r (Join-Path $root "backend\requirements-live.txt") -d $wheels
    if ($LASTEXITCODE -ne 0) { throw "Python wheel download failed" }
} else {
    Write-Host "[4/5] Python wheels skipped"
}

Write-Host "[5/5] Create archive"
if (Test-Path -LiteralPath $zip) { Remove-Item -LiteralPath $zip -Force }
Compress-Archive -LiteralPath $stage -DestinationPath $zip -CompressionLevel Optimal
Write-Host "Created: $zip"
