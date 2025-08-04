# 🎵 Guide Utilisateur - Serveur Audio Principal

## 🚀 Démarrage Rapide

### Une Seule Commande
```bash
./start_audio_server.sh
```

### Une Seule URL
```
http://localhost:8080
```

C'est tout ! Plus de confusion, plus de multiples serveurs.

## 🎯 Interface Unifiée

### 📊 Dashboard
- **Statut système** en temps réel
- **Modules disponibles** (classifier, analyzer, etc.)
- **Statistiques** projets et analyses

### 📁 Projets
- **Liste automatique** des projets audio
- **Compteurs de fichiers** par projet
- **Accès direct** aux analyses

### 🔍 Analyses
- **Analyse basique** : Comptage et types de fichiers
- **Comparaison** : Analyse comparative des fichiers
- **Classification** : Catégorisation masters/stems/références

### 📚 Archives
- **Consultation** des analyses passées
- **Organisation** par mois
- **Métadonnées** complètes

## 🛠️ Fonctionnalités

### ✅ Ce qui fonctionne
- ✅ Interface web moderne et responsive
- ✅ API REST complète
- ✅ Classification intelligente des fichiers
- ✅ Analyses audio basiques
- ✅ Système d'archives intégré
- ✅ Gestion d'erreurs robuste

### 🔄 En développement
- 🔄 Analyses audio avancées (spectrogrammes, etc.)
- 🔄 Visualisations graphiques
- 🔄 Export des résultats
- 🔄 Configuration personnalisée

## 🐛 Résolution de Problèmes

### Le serveur ne démarre pas
```bash
# Vérifier Python3
python3 --version

# Vérifier les ports
netstat -tlnp | grep 8080

# Forcer l'arrêt
pkill -f "main_server.py"
```

### Page web inaccessible
1. Vérifiez que le serveur tourne : `ps aux | grep main_server`
2. Testez l'API : `curl http://localhost:8080/api/status`
3. Vérifiez les logs dans la console

### Modules non disponibles
Les modules sont chargés automatiquement depuis `CORE_MODULES/` :
- `smart_file_classifier.py`
- `simple_comparison_analyzer.py`
- `analysis_manager.py`

## 📐 Architecture

```
audio_analysis/
├── 🎵 SERVER_PRINCIPAL/     # Point d'entrée unique
│   └── main_server.py      # Serveur unifié port 8080
├── 🧠 CORE_MODULES/        # Modules métier
├── 📁 stems_renoise/       # Projet 1
├── 📁 stems_au_soir.../    # Projet 2
├── 🗑️ DEPRECATED/          # Anciens fichiers
└── 📋 DOCS/               # Documentation
```

## 🎵 Projets Supportés

### Format Attendu
```
project_name/
├── master.wav              # Master final
├── reference_XX.mp3        # Références
├── stem_01_kick.wav        # Stems numérotés
├── stem_02_bass.wav
└── ...
```

### Nouvelle Norme de Nommage
```
PROJECT_TYPE_ID_DESCRIPTOR.wav

Exemples :
- mytrack_master.wav
- mytrack_reference_tunox.mp3
- mytrack_stem_01_kick.wav
- mytrack_stem_02_bass.wav
```

## 🔧 Configuration

### Ports par Défaut
- **Principal** : 8080 (interface + API)
- **Anciens ports** : Désactivés (8888, 8889, 8501, etc.)

### Dossiers
- **Projets** : `stems_renoise/`, `stems_au_soir_sortent_les_chats/`
- **Archives** : `stems_*/analyses_archive/YYYY-MM/`
- **Logs** : Console uniquement (pour l'instant)

## 📈 Évolutions Futures

### Version 1.1 (Prévue)
- [ ] Visualisations graphiques des analyses
- [ ] Export JSON/CSV des résultats
- [ ] Configuration via interface web
- [ ] Système de logs rotatifs

### Version 1.2 (Prévue)
- [ ] Analyses spectrales avancées
- [ ] Comparaisons visuelles
- [ ] API de bulk processing
- [ ] Authentification simple

## 💡 Conseils d'Utilisation

### Workflow Recommandé
1. **Démarrer** le serveur : `./start_audio_server.sh`
2. **Accéder** à l'interface : http://localhost:8080
3. **Vérifier** le dashboard système
4. **Sélectionner** un projet dans l'onglet Projets
5. **Lancer** une analyse appropriée
6. **Consulter** les résultats et archives

### Bonnes Pratiques
- ✅ Un seul serveur à la fois
- ✅ Nommer les fichiers selon la nouvelle norme
- ✅ Consulter les archives avant de relancer des analyses
- ✅ Vérifier le statut système régulièrement

---

## 🎯 Support

Pour des questions ou problèmes :
1. Consultez les logs dans la console du serveur
2. Vérifiez l'API : `curl http://localhost:8080/api/status`
3. Redémarrez le serveur si nécessaire

**Rappel :** Une seule URL, une seule interface, zéro confusion ! 🎵