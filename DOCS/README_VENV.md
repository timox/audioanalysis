# GUIDE ENVIRONNEMENT VIRTUEL ET DÉPENDANCES

## Problème résolu

Votre système d'analyse audio utilise un **environnement virtuel Python** (`audio_analysis_env/`) pour isoler les dépendances spécifiques comme `librosa` et `numpy` qui peuvent causer des conflits.

## Deux modes de fonctionnement

### 1. Mode Simplifié (par défaut)
- **Dépendances** : Aucune (juste Python standard)
- **Bibliothèques** : `wave`, `math`, `json`, `pathlib`
- **Fonctionnalités** : Comparaison de niveau, dynamique, métadonnées
- **Avantage** : Fonctionne partout, pas de problème de version

### 2. Mode Avancé (avec venv)
- **Dépendances** : `librosa`, `numpy`, `scipy`, `matplotlib`
- **Fonctionnalités** : Analyse spectrale multi-bandes, FFT, corrélations
- **Avantage** : Analyses très détaillées par bandes de fréquences

## Activation de l'environnement virtuel

### Méthode 1 : Manuelle
```bash
# Activation
source audio_analysis_env/bin/activate

# Vérification
which python3
# Doit afficher : /home/timo/audio_analysis/audio_analysis_env/bin/python3

# Lancement du meta-lanceur
python3 ultimate_audio_launcher.py

# Désactivation (quand terminé)
deactivate
```

### Méthode 2 : Script automatique
```bash
# Utilisation du script launchvenv
source audio_analysis_env/bin/activate && python3 ultimate_audio_launcher.py
```

## Détection automatique dans le meta-lanceur

Le meta-lanceur détecte automatiquement l'environnement :

```
⚠️ ATTENTION: Environnement virtuel non activé
💡 Pour activer: source audio_analysis_env/bin/activate
📝 Ou voir le fichier 'launchvenv' pour les instructions

⚠️ Analyseur avancé non disponible - utilisation de la version simplifiée
✅ Analyseur simplifié chargé

🔍 Types de comparaison disponibles (MODE SIMPLIFIÉ):
  1. 📊 Comparaison de deux fichiers
  2. 📂 Analyse complète du projet
```

**Avec venv activé :**
```
✅ Analyseur avancé (librosa) disponible

🔍 Types de comparaison disponibles (MODE AVANCÉ):
  1. 🎵 Stems → Master (traitements de mastering)
  2. 🎯 Master → Référence (qualité et style)  
  3. 🔀 Comparaison complète (stems/master/référence)
  4. 📊 Analyse par bandes personnalisée
```

## Comparaison des fonctionnalités

| Fonctionnalité | Mode Simplifié | Mode Avancé |
|----------------|----------------|-------------|
| Niveau RMS/Peak | ✅ | ✅ |
| Range dynamique | ✅ | ✅ |
| Détection silences | ✅ | ✅ |
| Métadonnées WAV | ✅ | ✅ |
| Analyse par bandes 3-way | ❌ | ✅ |
| Analyse par bandes 7-way | ❌ | ✅ |
| Analyse spectrale FFT | ❌ | ✅ |
| Corrélation temporelle | ❌ | ✅ |
| Détection compression | Basique | Avancée |
| Détection EQ | ❌ | ✅ |
| Centroïde spectral | ❌ | ✅ |

## Scripts compatibles sans venv

Ces scripts fonctionnent **sans** environnement virtuel :
- `quick_audio_summary.py` - Métadonnées uniquement
- `simple_comparison_analyzer.py` - Comparaison basique
- `test_simple_comparison.py` - Tests sans dépendances
- `ultimate_audio_launcher.py` - Avec fallback automatique

## Scripts nécessitant le venv

Ces scripts **requièrent** l'environnement virtuel :
- `master_aware_synthesis.py` - Utilise librosa
- `advanced_comparison_analyzer.py` - Utilise librosa + scipy
- `enhanced_audio_analyzer.py` - Analyse spectrale
- Tous les scripts avec analyse fréquentielle avancée

## Résolution des problèmes

### Erreur "ImportError: No module named 'librosa'"
```bash
# Solution : Activer le venv
source audio_analysis_env/bin/activate
python3 votre_script.py
```

### Erreur "numpy version conflict"
```bash
# Solution : Rester dans le venv pour l'isolation
source audio_analysis_env/bin/activate
# Toutes les versions sont cohérentes dans le venv
```

### Le venv ne s'active pas
```bash
# Recréer le venv si nécessaire
python3 -m venv audio_analysis_env
source audio_analysis_env/bin/activate
pip install librosa numpy scipy matplotlib
```

## Workflow recommandé

### Pour les analyses quotidiennes
```bash
# Pas besoin d'activer le venv
python3 ultimate_audio_launcher.py
# → Utilise automatiquement le mode simplifié
# → Suffit pour la plupart des comparaisons
```

### Pour les analyses poussées
```bash
# Activer le venv pour les fonctionnalités avancées
source audio_analysis_env/bin/activate
python3 ultimate_audio_launcher.py
# → Mode avancé avec analyse spectrale complète
```

## Tests de validation

### Test mode simplifié
```bash
python3 test_simple_comparison.py
```

### Test mode avancé
```bash
source audio_analysis_env/bin/activate
python3 demo_frequency_comparison.py
```

Cette approche garantit que vos analyses fonctionnent **toujours**, avec dégradation gracieuse vers le mode simplifié si nécessaire.