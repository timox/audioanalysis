# 🎵 Audio Analysis Dashboard - Guide d'Utilisation

## 🚀 Lancement Rapide

### Méthode Simple
```bash
./launch_dashboard.sh
```

### Méthode Manuelle
```bash
streamlit run audio_dashboard.py
```

Ouvre automatiquement **http://localhost:8501** dans votre navigateur.

## 📊 Fonctionnalités

### 1. **Upload de Fichiers**
- **Drag & Drop** : Glissez vos fichiers JSON directement
- **Bouton Upload** : Cliquez pour sélectionner
- **Fichiers d'exemple** : Sélection automatique des JSON du projet

### 2. **Types de Rapports Supportés**

#### 🎛️ **Rapports de Comparaison**
- **Graphiques** : Différences d'énergie par bande
- **Radar Chart** : Similarité globale
- **Métriques** : Score de similarité, différence moyenne
- **Recommandations** : Corrections EQ automatiques

#### 📊 **Rapports de Projet**
- **Pie Chart** : Classification des fichiers
- **Métriques** : Durée, sample rate, RMS
- **Caractéristiques** : Genre estimé, complexité
- **Tableau** : Détails de chaque fichier

#### 📋 **Analyses Basiques**
- **Vue d'ensemble** : Statut des fichiers
- **Détails** : RMS, Peak, Clipping par fichier

### 3. **Interactivité**

#### 🎛️ **Comparaisons Multi-Bandes**
- **Sélecteur de bande** : Analyse détaillée par fréquence
- **Graphiques zoomables** : Cliquez et zoomez
- **Métriques temps réel** : Valeurs actualisées

#### 📈 **Visualisations**
- **Barres colorées** : Rouge=problème, Vert=OK
- **Graphiques radar** : Vue 360° de la similarité
- **Tableaux interactifs** : Tri et filtrage automatique

## 🎨 Interface

### **Sidebar (Gauche)**
- Upload de fichiers
- Sélection d'exemples
- Informations du fichier chargé

### **Zone Principale**
- Métriques en cartes colorées
- Graphiques interactifs
- Analyses détaillées
- Recommandations

## 💡 Cas d'Usage

### **Mastering Engineer**
1. Upload du rapport `master_to_reference_comparison.json`
2. Visualisation des différences par bande
3. Lecture des recommandations EQ
4. Ajustements basés sur les graphiques

### **Producteur**
1. Upload du rapport `basic_audio_analysis.json`
2. Vue d'ensemble des stems
3. Identification des fichiers problématiques
4. Vérification de la cohérence du projet

### **Mixing Engineer**
1. Upload du rapport de comparaison
2. Analyse de la corrélation temporelle
3. Ajustements de balance par bande
4. Optimisation de la similarité

## 🛠️ Fonctionnalités Avancées

### **Graphiques Interactifs**
- **Zoom** : Molette de souris
- **Pan** : Clic et glisser
- **Sélection** : Dessiner une zone
- **Reset** : Double-clic

### **Export**
- **PNG** : Clic droit → "Save image"
- **HTML** : Export complet via navigateur
- **Données** : Copy/paste des valeurs

### **Personnalisation**
- **Thèmes** : Clair/Sombre automatique
- **Responsive** : S'adapte à votre écran
- **Temps réel** : Mise à jour instantanée

## 📂 Structure des Fichiers

```
audio_analysis/
├── audio_dashboard.py          # Application principale
├── launch_dashboard.sh         # Script de lancement
├── requirements_streamlit.txt  # Dépendances
├── stems_renoise/             # Exemples JSON
│   ├── master_to_reference_comparison.json
│   └── basic_audio_analysis.json
└── reports_html/              # Rapports générés
```

## 🔧 Dépendances

```bash
pip install streamlit plotly pandas numpy
```

## 🎯 Exemples d'Utilisation

### **Workflow Typique**
1. **Génération** : `python3 basic_audio_analysis.py stems_renoise/`
2. **Visualisation** : `./launch_dashboard.sh`
3. **Upload** : Glisser le JSON généré
4. **Analyse** : Explorer les graphiques
5. **Action** : Appliquer les recommandations

### **Comparaison Master/Référence**
1. **Analyse** : L'outil compare automatiquement
2. **Dashboard** : Upload du JSON de comparaison
3. **Visualisation** : Graphiques des différences
4. **Correction** : EQ selon les recommandations

## 🚨 Dépannage

### **Port 8501 occupé**
```bash
streamlit run audio_dashboard.py --server.port 8502
```

### **Erreur d'import**
```bash
pip install --upgrade streamlit plotly pandas
```

### **Fichier JSON invalide**
- Vérifiez que c'est un rapport d'analyse audio
- Rechargez le fichier
- Consultez la console pour les erreurs

## 📈 Performance

- **Fichiers recommandés** : < 10 MB
- **Navigateurs supportés** : Chrome, Firefox, Safari
- **Temps de chargement** : < 3 secondes
- **Mémoire** : ~200 MB pour projets moyens

## 🎵 Avantages vs JSON Brut

| Aspect | JSON Brut | Dashboard |
|--------|-----------|-----------|
| **Lisibilité** | ❌ Difficile | ✅ Immédiate |
| **Interaction** | ❌ Aucune | ✅ Totale |
| **Graphiques** | ❌ Aucun | ✅ Professionnels |
| **Comparaisons** | ❌ Manuelle | ✅ Automatique |
| **Partage** | ❌ Technique | ✅ Universel |

Le dashboard transforme vos données techniques en insights visuels utilisables immédiatement !