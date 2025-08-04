# 🚀 DÉMARRAGE RAPIDE - SYSTÈME D'ANALYSE AUDIO

## Tout en Une Page - Plus Jamais de Réexplication !

### ⚡ Installation Express
```bash
# 1. Activer environnement virtuel
source audio_analysis_env/bin/activate

# 2. Test système
python3 -c "
from analysis_manager import AnalysisManager
from session_manager import SessionManager
print('✅ Système opérationnel')
"
```

### 🎯 Usage Principal - Session Manager

```python
# Création session intelligente
from session_manager import SessionManager

manager = SessionManager()

# 1. Scanner répertoire + archives existantes
session = manager.create_session_from_directory(
    Path("mon_projet"), 
    "Session Master Final"
)

# 2. Voir ce qui existe déjà vs ce qui manque
status = manager.analyze_session_status(session)
print(f"Couverture: {status['coverage_by_analyzer']}")

# 3. Préparer plan d'analyse
plan = manager.prepare_analysis_plan(session)
print(f"Durée estimée: {plan['estimated_duration_minutes']} min")

# 4. Exécuter analyses manquantes
results = manager.execute_analysis_plan(plan)
```

### 🧠 Analyseurs Disponibles

| Analyseur | Fonction | Sortie Clé |
|-----------|----------|-------------|
| **temporal** | Timeline pic/RMS/variance | Dynamique temporelle |
| **dynamics** | Clipper vs Limiter | Score transparence |
| **frequency** | 6 bandes + compression irrégulière | Patterns compression |
| **mixing** | Ancrages + hiérarchie + routing | Score workflow pro |

### 📊 Principe Dashboard
1. **Sélectionner** : Archives + nouveaux fichiers
2. **Constituer** : Ensemble cohérent (stems + master + références)  
3. **Proposer** : Analyses manquantes avec état existant
4. **Analyser** : Lancement intelligent des analyses
5. **Visualiser** : Comptes-rendus graphiques unifiés

### 🔧 Commandes Essentielles

```bash
# Test analyseur simple
python3 test_new_analyzers.py

# Test session complète  
python3 session_manager.py

# API des principes
python3 principles_api.py

# Visualiseur méthodologie
python3 methodology_visualizer.py
```

### 🎛️ Principes Clés Détectés

1. **Ancrages** : *"Les basses sont l'ancrage en électronique"*
2. **Hiérarchie** : *"Fondation > Détails de 6dB minimum"*
3. **Compression** : *"Irrégulière = PLUS audible que forte"*
4. **Routing** : *"Plus simple de router dès le début"*
5. **Workflow** : *"Ancrages → Hiérarchie → Compression → Détails"*

### 📁 Fichiers de Résultats
```
analysis_results/
├── [project_name]/
│   ├── temporal/        # Timeline analyses
│   ├── dynamics/        # Compression détection
│   ├── frequency/       # 6 bandes + patterns
│   ├── mixing/          # Workflow pro
│   └── consolidated_report.json  # Rapport complet
```

### ⚠️ Si Problème
1. **Timeout** → Utiliser environnement virtuel
2. **NumPy Error** → `pip install "numpy<2"`
3. **MP3 Error** → `sudo apt install ffmpeg`
4. **Permission** → `chmod +x *.py`

### 🔍 Structure JSON Standard
```json
{
  "metadata": {
    "analyzer": "nom",
    "timestamp": "2025-08-03T...",
    "file_analyzed": "path/to/file.wav"
  },
  "results": {
    // Données spécifiques analyseur
  },
  "summary": {
    // Stats pour dashboard
  },
  "visualization_hints": {
    "chart_type": "type_recommandé"
  }
}
```

### 💡 Innovations Système

- **Compression Irrégulière** : Première détection automatique
- **Effets Intentionnels** : IA distingue oublis vs créativité  
- **Ancrages Fréquentiels** : Détection fondations mix
- **Session Intelligence** : Gestion archives + nouveaux fichiers
- **Transparence Totale** : Toutes méthodes documentées

### 📚 Documentation Complète
- **`COMPLETE_SYSTEM_DOCUMENTATION.md`** : Doc technique complète
- **`MIXING_PRINCIPLES_DOCUMENTATION.md`** : 8 principes détaillés
- **`ANALYZERS_DOCUMENTATION.md`** : Format JSON et méthodes

---

**🎯 RÈGLE D'OR : Plus jamais besoin de tout réexpliquer !**
*Consultez `COMPLETE_SYSTEM_DOCUMENTATION.md` pour tous les détails.*

---

*Guide de démarrage rapide - Version 1.0*