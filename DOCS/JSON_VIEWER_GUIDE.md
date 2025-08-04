# GUIDE DE VISUALISATION DES FICHIERS JSON D'ANALYSE AUDIO

## Vue d'ensemble

Ce guide détaille comment explorer et visualiser les fichiers JSON générés par votre système d'analyse audio en utilisant les outils déjà installés sur votre système.

## Outils disponibles (préinstallés)

### 1. jq (RECOMMANDÉ)
- **Version installée :** 1.6
- **Emplacement :** `/usr/bin/jq`
- **Usage :** Processeur JSON en ligne de commande le plus puissant

### 2. Python natif
- **Modules :** `json`, `pprint`
- **Usage :** Alternative simple pour formatage basique

## Types de fichiers JSON générés

Votre système génère plusieurs types de rapports JSON :

### 📊 Analyses complètes
```
complete_integrated_analysis.json
├── context (genre, style, caractéristiques)
├── master_validation (validation technique)
├── advanced_analysis (analyses détaillées)
└── final_synthesis (synthèse globale)
```

### 🎛️ Comparaisons fréquentielles
```
demo_7way_comparison.json
├── band_comparison (analyse par bandes)
├── global_analysis (évaluation globale)
└── comparison_summary (résumé des résultats)
```

### 🎵 Contextes musicaux
```
comprehensive_musical_context.json
auto_generated_context.json
complete_visible_context.json
```

### 📋 Classifications
```
advanced_classification_report.json
```

## Commandes jq essentielles

### Navigation de base

```bash
# Affichage complet formaté
jq . stems_renoise/complete_integrated_analysis.json

# Voir uniquement les clés principales
jq 'keys' stems_renoise/complete_integrated_analysis.json

# Taille du fichier en nombre d'éléments
jq 'length' stems_renoise/complete_integrated_analysis.json
```

### Exploration par sections

```bash
# Context musical
jq '.context' stems_renoise/complete_integrated_analysis.json

# Validation du master
jq '.master_validation' stems_renoise/complete_integrated_analysis.json

# Synthèse finale uniquement
jq '.final_synthesis' stems_renoise/complete_integrated_analysis.json

# Analyse avancée
jq '.advanced_analysis' stems_renoise/complete_integrated_analysis.json
```

### Extraction d'informations spécifiques

```bash
# Genre détecté
jq '.context.genre_name' stems_renoise/complete_integrated_analysis.json

# Score de validation du master
jq '.master_validation.meta.total_issues_analyzed' stems_renoise/complete_integrated_analysis.json

# Caractéristiques du genre
jq '.context.characteristics[]' stems_renoise/complete_integrated_analysis.json

# Effets intentionnels
jq '.context.intentional_effects[]' stems_renoise/complete_integrated_analysis.json
```

## Commandes pour analyses de comparaison

### Structure des comparaisons 7-way
```bash
# Vue d'ensemble de la comparaison
jq '.global_analysis' demo_7way_comparison.json

# Résumé de la comparaison
jq '.comparison_summary' demo_7way_comparison.json

# Toutes les bandes analysées
jq '.band_comparison | keys' demo_7way_comparison.json

# Détails d'une bande spécifique (exemple: graves)
jq '.band_comparison."Graves (20-250Hz)"' demo_7way_comparison.json
```

### Filtrage des résultats critiques
```bash
# Bandes avec problèmes (différence > 5dB)
jq '.band_comparison | to_entries[] | select(.value.energy_difference_db > 5 or .value.energy_difference_db < -5)' demo_7way_comparison.json

# Score de similarité global
jq '.global_analysis.similarity_score' demo_7way_comparison.json

# Recommandations d'action
jq '.band_comparison[].recommended_action' demo_7way_comparison.json
```

## Commandes batch pour plusieurs fichiers

### Analyse de tous les projets
```bash
# Genres détectés dans tous les projets
find . -name "complete_integrated_analysis.json" -exec jq -r '.context.genre_name' {} \;

# Scores de validation de tous les masters
find . -name "complete_integrated_analysis.json" -exec jq -r '.master_validation.meta.total_issues_analyzed' {} \;

# Comparaison des scores de similarité
find . -name "*comparison*.json" -exec jq -r '.global_analysis.similarity_score // .comparison_summary.similarity_score // "N/A"' {} \;
```

### Recherche dans tous les JSON
```bash
# Rechercher tous les problèmes détectés
find . -name "*.json" -exec jq -r 'path(.. | select(type == "string" and (contains("error") or contains("problem") or contains("issue"))))' {} \;

# Trouver tous les scores > 0.8
find . -name "*.json" -exec jq -r '. as $root | paths(scalars) as $p | select($root | getpath($p) | type == "number" and . > 0.8) | [$p, $root | getpath($p)]' {} \;
```

## Formatage avancé et export

### Export en format tabulaire
```bash
# Résumé de projet en une ligne
jq -r '[.context.genre_name, .master_validation.meta.total_issues_analyzed, .final_synthesis.global_confidence] | @csv' stems_renoise/complete_integrated_analysis.json

# Tableau des comparaisons par bandes
jq -r '.band_comparison | to_entries[] | [.key, .value.energy_difference_db, .value.correlation] | @csv' demo_7way_comparison.json
```

### Filtres personnalisés
```bash
# Créer un résumé personnalisé
jq '{
  projet: input_filename,
  genre: .context.genre_name,
  validation_score: .master_validation.meta.total_issues_analyzed,
  confidence: .final_synthesis.global_confidence // "N/A"
}' stems_renoise/complete_integrated_analysis.json
```

## Alternatives Python pour cas spéciaux

### Pretty-print simple
```bash
python3 -m json.tool stems_renoise/complete_integrated_analysis.json
```

### Script Python pour analyses custom
```python
# Créer un fichier explore_json.py
import json
import sys
from pathlib import Path

def explore_audio_json(filepath):
    with open(filepath) as f:
        data = json.load(f)
    
    print(f"📁 Fichier: {filepath}")
    print(f"📊 Sections: {list(data.keys())}")
    
    if 'context' in data:
        print(f"🎵 Genre: {data['context'].get('genre_name', 'N/A')}")
    
    if 'global_analysis' in data:
        print(f"📈 Score: {data['global_analysis'].get('similarity_score', 'N/A')}")

# Usage: python3 explore_json.py stems_renoise/complete_integrated_analysis.json
```

## Outils modernes (installation optionnelle)

### fx - Navigateur interactif
```bash
# Installation
sudo npm install -g fx

# Usage
fx stems_renoise/complete_integrated_analysis.json
```

### jless - Viewer avec navigation vim
```bash
# Installation
wget https://github.com/PaulJuliusMartinez/jless/releases/download/v0.9.0/jless-v0.9.0-x86_64-unknown-linux-gnu.zip
unzip jless-v0.9.0-x86_64-unknown-linux-gnu.zip
sudo mv jless /usr/local/bin/

# Usage
jless stems_renoise/complete_integrated_analysis.json
```

## Cas d'usage courants

### 1. Diagnostic rapide d'un projet
```bash
# Vue d'ensemble complète
echo "=== DIAGNOSTIC PROJET ===" 
echo "Genre: $(jq -r '.context.genre_name' stems_renoise/complete_integrated_analysis.json)"
echo "Validation: $(jq -r '.master_validation.meta.total_issues_analyzed' stems_renoise/complete_integrated_analysis.json) problèmes"
echo "Confiance: $(jq -r '.final_synthesis.global_confidence // "N/A"' stems_renoise/complete_integrated_analysis.json)"
```

### 2. Comparaison entre projets
```bash
# Comparer les genres de 2 projets
echo "Projet 1: $(jq -r '.context.genre_name' stems_renoise/complete_integrated_analysis.json)"
echo "Projet 2: $(jq -r '.context.genre_name' 'stems_au soir_sortent_les_chats/complete_integrated_analysis.json')"
```

### 3. Recherche de problèmes spécifiques
```bash
# Chercher les analyses avec des scores faibles
find . -name "*comparison*.json" -exec sh -c 'score=$(jq -r ".global_analysis.similarity_score // .comparison_summary.similarity_score // 0" "$1"); if [ $(echo "$score < 0.5" | bc -l) -eq 1 ]; then echo "$1: Score faible ($score)"; fi' _ {} \;
```

## Raccourcis utiles

Ajoutez ces alias à votre `~/.bashrc` :

```bash
# Raccourcis JSON
alias jqkeys='jq "keys"'
alias jqcontext='jq ".context"'
alias jqvalidation='jq ".master_validation"'
alias jqscore='jq -r ".global_analysis.similarity_score // .comparison_summary.similarity_score // \"N/A\""'

# Usage
# jqkeys stems_renoise/complete_integrated_analysis.json
# jqscore demo_7way_comparison.json
```

## Troubleshooting

### Fichier JSON invalide
```bash
# Vérifier la validité d'un JSON
jq empty stems_renoise/complete_integrated_analysis.json && echo "✅ JSON valide" || echo "❌ JSON invalide"
```

### Fichier trop volumineux
```bash
# Afficher seulement les clés principales
jq 'keys' large_file.json

# Pagination avec less
jq . large_file.json | less
```

### Caractères spéciaux
```bash
# Forcer l'encodage UTF-8
LC_ALL=C.UTF-8 jq . file.json
```

---

**📝 Note :** Ce guide est spécifiquement adapté aux fichiers JSON générés par votre système d'analyse audio. Les structures et champs mentionnés correspondent aux formats actuels de vos rapports.