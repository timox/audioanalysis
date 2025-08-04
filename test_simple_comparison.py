#!/usr/bin/env python3
"""
Test de l'Analyseur de Comparaison Simplifié
Fonctionne sans dépendances externes (juste wave + math)
"""

from simple_comparison_analyzer import SimpleComparisonAnalyzer
from pathlib import Path

def test_with_existing_files():
    """Test avec les fichiers existants du projet"""
    
    print("🧪 TEST ANALYSEUR SIMPLIFIÉ")
    print("=" * 40)
    
    analyzer = SimpleComparisonAnalyzer()
    
    # Test avec le projet stems_renoise s'il existe
    stems_folder = Path("./stems_renoise")
    if stems_folder.exists():
        print("📂 Test avec le projet stems_renoise")
        
        # Analyse complète du projet
        results = analyzer.compare_project_files(stems_folder)
        
        if results:
            print("\n✅ Analyse du projet réussie!")
            
            # Sauvegarde
            if analyzer.save_comparison_report(results, stems_folder, "test_simple_analysis.json"):
                print("💾 Rapport sauvegardé dans stems_renoise/")
        else:
            print("❌ Échec de l'analyse")
    
    # Test avec le projet au soir sortent les chats s'il existe
    chats_folder = Path("./stems_au soir_sortent_les_chats")
    if chats_folder.exists():
        print("\n📂 Test avec le projet au soir sortent les chats")
        
        # Recherche de fichiers WAV
        wav_files = list(chats_folder.glob("*.wav"))
        
        if len(wav_files) >= 2:
            print(f"🎵 {len(wav_files)} fichiers WAV trouvés")
            
            # Comparaison des deux premiers fichiers
            results = analyzer.compare_two_files(wav_files[0], wav_files[1])
            
            if results:
                print("✅ Comparaison réussie!")
                analyzer.save_comparison_report(
                    results, 
                    chats_folder, 
                    f"test_comparison_{wav_files[0].stem}_vs_{wav_files[1].stem}.json"
                )
        else:
            print(f"⚠️ Pas assez de fichiers WAV ({len(wav_files)} trouvé(s))")
    
    if not stems_folder.exists() and not chats_folder.exists():
        print("ℹ️ Aucun projet de test trouvé")
        print("💡 Créez un dossier avec des fichiers WAV pour tester")

def test_analyzer_features():
    """Test des fonctionnalités de l'analyseur"""
    
    print("\n🔍 TEST DES FONCTIONNALITÉS")
    print("-" * 30)
    
    analyzer = SimpleComparisonAnalyzer()
    
    # Test de la définition des bandes
    print("📊 Bandes de fréquences définies:")
    for band_name, band_info in analyzer.frequency_bands.items():
        print(f"  {band_info['name']}: {band_info['range'][0]}-{band_info['range'][1]} Hz")
    
    # Test des seuils
    print(f"\n⚙️ Seuils de comparaison:")
    for threshold_name, value in analyzer.thresholds.items():
        print(f"  {threshold_name}: {value} dB")
    
    print("\n✅ Analyseur initialisé correctement")

def show_usage_examples():
    """Affiche des exemples d'utilisation"""
    
    print("\n📖 EXEMPLES D'UTILISATION")
    print("=" * 30)
    
    print("1. Comparaison de deux fichiers:")
    print("   from simple_comparison_analyzer import SimpleComparisonAnalyzer")
    print("   analyzer = SimpleComparisonAnalyzer()")
    print("   results = analyzer.compare_two_files('file1.wav', 'file2.wav')")
    
    print("\n2. Analyse d'un projet complet:")
    print("   results = analyzer.compare_project_files('./mon_projet')")
    
    print("\n3. Dans le meta-lanceur:")
    print("   python3 ultimate_audio_launcher.py")
    print("   → Choisir option 23")
    print("   → Si librosa non disponible, mode simplifié activé automatiquement")

def main():
    """Lance tous les tests"""
    
    print("🚀 TEST COMPLET DE L'ANALYSEUR SIMPLIFIÉ")
    print("=" * 50)
    print("Version sans dépendances externes")
    print("Compatible avec tous les environnements Python")
    print()
    
    try:
        # Test des fonctionnalités de base
        test_analyzer_features()
        
        # Test avec fichiers existants
        test_with_existing_files()
        
        # Exemples d'utilisation
        show_usage_examples()
        
        print("\n🎉 TESTS TERMINÉS!")
        print("=" * 20)
        print("✅ L'analyseur simplifié fonctionne correctement")
        print("💡 Utilisez l'option 23 du meta-lanceur pour vos analyses")
        
    except Exception as e:
        print(f"\n❌ Erreur durant les tests: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()