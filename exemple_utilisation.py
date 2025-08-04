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
