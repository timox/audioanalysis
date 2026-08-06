<#
.SYNOPSIS
    Scanne un disque, identifie les dossiers contenant des photos ou des videos,
    puis les regroupe dans un dossier de destination unique en concatenant
    le chemin du dossier parent.

.DESCRIPTION
    Exemple : les images trouvees dans  C:\user\toto\image\anniv
    seront deplacees vers                D:\Destination\C_user_toto_image_anniv

    Le script fonctionne en deux temps :

    1. DRY RUN (par defaut) : aucun fichier n'est deplace.
       - Liste tous les dossiers contenant des medias
       - Calcule le nom et la LONGUEUR du chemin de destination (alerte si > 240 caracteres)
       - Calcule la TAILLE totale necessaire et la compare a l'espace libre du disque cible
       - Detecte les DOUBLONS potentiels :
           a) collisions de noms de dossiers de destination
           b) fichiers identiques (meme nom + meme taille) presents dans plusieurs dossiers
       - Genere un rapport CSV du plan de deplacement

    2. EXECUTION REELLE : relancer avec -Execute pour deplacer effectivement les fichiers.

.PARAMETER SourceRoot
    Racine du scan (par defaut : C:\)

.PARAMETER Destination
    Dossier de destination (par defaut : D:\Destination). Cree s'il n'existe pas.
    Doit etre vide (ou inexistant) lors de la premiere execution reelle.

.PARAMETER Execute
    Sans ce switch, le script fait uniquement le DRY RUN (simulation).

.PARAMETER MinFilesPerFolder
    Nombre minimum de fichiers media pour qu'un dossier soit retenu (defaut : 1).

.PARAMETER ReportPath
    Chemin du rapport CSV du dry run (defaut : .\MediaMove_Report.csv)

.EXAMPLE
    # Simulation (recommande en premier)
    .\Organize-MediaFolders.ps1 -SourceRoot C:\ -Destination D:\Destination

.EXAMPLE
    # Deplacement reel apres verification du rapport
    .\Organize-MediaFolders.ps1 -SourceRoot C:\ -Destination D:\Destination -Execute
#>

[CmdletBinding()]
param(
    [string]$SourceRoot        = 'C:\',
    [string]$Destination       = 'D:\Destination',
    [switch]$Execute,
    [int]   $MinFilesPerFolder = 1,
    [string]$ReportPath        = '.\MediaMove_Report.csv'
)

# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------

# Extensions considerees comme "media"
$PhotoExtensions = @('.jpg','.jpeg','.png','.gif','.bmp','.tif','.tiff','.webp',
                     '.heic','.heif','.raw','.cr2','.cr3','.nef','.arw','.dng','.orf','.rw2')
$VideoExtensions = @('.mp4','.avi','.mov','.mkv','.wmv','.m4v','.mpg','.mpeg',
                     '.flv','.webm','.3gp','.mts','.m2ts','.vob','.ts')
$MediaExtensions = $PhotoExtensions + $VideoExtensions

# Dossiers systeme / techniques a exclure du scan
$ExcludedPathPatterns = @(
    '\Windows\', '\Program Files\', '\Program Files (x86)\', '\ProgramData\',
    '\$Recycle.Bin\', '\System Volume Information\', '\AppData\',
    '\node_modules\', '\.git\'
)

# Limite de securite pour la longueur des chemins Windows (MAX_PATH = 260)
$MaxPathWarning = 240

# ------------------------------------------------------------------
# Fonctions
# ------------------------------------------------------------------

function Format-Size {
    param([long]$Bytes)
    if ($Bytes -ge 1GB) { return ('{0:N2} Go' -f ($Bytes / 1GB)) }
    if ($Bytes -ge 1MB) { return ('{0:N2} Mo' -f ($Bytes / 1MB)) }
    if ($Bytes -ge 1KB) { return ('{0:N2} Ko' -f ($Bytes / 1KB)) }
    return "$Bytes octets"
}

function Get-DestinationFolderName {
    <#
        Transforme  C:\user\toto\image\anniv  en  C_user_toto_image_anniv
        - la lettre de lecteur est conservee en prefixe pour eviter les collisions entre disques
        - les caracteres interdits dans un nom de dossier sont remplaces par '_'
    #>
    param([string]$FolderPath)

    $drive = ($FolderPath -split ':')[0]                   # "C"
    $rest  = $FolderPath.Substring([Math]::Min(3, $FolderPath.Length))  # enleve "C:\"
    $name  = ($drive + '_' + ($rest -replace '[\\/]', '_')).TrimEnd('_')

    # Nettoyage des caracteres invalides pour un nom de dossier
    foreach ($c in [IO.Path]::GetInvalidFileNameChars()) {
        $name = $name.Replace([string]$c, '_')
    }
    # Compacte les '_' multiples
    $name = $name -replace '_{2,}', '_'
    return $name
}

function Test-ExcludedPath {
    param([string]$Path)
    foreach ($pattern in $ExcludedPathPatterns) {
        if ($Path -like "*$pattern*") { return $true }
    }
    # Exclut aussi le dossier de destination lui-meme
    if ($Path -like "$Destination*") { return $true }
    return $false
}

# ------------------------------------------------------------------
# Phase 1 : SCAN
# ------------------------------------------------------------------

$mode = if ($Execute) { 'EXECUTION REELLE' } else { 'DRY RUN (simulation)' }
Write-Host ''
Write-Host '==================================================================' -ForegroundColor Cyan
Write-Host "  ORGANISATION DES MEDIAS - $mode" -ForegroundColor Cyan
Write-Host '==================================================================' -ForegroundColor Cyan
Write-Host "  Source      : $SourceRoot"
Write-Host "  Destination : $Destination"
Write-Host ''

Write-Host "[1/4] Scan du disque en cours (peut prendre plusieurs minutes)..." -ForegroundColor Yellow

$mediaFiles = Get-ChildItem -Path $SourceRoot -Recurse -File -Force -ErrorAction SilentlyContinue |
    Where-Object {
        $MediaExtensions -contains $_.Extension.ToLower() -and
        -not (Test-ExcludedPath $_.FullName)
    }

if (-not $mediaFiles) {
    Write-Host 'Aucun fichier media trouve. Fin.' -ForegroundColor Red
    return
}

Write-Host ("      {0} fichiers media trouves." -f $mediaFiles.Count) -ForegroundColor Green

# ------------------------------------------------------------------
# Phase 2 : REGROUPEMENT PAR DOSSIER PARENT
# ------------------------------------------------------------------

Write-Host '[2/4] Regroupement par dossier parent...' -ForegroundColor Yellow

$groups = $mediaFiles | Group-Object DirectoryName |
    Where-Object { $_.Count -ge $MinFilesPerFolder }

$plan = foreach ($g in $groups) {
    $destName   = Get-DestinationFolderName -FolderPath $g.Name
    $destFolder = Join-Path $Destination $destName
    $size       = ($g.Group | Measure-Object Length -Sum).Sum

    # Longueur maximale reelle : chemin du dossier destination + nom de fichier le plus long
    $longestFile = ($g.Group | Sort-Object { $_.Name.Length } -Descending | Select-Object -First 1).Name
    $maxFullPath = (Join-Path $destFolder $longestFile).Length

    [PSCustomObject]@{
        SourceFolder      = $g.Name
        DestinationFolder = $destFolder
        FileCount         = $g.Count
        SizeBytes         = $size
        SizeReadable      = Format-Size $size
        DestPathLength    = $destFolder.Length
        MaxFullPathLength = $maxFullPath
        PathTooLong       = ($maxFullPath -gt $MaxPathWarning)
        Files             = $g.Group
    }
}

Write-Host ("      {0} dossiers contenant des medias." -f @($plan).Count) -ForegroundColor Green

# ------------------------------------------------------------------
# Phase 3 : ANALYSE DRY RUN (longueurs, taille, doublons)
# ------------------------------------------------------------------

Write-Host '[3/4] Analyse : longueurs de chemins, espace requis, doublons...' -ForegroundColor Yellow

# --- a) Chemins trop longs -----------------------------------------
$tooLong = @($plan | Where-Object PathTooLong)
if ($tooLong) {
    Write-Host ''
    Write-Host ("  ATTENTION : {0} destination(s) depassent {1} caracteres :" -f $tooLong.Count, $MaxPathWarning) -ForegroundColor Red
    $tooLong | ForEach-Object {
        Write-Host ("    [{0} car.] {1}" -f $_.MaxFullPathLength, $_.DestinationFolder) -ForegroundColor Red
    }
}

# --- b) Taille totale vs espace disponible -------------------------
$totalSize  = ($plan | Measure-Object SizeBytes -Sum).Sum
$destDrive  = ($Destination -split ':')[0] + ':'
$driveInfo  = Get-PSDrive -Name $destDrive.TrimEnd(':') -ErrorAction SilentlyContinue
$freeSpace  = if ($driveInfo) { $driveInfo.Free } else { $null }

Write-Host ''
Write-Host ("  Taille totale a deplacer : {0}" -f (Format-Size $totalSize)) -ForegroundColor Cyan
if ($null -ne $freeSpace) {
    Write-Host ("  Espace libre sur {0}      : {1}" -f $destDrive, (Format-Size $freeSpace)) -ForegroundColor Cyan
    if ($totalSize -gt $freeSpace) {
        Write-Host '  ERREUR : espace insuffisant sur le disque de destination !' -ForegroundColor Red
    } else {
        Write-Host ("  OK : il restera {0} apres deplacement." -f (Format-Size ($freeSpace - $totalSize))) -ForegroundColor Green
    }
} else {
    Write-Host "  Impossible de lire l'espace libre du lecteur $destDrive" -ForegroundColor Yellow
}

# --- c) Doublons : collisions de dossiers de destination -----------
$folderCollisions = $plan | Group-Object DestinationFolder | Where-Object { $_.Count -gt 1 }
if ($folderCollisions) {
    Write-Host ''
    Write-Host '  COLLISIONS de dossiers de destination (plusieurs sources -> meme cible) :' -ForegroundColor Magenta
    foreach ($c in $folderCollisions) {
        Write-Host ("    Cible : {0}" -f $c.Name) -ForegroundColor Magenta
        $c.Group | ForEach-Object { Write-Host ("      <- {0}" -f $_.SourceFolder) }
    }
}

# --- d) Doublons : fichiers identiques (nom + taille) --------------
$fileDuplicates = $mediaFiles | Group-Object Name, Length | Where-Object { $_.Count -gt 1 }
if ($fileDuplicates) {
    Write-Host ''
    Write-Host ("  DOUBLONS potentiels : {0} groupe(s) de fichiers identiques (meme nom + meme taille) :" -f @($fileDuplicates).Count) -ForegroundColor Magenta
    $shown = 0
    foreach ($d in $fileDuplicates) {
        if ($shown -ge 20) {
            Write-Host ("    ... et {0} autres groupes (voir le rapport CSV)." -f (@($fileDuplicates).Count - 20)) -ForegroundColor DarkGray
            break
        }
        Write-Host ("    {0} ({1}) present {2} fois :" -f $d.Group[0].Name, (Format-Size $d.Group[0].Length), $d.Count) -ForegroundColor Magenta
        $d.Group | ForEach-Object { Write-Host ("      - {0}" -f $_.DirectoryName) }
        $shown++
    }
} else {
    Write-Host ''
    Write-Host '  Aucun doublon detecte (nom + taille).' -ForegroundColor Green
}

# --- Rapport CSV ---------------------------------------------------
$plan | Select-Object SourceFolder, DestinationFolder, FileCount, SizeBytes, SizeReadable,
                      DestPathLength, MaxFullPathLength, PathTooLong |
    Sort-Object -Property SizeBytes -Descending |
    Export-Csv -Path $ReportPath -NoTypeInformation -Encoding UTF8

Write-Host ''
Write-Host ("  Rapport detaille : {0}" -f (Resolve-Path $ReportPath)) -ForegroundColor Cyan

# ------------------------------------------------------------------
# Phase 4 : DEPLACEMENT (uniquement avec -Execute)
# ------------------------------------------------------------------

if (-not $Execute) {
    Write-Host ''
    Write-Host '==================================================================' -ForegroundColor Yellow
    Write-Host '  DRY RUN termine - AUCUN fichier n''a ete deplace.' -ForegroundColor Yellow
    Write-Host '  Verifiez le rapport CSV puis relancez avec -Execute pour agir :' -ForegroundColor Yellow
    Write-Host ("    .\Organize-MediaFolders.ps1 -SourceRoot '{0}' -Destination '{1}' -Execute" -f $SourceRoot, $Destination) -ForegroundColor Yellow
    Write-Host '==================================================================' -ForegroundColor Yellow
    return
}

# Garde-fous avant execution reelle
if ($tooLong) {
    Write-Host 'ARRET : des chemins de destination sont trop longs. Corrigez avant de relancer.' -ForegroundColor Red
    return
}
if ($null -ne $freeSpace -and $totalSize -gt $freeSpace) {
    Write-Host 'ARRET : espace disque insuffisant sur la destination.' -ForegroundColor Red
    return
}

if (-not (Test-Path $Destination)) {
    New-Item -Path $Destination -ItemType Directory -Force | Out-Null
    Write-Host ("Dossier de destination cree : {0}" -f $Destination) -ForegroundColor Green
} elseif (Get-ChildItem $Destination -Force -ErrorAction SilentlyContinue) {
    Write-Host "ATTENTION : le dossier de destination n'est pas vide. Les fichiers en conflit seront renommes." -ForegroundColor Yellow
}

Write-Host '[4/4] Deplacement des fichiers...' -ForegroundColor Yellow

$moved = 0; $renamed = 0; $errors = 0
$logPath = Join-Path (Split-Path $ReportPath -Parent) 'MediaMove_Errors.log'

foreach ($entry in $plan) {
    if (-not (Test-Path $entry.DestinationFolder)) {
        New-Item -Path $entry.DestinationFolder -ItemType Directory -Force | Out-Null
    }
    foreach ($file in $entry.Files) {
        $target = Join-Path $entry.DestinationFolder $file.Name
        try {
            # Gestion des collisions de noms : suffixe _1, _2, ...
            if (Test-Path $target) {
                $base = [IO.Path]::GetFileNameWithoutExtension($file.Name)
                $ext  = $file.Extension
                $i    = 1
                do {
                    $target = Join-Path $entry.DestinationFolder ("{0}_{1}{2}" -f $base, $i, $ext)
                    $i++
                } while (Test-Path $target)
                $renamed++
            }
            Move-Item -LiteralPath $file.FullName -Destination $target -ErrorAction Stop
            $moved++
        }
        catch {
            $errors++
            ("[{0}] ECHEC {1} -> {2} : {3}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'),
                $file.FullName, $target, $_.Exception.Message) |
                Add-Content -Path $logPath -Encoding UTF8
        }
    }
    Write-Host ("  OK  {0}  ({1} fichiers)" -f $entry.DestinationFolder, $entry.FileCount) -ForegroundColor Green
}

Write-Host ''
Write-Host '==================================================================' -ForegroundColor Green
Write-Host ("  TERMINE : {0} fichiers deplaces, {1} renommes (collision), {2} erreurs." -f $moved, $renamed, $errors) -ForegroundColor Green
if ($errors -gt 0) {
    Write-Host ("  Voir le journal des erreurs : {0}" -f $logPath) -ForegroundColor Red
}
Write-Host '=================================================================='  -ForegroundColor Green
