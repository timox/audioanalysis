#!/usr/bin/env python3
"""
Test de détection de tous les formats JSON
"""
import json
import glob
import os

def detect_report_format(report_data):
    """Détecte le format d'un rapport (même logique que le visualisateur)"""
    
    # 1. Comparaison Multi-Bandes (traditionnel)
    if 'traditional_band_comparison' in report_data:
        return "Comparaison Multi-Bandes (Traditionnel)"
    
    # 2. Analyse de Projet
    if 'project_summary' in report_data:
        return "Analyse de Projet"
    
    # 3. Classification Avancée
    if 'detailed_classification' in report_data:
        return "Classification Avancée"
    
    # 4. Validation Master
    if 'validated_issues' in report_data and 'statistics' in report_data:
        return "Validation Master"
    
    # 5. Données Fréquentielles
    if 'frequency_data' in report_data:
        return "Données Fréquentielles"
    
    # 6. Analyse Master-Aware
    if 'master_analysis' in report_data and 'stems_contributions' in report_data:
        return "Analyse Master-Aware"
    
    # 7. Synthèse Intelligente
    if 'problem_analysis' in report_data and 'expert_diagnosis' in report_data:
        return "Synthèse Intelligente"
    
    # 8. Comparaison Statistique
    if 'track1_stats' in report_data and 'track2_stats' in report_data:
        return "Comparaison Statistique"
    
    # 9. Rapports Spécifiques Genre (NOUVEAU)
    if ('context' in report_data and 
        isinstance(report_data['context'], dict) and 
        'genre_family' in report_data['context'] and 
        'master_validation' in report_data):
        return "Rapport Spécifique Genre"
    
    # 10. Comparaison Multi-Features (NOUVEAU)
    if ('features_track1' in report_data and 
        'features_track2' in report_data and 
        'similarity_analysis' in report_data):
        return "Comparaison Multi-Features"
    
    # 11. Comparaison Détaillée par Bande (NOUVEAU)
    if (('band_comparison' in report_data or 
         ('frequency_band_comparison' in report_data and 'band_comparison' in report_data.get('frequency_band_comparison', {}))) and 
        ('overall_similarity' in report_data or 'overall_similarity_score' in report_data or
         ('frequency_band_comparison' in report_data and 'comparison_summary' in report_data.get('frequency_band_comparison', {})) or
         ('comparison_summary' in report_data and 'similarity_score' in report_data.get('comparison_summary', {})))):
        return "Comparaison Détaillée par Bande"
    
    # 12. Synthèse Intelligente Avancée (NOUVEAU)
    if ('project_profile' in report_data and 
        'certainty_score' in report_data and 
        'actionable_recommendations' in report_data):
        return "Synthèse Intelligente Avancée"
    
    # Format générique
    return "Format Générique"

def test_all_json_files():
    """Teste tous les fichiers JSON dans le répertoire"""
    json_files = glob.glob("*.json")
    
    if not json_files:
        print("❌ Aucun fichier JSON trouvé")
        return
    
    print(f"🔍 Test de {len(json_files)} fichiers JSON")
    print("=" * 60)
    
    summary = {
        'total': len(json_files),
        'detected': 0,
        'generic': 0,
        'formats': {}
    }
    
    for json_file in sorted(json_files):
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            format_name = detect_report_format(data)
            
            if format_name == "Format Générique":
                summary['generic'] += 1
                status = "❌"
            else:
                summary['detected'] += 1
                status = "✅"
                summary['formats'][format_name] = summary['formats'].get(format_name, 0) + 1
            
            print(f"{status} {json_file}")
            print(f"   📋 Format: {format_name}")
            print()
            
        except json.JSONDecodeError as e:
            print(f"❌ {json_file}")
            print(f"   🚨 Erreur JSON: {e}")
            print()
        except Exception as e:
            print(f"❌ {json_file}")
            print(f"   🚨 Erreur: {e}")
            print()
    
    # Résumé final
    print("=" * 60)
    print("📊 RÉSUMÉ DES TESTS")
    print("=" * 60)
    print(f"Total fichiers: {summary['total']}")
    print(f"Formats détectés: {summary['detected']}")
    print(f"Formats génériques: {summary['generic']}")
    print(f"Taux de détection: {summary['detected'] / summary['total'] * 100:.1f}%")
    
    if summary['formats']:
        print("\n📋 Formats détectés:")
        for format_name, count in sorted(summary['formats'].items()):
            print(f"  • {format_name}: {count} fichier(s)")

if __name__ == "__main__":
    test_all_json_files()