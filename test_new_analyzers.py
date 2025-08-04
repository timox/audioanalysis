#!/usr/bin/env python3
"""
Test des nouveaux analyseurs avec les fichiers existants
"""
from analysis_manager import AnalysisManager
from pathlib import Path

def main():
    manager = AnalysisManager()
    
    # Fichiers de test disponibles
    test_files = [
        "stems_renoise/SB_01_kick.wav",
        "stems_renoise/SB_02_snare.wav", 
        "stems_renoise/reference_05 Tunox.mp3"
    ]
    
    for test_file in test_files:
        test_path = Path(test_file)
        if test_path.exists():
            print(f"\n{'='*60}")
            print(f"🎵 Test avec: {test_path.name}")
            print(f"{'='*60}")
            
            try:
                # Test avec tous les analyseurs
                report = manager.run_analysis(
                    test_path,
                    analysis_types=['temporal', 'dynamics', 'frequency'],
                    parallel=False  # Séquentiel pour debug
                )
                
                print(f"\n📊 Résumé pour {test_path.name}:")
                print(f"  Qualité globale: {report['summary']['overall_quality']}")
                print(f"  Problèmes détectés: {len(report['summary']['main_issues'])}")
                
                if report['summary']['main_issues']:
                    print("  Issues:")
                    for issue in report['summary']['main_issues']:
                        print(f"    - {issue}")
                
                if report['recommendations']:
                    print("  Recommandations:")
                    for rec in report['recommendations']:
                        print(f"    - {rec}")
                
                # Focus sur l'analyse fréquentielle
                if 'frequency' in report['analyses']:
                    freq_analysis = report['analyses']['frequency']
                    freq_summary = freq_analysis['summary']
                    
                    print(f"\n🔊 Analyse Fréquentielle:")
                    print(f"  Évaluation: {freq_summary['overall_assessment']}")
                    print(f"  Score transparence: {freq_summary['transparency_score']}/100")
                    print(f"  Bande la plus compressée: {freq_summary['most_compressed_band']['band']} "
                          f"(ratio: {freq_summary['most_compressed_band']['ratio']}:1)")
                    print(f"  Problèmes de pumping: {freq_summary['pumping_issues']} bandes")
                    
                    # Analyse d'irrégularité par bande
                    irregularity = freq_analysis['results']['irregularity_analysis']
                    print(f"\n  📈 Régularité de compression par bande:")
                    for band_name, band_data in irregularity.items():
                        pattern = band_data['pattern_type']
                        impact = band_data['audibility_impact']
                        regularity = band_data['regularity_score']
                        print(f"    {band_name:10}: {pattern:12} (impact: {impact:6}, régularité: {regularity:.2f})")
                
            except Exception as e:
                print(f"❌ Erreur avec {test_path}: {e}")
                import traceback
                traceback.print_exc()
        else:
            print(f"⚠️ Fichier non trouvé: {test_file}")

if __name__ == "__main__":
    main()