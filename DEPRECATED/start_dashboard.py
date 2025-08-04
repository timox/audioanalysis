#!/usr/bin/env python3
"""
Script simple pour démarrer le dashboard
"""
import os
import sys

# Configurer l'environnement pour éviter les prompts
os.environ['STREAMLIT_BROWSER_GATHER_USAGE_STATS'] = 'false'
os.environ['STREAMLIT_GLOBAL_SUPPRESS_DEPRECATION_WARNINGS'] = 'true'

print("🚀 Démarrage du Dashboard...")
print("🔗 Ouvrez http://localhost:8501 dans votre navigateur")
print("⏹️  Ctrl+C pour arrêter")
print()

# Importer et lancer streamlit directement
try:
    import streamlit.web.cli as stcli
    import streamlit as st
    
    # Configurer streamlit
    sys.argv = ["streamlit", "run", "audio_dashboard.py", "--server.port=8501"]
    stcli.main()
    
except ImportError:
    print("❌ Streamlit non installé")
    print("Installation: pip install streamlit plotly pandas")
except Exception as e:
    print(f"❌ Erreur: {e}")