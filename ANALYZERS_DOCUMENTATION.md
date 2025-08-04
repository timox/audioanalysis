# 📊 DOCUMENTATION DES ANALYSEURS AUDIO

## Format JSON Standardisé

Tous les analyseurs doivent produire des fichiers JSON avec cette structure :

```json
{
  "metadata": {
    "analyzer": "nom_analyseur",
    "version": "1.0",
    "timestamp": "ISO 8601",
    "file_analyzed": "chemin/fichier.wav",
    "parameters": {}
  },
  "results": {
    // Données spécifiques à l'analyseur
  },
  "summary": {
    // Statistiques résumées pour affichage rapide
  },
  "visualization_hints": {
    "chart_type": "line|bar|heatmap|etc",
    "recommended_display": "description"
  }
}
```

## 🎯 Analyseurs Disponibles

### 1. Temporal Analyzer (`temporal_analyzer.py`)
**Fonction**: Analyse temporelle avec fenêtres glissantes

**Sortie JSON**:
```json
{
  "metadata": {
    "analyzer": "temporal_analyzer",
    "version": "1.0",
    "window_size_ms": 100
  },
  "results": {
    "time_ms": [0, 100, 200...],
    "peak": [0.8, 0.9...],
    "rms": [0.3, 0.4...],
    "variance": [0.02...],
    "std_dev": [0.14...],
    "dynamic_range": [2.3...]
  },
  "summary": {
    "peak_max": 0.95,
    "rms_mean": 0.35,
    "duration_ms": 180000
  },
  "visualization_hints": {
    "chart_type": "multi_line",
    "recommended_display": "5 graphiques temporels empilés"
  }
}
```

**Usage Dashboard**:
- Timeline zoomable
- Curseurs pour navigation
- Export sections

### 2. Dynamics Detector (`dynamics_detector.py`)
**Fonction**: Détection clipper vs limiter

**Sortie JSON**:
```json
{
  "metadata": {
    "analyzer": "dynamics_detector",
    "version": "1.0"
  },
  "results": {
    "clipping": {
      "hard_clip_detected": false,
      "soft_clip_detected": true,
      "clip_ratio": 0.002,
      "plateau_count": 15,
      "harmonics_thd": 0.03
    },
    "limiting": {
      "limiting_detected": true,
      "pumping_score": 0.25,
      "gain_reduction_events": 8,
      "attack_time_ms": 0.5,
      "release_time_ms": 50
    }
  },
  "summary": {
    "dominant_processing": "limiter",
    "transparency_score": 75,
    "recommendations": ["Réduire gain de 2dB"]
  },
  "visualization_hints": {
    "chart_type": "mixed",
    "recommended_display": "Barres + forme d'onde annotée"
  }
}
```

**Usage Dashboard**:
- Indicateurs visuels rouge/vert
- Graphique avant/après
- Score de transparence

### 3. Simple Comparison Analyzer (`simple_comparison_analyzer.py`)
**Fonction**: Comparaison basique sans dépendances

**Sortie JSON**:
```json
{
  "metadata": {
    "analyzer": "simple_comparison",
    "version": "1.0",
    "files_compared": ["master.wav", "reference.wav"]
  },
  "results": {
    "level_difference_db": -3.2,
    "rms_ratio": 0.85,
    "peak_ratio": 0.92,
    "dynamic_range_comparison": {
      "file1": 12.5,
      "file2": 15.2
    }
  },
  "summary": {
    "overall_similarity": 0.78,
    "louder_file": "reference.wav",
    "recommendation": "Augmenter niveau master de 3dB"
  },
  "visualization_hints": {
    "chart_type": "bar_comparison",
    "recommended_display": "Barres côte à côte"
  }
}
```

### 4. Frequency Analyzer (À créer)
**Fonction**: Analyse spectrale par bandes

**Format JSON prévu**:
```json
{
  "metadata": {
    "analyzer": "frequency_analyzer",
    "version": "1.0",
    "fft_size": 4096,
    "bands": ["sub", "bass", "low_mid", "mid", "high_mid", "high", "air"]
  },
  "results": {
    "frequency_bands": {
      "sub_20_60": {"mean": -25, "peak": -18},
      "bass_60_250": {"mean": -20, "peak": -12},
      "low_mid_250_500": {"mean": -22, "peak": -15},
      "mid_500_2k": {"mean": -24, "peak": -16},
      "high_mid_2k_6k": {"mean": -28, "peak": -20},
      "high_6k_12k": {"mean": -35, "peak": -25},
      "air_12k_20k": {"mean": -45, "peak": -35}
    },
    "spectral_centroid": 2500,
    "spectral_rolloff": 8000
  },
  "summary": {
    "tonal_balance": "dark",
    "problematic_bands": ["high"],
    "eq_suggestions": ["+3dB @ 8kHz shelf"]
  },
  "visualization_hints": {
    "chart_type": "spectrum_analyzer",
    "recommended_display": "Analyseur de spectre temps réel"
  }
}
```

### 5. Stereo Analyzer (À créer)
**Fonction**: Analyse stéréo et phase

**Format JSON prévu**:
```json
{
  "metadata": {
    "analyzer": "stereo_analyzer",
    "version": "1.0"
  },
  "results": {
    "width_percentage": 85,
    "correlation": 0.65,
    "balance": -2.1,
    "phase_issues": [],
    "mono_compatibility": 0.92
  },
  "summary": {
    "stereo_health": "good",
    "recommendations": ["Léger déséquilibre gauche"]
  },
  "visualization_hints": {
    "chart_type": "vectorscope",
    "recommended_display": "Vectorscope + correlation meter"
  }
}
```

## 🔧 Architecture Unifiée

### Base Analyzer Class
```python
class BaseAnalyzer:
    def __init__(self):
        self.version = "1.0"
        self.analyzer_name = "base"
    
    def analyze(self, audio_file):
        # À implémenter par chaque analyseur
        pass
    
    def save_json(self, results, output_path):
        # Format standardisé
        pass
    
    def validate_output(self, json_data):
        # Vérifie la structure JSON
        pass
```

### Gestionnaire d'Analyses
```python
class AnalysisManager:
    def __init__(self):
        self.analyzers = {
            'temporal': TemporalAnalyzer(),
            'dynamics': DynamicsDetector(),
            'comparison': SimpleComparisonAnalyzer(),
            'frequency': FrequencyAnalyzer(),
            'stereo': StereoAnalyzer()
        }
    
    def run_analysis(self, audio_file, analysis_types):
        results = {}
        for analysis_type in analysis_types:
            if analysis_type in self.analyzers:
                results[analysis_type] = self.analyzers[analysis_type].analyze(audio_file)
        return results
```

## 📁 Organisation des Fichiers

```
audio_analysis/
├── analyzers/
│   ├── __init__.py
│   ├── base_analyzer.py
│   ├── temporal_analyzer.py
│   ├── dynamics_detector.py
│   ├── comparison_analyzer.py
│   ├── frequency_analyzer.py
│   └── stereo_analyzer.py
├── analysis_results/
│   ├── [project_name]/
│   │   ├── temporal/
│   │   ├── dynamics/
│   │   ├── comparison/
│   │   └── reports/
├── visualizations/
│   └── [project_name]/
└── analysis_manager.py
```

## 🎨 Intégration Dashboard

### Endpoints API
```
GET  /api/analysis/list
POST /api/analysis/run
GET  /api/analysis/results/{id}
GET  /api/analysis/visualize/{id}
```

### Composants Dashboard
1. **Sélecteur d'analyses** : Choix multiple des analyseurs
2. **Visualisateur unifié** : Adapte l'affichage selon le type
3. **Comparateur** : Affiche plusieurs analyses côte à côte
4. **Export** : JSON, PNG, PDF

## 🚀 Workflow Recommandé

1. **Analyse rapide** : Simple comparison + Temporal
2. **Mastering check** : Dynamics + Frequency + Stereo
3. **Diagnostic complet** : Tous les analyseurs
4. **Monitoring continu** : Temporal en temps réel

## 📝 Standards de Qualité

- Tous les JSON doivent être validés
- Erreurs loggées dans `error_logger.py`
- Tests unitaires pour chaque analyseur
- Documentation des paramètres
- Exemples d'utilisation