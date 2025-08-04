# 🎵 Serveur Audio Unifié - Guide d'Utilisation

## ✅ Problème Résolu

Le serveur unifié a été créé pour remplacer les multiples dashboards dispersés sur différents ports (8890-8894, 5000, 8080) par une interface unique et robuste.

## 🚀 Démarrage Rapide

### Option 1 : Script de lancement
```bash
./start_server.sh
```

### Option 2 : Démarrage direct
```bash
python3 fixed_unified_server.py
```

## 🌐 Interface Web

**URL :** http://localhost:8888

### 📊 Fonctionnalités Disponibles

1. **Aperçu Système**
   - État des modules (AnalysisManager, SmartFileClassifier, etc.)
   - Compteurs de projets et fichiers
   - Indicateur de santé général

2. **Gestion des Projets**
   - Liste automatique des projets audio
   - Comptage des fichiers par projet
   - Sélection rapide pour analyse

3. **Analyses Audio**
   - Analyse simple (comptage, listing)
   - Classification des fichiers
   - Comparaison (interface préparée)

4. **Journal d'Activité**
   - Logs en temps réel
   - Suivi des opérations API
   - Historique des erreurs

## 🛠️ Architecture Technique

### Gestion d'Erreurs Robuste
- Lazy loading des modules
- Fallback gracieux si modules manquants  
- Gestion des timeouts et erreurs réseau
- Logging détaillé

### Modules Intégrés
- ✅ `analysis_manager.py` (si disponible)
- ✅ `smart_file_classifier.py` (si disponible)
- ✅ `simple_comparison_analyzer.py` (si disponible)

### API REST Endpoints
- `GET /api/status` - État du système
- `GET /api/projects` - Liste des projets
- `GET /api/classification?project=X` - Classification
- `GET /api/analysis?project=X&type=Y` - Analyses

## 🔧 Configuration

### Projets Supportés
- `stems_renoise/`
- `stems_au_soir_sortent_les_chats/`

### Types d'Analyses
- `simple` : Comptage et listing des fichiers
- `classification` : Catégorisation masters/stems/references
- `comparison` : Analyse comparative (à développer)

## 🐛 Résolution de Problèmes

### Serveur ne démarre pas
```bash
# Vérifier si le port est libre
lsof -i :8888

# Arrêter les processus existants
pkill -f "fixed_unified_server.py"

# Relancer
./start_server.sh
```

### Modules manquants
Le serveur fonctionne même si certains modules ne sont pas disponibles :
- Interface dégradée mais fonctionnelle
- Messages d'erreur explicites
- Fallback sur fonctionnalités de base

### Interface ne charge pas
1. Vérifier que le serveur tourne : http://localhost:8888
2. Consulter les logs dans la console
3. Vérifier la console du navigateur (F12)

## 📈 Évolutions Futures

### À Implémenter
- [ ] Système d'archives complet via interface web
- [ ] Renommage de fichiers en ligne
- [ ] Analyses audio avancées avec visualisations
- [ ] Configuration paramétrable des seuils
- [ ] Export des résultats (JSON, CSV)

### Optimisations
- [ ] Cache des résultats d'analyse
- [ ] Pagination pour gros projets
- [ ] WebSocket pour updates temps réel
- [ ] Authentification simple

## 🔗 Intégration

Le serveur unifié est conçu pour :
- Remplacer progressivement les anciens dashboards
- Intégrer le système d'archives existant
- Supporter la nouvelle norme de nommage
- Être extensible pour nouvelles fonctionnalités

## 🎯 Avantages

✅ **Interface unique** : Plus besoin de jongler entre plusieurs ports  
✅ **Robustesse** : Gestion d'erreurs et fallbacks  
✅ **Extensibilité** : Architecture modulaire  
✅ **Simplicité** : Une seule commande pour tout lancer  
✅ **Monitoring** : Logs et état système intégrés  

---

*Serveur créé pour consolider et simplifier l'écosystème d'analyse audio existant.*