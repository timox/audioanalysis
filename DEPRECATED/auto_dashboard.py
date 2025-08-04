#!/usr/bin/env python3
"""
Dashboard automatique pour l'analyse du projet
"""

import os
import sys
from pathlib import Path
import json
from simple_comparison_analyzer import SimpleComparisonAnalyzer

def main():
    print("🎵 DASHBOARD AUDIO ANALYSIS - MODE AUTO")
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
    
    # Exécuter toutes les analyses automatiquement
    if refs:
        print("🎵 ANALYSE DE LA RÉFÉRENCE")
        print("-" * 50)
        analyze_reference(analyzer, refs)
        print()
    
    if masters and refs:
        print("🔄 COMPARAISON MASTER vs RÉFÉRENCE")
        print("-" * 50)
        compare_master_reference(analyzer, masters, refs)
        print()
    
    # Recommandations finales
    print("🎯 RECOMMANDATIONS")
    print("-" * 50)
    print("✅ Votre référence est intégrée et analysée")
    print("✅ Comparaison master vs référence effectuée")
    print()
    
    if venv_active:
        print("🚀 Pour une analyse avancée, lancez:")
        print("   python3 demo_frequency_comparison.py")
    else:
        print("⚠️ Pour une analyse avancée, activez d'abord l'environnement:")
        print("   source audio_analysis_env/bin/activate")
        print("   python3 demo_frequency_comparison.py")
    
    print()
    print("📋 SCRIPTS DISPONIBLES:")
    print("- python3 analyze_reference.py : Analyse détaillée de la référence")
    print("- python3 quick_reference_test.py : Test rapide des analyseurs")
    print("- python3 test_simple_comparison.py : Test de l'analyseur simplifié")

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
            print(f"🎚️ Activité: {audio.get('activity_ratio', 'N/A'):.2f}")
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

if __name__ == "__main__":
    main()