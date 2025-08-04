#!/usr/bin/env python3
"""
Meta-Lanceur Audio Ultimate - Version Simple et Rapide
Choix entre différents modes d'analyse sans crash
"""

import sys
from pathlib import Path

def show_menu():
    """Afficher le menu principal"""
    print("🎵 ANALYSEUR AUDIO ULTIMATE")
    print("=" * 40)
    print()
    print("MODES D'ANALYSE DISPONIBLES :")
    print()
    print("📊 ANALYSES RAPIDES :")
    print("  1. 🔬 Dashboard Workflows (NOUVEAU)")
    print("     • Menu graphique avec 6 types d'analyse")
    print("     • Interface moderne et intuitive")
    print("     • http://localhost:8894")
    print()
    print("  2. ⚡ Dashboard Simple Optimisé")
    print("     • Workflow 3 étapes maximum")
    print("     • Réutilisation intelligente")
    print("     • http://localhost:8893")
    print()
    print("📈 ANALYSES SPÉCIALISÉES :")
    print("  3. 🎯 Analyseur Simple (sans dépendances)")
    print("     • Test rapide mode console")
    print("     • Fonctionne sans librosa")
    print()
    print("  4. 🔗 Matrice de Corrélation")
    print("     • Analyse des relations stems")
    print("     • Détection problèmes de phase")
    print()
    print("  5. 💾 Génération de Données")
    print("     • Générer données corrélation")
    print("     • Mode sans matplotlib")
    print()
    print("⚙️ UTILITAIRES :")
    print("  6. 📖 Documentation complète")
    print("  7. 🧪 Tests de validation")
    print("  8. 📝 Voir les logs d'erreur")
    print()
    print("  0. ❌ Quitter")
    print()

def launch_workflow_dashboard():
    """Lancer le dashboard avec menu workflows"""
    print("🚀 Lancement Dashboard Workflows...")
    print("URL : http://localhost:8894")
    print("Ctrl+C pour arrêter")
    
    try:
        from workflow_menu_dashboard import WorkflowMenuHandler
        from http.server import HTTPServer
        
        server = HTTPServer(('localhost', 8894), WorkflowMenuHandler)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Dashboard arrêté")
    except Exception as e:
        print(f"❌ Erreur : {e}")

def launch_simple_dashboard():
    """Lancer le dashboard simple optimisé"""
    print("🚀 Lancement Dashboard Simple...")
    print("URL : http://localhost:8893")
    print("Ctrl+C pour arrêter")
    
    try:
        from simple_optimized_dashboard import SimpleHandler
        from http.server import HTTPServer
        
        server = HTTPServer(('localhost', 8893), SimpleHandler)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Dashboard arrêté")
    except Exception as e:
        print(f"❌ Erreur : {e}")

def run_simple_analyzer():
    """Lancer l'analyseur simple en mode console"""
    print("🔬 Test Analyseur Simple...")
    
    try:
        import subprocess
        result = subprocess.run([sys.executable, "test_simple_comparison.py"], 
                              capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print("✅ Test réussi !")
            print(result.stdout)
        else:
            print("❌ Erreur dans le test :")
            print(result.stderr)
    except Exception as e:
        print(f"❌ Erreur : {e}")

def generate_correlation_matrix():
    """Générer la matrice de corrélation"""
    print("🔗 Génération Matrice de Corrélation...")
    
    try:
        import subprocess
        result = subprocess.run([sys.executable, "correlation_data_generator.py"], 
                              capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0:
            print("✅ Matrice générée !")
            print(result.stdout)
        else:
            print("❌ Erreur :")
            print(result.stderr)
    except Exception as e:
        print(f"❌ Erreur : {e}")

def generate_correlation_data():
    """Générer les données de corrélation sans matplotlib"""
    print("💾 Génération Données Corrélation...")
    
    try:
        from correlation_data_generator import generate_correlation_data
        result = generate_correlation_data()
        
        if result:
            print("✅ Données générées avec succès !")
        else:
            print("❌ Échec de la génération")
    except Exception as e:
        print(f"❌ Erreur : {e}")

def show_documentation():
    """Afficher la documentation"""
    print("📖 Documentation disponible :")
    print()
    
    docs = [
        ("DOCUMENTATION_COMPLETE.md", "Documentation système complète"),
        ("README_VENV.md", "Guide environnement virtuel"),
        ("CLAUDE.md", "Instructions projet")
    ]
    
    for doc_file, description in docs:
        if Path(doc_file).exists():
            print(f"✅ {doc_file} - {description}")
        else:
            print(f"❌ {doc_file} - Manquant")
    
    print()
    print("💡 Conseil : cat DOCUMENTATION_COMPLETE.md | head -50")

def run_tests():
    """Lancer les tests de validation"""
    print("🧪 Tests de Validation...")
    
    tests = [
        ("test_simple_comparison.py", "Test analyseur simple"),
        ("demo_frequency_comparison.py", "Test analyseur avancé (avec venv)")
    ]
    
    for test_file, description in tests:
        if Path(test_file).exists():
            print(f"📁 {test_file} - {description}")
            try:
                import subprocess
                result = subprocess.run([sys.executable, test_file], 
                                      capture_output=True, text=True, timeout=30)
                
                if result.returncode == 0:
                    print(f"  ✅ Réussi")
                else:
                    print(f"  ❌ Échec")
                    print(f"  Erreur : {result.stderr[:200]}")
            except Exception as e:
                print(f"  ❌ Erreur d'exécution : {e}")
        else:
            print(f"❌ {test_file} - Manquant")
        print()

def show_error_logs():
    """Afficher les logs d'erreur récents"""
    print("📝 Logs d'Erreur...")
    
    logs_dir = Path("logs")
    if not logs_dir.exists():
        print("❌ Dossier logs/ non trouvé")
        return
    
    # Chercher le fichier de log le plus récent
    log_files = list(logs_dir.glob("errors_*.log"))
    
    if not log_files:
        print("✅ Aucun log d'erreur trouvé")
        return
    
    latest_log = max(log_files, key=lambda f: f.stat().st_mtime)
    print(f"📄 Fichier le plus récent : {latest_log}")
    
    try:
        with open(latest_log, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        if lines:
            print("🔍 Dernières erreurs :")
            for line in lines[-10:]:  # 10 dernières lignes
                print(f"  {line.strip()}")
        else:
            print("✅ Aucune erreur dans le fichier")
    except Exception as e:
        print(f"❌ Erreur lecture : {e}")

def main():
    """Fonction principale"""
    while True:
        try:
            show_menu()
            choice = input("Votre choix [1]: ").strip()
            
            if not choice:
                choice = "1"  # Défaut : Dashboard Workflows
            
            if choice == "0":
                print("👋 Au revoir !")
                break
            elif choice == "1":
                launch_workflow_dashboard()
            elif choice == "2":
                launch_simple_dashboard()
            elif choice == "3":
                run_simple_analyzer()
            elif choice == "4":
                generate_correlation_matrix()
            elif choice == "5":
                generate_correlation_data()
            elif choice == "6":
                show_documentation()
            elif choice == "7":
                run_tests()
            elif choice == "8":
                show_error_logs()
            else:
                print("❌ Choix invalide")
            
            if choice not in ["0", "1", "2"]:  # Les dashboards restent actifs
                input("\nAppuyez sur Entrée pour continuer...")
        
        except KeyboardInterrupt:
            print("\n👋 Arrêt demandé")
            break
        except Exception as e:
            print(f"\n❌ Erreur inattendue : {e}")
            input("Appuyez sur Entrée pour continuer...")

if __name__ == "__main__":
    main()