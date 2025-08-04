#!/usr/bin/env python3
"""
Test Complet du Session Manager
Démonstration du workflow complet
"""
from session_manager import SessionManager
from pathlib import Path

def test_session_workflow():
    """Test du workflow complet de session"""
    manager = SessionManager()
    
    print("🎛️ TEST COMPLET SESSION MANAGER")
    print("=" * 60)
    
    # 1. Création session
    print("\n📂 ÉTAPE 1: Création session depuis stems_renoise")
    session = manager.create_session_from_directory(
        Path("stems_renoise"), 
        "Test Session Complète"
    )
    
    # 2. Analyse statut
    print("\n📊 ÉTAPE 2: Analyse du statut")
    status = manager.analyze_session_status(session)
    
    print(f"   📁 Fichiers totaux: {status['total_files']}")
    print(f"   📊 Avec analyses: {status['files_with_analyses']}")
    print(f"   🔍 Analyses existantes: {status['total_existing_analyses']}")
    print(f"   🆕 Nouvelles proposées: {status['proposed_new_analyses']}")
    
    print(f"\n   🎯 Couverture par analyseur:")
    for analyzer, coverage in status["coverage_by_analyzer"].items():
        percent = coverage['coverage_percent']
        status_icon = "✅" if percent == 100 else "⚠️" if percent > 0 else "❌"
        print(f"      {status_icon} {analyzer}: {coverage['covered_files']}/{coverage['total_files']} ({percent:.1f}%)")
    
    if status["recommendations"]:
        print(f"\n   💡 Recommandations:")
        for rec in status["recommendations"]:
            print(f"      • {rec}")
    
    # 3. Plan d'analyse
    print(f"\n🚀 ÉTAPE 3: Préparation plan d'analyse")
    
    # Sélection intelligente : analyser seulement quelques fichiers pour démo
    selected_analyses = []
    
    # Prendre seulement les analyses pour la référence (rapide)
    for proposal in session.proposed_analyses[:8]:  # Limiter à 8 pour test
        if "reference" in proposal.lower():
            selected_analyses.append(proposal)
    
    if not selected_analyses:
        # Si pas de référence, prendre les premiers
        selected_analyses = session.proposed_analyses[:4]
    
    print(f"   🎯 Analyses sélectionnées pour test: {len(selected_analyses)}")
    for analysis in selected_analyses:
        print(f"      • {analysis}")
    
    plan = manager.prepare_analysis_plan(session, selected_analyses)
    print(f"   ⏱️ Durée estimée: {plan['estimated_duration_minutes']:.1f} minutes")
    
    # 4. Exécution (sur sélection réduite)
    print(f"\n⚡ ÉTAPE 4: Exécution du plan")
    results = manager.execute_analysis_plan(plan)
    
    print(f"   ✅ Analyses réussies: {len(results['analyses_completed'])}")
    print(f"   ❌ Analyses échouées: {len(results['analyses_failed'])}")
    print(f"   ⏱️ Durée totale: {results['total_duration_seconds']:.1f}s")
    
    if results['analyses_completed']:
        print(f"\n   📊 Détail des analyses réussies:")
        for analysis in results['analyses_completed']:
            duration = analysis['duration_seconds']
            target_name = Path(analysis['target']).name
            print(f"      ✅ {analysis['analyzer']} sur {target_name} ({duration:.1f}s)")
    
    if results['analyses_failed']:
        print(f"\n   ❌ Analyses échouées:")
        for analysis in results['analyses_failed']:
            print(f"      ❌ {analysis['analyzer']}: {analysis['error']}")
    
    # 5. Sauvegarde session
    print(f"\n💾 ÉTAPE 5: Sauvegarde session")
    manager.save_session(session)
    
    # 6. Liste des sessions
    print(f"\n📚 ÉTAPE 6: Sessions disponibles")
    sessions = manager.list_sessions()
    print(f"   📊 Total sessions: {len(sessions)}")
    
    for i, sess in enumerate(sessions[:3], 1):
        print(f"   {i}. {sess['name']}")
        print(f"      📁 {sess['files_count']} fichiers")
        print(f"      📅 {sess['created_at'][:19]}")
        print(f"      📊 Status: {sess['status']}")
    
    print(f"\n🎉 WORKFLOW COMPLET TERMINÉ!")
    print(f"   Session créée, analysée et sauvegardée avec succès!")
    
    return session, results

if __name__ == "__main__":
    test_session_workflow()