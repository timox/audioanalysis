#!/bin/bash

echo "🎵 DÉMARRAGE DU SERVEUR AUDIO PRINCIPAL"
echo "======================================"

# Vérifier Python3
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 n'est pas installé"
    exit 1
fi

# Nettoyer les anciens processus
echo "🧹 Nettoyage des anciens serveurs..."
pkill -f "python.*server" 2>/dev/null || true
pkill -f "python.*dashboard" 2>/dev/null || true
sleep 2

# Libérer tous les ports
echo "🔓 Libération des ports..."
lsof -ti:8080,8888,8889,8501 | xargs kill -9 2>/dev/null || true
sleep 1

# Vérifier la structure
if [ ! -d "SERVER_PRINCIPAL" ]; then
    echo "❌ Dossier SERVER_PRINCIPAL introuvable"
    echo "💡 Exécutez ce script depuis le dossier audio_analysis"
    exit 1
fi

if [ ! -f "SERVER_PRINCIPAL/main_server.py" ]; then
    echo "❌ Serveur principal introuvable"
    exit 1
fi

# Démarrer le serveur
echo "🚀 Lancement du serveur principal..."
cd SERVER_PRINCIPAL
python3 main_server.py

echo "🛑 Serveur arrêté"