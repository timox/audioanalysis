#!/bin/bash

echo "🎵 Installation de l'analyseur audio pour Ubuntu 22.04"
echo "=================================================="

# Vérification de l'environnement virtuel
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "⚠️  Vous devriez être dans un environnement virtuel"
    echo "Voulez-vous continuer ? (y/N)"
    read -r response
    if [[ ! "$response" =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Création du dossier de travail
WORK_DIR="$HOME/audio_analysis"
mkdir -p "$WORK_DIR"
cd "$WORK_DIR"

echo "📁 Dossier de travail: $WORK_DIR"

# Création du dossier pour les stems
mkdir -p stems_renoise
echo "📂 Dossier stems créé: stems_renoise/"

# Téléchargement/création du script principal
echo "📝 Création du script audio_analyzer.py..."

cat > audio_analyzer.py << 'EOFSRIPT'
# Copiez ici le contenu complet de l'artifact "Scripts d'analyse audio pré-mastering"
# (Le script est trop long pour être inclus directement dans ce bash)

print("❌ ATTENTION: Vous devez copier le code de l'artifact dans ce fichier!")
print("📋 Ouvrez l'artifact 'Scripts d'analyse audio pré-mastering' et copiez tout le contenu")
print("📝 Puis remplacez ce message dans audio_analyzer.py")
EOFSRIPT

# Test des dépendances
echo "🔍 Vérification des dépendances..."

python3 -c "
try:
    import librosa, numpy, matplotlib, scipy, soundfile, pandas
    print('✅ Toutes les dépendances Python sont installées')
except ImportError as e:
    print(f'❌ Dépendance manquante: {e}')
    print('Installez avec: pip install librosa numpy matplotlib scipy soundfile pandas')
"

# Création d'un script de test
echo "🧪 Création du script de test..."

cat > test_installation.py << 'EOFTEST'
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
EOFTEST

chmod +x test_installation.py

# Création d'un exemple d'utilisation
cat > exemple_utilisation.py << 'EOFEXAMPLE'
#!/usr/bin/env python3
"""Exemple d'utilisation de l'analyseur audio"""

# IMPORTANT: D'abord copiez le code de l'artifact dans audio_analyzer.py !

try:
    from audio_analyzer import analyze_project_tracks, analyze_track
    
    print("🎵 Analyseur audio - Exemple d'utilisation")
    print("=" * 45)
    
    # Vérification du dossier stems
    import os
    if not os.path.exists("stems_renoise"):
        print("📁 Création du dossier stems_renoise/")
        os.makedirs("stems_renoise")
    
    # Vérification des fichiers audio
    audio_files = []
    for ext in ["wav", "aiff", "flac"]:
        audio_files.extend(glob.glob(f"stems_renoise/*.{ext}"))
    
    if audio_files:
        print(f"🎵 {len(audio_files)} fichiers audio trouvés")
        
        # Analyse du projet
        print("\n🔍 Lancement de l'analyse...")
        results = analyze_project_tracks("./stems_renoise", expected_level_db=-12)
        
        if results:
            print("\n✅ Analyse terminée!")
        else:
            print("\n❌ Erreur pendant l'analyse")
    else:
        print("📂 Dossier stems_renoise/ vide")
        print("💡 Placez vos fichiers audio exportés de Renoise dans ce dossier")
        print("   (formats supportés: WAV, AIFF, FLAC)")

except ImportError:
    print("❌ Impossible d'importer audio_analyzer")
    print("📋 Vous devez d'abord copier le code de l'artifact dans audio_analyzer.py")
    print("\n📝 Instructions:")
    print("1. Ouvrez l'artifact 'Scripts d'analyse audio pré-mastering'")
    print("2. Copiez tout le contenu")
    print("3. Collez dans le fichier audio_analyzer.py")
    print("4. Sauvegardez")
    print("5. Relancez ce script")

except Exception as e:
    print(f"❌ Erreur: {e}")
EOFEXAMPLE

chmod +x exemple_utilisation.py

echo ""
echo "✅ Installation terminée!"
echo ""
echo "📋 PROCHAINES ÉTAPES:"
echo "1. Copiez le code de l'artifact dans audio_analyzer.py:"
echo "   nano audio_analyzer.py"
echo ""
echo "2. Testez l'installation:"
echo "   python3 test_installation.py"
echo ""
echo "3. Placez vos stems dans stems_renoise/ et testez:"
echo "   python3 exemple_utilisation.py"
echo ""
echo "4. Ou utilisez directement:"
echo "   python3 -c \"from audio_analyzer import analyze_project_tracks; analyze_project_tracks('./stems_renoise')\""
echo ""
echo "📁 Fichiers créés:"
echo "  - audio_analyzer.py (à compléter avec le code de l'artifact)"
echo "  - test_installation.py"
echo "  - exemple_utilisation.py"
echo "  - stems_renoise/ (dossier pour vos fichiers)"
