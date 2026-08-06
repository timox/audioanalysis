# Organize-MediaFolders.ps1 — Regroupement des photos/vidéos (Windows)

Script PowerShell qui scanne un disque, identifie tous les dossiers contenant des
photos ou des vidéos, et les regroupe dans un dossier de destination unique.
Le nom de chaque sous-dossier de destination est la **concaténation du chemin
du dossier parent d'origine**.

## Principe

| Source | Destination |
|---|---|
| `C:\user\toto\image\anniv` | `D:\Destination\C_user_toto_image_anniv` |
| `C:\user\toto\videos\vacances` | `D:\Destination\C_user_toto_videos_vacances` |

La lettre du lecteur est conservée en préfixe (`C_...`) pour éviter les
collisions si vous scannez plusieurs disques.

## Utilisation

### 1. Dry run (simulation — mode par défaut, ne déplace RIEN)

```powershell
.\Organize-MediaFolders.ps1 -SourceRoot C:\ -Destination D:\Destination
```

Le dry run affiche et vérifie :

- la **longueur des chemins de destination** (alerte si > 240 caractères, limite Windows MAX_PATH)
- la **taille totale nécessaire** vs l'**espace libre** du disque de destination
- les **doublons potentiels** :
  - collisions de dossiers de destination (plusieurs sources → même cible)
  - fichiers identiques (même nom + même taille) présents dans plusieurs dossiers
- un **rapport CSV** complet : `MediaMove_Report.csv`

### 2. Exécution réelle (après vérification du rapport)

```powershell
.\Organize-MediaFolders.ps1 -SourceRoot C:\ -Destination D:\Destination -Execute
```

Le script refuse de s'exécuter si des chemins sont trop longs ou si l'espace
disque est insuffisant. Les collisions de noms de fichiers sont résolues par
suffixe (`photo_1.jpg`, `photo_2.jpg`, ...). Les échecs sont journalisés dans
`MediaMove_Errors.log`.

## Paramètres

| Paramètre | Défaut | Description |
|---|---|---|
| `-SourceRoot` | `C:\` | Racine du scan |
| `-Destination` | `D:\Destination` | Dossier de destination (créé si absent) |
| `-Execute` | désactivé | Sans ce switch : dry run uniquement |
| `-MinFilesPerFolder` | `1` | Nb minimum de médias pour retenir un dossier |
| `-ReportPath` | `.\MediaMove_Report.csv` | Chemin du rapport CSV |

## Extensions reconnues

- **Photos** : jpg, jpeg, png, gif, bmp, tif(f), webp, heic, heif, raw, cr2, cr3, nef, arw, dng, orf, rw2
- **Vidéos** : mp4, avi, mov, mkv, wmv, m4v, mpg, mpeg, flv, webm, 3gp, mts, m2ts, vob, ts

## Exclusions automatiques

`\Windows\`, `\Program Files\`, `\ProgramData\`, `\$Recycle.Bin\`,
`\System Volume Information\`, `\AppData\`, `\node_modules\`, `\.git\`
et le dossier de destination lui-même.

## Prérequis

- Windows PowerShell 5.1 ou PowerShell 7+
- Lancer en **administrateur** pour un scan complet de `C:\`
- Si l'exécution de scripts est bloquée :
  ```powershell
  powershell -ExecutionPolicy Bypass -File .\Organize-MediaFolders.ps1
  ```
