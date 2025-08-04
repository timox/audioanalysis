#!/usr/bin/env python3
"""
Lanceur pour le dashboard audio analysis connecté au système réel
"""
import os
import sys
import time
import subprocess
import threading
import webbrowser
from pathlib import Path

def check_dependencies():
    """Vérifie que les dépendances sont installées"""
    try:
        import flask
        import flask_socketio
        import flask_cors
        print("✅ Dépendances Flask OK")
        return True
    except ImportError as e:
        print(f"❌ Dépendances manquantes: {e}")
        print("Installation requise:")
        print("  pip install flask flask-socketio flask-cors")
        return False

def start_server():
    """Démarre le serveur Flask"""
    print("🚀 Démarrage du serveur backend...")
    
    # Démarrer le serveur dans un processus séparé
    server_process = subprocess.Popen([
        sys.executable, 'backend_server.py'
    ], cwd=Path(__file__).parent)
    
    return server_process

def wait_for_server(url="http://localhost:5000", max_attempts=30):
    """Attend que le serveur soit prêt"""
    import requests
    
    for attempt in range(max_attempts):
        try:
            response = requests.get(url, timeout=1)
            if response.status_code == 200:
                print("✅ Serveur prêt")
                return True
        except:
            pass
        
        print(f"⏳ Attente serveur... ({attempt + 1}/{max_attempts})")
        time.sleep(1)
    
    print("❌ Serveur non accessible")
    return False

def open_dashboard():
    """Ouvre le dashboard dans le navigateur"""
    dashboard_url = "http://localhost:5000"
    print(f"🌐 Ouverture du dashboard: {dashboard_url}")
    
    # Ouvrir dans le navigateur par défaut
    webbrowser.open(dashboard_url)

def main():
    """Fonction principale"""
    print("🎵 Audio Analysis - Dashboard Réel")
    print("=" * 50)
    
    # Vérifier les dépendances
    if not check_dependencies():
        sys.exit(1)
    
    # Vérifier que les fichiers nécessaires existent
    required_files = ['backend_server.py', 'real_project_dashboard.html']
    for file in required_files:
        if not Path(file).exists():
            print(f"❌ Fichier manquant: {file}")
            sys.exit(1)
    
    try:
        # Démarrer le serveur
        server_process = start_server()
        
        # Attendre que le serveur soit prêt
        if wait_for_server():
            # Ouvrir le dashboard
            open_dashboard()
            
            print("\n🎯 Dashboard Audio Analysis démarré avec succès !")
            print("=" * 50)
            print("📊 Interface: http://localhost:5000")
            print("📡 API: http://localhost:5000/api/*")
            print("🔌 WebSocket: ws://localhost:5000")
            print("=" * 50)
            print("Appuyez sur Ctrl+C pour arrêter le serveur")
            
            # Attendre l'arrêt
            try:
                server_process.wait()
            except KeyboardInterrupt:
                print("\n🛑 Arrêt du serveur...")
                server_process.terminate()
                server_process.wait()
                print("✅ Serveur arrêté")
        
        else:
            print("❌ Impossible de démarrer le serveur")
            server_process.terminate()
            sys.exit(1)
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()