#!/bin/bash
echo "🎵 LANCEMENT DU SERVEUR AUDIO UNIFIÉ"
echo "=================================="

# Vérifier si Python3 est disponible
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 non trouvé"
    exit 1
fi

# Vérifier les fichiers nécessaires
if [ ! -f "fixed_unified_server.py" ]; then
    echo "❌ fixed_unified_server.py non trouvé"
    exit 1
fi

echo "✅ Prérequis vérifiés"
echo ""

# Arrêter les anciens serveurs sur le port 8888
echo "🧹 Nettoyage des anciens processus..."
pkill -f "fixed_unified_server.py" 2>/dev/null || true
sleep 1

# Démarrer le serveur
echo "🚀 Démarrage du serveur..."
python3 fixed_unified_server.py

echo "🛑 Serveur arrêté"