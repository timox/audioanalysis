#!/usr/bin/env python3
"""
Script simple pour analyser votre référence avec l'analyseur simplifié
"""

import os
import sys
from pathlib import Path
from simple_comparison_analyzer import SimpleComparisonAnalyzer

def main():
    print("🎵 ANALYSE DE VOTRE RÉFÉRENCE")
    print("=" * 50)
    
    # Initialiser l'analyseur
    analyzer = SimpleComparisonAnalyzer()
    
    # Chemin vers votre référence
    reference_path = Path("stems_renoise/reference_05 Tunox.mp3")
    
    if not reference_path.exists():
        print(f"❌ Référence non trouvée: {reference_path}")
        return
    
    print(f"📁 Analyse de: {reference_path.name}")
    print()
    
    try:
        # Analyser le fichier
        analysis = analyzer.analyze_audio_file(reference_path)
        
        print("📊 STRUCTURE DES DONNÉES")
        print("-" * 30)
        print(f"Type: {type(analysis)}")
        print(f"Clés: {list(analysis.keys()) if isinstance(analysis, dict) else 'N/A'}")
        print()
        
        if isinstance(analysis, dict):
            # Informations fichier
            if 'file_info' in analysis:
                print("📁 INFORMATIONS FICHIER")
                print("-" * 30)
                file_info = analysis['file_info']
                for key, value in file_info.items():
                    if isinstance(value, (int, float)):
                        if key == 'duration':
                            print(f"⏱️  Durée: {value:.1f} secondes")
                        elif key == 'sample_rate':
                            print(f"🎚️  Taux d'échantillonnage: {value} Hz")
                        elif key == 'file_size':
                            print(f"📊 Taille fichier: {value/1024/1024:.1f} MB")
                        else:
                            print(f"{key}: {value}")
                    else:
                        print(f"{key}: {value}")
                print()
            
            # Analyse audio
            if 'audio_analysis' in analysis:
                print("🎵 ANALYSE AUDIO")
                print("-" * 30)
                audio_analysis = analysis['audio_analysis']
                for key, value in audio_analysis.items():
                    if isinstance(value, (int, float)):
                        if key == 'rms_level':
                            print(f"📈 Niveau RMS: {value:.2f}")
                        elif key == 'peak_level':
                            print(f"🔊 Niveau peak: {value:.2f}")
                        elif key == 'dynamic_range_db':
                            print(f"⚡ Dynamique: {value:.2f} dB")
                        elif key == 'crest_factor':
                            print(f"🎭 Crest factor: {value:.2f}")
                        elif key == 'zero_crossings':
                            print(f"🌊 Zero crossings: {value}")
                        else:
                            print(f"{key}: {value:.2f}")
                    else:
                        print(f"{key}: {value}")
                print()
            
            # Analyse simplifiée des bandes
            if 'audio_analysis' in analysis:
                audio_data = analysis['audio_analysis']
                if 'band_analysis' in audio_data:
                    print("🎛️ ANALYSE PAR BANDES")
                    print("-" * 30)
                    bands = audio_data['band_analysis']
                    for band_name, band_data in bands.items():
                        if isinstance(band_data, dict) and 'energy' in band_data:
                            print(f"{band_name}: {band_data['energy']:.2f} dB")
                    print()
            
            print("✅ Analyse terminée avec succès !")
            print("🎯 Utilisez cette référence avec l'analyseur de projet")
        else:
            print(f"❌ Format de données inattendu: {type(analysis)}")
        
    except Exception as e:
        print(f"❌ Erreur lors de l'analyse: {e}")
        return

if __name__ == "__main__":
    main()