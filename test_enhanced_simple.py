#!/usr/bin/env python3
"""Test simple de l'analyseur enrichi"""

import sys
import os
from pathlib import Path

# Test d'import des modules
try:
    import librosa
    import numpy as np
    import matplotlib.pyplot as plt
    print("✅ Modules importés avec succès")
except ImportError as e:
    print(f"❌ Erreur d'import: {e}")
    sys.exit(1)

# Test sur un seul fichier
stems_folder = Path("./stems_renoise")
if not stems_folder.exists():
    print(f"❌ Dossier {stems_folder} non trouvé")
    sys.exit(1)

# Recherche d'un fichier audio
audio_files = list(stems_folder.glob("*.wav"))
if not audio_files:
    print("❌ Aucun fichier WAV trouvé")
    sys.exit(1)

test_file = audio_files[0]
print(f"🎵 Test sur: {test_file.name}")

try:
    # Import de la classe
    from enhanced_audio_analyzer import EnhancedAudioAnalyzer
    
    # Test d'analyse simple
    analyzer = EnhancedAudioAnalyzer(str(test_file))
    temporal_data = analyzer.analyze_temporal_activity()
    
    print(f"✅ Analyse temporelle réussie:")
    print(f"  - Durée: {temporal_data['total_duration']:.1f}s")
    print(f"  - Activité: {temporal_data['activity_ratio']*100:.1f}%")
    print(f"  - Points temporels: {len(temporal_data['times'])}")
    
    # Test de détection de pistes fantômes
    ghost_issues = analyzer.detect_ghost_track_issues(temporal_data)
    print(f"  - Problèmes détectés: {len(ghost_issues)}")
    
    for issue in ghost_issues:
        print(f"    • {issue['type']}: {issue['message']}")
    
    print("\n🎉 Test réussi ! L'analyseur enrichi fonctionne.")
    
except Exception as e:
    print(f"❌ Erreur pendant l'analyse: {e}")
    import traceback
    traceback.print_exc()