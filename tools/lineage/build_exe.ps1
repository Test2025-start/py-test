$ErrorActionPreference = "Stop"

# Run PyInstaller from repo root so output goes to dist\LineageWeb (not only under build\work).
$SpecDir = $PSScriptRoot
$RepoRoot = (Resolve-Path (Join-Path $SpecDir "..\..")).Path
$Marker = Join-Path $RepoRoot "tools\lineage\lineage_web.spec"
if (-not (Test-Path $Marker)) {
    throw "Repo root resolve failed: missing $Marker"
}

$SpecPath = Join-Path $SpecDir "lineage_web.spec"
$DistPath = Join-Path $RepoRoot "dist"
$WorkPath = Join-Path $RepoRoot "build\lineage_web_pyi"

$env:LINEAGE_REPO_ROOT = $RepoRoot
Set-Location $RepoRoot

Write-Host "RepoRoot: $RepoRoot"
Write-Host "Spec:     $SpecPath"
Write-Host "Dist:     $DistPath"
Write-Host "If rebuild fails with Permission denied, close any running LineageWeb.exe and retry."

py -m PyInstaller --noconfirm `
    --distpath $DistPath `
    --workpath $WorkPath `
    $SpecPath

if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller exited with code $LASTEXITCODE"
}

$ExeOut = Join-Path $DistPath "LineageWeb\LineageWeb.exe"
if (-not (Test-Path $ExeOut)) {
    throw "Build did not produce: $ExeOut (do not run exe under build\, use dist\LineageWeb\)"
}
Write-Host "Build OK:" $ExeOut
