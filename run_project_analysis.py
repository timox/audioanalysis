#!/usr/bin/env python3
"""
Script final pour analyser le projet complet avec la référence
"""

import os
import sys
from pathlib import Path
import json
from simple_comparison_analyzer import SimpleComparisonAnalyzer

def main():
    print("🎵 ANALYSE COMPLÈTE DU PROJET")
    print("=" * 60)
    
    # Initialiser l'analyseur
    analyzer = SimpleComparisonAnalyzer()
    
    # Dossier du projet
    project_path = Path("stems_renoise")
    
    if not project_path.exists():
        print(f"❌ Dossier projet non trouvé: {project_path}")
        return
    
    print(f"📁 Analyse du projet: {project_path.name}")
    print()
    
    try:
        # Analyser le projet complet
        print("🔍 Analyse du projet en cours...")
        project_analysis = analyzer.compare_project_files(project_path)
        
        print("📊 RÉSULTATS D'ANALYSE DU PROJET")
        print("=" * 60)
        
        # Informations générales
        if 'project_info' in project_analysis:
            info = project_analysis['project_info']
            print(f"📁 Nom du projet: {info['name']}")
            print(f"📈 Fichiers analysés: {info['total_files']}")
            print(f"🎵 Stems: {info['stems']}")
            print(f"🎯 Masters: {info['masters']}")
            print(f"📚 Références: {info['references']}")
            print()
        
        # Analyse des fichiers
        if 'files' in project_analysis:
            print("📋 FICHIERS ANALYSÉS")
            print("-" * 50)
            files = project_analysis['files']
            for file_name, file_data in files.items():
                if isinstance(file_data, dict) and 'audio_analysis' in file_data:
                    audio = file_data['audio_analysis']
                    print(f"🎵 {file_name}:")
                    print(f"   📈 RMS: {audio.get('rms_db', 'N/A'):.2f} dB")
                    print(f"   🔊 Peak: {audio.get('peak_db', 'N/A'):.2f} dB")
                    print(f"   ⚡ Dynamique: {audio.get('dynamic_range_db', 'N/A'):.2f} dB")
                    print()
        
        # Comparaisons
        if 'comparisons' in project_analysis:
            print("🔄 COMPARAISONS")
            print("-" * 50)
            comparisons = project_analysis['comparisons']
            
            # Comparaison master vs référence
            if 'master_vs_reference' in comparisons:
                print("🎯 MASTER vs RÉFÉRENCE")
                print("-" * 30)
                comp = comparisons['master_vs_reference']
                if isinstance(comp, dict):
                    print(f"📊 Similarité: {comp.get('similarity_score', 'N/A'):.2f}")
                    print(f"📈 Différence RMS: {comp.get('rms_difference_db', 'N/A'):.2f} dB")
                    print(f"🔊 Différence Peak: {comp.get('peak_difference_db', 'N/A'):.2f} dB")
                    print()
        
        # Sauvegarder les résultats
        output_file = project_path / "analysis_results.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(project_analysis, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Résultats sauvegardés dans: {output_file}")
        print("✅ Analyse complète terminée !")
        print()
        print("🎯 RECOMMANDATIONS:")
        print("- Utilisez 'source audio_analysis_env/bin/activate' pour l'analyse avancée")
        print("- Consultez analysis_results.json pour les détails complets")
        print("- Votre référence reference_05 Tunox.mp3 est maintenant intégrée")
        
    except Exception as e:
        print(f"❌ Erreur lors de l'analyse: {e}")
        import traceback
        traceback.print_exc()
        return

if __name__ == "__main__":
    main()