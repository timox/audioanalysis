#!/usr/bin/env python3
"""
Script de lancement du dashboard d'analyse audio
Lance le backend et ouvre le dashboard dans le navigateur
"""

import os
import sys
import time
import subprocess
import webbrowser
from pathlib import Path
import threading
import signal

def launch_backend():
    """Lancer le backend en arrière-plan"""
    
    backend_script = Path(__file__).parent / "dashboard_backend.py"
    
    if not backend_script.exists():
        print("❌ Erreur: dashboard_backend.py non trouvé")
        return None
    
    print("🚀 Lancement du backend...")
    
    # Lancer le backend
    process = subprocess.Popen([
        sys.executable, str(backend_script)
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    
    # Attendre que le serveur soit prêt
    for i in range(10):
        if process.poll() is not None:
            # Le processus s'est arrêté
            stdout, stderr = process.communicate()
            print(f"❌ Erreur backend: {stderr}")
            return None
        
        try:
            import urllib.request
            urllib.request.urlopen("http://localhost:8080/api/status", timeout=1)
            print("✅ Backend prêt")
            break
        except:
            time.sleep(1)
    else:
        print("❌ Timeout - Backend non accessible")
        return None
    
    return process

def open_dashboard():
    """Ouvrir le dashboard dans le navigateur"""
    
    dashboard_file = Path(__file__).parent / "audio_analysis_dashboard.html"
    
    if not dashboard_file.exists():
        print("❌ Erreur: audio_analysis_dashboard.html non trouvé")
        return False
    
    print("🌐 Ouverture du dashboard...")
    
    # Ouvrir dans le navigateur
    webbrowser.open(f"file://{dashboard_file.absolute()}")
    
    return True

def main():
    """Point d'entrée principal"""
    
    print("🎵 Audio Analysis Dashboard Launcher")
    print("====================================")
    
    # Vérifier Python 3
    if sys.version_info < (3, 6):
        print("❌ Python 3.6+ requis")
        sys.exit(1)
    
    # Lancer le backend
    backend_process = launch_backend()
    
    if not backend_process:
        print("❌ Impossible de lancer le backend")
        sys.exit(1)
    
    # Ouvrir le dashboard
    if not open_dashboard():
        print("❌ Impossible d'ouvrir le dashboard")
        backend_process.terminate()
        sys.exit(1)
    
    print("✅ Dashboard lancé avec succès!")
    print()
    print("🌐 Dashboard: file://audio_analysis_dashboard.html")
    print("🔧 Backend API: http://localhost:8080")
    print()
    print("Appuyez sur Ctrl+C pour arrêter")
    
    # Fonction pour arrêter proprement
    def signal_handler(signum, frame):
        print("\n🛑 Arrêt du dashboard...")
        if backend_process:
            backend_process.terminate()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    try:
        # Attendre que le backend se termine
        backend_process.wait()
    except KeyboardInterrupt:
        print("\n🛑 Arrêt du dashboard...")
        backend_process.terminate()

if __name__ == "__main__":
    main()