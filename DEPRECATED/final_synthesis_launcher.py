#!/usr/bin/env python3
"""
Lanceur de Synthèse Finale - Combine toutes les analyses avec le classificateur avancé
Version finale qui produit le rapport de synthèse le plus intelligent
"""

from pathlib import Path
import json

def run_complete_intelligent_analysis(reports_folder="./stems_renoise"):
    """Lance l'analyse complète avec synthèse intelligente finale"""
    
    print("🎯 SYNTHÈSE FINALE INTELLIGENTE")
    print("=" * 40)
    print("Combinaison de toutes les analyses avec IA avancée")
    
    try:
        # 0. Interface contextuelle NOUVELLE
        print("\n🎵 Étape 0/3 - Configuration Contextuelle")
        from context_interface import run_context_interface
        context = run_context_interface(reports_folder)
        
        if not context:
            print("❌ Erreur dans la configuration contextuelle")
            return False
        
        # 1. Classification avancée avec contexte
        print("\n🧠 Étape 1/3 - Classification IA Avancée")
        from advanced_classifier import run_advanced_classification
        advanced_result = run_advanced_classification(reports_folder, context)
        
        if not advanced_result:
            print("❌ Erreur dans la classification avancée")
            return False
        
        # 2. Synthèse intelligente de base
        print("\n📊 Étape 2/3 - Synthèse Contextuelle")
        from intelligent_synthesis import run_intelligent_synthesis
        basic_synthesis = run_intelligent_synthesis(reports_folder)
        
        if not basic_synthesis:
            print("❌ Erreur dans la synthèse de base")
            return False
        
        # 3. Fusion des résultats
        print("\n🔀 Étape 3/3 - Fusion des analyses...")
        final_report = _create_final_synthesis(advanced_result, basic_synthesis, reports_folder)
        
        # 4. Affichage et sauvegarde
        _display_final_report(final_report)
        _save_final_report(final_report, reports_folder)
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur dans l'analyse finale: {e}")
        return False

def _create_final_synthesis(advanced_result, basic_synthesis, reports_folder):
    """Fusionne les résultats pour créer la synthèse finale optimale"""
    
    # Extraction des données clés
    context = advanced_result['project_context']
    confidence = advanced_result['confidence_scores']
    expert_reco = advanced_result['expert_recommendations']
    basic_summary = basic_synthesis['executive_summary']
    
    # Création du rapport final fusionné
    final_report = {
        'meta': {
            'analysis_type': 'complete_intelligent_synthesis',
            'confidence_level': confidence['recommendation_strength'],
            'certainty_score': confidence['classification_certainty']
        },
        'project_profile': {
            'detected_style': context['primary_style'],
            'arrangement_philosophy': context['arrangement_philosophy'],
            'production_quality': context['production_style'],
            'complexity_assessment': context['complexity_level'],
            'track_count': basic_summary['total_tracks']
        },
        'problem_analysis': {
            'total_issues_detected': basic_summary['technical_issues_count'],
            'technical_confidence': confidence['overall_technical_confidence'] * 100,
            'artistic_confidence': confidence['overall_artistic_confidence'] * 100,
            'critical_problems': _extract_critical_problems(advanced_result),
            'artistic_elements': _extract_artistic_elements(advanced_result)
        },
        'expert_diagnosis': {
            'primary_strategy': expert_reco['primary_strategy'],
            'technical_priorities': expert_reco.get('technical_priorities', []),
            'creative_considerations': expert_reco.get('creative_considerations', []),
            'mastering_strategy': expert_reco['mastering_adjustments']
        },
        'actionable_recommendations': _generate_actionable_plan(advanced_result, basic_synthesis)
    }
    
    return final_report

def _extract_critical_problems(advanced_result):
    """Extrait les problèmes critiques à corriger absolument"""
    
    critical = []
    classification = advanced_result['detailed_classification']
    
    # Problèmes techniques certains
    for item in classification['definite_technical']:
        critical.append({
            'track': item['track'],
            'problem': item['automation']['description'],
            'confidence': f"{item['technical_confidence']*100:.0f}%",
            'action': 'correction_immediate'
        })
    
    # Problèmes techniques probables les plus graves
    likely_technical = sorted(classification['likely_technical'], 
                            key=lambda x: x['technical_confidence'], reverse=True)
    
    for item in likely_technical[:5]:  # Top 5
        critical.append({
            'track': item['track'],
            'problem': item['automation']['description'],
            'confidence': f"{item['technical_confidence']*100:.0f}%",
            'action': 'correction_prioritaire'
        })
    
    return critical

def _extract_artistic_elements(advanced_result):
    """Extrait les éléments artistiques à préserver"""
    
    artistic = []
    classification = advanced_result['detailed_classification']
    
    # Choix artistiques certains
    for item in classification['definite_artistic']:
        artistic.append({
            'track': item['track'],
            'element': item.get('issue', item.get('automation', {})).get('description', 'N/A'),
            'confidence': f"{item['artistic_confidence']*100:.0f}%",
            'action': 'preserver_absolument'
        })
    
    # Éléments probablement artistiques
    for item in classification['likely_artistic']:
        artistic.append({
            'track': item['track'],
            'element': item.get('issue', item.get('automation', {})).get('description', 'N/A'),
            'confidence': f"{item['artistic_confidence']*100:.0f}%",
            'action': 'preserver_probablement'
        })
    
    return artistic

def _generate_actionable_plan(advanced_result, basic_synthesis):
    """Génère un plan d'action concret et actionnable"""
    
    confidence = advanced_result['confidence_scores']
    expert_reco = advanced_result['expert_recommendations']
    
    plan = {
        'immediate_actions': [],
        'before_mastering': [],
        'mastering_phase': [],
        'final_validation': []
    }
    
    # Actions immédiates basées sur la stratégie experte
    strategy = expert_reco['primary_strategy']
    
    if strategy == 'aggressive_technical_correction':
        plan['immediate_actions'] = [
            "🚨 URGENT: Ouvrir Renoise et identifier les automations corrompues",
            "🔧 Supprimer toutes les automations avec des valeurs > +50dB", 
            "⚡ Fixer les transitions de 0.00s (bugs d'automation)",
            "🔄 Sauvegarder une version de backup avant corrections"
        ]
        
        plan['before_mastering'] = [
            "✅ Re-exporter les pistes corrigées",
            "🎧 Écoute de validation pour s'assurer que le son n'a pas changé",
            "📊 Relancer l'analyse pour vérifier les corrections"
        ]
    
    elif strategy == 'preserve_artistic_intent':
        plan['immediate_actions'] = [
            "🎨 Validation artistique: écouter attentivement chaque 'anomalie'",
            "📝 Documenter les effets intentionnels pour le mastering",
            "🔍 Identifier uniquement les vrais bugs techniques"
        ]
        
        plan['before_mastering'] = [
            "🎛️ Préparation mastering adapté au style détecté",
            "🎯 Configuration spéciale pour préserver les effets créatifs"
        ]
    
    elif strategy == 'collaborative_evaluation':
        plan['immediate_actions'] = [
            "👂 Écoute case-by-case de chaque problème détecté",
            "🤝 Session de validation avec l'artiste si possible",
            "📋 Création d'une liste 'corriger/préserver' par piste"
        ]
        
        plan['before_mastering'] = [
            "🔀 Tests A/B avant/après correction sur quelques échantillons",
            "✅ Validation finale de la liste des corrections"
        ]
    
    else:  # balanced_approach
        plan['immediate_actions'] = [
            "🎯 Correction sélective: commencer par les problèmes évidents",
            "📊 Focus sur les automations impossibles (>+70dB)",
            "🎨 Préservation des éléments cohérents avec le style"
        ]
    
    # Phase mastering (commune)
    mastering_adj = expert_reco['mastering_adjustments']
    plan['mastering_phase'] = [
        f"🎛️ Compression: {mastering_adj.get('compression', 'standard')}",
        f"🎚️ EQ: {mastering_adj.get('eq', 'balanced')}",
        f"📈 Limiting: {mastering_adj.get('limiting', 'standard')}",
        "🎧 Monitoring continu des effets créatifs préservés"
    ]
    
    # Validation finale
    plan['final_validation'] = [
        "👂 Écoute comparative avant/après analyse",
        "✅ Vérification que l'intention artistique est préservée",
        "📊 Mesures finales pour confirmer la qualité technique",
        "🎵 Test sur différents systèmes d'écoute"
    ]
    
    return plan

def _display_final_report(final_report):
    """Affiche le rapport final de synthèse"""
    
    print(f"\n" + "="*60)
    print(f"🎯 RAPPORT FINAL DE SYNTHÈSE INTELLIGENTE")
    print(f"="*60)
    
    # Profil du projet
    profile = final_report['project_profile']
    print(f"\n🎨 PROFIL DU PROJET:")
    print(f"  Style détecté: {profile['detected_style']}")
    print(f"  Philosophie: {profile['arrangement_philosophy']}")
    print(f"  Qualité production: {profile['production_quality']}")
    print(f"  Complexité: {profile['complexity_assessment']}")
    print(f"  Nombre de pistes: {profile['track_count']}")
    
    # Analyse des problèmes
    problems = final_report['problem_analysis']
    print(f"\n📊 ANALYSE DES PROBLÈMES:")
    print(f"  Total détecté: {problems['total_issues_detected']}")
    print(f"  Confiance technique: {problems['technical_confidence']:.1f}%")
    print(f"  Confiance artistique: {problems['artistic_confidence']:.1f}%")
    
    # Diagnostic expert
    diagnosis = final_report['expert_diagnosis']
    print(f"\n🧠 DIAGNOSTIC EXPERT:")
    print(f"  Stratégie: {diagnosis['primary_strategy']}")
    
    if diagnosis['technical_priorities']:
        print(f"  Priorités techniques:")
        for priority in diagnosis['technical_priorities'][:3]:
            print(f"    • {priority}")
    
    # Plan d'action
    actions = final_report['actionable_recommendations']
    print(f"\n🎯 PLAN D'ACTION IMMÉDIAT:")
    for action in actions['immediate_actions'][:3]:
        print(f"  {action}")
    
    # Qualité de la synthèse
    meta = final_report['meta']
    print(f"\n📈 QUALITÉ DE L'ANALYSE:")
    print(f"  Niveau de confiance: {meta['confidence_level']}")
    print(f"  Score de certitude: {meta['certainty_score']:.1f}")

def _save_final_report(final_report, reports_folder):
    """Sauvegarde le rapport final"""
    
    output_path = Path(reports_folder)
    
    # Sauvegarde JSON
    json_file = output_path / "final_intelligent_synthesis.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(final_report, f, indent=2, ensure_ascii=False, default=str)
    
    # Sauvegarde texte lisible
    txt_file = output_path / "final_synthesis_report.txt"
    with open(txt_file, 'w', encoding='utf-8') as f:
        f.write("RAPPORT FINAL DE SYNTHÈSE INTELLIGENTE\n")
        f.write("="*50 + "\n\n")
        
        # Résumé exécutif
        f.write("📋 RÉSUMÉ EXÉCUTIF\n")
        f.write("-"*20 + "\n")
        profile = final_report['project_profile']
        f.write(f"Style détecté: {profile['detected_style']}\n")
        f.write(f"Qualité production: {profile['production_quality']}\n")
        f.write(f"Stratégie recommandée: {final_report['expert_diagnosis']['primary_strategy']}\n\n")
        
        # Plan d'action détaillé
        f.write("🎯 PLAN D'ACTION DÉTAILLÉ\n")
        f.write("-"*30 + "\n")
        actions = final_report['actionable_recommendations']
        
        f.write("ACTIONS IMMÉDIATES:\n")
        for action in actions['immediate_actions']:
            f.write(f"  {action}\n")
        
        f.write(f"\nAVANT MASTERING:\n")
        for action in actions['before_mastering']:
            f.write(f"  {action}\n")
        
        f.write(f"\nPHASE MASTERING:\n")
        for action in actions['mastering_phase']:
            f.write(f"  {action}\n")
        
        f.write(f"\nVALIDATION FINALE:\n")
        for action in actions['final_validation']:
            f.write(f"  {action}\n")
    
    print(f"\n💾 Rapport final sauvegardé:")
    print(f"  📄 {txt_file}")
    print(f"  📊 {json_file}")

if __name__ == "__main__":
    success = run_complete_intelligent_analysis()
    
    if success:
        print(f"\n🎉 SYNTHÈSE FINALE INTELLIGENTE TERMINÉE!")
        print(f"📁 Consultez les rapports dans ./stems_renoise/")
        print(f"🎯 Suivez le plan d'action pour optimiser votre projet")
    else:
        print(f"\n❌ Erreur dans la synthèse finale")