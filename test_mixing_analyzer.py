#!/usr/bin/env python3
"""
Test spécifique de l'analyseur de workflow mixing
Focus sur les ancrages et hiérarchie
"""
from analysis_manager import AnalysisManager
from pathlib import Path

def main():
    manager = AnalysisManager()
    
    # Test avec la référence
    test_file = Path("stems_renoise/reference_05 Tunox.mp3")
    
    if test_file.exists():
        print(f"🎛️ Test Analyseur Mixing Workflow")
        print(f"Fichier: {test_file.name}")
        print("="*60)
        
        try:
            # Test spécifique de l'analyseur mixing
            report = manager.run_analysis(
                test_file,
                analysis_types=['mixing'],
                parallel=False
            )
            
            mixing_analysis = report['analyses']['mixing']
            mixing_summary = mixing_analysis['summary']
            mixing_results = mixing_analysis['results']
            
            print(f"\n🎯 WORKFLOW MIXING - Résultats:")
            print(f"  Qualité globale: {mixing_summary['workflow_quality']}")
            print(f"  Score global: {mixing_summary['global_score']:.1f}/100")
            print(f"  Priorité immédiate: {'OUI' if mixing_summary['needs_immediate_attention'] else 'NON'}")
            
            print(f"\n📊 Contributions par domaine:")
            print(f"  Ancrages: {mixing_summary['anchor_quality']:.1f}/100")
            print(f"  Hiérarchie: {mixing_summary['hierarchy_quality']:.1f}/100") 
            print(f"  Routing: {mixing_summary['routing_quality']:.1f}/100")
            
            print(f"\n⚓ ANALYSE DES ANCRAGES:")
            anchor_analysis = mixing_results['anchor_analysis']
            for zone_name, zone_data in anchor_analysis.items():
                importance = zone_data['importance']
                strength = zone_data['anchor_strength']
                consistency = zone_data['consistency_rating']
                level = zone_data['mean_level_db']
                
                print(f"  {zone_name:12}: {strength:8} | {consistency:9} | {level:6.1f}dB | {importance}")
                if zone_data['recommendation'] and "CRITIQUE" in zone_data['recommendation']:
                    print(f"    🚨 {zone_data['recommendation']}")
            
            print(f"\n📈 HIÉRARCHIE DU MIX:")
            hierarchy = mixing_results['hierarchy_analysis']
            print(f"  Status: {hierarchy['hierarchy_balance']['status']}")
            print(f"  Score: {hierarchy['hierarchy_balance']['score']}/100")
            print(f"  Dominance fondation: {hierarchy['hierarchy_balance'].get('foundation_dominance_db', 0):.1f}dB")
            
            zone_levels = hierarchy['zone_levels']
            print(f"  Niveaux par zone:")
            for zone, level in zone_levels.items():
                print(f"    {zone:12}: {level:6.1f} dB")
            
            print(f"\n🎨 COMPRESSION TONALE:")
            tonal_compression = mixing_results['tonal_compression']
            for band_name, band_data in tonal_compression.items():
                impact = band_data['tonal_impact']
                coloration = band_data['coloration_level']
                variation = band_data['variation_ratio']
                
                print(f"  {band_name:12}: {coloration:12} | Impact: {impact:10} | Variation: {variation:.3f}")
            
            print(f"\n🔌 QUALITÉ ROUTING:")
            routing = mixing_results['routing_quality']
            print(f"  Score: {routing['quality_score']}/100")
            if routing['routing_issues']:
                print("  Problèmes détectés:")
                for issue in routing['routing_issues']:
                    print(f"    - {issue}")
            else:
                print("  ✅ Aucun problème de routing détecté")
            
            print(f"\n💡 RECOMMANDATIONS PRINCIPALES:")
            workflow_recs = mixing_results['workflow_assessment']['main_recommendations']
            for rec in workflow_recs:
                print(f"  • {rec}")
            
            if mixing_summary['primary_recommendation']:
                print(f"\n🎯 PRIORITÉ: {mixing_summary['primary_recommendation']}")
                
        except Exception as e:
            print(f"❌ Erreur: {e}")
            import traceback
            traceback.print_exc()
    else:
        print(f"⚠️ Fichier non trouvé: {test_file}")

if __name__ == "__main__":
    main()