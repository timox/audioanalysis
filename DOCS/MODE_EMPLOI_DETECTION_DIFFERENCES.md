# MODE D'EMPLOI - DÉTECTION DE DIFFÉRENCES ENTRE MORCEAUX SIMILAIRES

## 🎯 OBJECTIF
Détecter automatiquement les différences systématiques entre deux morceaux similaires (déformations VST, traitements, etc.)

---

## ⚡ UTILISATION RAPIDE (3 étapes)

### **Étape 1: Générer la comparaison**
```bash
# Activer l'environnement
source audio_analysis_env/bin/activate

# Lancer le meta-lanceur
python3 ultimate_audio_launcher.py
```

**Dans le menu :**
1. Tapez `p` → Sélectionner projet → `1` (stems_renoise)
2. Tapez `23` → Analyse comparative multi-bandes
3. Tapez `2` → Master → Référence
4. Attendez la génération du fichier JSON

### **Étape 2: Analyser visuellement**
```bash
# Utiliser le fichier généré (exemple)
python3 visual_diff_analyzer.py stems_renoise/master_to_reference_comparison.json
```

### **Étape 3: Consulter les résultats**
- **Console** → Patterns VST détectés automatiquement
- **Graphiques PNG** → 3 visualisations générées
- **Rapport JSON** → Données détaillées

---

## 📊 LECTURE DES RÉSULTATS

### **Affichage console (exemple)**
```
🎯 ANALYSE VISUELLE DIFFÉRENTIELLE - master_to_reference_comparison
============================================================
📊 Différence énergétique max: 17.8 dB          ← Plus grosse différence
🔗 Corrélation minimale: 0.000                  ← Cohérence temporelle
⚠️  Bandes affectées (>3dB): 6/7               ← Nombre de problèmes

🔍 PATTERNS VST DÉTECTÉS (4):
  • 📈 BRIGHTENING/EQ haute fréquence détecté   ← Votre master plus brillant
  • 🔥 SATURATION/EXCITATION détectée           ← Harmoniques ajoutées
  • 🔧 FILTRAGE agressif détecté                ← EQ/filtre important
  • 🌐 EFFET STÉRÉO/PHASE détecté               ← Widening/delay
```

### **Interprétation des patterns**
| Pattern | Signification | Action |
|---------|---------------|--------|
| 📈 **BRIGHTENING** | EQ haute fréquence | Vérifier EQ 4-20kHz |
| 📉 **ENHANCEMENT basses** | Boost graves | Vérifier EQ 20-250Hz |
| 🔥 **SATURATION** | Harmoniques ajoutées | Vérifier saturation/excitation |
| 🔧 **FILTRAGE agressif** | Différence >10dB | Vérifier filtres/EQ drastiques |
| 🌐 **STÉRÉO/PHASE** | Corrélation <0.3 | Vérifier widening/delay/phase |

### **Seuils d'alerte**
- **>3dB** → Différence notable
- **>6dB** → Différence importante  
- **>10dB** → Filtrage agressif
- **Corrélation <0.3** → Problème de phase/stéréo

---

## 📈 GRAPHIQUES GÉNÉRÉS

### **1. Profil Fréquentiel (`*_frequency_response.png`)**
- **Barres supérieures** → Différences d'énergie par bande
- **Barres inférieures** → Corrélations par bande
- **Zones rouges** → Problèmes (>3dB ou corrélation <0.3)
- **→ USAGE :** Vue d'ensemble rapide des déformations

### **2. Radar Chart (`*_radar.png`)**
- **Forme circulaire** → Profil des différences
- **Pointes vers l'extérieur** → Grosses différences
- **→ USAGE :** Visualisation du "caractère" de la déformation

### **3. Heatmap (`*_heatmap.png`)**
- **Couleurs chaudes** → Problèmes
- **4 lignes** → Différence énergie, intensité, corrélation, décorrélation
- **→ USAGE :** Carte détaillée des problèmes par bande

---

## 🔧 CAS D'USAGE COURANTS

### **Détecter compression/limiting**
```
Résultat attendu: Toutes bandes <2dB, corrélations >0.8
Pattern: "COMPRESSION légère détectée"
```

### **Détecter EQ agressif**
```
Résultat attendu: 1-2 bandes >6dB, autres normales
Pattern: "BRIGHTENING" ou "ENHANCEMENT basses"
```

### **Détecter saturation**
```
Résultat attendu: Mediums >5dB + corrélations <0.6
Pattern: "SATURATION/EXCITATION détectée"
```

### **Détecter widening stéréo**
```
Résultat attendu: Corrélations très faibles (<0.3)
Pattern: "EFFET STÉRÉO/PHASE détecté"
```

---

## 🎛️ BANDES FRÉQUENTIELLES ANALYSÉES

| Bande | Fréquences | Rôle Musical | Effets VST Typiques |
|-------|------------|--------------|---------------------|
| **Sub-Bass** | 20-60Hz | Profondeur | Sub harmonics, filtres HP |
| **Bass Fondamental** | 60-250Hz | Graves principaux | Compression, boost, side-chain |
| **Bas-Mediums** | 250-500Hz | Warmth/body | Réduction, muddy fix |
| **Mediums Présence** | 500-2000Hz | Voix/intelligibilité | Présence vocale, compression |
| **Hauts-Mediums** | 2000-4000Hz | Clarté/définition | De-esser, harsh fix |
| **Présence** | 4000-8000Hz | Brillance/attack | Excitation, brightening |
| **Brillance** | 8000-20000Hz | Air/sparkle | Air EQ, harmonics |

---

## 🚨 DÉPANNAGE

### **Erreur "No such file"**
```bash
# Vérifier que le fichier existe
ls -la stems_renoise/*.json
```

### **Erreur "ImportError matplotlib"**
```bash
# Vérifier l'environnement virtuel
source audio_analysis_env/bin/activate
python3 -c "import matplotlib; print('OK')"
```

### **Pas de patterns détectés**
```
Cause possible: Fichiers très similaires ou différences <3dB
Solution: Normal si pas de traitement VST significatif
```

### **Toutes les corrélations à 0**
```
Cause possible: Fichiers complètement différents (pas même morceau)
Solution: Vérifier que vous comparez le bon master/référence
```

---

## 📋 WORKFLOW COMPLET DÉTAILLÉ

### **1. Préparation**
```bash
cd /home/timo/audio_analysis
source audio_analysis_env/bin/activate
```

### **2. Génération comparaison (Option A: Menu)**
```bash
python3 ultimate_audio_launcher.py
# p → 1 → 23 → 2
```

### **3. Génération comparaison (Option B: Direct)**
```bash
python3 -c "
from advanced_comparison_analyzer import AdvancedComparisonAnalyzer
import librosa, json

analyzer = AdvancedComparisonAnalyzer()
master, sr = librosa.load('stems_renoise/master.wav', sr=None)
ref, sr = librosa.load('stems_renoise/reference_05 Tunox.mp3', sr=None)

results = analyzer.compare_frequency_bands(
    master[:sr*30], ref[:sr*30],  # 30 secondes
    band_set='extended',          # 7-way analysis
    comparison_name='Master vs Reference'
)

with open('my_comparison.json', 'w') as f:
    json.dump(results, f, indent=2)
print('✅ my_comparison.json créé')
"
```

### **4. Analyse visuelle**
```bash
python3 visual_diff_analyzer.py my_comparison.json
```

### **5. Consultation résultats**
```bash
# Voir les graphiques
ls -la visual_diff_*.png

# Voir le rapport détaillé
cat visual_diff_*_report.json
```

---

## 🎯 EXEMPLES PRATIQUES

### **Cas 1: Master vs Référence commerciale**
```bash
# Objectif: Voir si votre master ressemble à une référence
# Attente: Différences modérées, patterns de mastering
```

### **Cas 2: Version avant/après mastering**
```bash
# Objectif: Voir l'impact du mastering
# Attente: Compression, EQ, loudness
```

### **Cas 3: Différentes versions d'un mix**
```bash
# Objectif: Comparer 2 versions de votre mix
# Attente: Changements d'EQ, effets, automation
```

### **Cas 4: Plugin bypass/activate**
```bash
# Objectif: Voir l'impact d'un plugin VST
# Attente: Pattern spécifique au type de plugin
```

---

## 💡 CONSEILS D'INTERPRÉTATION

### **Différences normales**
- **<3dB** → Variations acceptables
- **Corrélation >0.7** → Bonne cohérence temporelle
- **1-2 bandes affectées** → Traitement ciblé normal

### **Différences importantes**
- **>6dB** → Traitement significatif
- **Corrélation <0.5** → Changement de contenu/phase
- **>4 bandes affectées** → Traitement global important

### **Problèmes potentiels**
- **>15dB** → Filtrage très agressif (vérifier)
- **Corrélation <0.2** → Problème de phase sérieux
- **Toutes bandes >5dB** → Fichiers très différents

---

**📝 Ce guide couvre tout ce dont vous avez besoin pour détecter et interpréter les différences systématiques entre vos morceaux !**