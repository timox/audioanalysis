#!/usr/bin/env python3
"""
Lanceur Audio Simplifié - Sans crash
Version allégée pour éviter les problèmes de sortie volumineuse
"""

import sys
import subprocess
from pathlib import Path

def show_menu():
    """Menu principal simple"""
    print("\n🎵 ANALYSEUR AUDIO SIMPLIFIÉ")
    print("=" * 35)
    print("1. 🔬 Dashboard Moderne")
    print("2. 🎯 Test Analyseur Simple")  
    print("3. 📊 Dashboard Standalone")
    print("0. ❌ Quitter")

def launch_modern_dashboard():
    """Lancer le dashboard moderne"""
    print("\n🚀 Lancement Dashboard Moderne...")
    print("URL: http://localhost:8899")
    print("Ctrl+C pour arrêter\n")
    
    try:
        subprocess.run([sys.executable, "modern_workflow_server.py"])
    except KeyboardInterrupt:
        print("\n👋 Dashboard arrêté")
    except Exception as e:
        print(f"❌ Erreur: {e}")

def run_simple_test():
    """Test analyseur simple"""
    print("\n🔬 Test Analyseur Simple...")
    
    try:
        result = subprocess.run([sys.executable, "test_simple_comparison.py"], 
                              capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print("✅ Test réussi !")
            # Afficher seulement les dernières lignes
            lines = result.stdout.strip().split('\n')
            for line in lines[-10:]:  # Dernières 10 lignes seulement
                print(line)
        else:
            print("❌ Erreur:", result.stderr[:200])  # Limiter l'affichage
            
    except Exception as e:
        print(f"❌ Erreur: {e}")

def open_standalone():
    """Ouvrir dashboard standalone dans navigateur"""
    print("\n📊 Ouverture Dashboard Standalone...")
    
    standalone_file = Path("dashboard_standalone.html")
    if standalone_file.exists():
        import webbrowser
        try:
            webbrowser.open(f"file://{standalone_file.absolute()}")
            print("✅ Dashboard ouvert dans le navigateur")
        except:
            print(f"📁 Ouvrez manuellement: {standalone_file.absolute()}")
    else:
        print("❌ Fichier dashboard_standalone.html non trouvé")

def main():
    """Point d'entrée principal"""
    while True:
        show_menu()
        
        try:
            choice = input("\nVotre choix [1-3, 0]: ").strip()
            
            if choice == "0":
                print("👋 Au revoir !")
                break
            elif choice == "1":
                launch_modern_dashboard()
            elif choice == "2":
                run_simple_test()
            elif choice == "3":
                open_standalone()
            else:
                print("❌ Choix invalide")
                
        except KeyboardInterrupt:
            print("\n👋 Au revoir !")
            break
        except Exception as e:
            print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    main()