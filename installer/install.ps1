# 10 Million Pixels - Deutsche Uebersetzung (inoffiziell)
# Installiert oder entfernt die deutsche Sprache.
#   install.ps1                 installieren (Spielordner wird automatisch gesucht)
#   install.ps1 -GameDir "..."  installieren in einen bestimmten Spielordner
#   install.ps1 -Uninstall      entfernen und Originaldateien wiederherstellen
param(
    [string]$GameDir,
    [switch]$Uninstall
)
$ErrorActionPreference = 'Stop'

$AppId          = '4738100'
$GameFolderName = '10 Million Pixels'
$PatchName      = 'GermanLanguagePatch'
# SHA256 der Original-catalog.bin von Version 1.0 (Steam-Build 27293757)
$SupportedCatalogHashes = @('5C2E8CD6539BD0EAFEA13734F445297699853C18CEDD58E3092248A0A3BE7FDE')

$Here  = Split-Path -Parent $MyInvocation.MyCommand.Path
$Files = Join-Path $Here 'files'
$Utf8NoBom = New-Object System.Text.UTF8Encoding $false

function Write-Step($msg) { Write-Host "  $msg" }

function Find-GameDir {
    $roots = @()
    foreach ($key in 'HKCU:\Software\Valve\Steam', 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam', 'HKLM:\SOFTWARE\Valve\Steam') {
        try {
            $item = Get-ItemProperty -Path $key -ErrorAction Stop
            foreach ($n in 'SteamPath', 'InstallPath') { if ($item.$n) { $roots += $item.$n } }
        } catch {}
    }
    $libs = @()
    foreach ($r in $roots | Select-Object -Unique) {
        $libs += $r
        $vdf = Join-Path $r 'steamapps\libraryfolders.vdf'
        if (Test-Path $vdf) {
            foreach ($m in [regex]::Matches((Get-Content $vdf -Raw), '"path"\s+"([^"]+)"')) {
                $libs += $m.Groups[1].Value -replace '\\\\', '\'
            }
        }
    }
    foreach ($l in $libs | Select-Object -Unique) {
        $p = Join-Path $l "steamapps\common\$GameFolderName"
        if (Test-Path (Join-Path $p "$GameFolderName.exe")) { return (Resolve-Path $p).Path }
    }
    return $null
}

function Write-TextNoBom($path, $text) { [System.IO.File]::WriteAllText($path, $text, $Utf8NoBom) }

Write-Host ''
Write-Host '10 Million Pixels - Deutsche Uebersetzung (inoffiziell)'
Write-Host '========================================================'

if (-not $GameDir) { $GameDir = Find-GameDir }
if (-not $GameDir -or -not (Test-Path (Join-Path $GameDir "$GameFolderName.exe"))) {
    throw "Spielordner nicht gefunden. Bitte so aufrufen: install.ps1 -GameDir `"<Pfad zu $GameFolderName>`""
}
Write-Step "Spielordner: $GameDir"

if (Get-Process -Name $GameFolderName -ErrorAction SilentlyContinue) {
    throw 'Das Spiel laeuft noch. Bitte zuerst beenden.'
}

$Data    = Join-Path $GameDir "$GameFolderName`_Data"
$AA      = Join-Path $Data 'StreamingAssets\aa'
$Bundles = Join-Path $AA 'StandaloneWindows64'
$Backup  = Join-Path $GameDir 'GermanPatch_Backup'

$Catalog   = Join-Path $AA 'catalog.bin'
$SAJson    = Join-Path $Data 'ScriptingAssemblies.json'
$RIJson    = Join-Path $Data 'RuntimeInitializeOnLoads.json'
$AddedFiles = @(
    (Join-Path $Bundles 'localization-string-tables-german(de)_assets_all.bundle'),
    (Join-Path $Bundles 'localization-locales-german_assets_all.bundle'),
    (Join-Path $Data "Managed\$PatchName.dll")
)

if ($Uninstall) {
    if (-not (Test-Path $Backup)) { throw 'Kein Backup gefunden - die Uebersetzung scheint nicht installiert zu sein.' }
    Copy-Item (Join-Path $Backup 'catalog.bin') $Catalog -Force
    Copy-Item (Join-Path $Backup 'ScriptingAssemblies.json') $SAJson -Force
    Copy-Item (Join-Path $Backup 'RuntimeInitializeOnLoads.json') $RIJson -Force
    foreach ($f in $AddedFiles) { if (Test-Path -LiteralPath $f) { Remove-Item -LiteralPath $f -Force } }
    Remove-Item $Backup -Recurse -Force
    Write-Step 'Originaldateien wiederhergestellt, deutsche Dateien entfernt.'
    Write-Host ''
    Write-Host 'Fertig.'
    return
}

# Spielversion pruefen
$hash = (Get-FileHash $Catalog -Algorithm SHA256).Hash
$alreadyInstalled = Test-Path $Backup
if (-not $alreadyInstalled -and $SupportedCatalogHashes -notcontains $hash) {
    throw ('Diese Spielversion wird nicht unterstuetzt (vermutlich ein Spiel-Update). ' +
           'Es wurde nichts veraendert. Bitte nach einer neuen Version der Uebersetzung schauen.')
}

# Backup der Originale (nur beim ersten Mal)
if (-not $alreadyInstalled) {
    New-Item -ItemType Directory -Path $Backup | Out-Null
    Copy-Item $Catalog, $SAJson, $RIJson $Backup
    Write-Step "Backup angelegt: $Backup"
}

# Dateien kopieren
Copy-Item (Join-Path $Files 'catalog.bin') $Catalog -Force
Copy-Item -LiteralPath (Join-Path $Files 'localization-string-tables-german(de)_assets_all.bundle') -Destination $Bundles -Force
Copy-Item -LiteralPath (Join-Path $Files 'localization-locales-german_assets_all.bundle') -Destination $Bundles -Force
Copy-Item -LiteralPath (Join-Path $Files "$PatchName.dll") -Destination (Join-Path $Data 'Managed') -Force
Write-Step 'Sprachdateien und Patch kopiert.'

# Patch-DLL beim Spiel anmelden (nur Eintraege ergaenzen)
$sa = [System.IO.File]::ReadAllText($SAJson)
if ($sa -notmatch [regex]::Escape("`"$PatchName.dll`"")) {
    $sa = [regex]::Replace($sa, '("names"\s*:\s*\[[^\]]*)\]', "`$1,`"$PatchName.dll`"]")
    $sa = [regex]::Replace($sa, '("types"\s*:\s*\[[^\]]*)\]', '$1,16]')
    Write-TextNoBom $SAJson $sa
}
$ri = [System.IO.File]::ReadAllText($RIJson)
if ($ri -notmatch [regex]::Escape("`"assemblyName`":`"$PatchName`"")) {
    $entry = "{`"assemblyName`":`"$PatchName`",`"nameSpace`":`"`",`"className`":`"$PatchName`",`"methodName`":`"Init`",`"loadTypes`":1,`"isUnityClass`":false}"
    $ri = [regex]::Replace($ri, '\]\s*\}\s*$', ",$entry]}")
    Write-TextNoBom $RIJson $ri
}
Write-Step 'Patch beim Spiel angemeldet.'

Write-Host ''
Write-Host 'Fertig! Im Spiel: Einstellungen > Sprache > Deutsch'
Write-Host '(oder unten links im Hauptmenue auf die deutsche Flagge klicken).'
