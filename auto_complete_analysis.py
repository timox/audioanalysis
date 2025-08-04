#!/usr/bin/env python3
"""
Analyse Complète Automatisée avec Master et Interface Contextuelle
Version automatique sans interactions utilisateur
"""

import json
from pathlib import Path

def run_auto_complete_analysis(reports_folder="./stems_renoise"):
    """Lance l'analyse complète automatisée"""
    
    print("🚀 ANALYSE COMPLÈTE AUTOMATISÉE")
    print("=" * 50)
    print("Interface contextuelle + Master validation + Synthèse")
    print()
    
    results = {
        'context': None,
        'master_validation': None,
        'advanced_analysis': None,
        'final_synthesis': None
    }
    
    try:
        # 1. Configuration contextuelle automatique
        print("🎵 Étape 1/4 - Configuration Contextuelle")
        context = _get_or_create_context(reports_folder)
        results['context'] = context
        
        if context:
            print(f"✅ Contexte configuré: {context.get('genre_name', 'N/A')}")
        else:
            print("⚠️ Contexte par défaut utilisé")
        
        # 2. Validation master-aware
        print("\n🎯 Étape 2/4 - Validation Master-Aware")
        try:
            from simple_master_validation import run_master_validation
            master_validation = run_master_validation(reports_folder)
            results['master_validation'] = master_validation
            
            if master_validation:
                stats = master_validation.get('statistics', {})
                print(f"✅ Validation terminée: {stats.get('total_issues', 0)} issues analysées")
            else:
                print("⚠️ Validation master limitée")
        except Exception as e:
            print(f"❌ Erreur validation master: {e}")
        
        # 3. Analyse avancée (si disponible)
        print("\n🧠 Étape 3/4 - Classification Avancée")
        try:
            from advanced_classifier import run_advanced_classification
            if context:
                advanced_result = run_advanced_classification(reports_folder, context)
                results['advanced_analysis'] = advanced_result
                print("✅ Classification avancée terminée")
            else:
                print("⚠️ Classification avancée ignorée (pas de contexte)")
        except Exception as e:
            print(f"⚠️ Classification avancée non disponible: {e}")
        
        # 4. Synthèse finale intégrée
        print("\n📊 Étape 4/4 - Synthèse Finale Intégrée")
        final_synthesis = _create_integrated_synthesis(results, reports_folder)
        results['final_synthesis'] = final_synthesis
        
        # 5. Sauvegarde et affichage
        _save_complete_results(results, reports_folder)
        _display_complete_summary(results)
        
        print("\n✅ ANALYSE COMPLÈTE TERMINÉE")
        return results
        
    except Exception as e:
        print(f"❌ Erreur dans l'analyse complète: {e}")
        return None

def _get_or_create_context(reports_folder):
    """Récupère le contexte existant ou crée un contexte par défaut"""
    
    reports_path = Path(reports_folder)
    
    # Cherche un contexte existant
    context_files = [
        'complete_visible_context.json',
        'expanded_context.json', 
        'improved_context.json',
        'context.json'
    ]
    
    for context_file in context_files:
        context_path = reports_path / context_file
        if context_path.exists():
            try:
                with open(context_path, 'r', encoding='utf-8') as f:
                    context = json.load(f)
                print(f"📂 Contexte chargé depuis {context_file}")
                return context
            except Exception as e:
                print(f"❌ Erreur chargement {context_file}: {e}")
    
    # Crée un contexte par défaut basé sur l'analyse du master
    print("🛠️ Création d'un contexte par défaut...")
    
    # Recherche le master pour estimer le genre
    master_files = list(reports_path.glob("master*.wav")) + list(reports_path.glob("*master*.wav"))
    
    if master_files:
        master_size = master_files[0].stat().st_size / (1024 * 1024)  # MB
        
        # Estimation basique du genre par la taille
        if master_size > 100:  # >100MB = probablement expérimental/long
            estimated_genre = 'experimental'
        elif master_size > 50:  # 50-100MB = électronique
            estimated_genre = 'electronic'
        else:  # <50MB = ambient/minimal
            estimated_genre = 'ambient'
        
        context = {
            'genre_family': 'estimated',
            'genre_name': f'{estimated_genre.title()} (estimé)',
            'genre_description': f'Genre estimé basé sur l\'analyse du master',
            'characteristics': ['analyse automatique', 'estimation'],
            'accepts_experimental_elements': True,
            'accepts_electronic_elements': True,
            'accepts_unusual_patterns': True,
            'auto_generated': True,
            'master_size_mb': master_size
        }
        
        print(f"🎯 Genre estimé: {estimated_genre} ({master_size:.1f}MB)")
    else:
        # Contexte ultra-générique
        context = {
            'genre_family': 'unknown',
            'genre_name': 'Musique Expérimentale (par défaut)',
            'genre_description': 'Contexte par défaut permissif',
            'characteristics': ['expérimental', 'ouvert'],
            'accepts_experimental_elements': True,
            'accepts_unusual_patterns': True,
            'accepts_electronic_elements': True,
            'accepts_acoustic_elements': True,
            'auto_generated': True
        }
        print("🔧 Contexte générique créé")
    
    # Sauvegarde le contexte créé
    try:
        context_path = reports_path / "auto_generated_context.json"
        with open(context_path, 'w', encoding='utf-8') as f:
            json.dump(context, f, indent=2, ensure_ascii=False)
        print(f"💾 Contexte sauvegardé: {context_path.name}")
    except Exception as e:
        print(f"⚠️ Impossible de sauvegarder le contexte: {e}")
    
    return context

def _create_integrated_synthesis(results, reports_folder):
    """Crée une synthèse intégrée de tous les résultats"""
    
    synthesis = {
        'meta': {
            'analysis_type': 'complete_integrated_synthesis',
            'components': {
                'context_available': bool(results['context']),
                'master_validation_available': bool(results['master_validation']),
                'advanced_analysis_available': bool(results['advanced_analysis'])
            }
        },
        'context_summary': _summarize_context(results['context']),
        'master_validation_summary': _summarize_master_validation(results['master_validation']),
        'integrated_recommendations': []
    }
    
    # Analyse intégrée
    if results['master_validation'] and results['context']:
        synthesis['integrated_recommendations'] = _generate_integrated_recommendations(
            results['master_validation'], 
            results['context']
        )
    
    # Stratégie finale
    synthesis['final_strategy'] = _determine_final_strategy(results)
    
    return synthesis

def _summarize_context(context):
    """Résumé du contexte"""
    
    if not context:
        return {'status': 'no_context', 'message': 'Aucun contexte disponible'}
    
    return {
        'status': 'context_available',
        'genre': context.get('genre_name', 'N/A'),
        'family': context.get('genre_family', 'N/A'),
        'auto_generated': context.get('auto_generated', False),
        'characteristics': context.get('characteristics', [])
    }

def _summarize_master_validation(validation):
    """Résumé de la validation master"""
    
    if not validation:
        return {'status': 'no_validation', 'message': 'Aucune validation master'}
    
    stats = validation.get('statistics', {})
    
    return {
        'status': 'validation_available',
        'master_exists': validation['meta']['master_exists'],
        'total_issues': stats.get('total_issues', 0),
        'technical_fixes': stats.get('technical_fixes', 0),
        'artistic_preserve': stats.get('artistic_preserve', 0),
        'manual_review': stats.get('manual_review', 0)
    }

def _generate_integrated_recommendations(validation, context):
    """Génère des recommandations intégrées"""
    
    recommendations = []
    
    # Analyse croisée contexte + validation
    genre_family = context.get('genre_family', 'unknown')
    master_exists = validation['meta']['master_exists']
    stats = validation.get('statistics', {})
    
    if master_exists and genre_family in ['experimental', 'ambient', 'noise']:
        recommendations.append({
            'type': 'genre_aware_validation',
            'message': f"Genre {genre_family} + master présent → la plupart des éléments inhabituels sont probablement intentionnels",
            'confidence': 'high'
        })
    
    if stats.get('technical_fixes', 0) > 0:
        recommendations.append({
            'type': 'technical_fixes',
            'message': f"{stats['technical_fixes']} corrections techniques recommandées",
            'confidence': 'medium'
        })
    
    if stats.get('manual_review', 0) > 5:
        recommendations.append({
            'type': 'manual_review_priority',
            'message': f"{stats['manual_review']} éléments nécessitent une écoute manuelle",
            'confidence': 'medium'
        })
    
    return recommendations

def _determine_final_strategy(results):
    """Détermine la stratégie finale recommandée"""
    
    validation = results.get('master_validation')
    context = results.get('context')
    
    if not validation:
        return {
            'strategy': 'conservative_manual_review',
            'description': 'Révision manuelle recommandée (pas de validation master)',
            'confidence': 'low'
        }
    
    master_exists = validation['meta']['master_exists']
    stats = validation.get('statistics', {})
    technical_fixes = stats.get('technical_fixes', 0)
    artistic_preserve = stats.get('artistic_preserve', 0)
    
    if master_exists and technical_fixes == 0:
        return {
            'strategy': 'preserve_master_validated',
            'description': 'Le master valide les choix artistiques - préservation recommandée',
            'confidence': 'high'
        }
    elif technical_fixes > 0 and artistic_preserve > technical_fixes:
        return {
            'strategy': 'selective_corrections',
            'description': f'Corrections sélectives: {technical_fixes} techniques, préserver {artistic_preserve} artistiques',
            'confidence': 'medium'
        }
    else:
        return {
            'strategy': 'balanced_review',
            'description': 'Approche équilibrée entre corrections et préservation',
            'confidence': 'medium'
        }

def _save_complete_results(results, reports_folder):
    """Sauvegarde tous les résultats"""
    
    output_file = Path(reports_folder) / "complete_integrated_analysis.json"
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"💾 Résultats complets sauvegardés: {output_file}")
    except Exception as e:
        print(f"❌ Erreur sauvegarde: {e}")

def _display_complete_summary(results):
    """Affichage du résumé complet"""
    
    print("\n" + "=" * 60)
    print("📊 RÉSUMÉ DE L'ANALYSE COMPLÈTE")
    print("=" * 60)
    
    # Contexte
    context_sum = results['final_synthesis']['context_summary']
    print(f"🎵 Contexte: {context_sum.get('genre', 'N/A')} ({context_sum.get('status', 'N/A')})")
    
    # Master validation
    master_sum = results['final_synthesis']['master_validation_summary']
    if master_sum['status'] == 'validation_available':
        print(f"🎯 Master: {'✅ Présent' if master_sum['master_exists'] else '❌ Absent'}")
        print(f"📊 Issues: {master_sum['total_issues']} total, {master_sum['technical_fixes']} à corriger")
    
    # Stratégie finale
    strategy = results['final_synthesis']['final_strategy']
    print(f"\n🎯 STRATÉGIE RECOMMANDÉE:")
    print(f"   {strategy['description']}")
    print(f"   Confiance: {strategy['confidence']}")
    
    # Recommandations intégrées
    recs = results['final_synthesis']['integrated_recommendations']
    if recs:
        print(f"\n💡 RECOMMANDATIONS:")
        for rec in recs:
            print(f"   • {rec['message']}")

if __name__ == "__main__":
    results = run_auto_complete_analysis()