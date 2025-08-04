#!/usr/bin/env python3
"""
Lancement direct du dashboard sans prompts
"""
import subprocess
import sys
import os

def main():
    print("🚀 Lancement du Dashboard Audio Analysis")
    print("=" * 50)
    print("📊 Ouverture dans votre navigateur...")
    print("🔗 URL: http://localhost:8501")
    print("⏹️  Pour arrêter: Ctrl+C")
    print()
    
    # Définir les variables d'environnement pour éviter les prompts
    env = os.environ.copy()
    env['STREAMLIT_BROWSER_GATHER_USAGE_STATS'] = 'false'
    env['STREAMLIT_GLOBAL_DISABLE_WATCHDOG_WARNING'] = 'true'
    
    # Lancer streamlit
    cmd = [
        sys.executable, "-m", "streamlit", "run", "audio_dashboard.py",
        "--server.port", "8501",
        "--server.address", "localhost",
        "--browser.gatherUsageStats", "false"
    ]
    
    try:
        subprocess.run(cmd, env=env)
    except KeyboardInterrupt:
        print("\n👋 Dashboard arrêté")
    except Exception as e:
        print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    main()