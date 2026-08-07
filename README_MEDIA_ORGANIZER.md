# Organize-MediaFolders.ps1 — Regroupement des photos/vidéos (Windows)

Script PowerShell qui scanne un disque, identifie tous les dossiers contenant des
photos ou des vidéos, et les regroupe dans un dossier de destination unique.
Le nom de chaque sous-dossier de destination est la **concaténation du chemin
du dossier parent d'origine**. La déduplication par hash est pilotée par un CSV.

## Principe

| Source | Destination |
|---|---|
| `C:\user\toto\image\anniv` | `D:\Destination\C_user_toto_image_anniv` |
| `C:\user\toto\videos\vacances` | `D:\Destination\C_user_toto_videos_vacances` |

La lettre du lecteur est conservée en préfixe (`C_...`) pour éviter les
collisions si vous scannez plusieurs disques.

## Workflow en 3 passes (pilotées par le même CSV)

Le fichier **`MediaMove_Files.csv`** (une ligne par fichier) est le pivot :
généré en passe 1, enrichi en passe 2, consommé en passe 3. Vous pouvez
l'inspecter et le corriger à la main entre chaque passe.

### Passe 1 — Scan + dry run (ne déplace RIEN)

```powershell
.\Organize-MediaFolders.ps1 -SourceRoot C:\ -Destination D:\Destination
```

- Ignore les fichiers < `-MinFileSizeKB` (défaut **50 Ko**) pour ne pas
  ramener les icônes et vignettes d'applications
- Vérifie la **longueur des chemins de destination** (alerte si > 240 caractères)
- Compare la **taille totale nécessaire** à l'**espace libre** du disque cible
- Pré-détecte les **candidats doublons** (fichiers de même taille)
- Génère `MediaMove_Files.csv` (pivot) + `MediaMove_Report.csv` (synthèse par dossier)

### Passe 2 — Confirmation des doublons par hash

```powershell
.\Organize-MediaFolders.ps1 -VerifyDuplicates
```

Stratégie rapide et efficace :

1. Seuls les fichiers de **même taille** sont candidats (les autres ne sont jamais lus)
2. **Hash partiel** — MD5 des 64 premiers Ko — pour écarter très vite les faux positifs
3. **Hash complet** (MD5) uniquement quand les hash partiels coïncident

Les doublons confirmés sont **marqués dans le CSV** : colonnes `FullHash`,
`IsDuplicate`, `DuplicateGroup` et `Action`. Un seul exemplaire par groupe
garde `Action=MOVE` ; les autres passent à `Action=SKIP_DUPLICATE`.

### Passe 3 — Transfert dédoublonné final

```powershell
# Déplacement
.\Organize-MediaFolders.ps1 -Destination D:\Destination -Execute

# Ou copie (les originaux restent en place)
.\Organize-MediaFolders.ps1 -Destination D:\Destination -Execute -CopyMode
```

- Relit le **même CSV** et ne transfère que les lignes `Action=MOVE` :
  **un seul exemplaire** de chaque doublon arrive dans la destination
- Refuse de démarrer si des chemins sont trop longs ou si l'espace manque
- Avertit si la passe 2 n'a pas été faite alors que des candidats existent
- Collisions de noms résolues par suffixe (`photo_1.jpg`, ...) ;
  échecs journalisés dans `MediaMove_Errors.log`

## Paramètres

| Paramètre | Défaut | Description |
|---|---|---|
| `-SourceRoot` | `C:\` | Racine du scan (passe 1) |
| `-Destination` | `D:\Destination` | Dossier de destination |
| `-VerifyDuplicates` | — | Passe 2 : confirme les doublons par hash |
| `-Execute` | — | Passe 3 : transfère selon le CSV |
| `-CopyMode` | — | Avec `-Execute` : copie au lieu de déplacer |
| `-MinFileSizeKB` | `50` | Taille minimale d'un fichier (anti-icônes) |
| `-MinFilesPerFolder` | `1` | Nb minimum de médias pour retenir un dossier |
| `-FilesCsvPath` | `.\MediaMove_Files.csv` | CSV pivot des 3 passes |
| `-ReportPath` | `.\MediaMove_Report.csv` | Rapport par dossier (passe 1) |

## Colonnes du CSV pivot (`MediaMove_Files.csv`)

| Colonne | Rôle |
|---|---|
| `SourcePath`, `FileName`, `SizeBytes` | Identité du fichier |
| `DestinationFolder`, `DestinationPath`, `DestPathLength` | Cible calculée |
| `SizeCandidate` | `True` = doublon *potentiel* (même taille qu'un autre) |
| `PartialHash`, `FullHash` | Remplis par la passe 2 |
| `IsDuplicate`, `DuplicateGroup` | Doublon *confirmé* + identifiant de groupe (hash) |
| `Action` | `MOVE` (transféré) ou `SKIP_DUPLICATE` (ignoré en passe 3) |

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
