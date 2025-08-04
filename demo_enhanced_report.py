#!/usr/bin/env python3
"""Démonstration du rapport enrichi sur quelques pistes"""

import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')  # Backend sans affichage pour les serveurs

try:
    from enhanced_audio_analyzer import EnhancedMultiTrackAnalyzer
    print("✅ Module enhanced_audio_analyzer importé")
except ImportError as e:
    print(f"❌ Erreur d'import: {e}")
    sys.exit(1)

def demo_enhanced_analysis():
    """Démonstration de l'analyse enrichie"""
    
    stems_folder = "./stems_renoise"
    
    print("🎵 Démonstration de l'Analyseur Audio Enrichi")
    print("=" * 50)
    
    # Initialisation
    analyzer = EnhancedMultiTrackAnalyzer(stems_folder, expected_level_db=-12)
    
    # Limitation à 3 pistes pour la démo
    print("📊 Analyse temporelle (démonstration sur 3 pistes max)...")
    
    # Recherche des fichiers
    audio_files = list(Path(stems_folder).glob("*.wav"))[:3]  # Limiter à 3 pour la démo
    
    if not audio_files:
        print("❌ Aucun fichier audio trouvé")
        return
    
    print(f"🔍 Fichiers sélectionnés pour la démo:")
    for f in audio_files:
        print(f"  • {f.name}")
    
    # Analyse manuelle des pistes sélectionnées
    from enhanced_audio_analyzer import EnhancedAudioAnalyzer
    from audio_analyzer import AudioAnalyzer
    
    for audio_file in audio_files:
        track_name = audio_file.stem
        print(f"\n📈 Analyse de: {track_name[:50]}...")
        
        try:
            # Analyse standard
            standard_analyzer = AudioAnalyzer(str(audio_file))
            standard_analysis = standard_analyzer.generate_mastering_recommendations()
            
            # Analyse temporelle
            enhanced_analyzer = EnhancedAudioAnalyzer(str(audio_file))
            temporal_data = enhanced_analyzer.analyze_temporal_activity()
            ghost_issues = enhanced_analyzer.detect_ghost_track_issues(temporal_data)
            
            # Stockage
            analyzer.track_analyses[track_name] = standard_analysis
            analyzer.temporal_data[track_name] = {
                'temporal_analysis': temporal_data,
                'ghost_issues': ghost_issues,
                'file_path': str(audio_file)
            }
            
            # Affichage des résultats
            print(f"  ✅ Durée: {temporal_data['total_duration']:.1f}s")
            print(f"  ✅ Activité: {temporal_data['activity_ratio']*100:.1f}%")
            print(f"  ✅ Problèmes temporels: {len(ghost_issues)}")
            
            if ghost_issues:
                for issue in ghost_issues:
                    print(f"    • {issue['type']}: {issue['severity']} - {issue['message']}")
            
        except Exception as e:
            print(f"    ❌ Erreur: {e}")
            continue
    
    # Génération du rapport
    if analyzer.track_analyses:
        print(f"\n📋 Génération du rapport enrichi...")
        
        try:
            # Génération des visualisations
            analyzer.generate_temporal_visualization()
            print("  ✅ Visualisations générées")
            
            # Statistiques temporelles
            print(f"\n📊 STATISTIQUES TEMPORELLES:")
            analyzer._print_temporal_statistics()
            
            # Pistes fantômes
            ghost_tracks = analyzer._identify_ghost_tracks()
            
            # Sauvegarde du rapport
            analyzer._save_enhanced_report()
            
            print(f"\n🎉 Démonstration terminée avec succès!")
            print(f"📁 Fichiers générés dans: {stems_folder}/")
            print(f"  • enhanced_mastering_report.txt")
            print(f"  • timeline_overview.png")
            print(f"  • activity_matrix.png")
            print(f"  • ghost_tracks_analysis.png")
            print(f"  • detail_*.png (pour chaque piste problématique)")
            
        except Exception as e:
            print(f"❌ Erreur lors de la génération: {e}")
            import traceback
            traceback.print_exc()
    
    else:
        print("❌ Aucune analyse réussie")

if __name__ == "__main__":
    demo_enhanced_analysis()