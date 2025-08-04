#!/usr/bin/env python3
"""
Script simple pour tester la détection de votre référence MP3
"""

import os
import sys
from pathlib import Path

# Test 1: Analyseur simplifié (sans venv)
print("🧪 TEST 1: Analyseur Simplifié")
print("=" * 40)

try:
    from simple_comparison_analyzer import SimpleComparisonAnalyzer
    analyzer = SimpleComparisonAnalyzer()
    
    # Chercher votre référence
    project_path = Path("stems_renoise")
    if project_path.exists():
        # Recherche manuelle des références
        references = []
        for file_path in project_path.glob("*.mp3"):
            if any(pattern in file_path.name.lower() for pattern in ['ref', 'reference', 'demo', 'inspiration']):
                references.append(file_path)
        
        print(f"📚 Références détectées: {len(references)}")
        for ref in references:
            print(f"  • {ref.name}")
            
            # Test conversion MP3 vers WAV
            try:
                temp_wav = analyzer.convert_mp3_to_wav_temp(ref)
                print(f"    ✅ Conversion MP3→WAV OK")
                Path(temp_wav).unlink()  # Nettoie le fichier temporaire
            except Exception as conv_error:
                print(f"    ❌ Erreur conversion: {conv_error}")
    else:
        print("❌ Dossier stems_renoise non trouvé")
        
except Exception as e:
    print(f"❌ Erreur analyseur simplifié: {e}")

print("\n" + "=" * 40)

# Test 2: Analyseur avancé (avec venv)
print("🧪 TEST 2: Analyseur Avancé")
print("=" * 40)

try:
    # Vérifier si librosa est disponible
    import librosa
    print("✅ Librosa disponible")
    
    # Test avec statistical_frequency_analyzer
    from statistical_frequency_analyzer import StatisticalFrequencyAnalyzer
    analyzer = StatisticalFrequencyAnalyzer()
    
    # Chercher votre référence
    project_path = Path("stems_renoise")
    if project_path.exists():
        # Recherche manuelle des références
        references = []
        for file_path in project_path.glob("*.mp3"):
            if any(pattern in file_path.name.lower() for pattern in ['ref', 'reference', 'demo', 'inspiration']):
                references.append(file_path)
        
        print(f"📚 Références détectées: {len(references)}")
        for ref in references:
            print(f"  • {ref.name}")
            
            # Tester le chargement
            try:
                audio_data, sr = analyzer.load_audio(ref)
                print(f"    📊 Chargé: {len(audio_data)} échantillons à {sr}Hz")
            except Exception as load_error:
                print(f"    ❌ Erreur chargement: {load_error}")
    else:
        print("❌ Dossier stems_renoise non trouvé")
        
except ImportError as import_error:
    print(f"⚠️ Import failed: {import_error}")
    print("⚠️ Librosa non disponible (venv non activé)")
except Exception as e:
    print(f"❌ Erreur analyseur avancé: {e}")

print("\n" + "=" * 40)
print("🎯 RECOMMANDATIONS:")
print("- Analyseur simplifié: Toujours disponible")
print("- Analyseur avancé: Activez venv avec 'source audio_analysis_env/bin/activate'")
print("- Votre référence: reference_05 Tunox.mp3")