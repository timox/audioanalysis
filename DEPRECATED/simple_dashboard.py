#!/usr/bin/env python3
"""
Dashboard simple pour l'analyse du projet
"""

import os
import sys
from pathlib import Path
import json
from simple_comparison_analyzer import SimpleComparisonAnalyzer

def main():
    print("🎵 DASHBOARD AUDIO ANALYSIS")
    print("=" * 60)
    
    # Vérifier l'environnement
    print("🔍 VÉRIFICATION DE L'ENVIRONNEMENT")
    print("-" * 50)
    
    # Vérifier l'analyseur simplifié
    try:
        analyzer = SimpleComparisonAnalyzer()
        print("✅ Analyseur simplifié: OK")
    except Exception as e:
        print(f"❌ Analyseur simplifié: {e}")
        return
    
    # Vérifier l'analyseur avancé
    try:
        import librosa
        print("✅ Analyseur avancé (librosa): OK")
        venv_active = True
    except ImportError:
        print("⚠️ Analyseur avancé (librosa): Non disponible")
        print("   Activez avec: source audio_analysis_env/bin/activate")
        venv_active = False
    
    print()
    
    # Vérifier le projet
    project_path = Path("stems_renoise")
    if not project_path.exists():
        print(f"❌ Projet non trouvé: {project_path}")
        return
    
    print("📁 ÉTAT DU PROJET")
    print("-" * 50)
    print(f"📂 Dossier: {project_path.name}")
    
    # Compter les fichiers
    wav_files = list(project_path.glob("*.wav"))
    mp3_files = list(project_path.glob("*.mp3"))
    
    print(f"🎵 Fichiers WAV: {len(wav_files)}")
    print(f"🎵 Fichiers MP3: {len(mp3_files)}")
    
    # Classification
    all_audio = wav_files + mp3_files
    masters = [f for f in all_audio if any(pattern in f.name.lower() 
              for pattern in ['master', 'final', 'mix', 'bounce'])]
    refs = [f for f in all_audio if any(pattern in f.name.lower() 
           for pattern in ['ref', 'reference', 'demo', 'inspiration'])]
    stems = [f for f in all_audio if f not in masters and f not in refs]
    
    print(f"🎯 Masters: {len(masters)}")
    print(f"📚 Références: {len(refs)}")
    print(f"🎼 Stems: {len(stems)}")
    
    # Afficher les fichiers principaux
    if masters:
        print(f"   Master principal: {masters[0].name}")
    if refs:
        print(f"   Référence: {refs[0].name}")
    
    print()
    
    # Menu simple
    print("🎛️ ACTIONS DISPONIBLES")
    print("-" * 50)
    print("1. 🎵 Analyser votre référence")
    print("2. 🎯 Comparer master vs référence")
    print("3. 📊 Analyser tout le projet")
    print("4. 🔄 Comparaison avancée (nécessite venv)")
    print("0. ❌ Quitter")
    print()
    
    choice = input("Votre choix [1]: ").strip()
    if not choice:
        choice = "1"
    
    if choice == "1":
        analyze_reference(analyzer, refs)
    elif choice == "2":
        compare_master_reference(analyzer, masters, refs)
    elif choice == "3":
        analyze_full_project(analyzer, project_path)
    elif choice == "4":
        if venv_active:
            print("🚀 Lancement de l'analyse avancée...")
            os.system("python3 demo_frequency_comparison.py")
        else:
            print("⚠️ Activez d'abord l'environnement virtuel:")
            print("   source audio_analysis_env/bin/activate")
    elif choice == "0":
        print("👋 Au revoir !")
    else:
        print("❌ Choix invalide")

def analyze_reference(analyzer, refs):
    """Analyser la référence"""
    if not refs:
        print("❌ Aucune référence trouvée")
        return
    
    print(f"🎵 Analyse de la référence: {refs[0].name}")
    try:
        analysis = analyzer.analyze_audio_file(refs[0])
        if 'audio_analysis' in analysis:
            audio = analysis['audio_analysis']
            print(f"📈 RMS: {audio.get('rms_db', 'N/A'):.2f} dB")
            print(f"🔊 Peak: {audio.get('peak_db', 'N/A'):.2f} dB")
            print(f"⚡ Dynamique: {audio.get('dynamic_range_db', 'N/A'):.2f} dB")
        print("✅ Analyse terminée")
    except Exception as e:
        print(f"❌ Erreur: {e}")

def compare_master_reference(analyzer, masters, refs):
    """Comparer master et référence"""
    if not masters or not refs:
        print("❌ Master ou référence manquant")
        return
    
    print(f"🔄 Comparaison: {masters[0].name} vs {refs[0].name}")
    try:
        comparison = analyzer.compare_two_files(masters[0], refs[0])
        if comparison:
            print("✅ Comparaison terminée - voir résultats ci-dessus")
        else:
            print("❌ Erreur lors de la comparaison")
    except Exception as e:
        print(f"❌ Erreur: {e}")

def analyze_full_project(analyzer, project_path):
    """Analyser tout le projet"""
    print(f"📊 Analyse complète du projet: {project_path.name}")
    try:
        result = analyzer.compare_project_files(project_path)
        if result:
            print("✅ Analyse complète terminée - voir résultats ci-dessus")
        else:
            print("❌ Erreur lors de l'analyse")
    except Exception as e:
        print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    main()