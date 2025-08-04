# 🎵 Guide d'Accès aux Dashboards Audio

## 🌐 Dashboards Actuellement Disponibles

### 1. 🔧 Dashboard de Test/Diagnostic
**URL :** http://localhost:8889  
**Statut :** ✅ Actif  
**Description :** Interface de test avec diagnostics intégrés  
**Fonctionnalités :**
- Tests de connexion API
- Diagnostic système
- Liste des projets
- Analyses de base

### 2. 🎛️ Dashboard Unifié (Principal)
**URL :** http://localhost:8888  
**Statut :** ⚠️ À démarrer  
**Description :** Interface principale complète  
**Démarrage :**
```bash
python3 fixed_unified_server.py
```

### 3. 📊 Dashboard Streamlit
**URL :** http://localhost:8501  
**Statut :** ⚠️ Via script  
**Description :** Interface Streamlit existante  
**Démarrage :**
```bash
./launch_dashboard.sh
```

## 🚀 Accès Rapide Recommandé

### Option 1 : Interface de Test (Immédiat)
```
http://localhost:8889
```
✅ **Déjà actif** - Accès direct pour tester les fonctionnalités

### Option 2 : Dashboard Principal (Complet)
```bash
# Démarrer le serveur unifié
python3 fixed_unified_server.py &

# Puis accéder à :
http://localhost:8888
```

### Option 3 : Dashboard Streamlit (Legacy)
```bash
# Via le script existant
./launch_dashboard.sh

# Puis accéder à :
http://localhost:8501
```

## 🔍 Diagnostic Rapide

Si vous avez des problèmes de connexion :

1. **Vérifier les ports actifs :**
```bash
netstat -tlnp | grep -E "888[0-9]|850[0-9]"
```

2. **Tester la connexion directement :**
```bash
curl http://localhost:8889/health
```

3. **Voir les serveurs en cours :**
```bash
ps aux | grep python | grep -E "(server|dashboard)"
```

## 🎯 Recommandation

**Pour un accès immédiat :** Utilisez http://localhost:8889  
**Pour une utilisation complète :** Démarrez le serveur 8888  
**Pour l'interface existante :** Utilisez le script launch_dashboard.sh  

## 🛠️ Scripts Utiles

- `python3 fixed_unified_server.py` - Dashboard principal
- `python3 public_server.py` - Dashboard de test  
- `./launch_dashboard.sh` - Dashboard Streamlit
- `./start_server.sh` - Script de démarrage unifié

---

💡 **Note :** Le port 8889 est actuellement actif et accessible immédiatement pour tester les fonctionnalités.