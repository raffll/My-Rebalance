param(
    [string]$Tes3conv = "D:\tes3conv\tes3conv.exe",
    [string]$SevenZip = "C:\Program Files\7-Zip\7z.exe"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$Name = "Remastered Rebalance Redux"
$Zip = Join-Path $PSScriptRoot "build\$Name.zip"

# Build every ESP from its JSON source
foreach ($json in Get-ChildItem "R3 - *.json") {
    $esp = [IO.Path]::ChangeExtension($json.Name, ".esp")
    & $Tes3conv $json.Name $esp --overwrite
    if ($LASTEXITCODE -ne 0) { throw "tes3conv failed: $($json.Name)" }
}

# Plugins (not the MO2 .omwscripts.esp stubs), READMEs, scripts and l10n
$files = @(Get-ChildItem "R3 - *.omwscripts", "R3 - *.esp" |
    Where-Object { $_.Name -notlike "*.omwscripts.esp" } |
    ForEach-Object { $_.Name })
$files += Get-ChildItem "README*.md" | ForEach-Object { $_.Name }
$files += "CHANGELOG.md"
$files += "scripts", "l10n"

$BuildDir = Split-Path $Zip
if (Test-Path $BuildDir) { Remove-Item (Join-Path $BuildDir "*") -Recurse -Force }
New-Item -ItemType Directory -Force $BuildDir | Out-Null
& $SevenZip a -tzip $Zip @files | Out-Null
if ($LASTEXITCODE -ne 0) { throw "7-Zip failed" }

& $SevenZip l $Zip
