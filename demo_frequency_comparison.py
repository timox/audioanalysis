#!/usr/bin/env python3
"""
Démonstration de l'Analyseur de Comparaison Multi-Bandes
Exemple d'utilisation avec données de test
"""

import numpy as np
import matplotlib.pyplot as plt
from advanced_comparison_analyzer import AdvancedComparisonAnalyzer

def generate_test_signals():
    """Génère des signaux de test pour démonstration"""
    
    sr = 44100
    duration = 5.0  # 5 secondes
    t = np.linspace(0, duration, int(duration * sr))
    
    # Signal 1: Mix équilibré
    bass = 0.3 * np.sin(2 * np.pi * 80 * t)  # 80 Hz
    mid = 0.2 * np.sin(2 * np.pi * 1000 * t)  # 1 kHz
    treble = 0.1 * np.sin(2 * np.pi * 8000 * t)  # 8 kHz
    signal1 = bass + mid + treble
    
    # Signal 2: Mix avec plus de graves
    bass_boosted = 0.6 * np.sin(2 * np.pi * 80 * t)  # Plus de basses
    mid_reduced = 0.1 * np.sin(2 * np.pi * 1000 * t)  # Moins de mediums
    treble_same = 0.1 * np.sin(2 * np.pi * 8000 * t)  # Aigus identiques
    signal2 = bass_boosted + mid_reduced + treble_same
    
    # Signal 3: Master "compressé"
    signal3 = np.tanh(signal1 * 1.5) * 0.8  # Compression/saturation
    
    return {
        'signal_equilibre': signal1,
        'signal_graves_boostes': signal2,
        'signal_compresse': signal3
    }, sr

def demo_frequency_analysis():
    """Démonstration de l'analyse par bandes de fréquences"""
    
    print("🎛️ DÉMONSTRATION ANALYSEUR MULTI-BANDES")
    print("=" * 50)
    
    # Génération des signaux de test
    signals, sr = generate_test_signals()
    analyzer = AdvancedComparisonAnalyzer(sample_rate=sr)
    
    print("📊 Génération de 3 signaux de test:")
    print("  1. Signal équilibré (bass/mid/treble)")
    print("  2. Signal avec graves boostés")
    print("  3. Signal compressé")
    print()
    
    # Test 1: Comparaison traditionnelle 3-way
    print("🔍 TEST 1: Analyse 3-way (Graves/Mediums/Aigus)")
    print("-" * 45)
    
    results_3way = analyzer.compare_frequency_bands(
        signals['signal_equilibre'],
        signals['signal_graves_boostes'],
        band_set='traditional',
        comparison_name="Équilibré vs Graves Boostés"
    )
    
    print("\n" + "="*60)
    
    # Test 2: Comparaison étendue 7-way
    print("🔍 TEST 2: Analyse 7-way (bandes étendues)")
    print("-" * 40)
    
    results_7way = analyzer.compare_frequency_bands(
        signals['signal_equilibre'],
        signals['signal_compresse'],
        band_set='extended',
        comparison_name="Original vs Compressé"
    )
    
    print("\n" + "="*60)
    
    # Test 3: Analyse spécialisée par genre
    print("🔍 TEST 3: Analyse spécialisée (kick, snare, vocal)")
    print("-" * 50)
    
    results_genre = analyzer.compare_frequency_bands(
        signals['signal_graves_boostes'],
        signals['signal_compresse'],
        band_set='genre_specific',
        comparison_name="Graves Boostés vs Compressé"
    )
    
    # Affichage des résumés
    print("\n📋 RÉSUMÉS DES ANALYSES")
    print("=" * 30)
    
    print("Test 1 - Analyse 3-way:")
    summary1 = results_3way['comparison_summary']
    print(f"  Bandes analysées: {summary1['total_bands_analyzed']}")
    print(f"  Bandes problématiques: {summary1['problematic_bands']}")
    print(f"  Différence moyenne: {summary1['average_difference_db']:.1f} dB")
    print(f"  Score similarité: {summary1['similarity_score']:.2f}")
    
    print("\nTest 2 - Analyse 7-way:")
    summary2 = results_7way['comparison_summary']
    print(f"  Bandes analysées: {summary2['total_bands_analyzed']}")
    print(f"  Différence moyenne: {summary2['average_difference_db']:.1f} dB")
    print(f"  Correction EQ nécessaire: {'Oui' if summary2['eq_correction_needed'] else 'Non'}")
    
    print("\nTest 3 - Analyse spécialisée:")
    summary3 = results_genre['comparison_summary']
    print(f"  Qualité équilibre: {summary3['overall_quality']}")
    print(f"  Problèmes majeurs: {len(summary3['major_issues'])}")
    
    return results_3way, results_7way, results_genre

def demo_stems_master_analysis():
    """Démonstration de l'analyse stems → master"""
    
    print("\n🔀 DÉMONSTRATION ANALYSE STEMS → MASTER")
    print("=" * 45)
    
    # Génération de stems de test
    sr = 44100
    duration = 3.0
    t = np.linspace(0, duration, int(duration * sr))
    
    # Création de stems simulés
    stems_data = {
        'kick': 0.4 * np.sin(2 * np.pi * 60 * t),  # Kick à 60 Hz
        'bass': 0.3 * np.sin(2 * np.pi * 120 * t),  # Bass à 120 Hz
        'snare': 0.2 * np.sin(2 * np.pi * 200 * t) * np.random.random(len(t)),  # Snare avec bruit
        'hihat': 0.1 * np.random.random(len(t)),  # Hi-hat simulé par bruit
        'vocal': 0.25 * np.sin(2 * np.pi * 400 * t),  # Vocal à 400 Hz
        'synth': 0.15 * np.sin(2 * np.pi * 1000 * t)  # Synth à 1 kHz
    }
    
    # Master simulé = somme + traitement
    stems_sum = sum(stems_data.values())
    master_data = np.tanh(stems_sum * 1.2) * 0.9  # Compression + limitation
    
    analyzer = AdvancedComparisonAnalyzer(sample_rate=sr)
    
    print("🎵 Stems simulés:")
    for stem_name in stems_data.keys():
        print(f"  • {stem_name}")
    
    print("\n🎯 Analyse stems → master avec traitements...")
    
    # Analyse comparative
    results = analyzer.compare_stems_to_master(stems_data, master_data)
    
    print("\n📊 RÉSULTATS ANALYSE STEMS → MASTER")
    print("-" * 40)
    
    # Affichage des traitements détectés
    mastering = results['mastering_treatments']
    print("🎛️ Traitements de mastering détectés:")
    
    if mastering['compression_detected']:
        print(f"  ✅ Compression: {mastering['compression_amount_db']:.1f} dB de réduction DR")
    
    if mastering['eq_applied']:
        print("  ✅ EQ appliqué:")
        for eq_change in mastering['eq_changes']:
            print(f"    • {eq_change['band']}: {eq_change['change_db']:+.1f} dB")
    
    if mastering['limiting_detected']:
        print(f"  ✅ Limitation: {mastering['limiting_amount']*100:.1f}% d'échantillons affectés")
    
    # Contribution des stems
    print("\n🎵 Contribution individuelle des stems:")
    contributions = results['individual_stem_contributions']
    
    for stem_name, contrib in contributions.items():
        audibility = contrib['audibility_in_master']
        correlation = contrib['correlation_with_master']
        energy = contrib['energy_contribution_ratio']
        
        print(f"  • {stem_name}:")
        print(f"    Corrélation: {correlation:.3f}")
        print(f"    Énergie: {energy*100:.1f}% du master")
        print(f"    Audibilité: {audibility}")
    
    return results

def save_demo_results(results_3way, results_7way, results_genre, stems_master_results):
    """Sauvegarde les résultats de démonstration"""
    
    print("\n💾 SAUVEGARDE DES RÉSULTATS")
    print("-" * 30)
    
    analyzer = AdvancedComparisonAnalyzer()
    
    # Sauvegarde des différents tests
    demo_files = [
        (results_3way, "demo_3way_comparison.json"),
        (results_7way, "demo_7way_comparison.json"),
        (results_genre, "demo_genre_comparison.json"),
        (stems_master_results, "demo_stems_master_analysis.json")
    ]
    
    for results, filename in demo_files:
        if analyzer.save_comparison_report(results, "./", filename):
            print(f"  ✅ {filename}")
        else:
            print(f"  ❌ Erreur: {filename}")

def main():
    """Lance la démonstration complète"""
    
    print("🚀 DÉMONSTRATION ANALYSEUR DE COMPARAISON AVANCÉ")
    print("=" * 55)
    print("Cette démonstration utilise des signaux synthétiques")
    print("pour illustrer les capacités d'analyse multi-bandes")
    print()
    
    try:
        # Démonstration analyse par bandes
        results_3way, results_7way, results_genre = demo_frequency_analysis()
        
        # Démonstration analyse stems → master
        stems_master_results = demo_stems_master_analysis()
        
        # Sauvegarde
        save_demo_results(results_3way, results_7way, results_genre, stems_master_results)
        
        print("\n🎉 DÉMONSTRATION TERMINÉE !")
        print("=" * 30)
        print("📁 Consultez les fichiers JSON générés pour voir les détails")
        print("🎛️ Utilisez l'option 23 du meta-lanceur pour vos vrais projets")
        
    except Exception as e:
        print(f"\n❌ Erreur dans la démonstration: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()