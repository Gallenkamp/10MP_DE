# Baut das Release-Paket aus Original-Spieldateien + Uebersetzung + Patch-Quellcode.
#
#   tools\build.ps1 -OriginalAA "<...>\StreamingAssets\aa" -Managed "<Spiel>\10 Million Pixels_Data\Managed"
#
#   -OriginalAA  Ordner "aa" der UNVERAENDERTEN Spieldateien (catalog.bin + StandaloneWindows64\*.bundle)
#   -Managed     Managed-Ordner des Spiels (Referenzen zum Kompilieren der Patch-DLL)
#   -Unity       Unity-Editor-Datenordner mit Roslyn + .NET-Runtime (jede Version ab 2021 genuegt)
#   -Python      Python 3 mit installiertem UnityPy (pip install UnityPy)
param(
    [Parameter(Mandatory)] [string]$OriginalAA,
    [Parameter(Mandatory)] [string]$Managed,
    [string]$Unity = 'C:\Program Files\Unity\Hub\Editor\2022.3.14f1\Editor\Data',
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$Root  = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Build = Join-Path $Root 'build'
$Dist  = Join-Path $Root 'dist\10MP_Deutsch'
Remove-Item $Build, (Join-Path $Root 'dist') -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force -Path $Build, (Join-Path $Dist 'files') | Out-Null

# 1) Bundles + Katalog
& $Python (Join-Path $Root 'tools\build_bundles.py') (Join-Path $OriginalAA 'StandaloneWindows64') $Build (Join-Path $Root 'translations\de.json')
if ($LASTEXITCODE) { throw 'build_bundles.py fehlgeschlagen' }
& $Python (Join-Path $Root 'tools\patch_catalog.py') (Join-Path $OriginalAA 'catalog.bin') $Build (Join-Path $Build 'catalog.bin')
if ($LASTEXITCODE) { throw 'patch_catalog.py fehlgeschlagen' }

# 2) Patch-DLL gegen die Spiel-Assemblies kompilieren
$rsp = @('-nologo', '-nostdlib+', '-target:library', '-optimize+', "-out:`"$Build\GermanLanguagePatch.dll`"")
Get-ChildItem $Managed -Filter *.dll | Where-Object Name -ne 'GermanLanguagePatch.dll' | ForEach-Object { $rsp += "-r:`"$($_.FullName)`"" }
$rsp += "`"$Root\mod\GermanLanguagePatch.cs`""
$rspFile = Join-Path $Build 'csc.rsp'
[System.IO.File]::WriteAllLines($rspFile, $rsp)
& (Join-Path $Unity 'NetCoreRuntime\dotnet.exe') (Join-Path $Unity 'DotNetSdkRoslyn\csc.dll') "@$rspFile"
if ($LASTEXITCODE) { throw 'Kompilieren fehlgeschlagen' }

# 3) Paket zusammenstellen
Copy-Item (Join-Path $Build 'catalog.bin'), (Join-Path $Build 'GermanLanguagePatch.dll') (Join-Path $Dist 'files')
Get-ChildItem $Build -Filter *.bundle | Copy-Item -Destination (Join-Path $Dist 'files')
Copy-Item (Join-Path $Root 'installer\*') $Dist
Copy-Item (Join-Path $Root 'LIESMICH.txt') $Dist
Compress-Archive -Path "$Dist\*" -DestinationPath (Join-Path $Root 'dist\10MP_Deutsch.zip') -Force
Write-Host "Fertig: $(Join-Path $Root 'dist\10MP_Deutsch.zip')"
