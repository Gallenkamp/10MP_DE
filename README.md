# 10 Million Pixels – Deutsche Übersetzung (inoffiziell)

Fügt dem Spiel [10 Million Pixels](https://store.steampowered.com/app/4738100/) **Deutsch als vierte Sprache** hinzu.
Englisch, Japanisch und Chinesisch bleiben unverändert erhalten.

> [!IMPORTANT]
> **Inoffizielles Fan-Projekt.** Ich habe keinerlei Rechte an dem Spiel *10 Million Pixels*.
> Dieses Projekt steht in keiner Verbindung zu BATTLE LAB und wird von ihnen weder unterstützt noch geprüft.
> Alle Rechte am Spiel, am Namen, an Grafiken, Musik und Originaltexten liegen bei den jeweiligen Rechteinhabern.
> Details siehe [Rechtliches](#rechtliches).

**Passend für:** Spielversion 1.0 (Steam-Build 27293757)

## Installation

1. Spiel beenden.
2. `10MP_Deutsch.zip` von der [Releases-Seite](../../releases) herunterladen und entpacken.
3. `install.bat` doppelklicken. Der Spielordner wird automatisch gefunden, die Originaldateien werden gesichert.
4. Im Spiel: **Einstellungen → Sprache → Deutsch** (oder unten links im Hauptmenü auf die deutsche Flagge klicken).

**Deinstallation:** `uninstall.bat` doppelklicken. Die Originaldateien werden wiederhergestellt.

Nach einem Spiel-Update prüft `install.bat` die Version und bricht bei einer unbekannten Version ab, ohne etwas zu verändern.

## Fehler in der Übersetzung melden

Gerne als [Issue](../../issues), am besten mit Screenshot.
Alle Texte stehen in [`translations/de.json`](translations/de.json); Korrekturen gerne direkt als Pull Request.

Hinweis: Viele Textfelder im Spiel sind schmal. Lange Wörter können umbrechen oder abgeschnitten werden – dann lieber eine kürzere Formulierung wählen.

## Wie es funktioniert

Das Spiel nutzt das Unity-Localization-Paket mit Addressables. Die Übersetzung besteht aus drei Teilen:

| Teil | Datei(en) | Zweck |
|---|---|---|
| Texte | `localization-string-tables-german(de)_assets_all.bundle` | 176 Texte in 16 Tabellen |
| Sprache | `localization-locales-german_assets_all.bundle` + Einträge in `catalog.bin` | meldet „de“ beim Localization-System an |
| Patch | `GermanLanguagePatch.dll` + Einträge in `ScriptingAssemblies.json` / `RuntimeInitializeOnLoads.json` | Das Spiel ist im Code fest auf 3 Sprachen ausgelegt (Dropdown-Optionen, Flaggen-Arrays, Icon-Offsets in `StatsDialogueLocalization`). Die DLL ergänzt beim Laden der Szene einen vierten Eintrag und berechnet die Icon-Offsets für Deutsch aus der Textbreite. |

Die DLL wird über Unitys `RuntimeInitializeOnLoads.json` geladen – es wird **kein** Mod-Loader benötigt und die Spiel-DLL `Assembly-CSharp.dll` bleibt unverändert.

Der Addressables-Katalog (`catalog.bin`, Binärformat von Addressables 2.2) wird nur **erweitert**: neue Daten werden angehängt, der Header und die Label-Listen `Locale`/`Preload` werden auf erweiterte Kopien umgebogen. Alle Originaleinträge bleiben byte-identisch.

## Selbst bauen

Voraussetzungen:
- Python 3 mit `pip install UnityPy`
- ein beliebiger Unity-Editor (für Roslyn-Compiler und .NET-Runtime, getestet mit 2022.3)
- **unveränderte** Spieldateien (z. B. nach „Spieldateien auf Fehler überprüfen“)

```powershell
.\tools\build.ps1 `
  -OriginalAA "D:\SteamLibrary\steamapps\common\10 Million Pixels\10 Million Pixels_Data\StreamingAssets\aa" `
  -Managed    "D:\SteamLibrary\steamapps\common\10 Million Pixels\10 Million Pixels_Data\Managed" `
  -Python     "C:\Pfad\zu\python.exe"
```

Ergebnis: `dist\10MP_Deutsch.zip`

| Datei | Inhalt |
|---|---|
| `translations/de.json` | Übersetzung, nach Tabelle und Schlüssel |
| `mod/GermanLanguagePatch.cs` | Quellcode der Patch-DLL |
| `tools/build_bundles.py` | erzeugt die deutschen Bundles aus den englischen |
| `tools/catalog.py` | Leser für den binären Addressables-Katalog |
| `tools/patch_catalog.py` | ergänzt den Katalog um die deutschen Einträge |
| `tools/build.ps1` | baut alles und packt das Release-ZIP |
| `installer/` | Installations- und Deinstallationsskript |

## Rechtliches

- Ich besitze **keine Rechte** an *10 Million Pixels*. Das Spiel, sein Name, Logo, Grafiken, Musik, Originaltexte und Programmcode gehören BATTLE LAB bzw. den jeweiligen Rechteinhabern.
- Dies ist eine **inoffizielle Fan-Übersetzung**. Sie ist nicht mit BATTLE LAB verbunden und wird von ihnen weder unterstützt noch geprüft. Fragen und Fehlermeldungen zur Übersetzung bitte **hier** stellen, nicht beim Entwickler.
- Das **Repository** enthält nur eigene Inhalte: die deutsche Übersetzung, den Quellcode der Patch-DLL und die Build-/Installationsskripte. Es enthält **keine** Dateien des Spiels.
- Das **Release-ZIP** enthält Dateien, die aus Spieldateien abgeleitet sind (erweiterter Katalog, deutsche Sprachdateien im Format des Spiels). Sie funktionieren nur zusammen mit einer legal erworbenen Kopie des Spiels und ersetzen es nicht.
- Die Nutzung erfolgt **auf eigene Gefahr**. Vor der Installation wird ein Backup angelegt; `uninstall.bat` oder „Spieldateien auf Fehler überprüfen“ in Steam stellen den Originalzustand wieder her.
- **Lizenz:** Die eigenen Inhalte dieses Repositorys (Übersetzung, Quellcode, Skripte) stehen unter der [AGPL-3.0](LICENSE). Die Lizenz gilt nicht für das Spiel selbst.
- **An BATTLE LAB:** Wenn ihr mit diesem Projekt nicht einverstanden seid, meldet euch bitte über ein Issue – ich nehme es dann umgehend offline. Und falls ihr die Übersetzung offiziell übernehmen möchtet: sehr gerne.

---

## English

> **Unofficial fan project.** I hold no rights to *10 Million Pixels*. This project is not affiliated with, endorsed or reviewed by BATTLE LAB. All rights to the game belong to their respective owners. The repository contains only the German translation, the patch source code and scripts – no game files. If you are the rights holder and object to this project, please open an issue and it will be taken down promptly.

Unofficial German translation for *10 Million Pixels*, added as a fourth language (English, Japanese and Chinese stay intact).
Download the zip from Releases, run `install.bat`, then pick **Deutsch** in the settings. `uninstall.bat` restores the original files.
The approach (extra Addressables bundles, an appended binary catalog, and a small patch DLL loaded via `RuntimeInitializeOnLoads.json`) may be useful for adding languages to other Unity Localization games.
