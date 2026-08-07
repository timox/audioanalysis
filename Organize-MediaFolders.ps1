<#
.SYNOPSIS
    Scanne un disque, identifie les dossiers contenant des photos ou des videos,
    puis les regroupe dans un dossier de destination unique en concatenant
    le chemin du dossier parent. Deduplication par hash pilotee par CSV.

.DESCRIPTION
    Exemple : les images trouvees dans  C:\user\toto\image\anniv
    seront deplacees vers                D:\Destination\C_user_toto_image_anniv

    Le script fonctionne en TROIS PASSES, toutes pilotees par le meme CSV
    (MediaMove_Files.csv) :

    PASSE 1 - SCAN (par defaut, aucun parametre special) :
       - Scanne le disque, ignore les fichiers plus petits que -MinFileSizeKB
         (evite de ramener les icones d'applications)
       - Calcule les destinations, longueurs de chemins, taille vs espace libre
       - Pre-detecte les CANDIDATS doublons (meme taille)
       - Genere le CSV fichier par fichier : MediaMove_Files.csv
         + un rapport par dossier : MediaMove_Report.csv

    PASSE 2 - VERIFICATION DOUBLONS : -VerifyDuplicates
       - Relit le CSV de la passe 1
       - Confirme les doublons par HASH, avec une strategie rapide :
           a) seuls les fichiers de MEME TAILLE sont candidats
           b) hash PARTIEL (64 Ko de tete, MD5) pour ecarter vite les faux positifs
           c) hash COMPLET (MD5) uniquement si les hash partiels coincident
       - MARQUE les doublons dans le CSV (colonnes FullHash, IsDuplicate,
         DuplicateGroup, Action) : un seul exemplaire garde Action=MOVE,
         les autres passent a Action=SKIP_DUPLICATE

    PASSE 3 - EXECUTION : -Execute
       - Relit le MEME CSV (verifie ou non) et ne transfere QUE les lignes
         Action=MOVE : un seul exemplaire de chaque doublon arrive
         dans la destination
       - -CopyMode pour COPIER au lieu de DEPLACER

.PARAMETER SourceRoot
    Racine du scan (par defaut : C:\). Utilise en passe 1 uniquement.

.PARAMETER Destination
    Dossier de destination (par defaut : D:\Destination).

.PARAMETER VerifyDuplicates
    Passe 2 : confirme les doublons par hash a partir du CSV et le met a jour.

.PARAMETER Execute
    Passe 3 : transfere les fichiers marques MOVE dans le CSV.

.PARAMETER CopyMode
    Avec -Execute : copie les fichiers au lieu de les deplacer.

.PARAMETER MinFileSizeKB
    Taille minimale (en Ko) pour retenir un fichier (defaut : 50).
    Evite de collecter icones, vignettes et caches d'applications.

.PARAMETER MinFilesPerFolder
    Nombre minimum de fichiers media pour qu'un dossier soit retenu (defaut : 1).

.PARAMETER FilesCsvPath
    CSV fichier par fichier, pivot des 3 passes (defaut : .\MediaMove_Files.csv)

.PARAMETER ReportPath
    Rapport CSV par dossier, genere en passe 1 (defaut : .\MediaMove_Report.csv)

.EXAMPLE
    # Passe 1 : scan + dry run
    .\Organize-MediaFolders.ps1 -SourceRoot C:\ -Destination D:\Destination

.EXAMPLE
    # Passe 2 : confirmation des doublons par hash (met a jour le CSV)
    .\Organize-MediaFolders.ps1 -VerifyDuplicates

.EXAMPLE
    # Passe 3 : copie dedoublonnee finale pilotee par le CSV
    .\Organize-MediaFolders.ps1 -Destination D:\Destination -Execute -CopyMode
#>

[CmdletBinding()]
param(
    [string]$SourceRoot        = 'C:\',
    [string]$Destination       = 'D:\Destination',
    [switch]$VerifyDuplicates,
    [switch]$Execute,
    [switch]$CopyMode,
    [int]   $MinFileSizeKB     = 50,
    [int]   $MinFilesPerFolder = 1,
    [string]$FilesCsvPath      = '.\MediaMove_Files.csv',
    [string]$ReportPath        = '.\MediaMove_Report.csv'
)

# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------

$PhotoExtensions = @('.jpg','.jpeg','.png','.gif','.bmp','.tif','.tiff','.webp',
                     '.heic','.heif','.raw','.cr2','.cr3','.nef','.arw','.dng','.orf','.rw2')
$VideoExtensions = @('.mp4','.avi','.mov','.mkv','.wmv','.m4v','.mpg','.mpeg',
                     '.flv','.webm','.3gp','.mts','.m2ts','.vob','.ts')
$MediaExtensions = $PhotoExtensions + $VideoExtensions

$ExcludedPathPatterns = @(
    '\Windows\', '\Program Files\', '\Program Files (x86)\', '\ProgramData\',
    '\$Recycle.Bin\', '\System Volume Information\', '\AppData\',
    '\node_modules\', '\.git\'
)

# Limite de securite pour la longueur des chemins Windows (MAX_PATH = 260)
$MaxPathWarning  = 240
# Taille du bloc lu pour le hash partiel
$PartialHashSize = 65536   # 64 Ko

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
    # C:\user\toto\image\anniv  ->  C_user_toto_image_anniv
    param([string]$FolderPath)
    $drive = ($FolderPath -split ':')[0]
    $rest  = $FolderPath.Substring([Math]::Min(3, $FolderPath.Length))
    $name  = ($drive + '_' + ($rest -replace '[\\/]', '_')).TrimEnd('_')
    foreach ($c in [IO.Path]::GetInvalidFileNameChars()) {
        $name = $name.Replace([string]$c, '_')
    }
    return ($name -replace '_{2,}', '_')
}

function Test-ExcludedPath {
    param([string]$Path)
    foreach ($pattern in $ExcludedPathPatterns) {
        if ($Path -like "*$pattern*") { return $true }
    }
    if ($Path -like "$Destination*") { return $true }
    return $false
}

function Get-PartialHash {
    # Hash MD5 des premiers octets seulement : tres rapide, suffit a ecarter
    # la grande majorite des faux candidats avant le hash complet.
    param([string]$Path, [int]$ByteCount = 65536)
    $md5 = [System.Security.Cryptography.MD5]::Create()
    $fs  = [IO.File]::OpenRead($Path)
    try {
        $buf  = New-Object byte[] $ByteCount
        $read = $fs.Read($buf, 0, $ByteCount)
        return ([BitConverter]::ToString($md5.ComputeHash($buf, 0, $read))) -replace '-', ''
    }
    finally {
        $fs.Dispose()
        $md5.Dispose()
    }
}

function Write-Banner {
    param([string]$Title)
    Write-Host ''
    Write-Host '==================================================================' -ForegroundColor Cyan
    Write-Host "  $Title" -ForegroundColor Cyan
    Write-Host '==================================================================' -ForegroundColor Cyan
}

# ==================================================================
# PASSE 2 : VERIFICATION DES DOUBLONS PAR HASH (-VerifyDuplicates)
# ==================================================================

if ($VerifyDuplicates) {
    Write-Banner 'PASSE 2 - CONFIRMATION DES DOUBLONS PAR HASH'

    if (-not (Test-Path $FilesCsvPath)) {
        Write-Host "ERREUR : CSV introuvable ($FilesCsvPath). Lancez d'abord la passe 1 (scan)." -ForegroundColor Red
        return
    }

    $rows = @(Import-Csv -Path $FilesCsvPath -Encoding UTF8)
    Write-Host ("  {0} fichiers charges depuis {1}" -f $rows.Count, $FilesCsvPath)

    # Reinitialise les marquages d'une eventuelle passe precedente
    foreach ($r in $rows) {
        $r.PartialHash    = ''
        $r.FullHash       = ''
        $r.IsDuplicate    = 'False'
        $r.DuplicateGroup = ''
        if ($r.Action -eq 'SKIP_DUPLICATE') { $r.Action = 'MOVE' }
    }

    # Etape a) : seuls les fichiers de meme taille peuvent etre identiques
    $sizeGroups = $rows | Group-Object SizeBytes | Where-Object { $_.Count -gt 1 }
    $candidates = @($sizeGroups | ForEach-Object { $_.Group })
    Write-Host ("  Candidats (meme taille)          : {0} fichiers dans {1} groupes" -f $candidates.Count, @($sizeGroups).Count)

    # Etape b) : hash partiel (64 Ko) sur les candidats uniquement
    $i = 0
    foreach ($r in $candidates) {
        $i++
        Write-Progress -Activity 'Hash partiel (64 Ko)' -Status $r.FileName -PercentComplete (100 * $i / [Math]::Max(1, $candidates.Count))
        try   { $r.PartialHash = Get-PartialHash -Path $r.SourcePath -ByteCount $PartialHashSize }
        catch { $r.PartialHash = "ERREUR:$($_.Exception.Message)" }
    }
    Write-Progress -Activity 'Hash partiel (64 Ko)' -Completed

    $partialGroups = $candidates |
        Where-Object { $_.PartialHash -and $_.PartialHash -notlike 'ERREUR*' } |
        Group-Object SizeBytes, PartialHash | Where-Object { $_.Count -gt 1 }
    $toFullHash = @($partialGroups | ForEach-Object { $_.Group })
    Write-Host ("  Restants apres hash partiel      : {0} fichiers dans {1} groupes" -f $toFullHash.Count, @($partialGroups).Count)

    # Etape c) : hash complet uniquement quand les hash partiels coincident
    $i = 0
    foreach ($r in $toFullHash) {
        $i++
        Write-Progress -Activity 'Hash complet (MD5)' -Status $r.FileName -PercentComplete (100 * $i / [Math]::Max(1, $toFullHash.Count))
        try   { $r.FullHash = (Get-FileHash -LiteralPath $r.SourcePath -Algorithm MD5 -ErrorAction Stop).Hash }
        catch { $r.FullHash = "ERREUR:$($_.Exception.Message)" }
    }
    Write-Progress -Activity 'Hash complet (MD5)' -Completed

    # Marquage : un seul exemplaire (premier chemin trie) garde Action=MOVE
    $dupGroups = $toFullHash |
        Where-Object { $_.FullHash -and $_.FullHash -notlike 'ERREUR*' } |
        Group-Object FullHash | Where-Object { $_.Count -gt 1 }

    $dupFiles = 0
    [long]$savedBytes = 0
    foreach ($g in $dupGroups) {
        $sorted = @($g.Group | Sort-Object SourcePath)
        $keeper = $sorted[0]
        $keeper.DuplicateGroup = $g.Name
        $keeper.IsDuplicate    = 'False'   # exemplaire conserve
        foreach ($dup in ($sorted | Select-Object -Skip 1)) {
            $dup.DuplicateGroup = $g.Name
            $dup.IsDuplicate    = 'True'
            $dup.Action         = 'SKIP_DUPLICATE'
            $dupFiles++
            $savedBytes += [long]$dup.SizeBytes
        }
    }

    $rows | Export-Csv -Path $FilesCsvPath -NoTypeInformation -Encoding UTF8

    Write-Host ''
    Write-Host ("  Doublons CONFIRMES : {0} groupes, {1} fichiers marques SKIP_DUPLICATE" -f @($dupGroups).Count, $dupFiles) -ForegroundColor Magenta
    Write-Host ("  Espace economise a la copie : {0}" -f (Format-Size $savedBytes)) -ForegroundColor Green
    Write-Host ("  CSV mis a jour : {0}" -f (Resolve-Path $FilesCsvPath)) -ForegroundColor Cyan
    Write-Host ''
    Write-Host '  Prochaine etape : verifier le CSV puis lancer la passe 3 :' -ForegroundColor Yellow
    Write-Host ("    .\Organize-MediaFolders.ps1 -Destination '{0}' -Execute" -f $Destination) -ForegroundColor Yellow
    return
}

# ==================================================================
# PASSE 3 : EXECUTION PILOTEE PAR LE CSV (-Execute)
# ==================================================================

if ($Execute) {
    $verb = if ($CopyMode) { 'COPIE' } else { 'DEPLACEMENT' }
    Write-Banner "PASSE 3 - $verb DEDOUBLONNE PILOTE PAR LE CSV"

    if (-not (Test-Path $FilesCsvPath)) {
        Write-Host "ERREUR : CSV introuvable ($FilesCsvPath). Lancez d'abord la passe 1 (scan)." -ForegroundColor Red
        return
    }

    $rows    = @(Import-Csv -Path $FilesCsvPath -Encoding UTF8)
    $toMove  = @($rows | Where-Object { $_.Action -eq 'MOVE' })
    $skipped = @($rows | Where-Object { $_.Action -eq 'SKIP_DUPLICATE' })

    # Avertit si la passe 2 n'a pas ete faite alors que des candidats existent
    $unverified = @($rows | Where-Object { $_.SizeCandidate -eq 'True' -and -not $_.FullHash -and -not $_.PartialHash })
    if ($unverified.Count -gt 0 -and $skipped.Count -eq 0) {
        Write-Host ("  ATTENTION : {0} candidats doublons non verifies par hash." -f $unverified.Count) -ForegroundColor Yellow
        Write-Host '  Conseil : lancez d''abord  .\Organize-MediaFolders.ps1 -VerifyDuplicates' -ForegroundColor Yellow
    }

    [long]$totalSize = 0
    foreach ($r in $toMove) { $totalSize += [long]$r.SizeBytes }

    Write-Host ("  A transferer : {0} fichiers ({1})" -f $toMove.Count, (Format-Size $totalSize))
    Write-Host ("  Ignores (doublons confirmes) : {0} fichiers" -f $skipped.Count) -ForegroundColor Magenta

    # Garde-fous : longueur de chemin et espace libre
    $tooLong = @($toMove | Where-Object { [int]$_.DestPathLength -gt $MaxPathWarning })
    if ($tooLong) {
        Write-Host ("  ARRET : {0} chemins de destination depassent {1} caracteres." -f $tooLong.Count, $MaxPathWarning) -ForegroundColor Red
        $tooLong | Select-Object -First 10 | ForEach-Object {
            Write-Host ("    [{0} car.] {1}" -f $_.DestPathLength, $_.DestinationPath) -ForegroundColor Red
        }
        return
    }
    $driveInfo = Get-PSDrive -Name (($Destination -split ':')[0]) -ErrorAction SilentlyContinue
    if ($driveInfo -and $totalSize -gt $driveInfo.Free) {
        Write-Host ("  ARRET : espace insuffisant ({0} requis, {1} libre)." -f (Format-Size $totalSize), (Format-Size $driveInfo.Free)) -ForegroundColor Red
        return
    }

    if (-not (Test-Path $Destination)) {
        New-Item -Path $Destination -ItemType Directory -Force | Out-Null
        Write-Host ("  Dossier de destination cree : {0}" -f $Destination) -ForegroundColor Green
    }

    $moved = 0; $renamed = 0; $errors = 0
    $logPath = Join-Path (Split-Path $FilesCsvPath -Parent) 'MediaMove_Errors.log'
    $i = 0

    foreach ($r in $toMove) {
        $i++
        Write-Progress -Activity $verb -Status $r.FileName -PercentComplete (100 * $i / [Math]::Max(1, $toMove.Count))

        if (-not (Test-Path $r.DestinationFolder)) {
            New-Item -Path $r.DestinationFolder -ItemType Directory -Force | Out-Null
        }
        $target = $r.DestinationPath
        try {
            # Collision de nom dans la destination : suffixe _1, _2, ...
            if (Test-Path -LiteralPath $target) {
                $base = [IO.Path]::GetFileNameWithoutExtension($r.FileName)
                $ext  = [IO.Path]::GetExtension($r.FileName)
                $n    = 1
                do {
                    $target = Join-Path $r.DestinationFolder ("{0}_{1}{2}" -f $base, $n, $ext)
                    $n++
                } while (Test-Path -LiteralPath $target)
                $renamed++
            }
            if ($CopyMode) {
                Copy-Item -LiteralPath $r.SourcePath -Destination $target -ErrorAction Stop
            } else {
                Move-Item -LiteralPath $r.SourcePath -Destination $target -ErrorAction Stop
            }
            $moved++
        }
        catch {
            $errors++
            ("[{0}] ECHEC {1} -> {2} : {3}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'),
                $r.SourcePath, $target, $_.Exception.Message) |
                Add-Content -Path $logPath -Encoding UTF8
        }
    }
    Write-Progress -Activity $verb -Completed

    Write-Host ''
    Write-Host '==================================================================' -ForegroundColor Green
    Write-Host ("  TERMINE : {0} fichiers transferes, {1} renommes (collision)," -f $moved, $renamed) -ForegroundColor Green
    Write-Host ("            {0} doublons ignores, {1} erreurs." -f $skipped.Count, $errors) -ForegroundColor Green
    if ($errors -gt 0) {
        Write-Host ("  Journal des erreurs : {0}" -f $logPath) -ForegroundColor Red
    }
    Write-Host '==================================================================' -ForegroundColor Green
    return
}

# ==================================================================
# PASSE 1 : SCAN + DRY RUN (mode par defaut)
# ==================================================================

Write-Banner 'PASSE 1 - SCAN + DRY RUN (aucun fichier deplace)'
Write-Host "  Source        : $SourceRoot"
Write-Host "  Destination   : $Destination"
Write-Host ("  Taille minimale : {0} Ko (fichiers plus petits ignores)" -f $MinFileSizeKB)
Write-Host ''

Write-Host '[1/4] Scan du disque en cours (peut prendre plusieurs minutes)...' -ForegroundColor Yellow

$minBytes = [long]$MinFileSizeKB * 1KB
$mediaFiles = Get-ChildItem -Path $SourceRoot -Recurse -File -Force -ErrorAction SilentlyContinue |
    Where-Object {
        $_.Length -ge $minBytes -and
        $MediaExtensions -contains $_.Extension.ToLower() -and
        -not (Test-ExcludedPath $_.FullName)
    }

if (-not $mediaFiles) {
    Write-Host 'Aucun fichier media trouve. Fin.' -ForegroundColor Red
    return
}
Write-Host ("      {0} fichiers media retenus (>= {1} Ko)." -f $mediaFiles.Count, $MinFileSizeKB) -ForegroundColor Green

Write-Host '[2/4] Regroupement par dossier parent...' -ForegroundColor Yellow

$groups = $mediaFiles | Group-Object DirectoryName |
    Where-Object { $_.Count -ge $MinFilesPerFolder }

# Tailles presentes plusieurs fois -> candidats doublons (a confirmer en passe 2)
$dupSizes = @{}
foreach ($g in ($mediaFiles | Group-Object Length | Where-Object { $_.Count -gt 1 })) {
    $dupSizes[[long]$g.Name] = $true
}

$folderPlan = @()
$fileRows   = New-Object System.Collections.Generic.List[object]

foreach ($g in $groups) {
    $destName   = Get-DestinationFolderName -FolderPath $g.Name
    $destFolder = Join-Path $Destination $destName
    $size       = ($g.Group | Measure-Object Length -Sum).Sum
    $maxLen     = 0

    foreach ($f in $g.Group) {
        $destPath = Join-Path $destFolder $f.Name
        if ($destPath.Length -gt $maxLen) { $maxLen = $destPath.Length }
        $fileRows.Add([PSCustomObject]@{
            SourcePath        = $f.FullName
            SourceFolder      = $g.Name
            FileName          = $f.Name
            SizeBytes         = $f.Length
            DestinationFolder = $destFolder
            DestinationPath   = $destPath
            DestPathLength    = $destPath.Length
            SizeCandidate     = [bool]$dupSizes[[long]$f.Length]   # doublon POTENTIEL (meme taille)
            PartialHash       = ''
            FullHash          = ''
            IsDuplicate       = 'False'
            DuplicateGroup    = ''
            Action            = 'MOVE'
        })
    }

    $folderPlan += [PSCustomObject]@{
        SourceFolder      = $g.Name
        DestinationFolder = $destFolder
        FileCount         = $g.Count
        SizeBytes         = $size
        SizeReadable      = Format-Size $size
        DestPathLength    = $destFolder.Length
        MaxFullPathLength = $maxLen
        PathTooLong       = ($maxLen -gt $MaxPathWarning)
    }
}

Write-Host ("      {0} dossiers contenant des medias." -f @($folderPlan).Count) -ForegroundColor Green

Write-Host '[3/4] Analyse : longueurs de chemins, espace requis, candidats doublons...' -ForegroundColor Yellow

# --- Chemins trop longs -------------------------------------------
$tooLong = @($folderPlan | Where-Object PathTooLong)
if ($tooLong) {
    Write-Host ''
    Write-Host ("  ATTENTION : {0} destination(s) depassent {1} caracteres :" -f $tooLong.Count, $MaxPathWarning) -ForegroundColor Red
    $tooLong | ForEach-Object {
        Write-Host ("    [{0} car.] {1}" -f $_.MaxFullPathLength, $_.DestinationFolder) -ForegroundColor Red
    }
}

# --- Taille totale vs espace disponible ----------------------------
$totalSize = ($folderPlan | Measure-Object SizeBytes -Sum).Sum
$destDrive = ($Destination -split ':')[0] + ':'
$driveInfo = Get-PSDrive -Name $destDrive.TrimEnd(':') -ErrorAction SilentlyContinue

Write-Host ''
Write-Host ("  Taille totale a transferer : {0}" -f (Format-Size $totalSize)) -ForegroundColor Cyan
if ($driveInfo) {
    Write-Host ("  Espace libre sur {0}        : {1}" -f $destDrive, (Format-Size $driveInfo.Free)) -ForegroundColor Cyan
    if ($totalSize -gt $driveInfo.Free) {
        Write-Host '  ERREUR : espace insuffisant sur le disque de destination !' -ForegroundColor Red
    } else {
        Write-Host ("  OK : il restera {0} apres transfert." -f (Format-Size ($driveInfo.Free - $totalSize))) -ForegroundColor Green
    }
} else {
    Write-Host "  Impossible de lire l'espace libre du lecteur $destDrive" -ForegroundColor Yellow
}

# --- Collisions de dossiers de destination -------------------------
$folderCollisions = $folderPlan | Group-Object DestinationFolder | Where-Object { $_.Count -gt 1 }
if ($folderCollisions) {
    Write-Host ''
    Write-Host '  COLLISIONS de dossiers de destination (plusieurs sources -> meme cible) :' -ForegroundColor Magenta
    foreach ($c in $folderCollisions) {
        Write-Host ("    Cible : {0}" -f $c.Name) -ForegroundColor Magenta
        $c.Group | ForEach-Object { Write-Host ("      <- {0}" -f $_.SourceFolder) }
    }
}

# --- Candidats doublons (meme taille, a confirmer par hash) --------
$candCount = @($fileRows | Where-Object { $_.SizeCandidate }).Count
[long]$candBytes = 0
foreach ($r in ($fileRows | Where-Object { $_.SizeCandidate })) { $candBytes += [long]$r.SizeBytes }
Write-Host ''
if ($candCount -gt 0) {
    Write-Host ("  CANDIDATS doublons (meme taille) : {0} fichiers ({1})" -f $candCount, (Format-Size $candBytes)) -ForegroundColor Magenta
    Write-Host '  -> A CONFIRMER par hash avec la passe 2 : -VerifyDuplicates' -ForegroundColor Magenta
} else {
    Write-Host '  Aucun candidat doublon detecte.' -ForegroundColor Green
}

Write-Host '[4/4] Generation des CSV...' -ForegroundColor Yellow

$fileRows | Export-Csv -Path $FilesCsvPath -NoTypeInformation -Encoding UTF8
$folderPlan | Sort-Object SizeBytes -Descending |
    Export-Csv -Path $ReportPath -NoTypeInformation -Encoding UTF8

Write-Host ''
Write-Host ("  CSV pivot (fichier par fichier) : {0}" -f (Resolve-Path $FilesCsvPath)) -ForegroundColor Cyan
Write-Host ("  Rapport par dossier             : {0}" -f (Resolve-Path $ReportPath)) -ForegroundColor Cyan

Write-Host ''
Write-Host '==================================================================' -ForegroundColor Yellow
Write-Host '  DRY RUN termine - AUCUN fichier n''a ete deplace.' -ForegroundColor Yellow
Write-Host '  Etapes suivantes :' -ForegroundColor Yellow
Write-Host '    2) Confirmer les doublons par hash (met a jour le CSV) :' -ForegroundColor Yellow
Write-Host '         .\Organize-MediaFolders.ps1 -VerifyDuplicates' -ForegroundColor Yellow
Write-Host ("    3) Transfert dedoublonne pilote par le CSV :") -ForegroundColor Yellow
Write-Host ("         .\Organize-MediaFolders.ps1 -Destination '{0}' -Execute" -f $Destination) -ForegroundColor Yellow
Write-Host '       (ajouter -CopyMode pour copier au lieu de deplacer)' -ForegroundColor Yellow
Write-Host '==================================================================' -ForegroundColor Yellow
