#!/usr/bin/env python3
"""Test de l'installation de l'analyseur audio"""

import sys
from pathlib import Path

def test_dependencies():
    """Test des dépendances"""
    print("🔍 Test des dépendances...")
    
    try:
        import librosa
        import numpy as np
        import matplotlib.pyplot as plt
        import scipy
        import soundfile as sf
        import pandas as pd
        from pathlib import Path
        print("✅ Toutes les dépendances sont disponibles")
        return True
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
        return False

def test_audio_generation():
    """Test de génération audio"""
    print("🎵 Test génération audio...")
    
    try:
        import numpy as np
        import soundfile as sf
        
        # Génération d'un signal test
        duration = 1.0
        sr = 44100
        frequency = 440  # La 4
        
        t = np.linspace(0, duration, int(duration * sr))
        signal = 0.5 * np.sin(2 * np.pi * frequency * t)
        
        # Sauvegarde
        test_file = "test_audio.wav"
        sf.write(test_file, signal, sr)
        
        # Vérification
        if Path(test_file).exists():
            print(f"✅ Fichier test créé: {test_file}")
            
            # Test de lecture
            data, sr_read = sf.read(test_file)
            print(f"✅ Lecture OK: {len(data)} échantillons à {sr_read}Hz")
            
            # Nettoyage
            Path(test_file).unlink()
            return True
        else:
            print("❌ Échec création fichier")
            return False
            
    except Exception as e:
        print(f"❌ Erreur génération audio: {e}")
        return False

def test_librosa():
    """Test spécifique de librosa"""
    print("📊 Test librosa...")
    
    try:
        import librosa
        import numpy as np
        
        # Signal test
        duration = 2.0
        sr = 22050
        signal = np.sin(2 * np.pi * 440 * np.linspace(0, duration, int(duration * sr)))
        
        # Tests librosa
        rms = librosa.feature.rms(y=signal)[0]
        spectral_centroid = librosa.feature.spectral_centroid(y=signal, sr=sr)[0]
        
        print(f"✅ RMS calculé: {np.mean(rms):.4f}")
        print(f"✅ Centroïde spectral: {np.mean(spectral_centroid):.1f} Hz")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur librosa: {e}")
        return False

def main():
    """Test principal"""
    print("🚀 Test de l'installation de l'analyseur audio")
    print("=" * 50)
    
    tests = [
        ("Dépendances", test_dependencies),
        ("Génération audio", test_audio_generation), 
        ("Librosa", test_librosa)
    ]
    
    results = []
    for name, test_func in tests:
        print(f"\n--- {name} ---")
        try:
            result = test_func()
            results.append(result)
        except Exception as e:
            print(f"❌ Erreur inattendue: {e}")
            results.append(False)
    
    print(f"\n{'=' * 50}")
    print("📋 RÉSULTATS:")
    
    for (name, _), result in zip(tests, results):
        status = "✅ OK" if result else "❌ ÉCHEC"
        print(f"  {name}: {status}")
    
    if all(results):
        print("\n🎉 Installation complète et fonctionnelle!")
        print("📝 N'oubliez pas de copier le code de l'artifact dans audio_analyzer.py")
        print("🎵 Placez vos fichiers audio dans le dossier stems_renoise/")
    else:
        print("\n⚠️  Certains tests ont échoué. Vérifiez les erreurs ci-dessus.")
    
    return all(results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
