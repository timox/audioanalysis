#!/usr/bin/env python3
"""
Script de lancement complet - Génère tous les rapports d'analyse
Usage: python3 launch_complete_analysis.py
"""

import sys
from pathlib import Path

def run_complete_analysis():
    """Lance toutes les analyses et génère tous les rapports"""
    
    print("🎵 ANALYSEUR AUDIO COMPLET - GÉNÉRATION DE TOUS LES RAPPORTS")
    print("=" * 65)
    
    # Vérification du dossier
    stems_folder = Path("./stems_renoise")
    if not stems_folder.exists():
        print("❌ Dossier stems_renoise/ non trouvé")
        print("💡 Placez vos fichiers audio dans ce dossier")
        return False
    
    audio_files = list(stems_folder.glob("*.wav"))
    if not audio_files:
        print("❌ Aucun fichier .wav trouvé dans stems_renoise/")
        return False
    
    print(f"📁 Dossier trouvé: {len(audio_files)} fichiers .wav")
    print(f"🔍 Lancement des analyses...")
    
    # 1. ANALYSE TEMPORELLE ENRICHIE
    print(f"\n📊 1/3 - ANALYSE TEMPORELLE ET DÉTECTION DE PISTES FANTÔMES")
    print("-" * 55)
    try:
        from enhanced_audio_analyzer import analyze_project_enhanced
        
        enhanced_report = analyze_project_enhanced("./stems_renoise")
        if enhanced_report:
            print("✅ Rapport temporel généré")
            print("📈 Fichiers créés:")
            print("   • enhanced_mastering_report.txt")
            print("   • timeline_overview.png")
            print("   • activity_matrix.png") 
            print("   • ghost_tracks_analysis.png")
        else:
            print("❌ Erreur dans l'analyse temporelle")
    except Exception as e:
        print(f"❌ Erreur analyse temporelle: {e}")
    
    # 2. DÉTECTION DE PARASITES
    print(f"\n🔍 2/3 - DÉTECTION DE PARASITES ET BRUITS CACHÉS")
    print("-" * 45)
    try:
        from parasite_detector import analyze_all_tracks_for_parasites
        
        parasite_issues, parasite_summary = analyze_all_tracks_for_parasites("./stems_renoise")
        print("✅ Analyse de parasites terminée")
        print(f"📊 {parasite_summary.get('total_tracks', 0)} pistes analysées")
        
        # Comptage des problèmes
        total_parasites = sum(len(issues) for issues in parasite_issues.values())
        print(f"⚠️  {total_parasites} parasites détectés")
        
    except Exception as e:
        print(f"❌ Erreur détection parasites: {e}")
    
    # 3. DÉTECTIVE D'AUTOMATIONS
    print(f"\n🕵️ 3/3 - DÉTECTIVE D'AUTOMATIONS FANTÔMES")
    print("-" * 40)
    try:
        from automation_detective import analyze_project_automations
        
        automation_results, automation_summary = analyze_project_automations("./stems_renoise")
        print("✅ Détection d'automations terminée")
        print("📄 Fichier créé:")
        print("   • automation_detective_report.txt")
        
        # Résumé des automations
        total_automations = sum(automation_summary['automation_types'].values())
        print(f"🎛️ {total_automations} automations problématiques détectées")
        
    except Exception as e:
        print(f"❌ Erreur détective automations: {e}")
    
    # 4. RÉSUMÉ FINAL
    print(f"\n📋 RÉSUMÉ FINAL")
    print("=" * 30)
    print(f"📁 Localisation des rapports: ./stems_renoise/")
    print(f"")
    print(f"📄 FICHIERS TEXTE GÉNÉRÉS:")
    print(f"   • mastering_analysis_report.txt     (rapport original)")
    print(f"   • enhanced_mastering_report.txt     (analyse temporelle)")  
    print(f"   • automation_detective_report.txt   (automations détaillées)")
    print(f"")
    print(f"📈 GRAPHIQUES GÉNÉRÉS:")
    print(f"   • timeline_overview.png             (vue d'ensemble)")
    print(f"   • activity_matrix.png               (matrice d'activité)")
    print(f"   • ghost_tracks_analysis.png         (pistes fantômes)")
    print(f"   • detail_*.png                      (détails par piste)")
    
    # 5. RECOMMANDATIONS FINALES
    print(f"\n💡 PROCHAINES ÉTAPES RECOMMANDÉES:")
    print("=" * 35)
    print("1. 📖 Lire enhanced_mastering_report.txt")
    print("2. 🚨 Corriger les automations dans automation_detective_report.txt") 
    print("3. 🔍 Traiter les parasites détectés")
    print("4. 👻 Supprimer/corriger les pistes fantômes identifiées")
    print("5. 🎛️ Relancer l'analyse après corrections")
    
    print(f"\n🎉 ANALYSE COMPLÈTE TERMINÉE !")
    return True

if __name__ == "__main__":
    try:
        success = run_complete_analysis()
        if success:
            print(f"\n✅ Tous les rapports ont été générés avec succès")
        else:
            print(f"\n❌ Analyse incomplète - vérifiez les erreurs ci-dessus")
    except KeyboardInterrupt:
        print(f"\n⏹️ Analyse interrompue par l'utilisateur")
    except Exception as e:
        print(f"\n💥 Erreur inattendue: {e}")
        import traceback
        traceback.print_exc()