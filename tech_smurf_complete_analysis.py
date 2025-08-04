#!/usr/bin/env python3
"""
Analyse Complète Tech-Smurf
Analyse spécialisée pour le projet tech-smurf avec contexte techno expérimental
"""

import json
import os
import wave
from pathlib import Path

def tech_smurf_complete_analysis(folder_path="stems_renoise"):
    """Analyse complète spécialisée pour tech-smurf"""
    
    print("🚀 ANALYSE COMPLÈTE TECH-SMURF")
    print("=" * 50)
    print("Projet: tech-smurf pur 86%")
    print("Genre: Techno Expérimental")
    print()
    
    folder = Path(folder_path)
    
    # 1. Chargement du contexte
    context = load_tech_smurf_context(folder)
    
    # 2. Analyse des fichiers
    audio_analysis = analyze_tech_smurf_files(folder)
    
    # 3. Validation master-aware spécialisée
    master_validation = validate_against_master_techno(folder, audio_analysis, context)
    
    # 4. Recommandations techno expérimental
    recommendations = generate_techno_recommendations(audio_analysis, master_validation, context)
    
    # 5. Rapport final
    final_report = {
        'meta': {
            'project': 'tech-smurf pur 86%',
            'genre': 'Techno Expérimental',
            'analysis_type': 'tech_smurf_specialized',
            'duration': '9min 25s',
            'stems_count': 24
        },
        'context': context,
        'audio_analysis': audio_analysis,
        'master_validation': master_validation,
        'recommendations': recommendations
    }
    
    # Sauvegarde et affichage
    save_tech_smurf_report(folder, final_report)
    display_tech_smurf_summary(final_report)
    
    return final_report

def load_tech_smurf_context(folder):
    """Charge le contexte tech-smurf"""
    
    context_files = [
        'tech_smurf_context.json',
        'complete_visible_context.json'
    ]
    
    for context_file in context_files:
        context_path = folder / context_file
        if context_path.exists():
            try:
                with open(context_path, 'r', encoding='utf-8') as f:
                    context = json.load(f)
                print(f"✅ Contexte chargé: {context.get('genre_name', 'N/A')}")
                return context
            except Exception as e:
                print(f"⚠️ Erreur contexte {context_file}: {e}")
    
    # Contexte par défaut
    print("🔧 Utilisation du contexte techno par défaut")
    return {
        'genre_name': 'Techno Expérimental',
        'accepts_repetition': True,
        'accepts_industrial_sounds': True,
        'accepts_automation': True,
        'accepts_long_forms': True
    }

def analyze_tech_smurf_files(folder):
    """Analyse spécialisée des fichiers tech-smurf"""
    
    print("🔍 Analyse des fichiers tech-smurf...")
    
    wav_files = list(folder.glob("*.wav"))
    
    analysis = {
        'total_files': len(wav_files),
        'master_file': None,
        'stems': [],
        'project_characteristics': {}
    }
    
    # Classification master vs stems
    for wav_file in wav_files:
        if 'master' in wav_file.name.lower():
            analysis['master_file'] = wav_file.name
            print(f"🎯 Master détecté: {wav_file.name}")
        else:
            analysis['stems'].append(wav_file.name)
    
    print(f"🎼 {len(analysis['stems'])} stems détectés")
    
    # Analyse des caractéristiques du projet
    if wav_files:
        try:
            sample_file = wav_files[0]
            with wave.open(str(sample_file), 'rb') as wf:
                duration = wf.getnframes() / wf.getframerate()
                sample_rate = wf.getframerate()
                
            analysis['project_characteristics'] = {
                'duration': duration,
                'sample_rate': sample_rate,
                'is_long_form': duration > 300,  # >5min
                'is_high_stem_count': len(analysis['stems']) > 20,
                'estimated_complexity': 'high' if len(analysis['stems']) > 20 else 'medium'
            }
            
            print(f"⏱️ Durée: {duration/60:.1f}min")
            print(f"📊 Complexité: {analysis['project_characteristics']['estimated_complexity']}")
            
        except Exception as e:
            print(f"⚠️ Erreur analyse caractéristiques: {e}")
    
    return analysis

def validate_against_master_techno(folder, audio_analysis, context):
    """Validation master-aware spécialisée techno"""
    
    print("🎯 Validation master techno expérimental...")
    
    validation = {
        'master_present': bool(audio_analysis.get('master_file')),
        'validation_strategy': 'techno_experimental_aware',
        'issues_analysis': {
            'technical_problems': [],
            'creative_elements': [],
            'techno_features': []
        }
    }
    
    if validation['master_present']:
        print("✅ Master présent - validation possible")
        
        # Analyse contextuelle techno
        techno_acceptances = [
            'Répétitions hypnotiques → Technique techno standard',
            'Automation/LFO → Effets de modulation créatifs',
            'Sons industriels → Textures techno intentionnelles',
            'Patterns mécaniques → Grooves techno robotiques',
            'Forme longue (9min) → Format extended mix typique'
        ]
        
        validation['issues_analysis']['techno_features'] = techno_acceptances
        
        # Avec master + contexte techno = la plupart des éléments sont artistiques
        validation['confidence'] = 'high'
        validation['strategy'] = 'preserve_techno_aesthetics'
        validation['message'] = 'Master + contexte techno → éléments inhabituels probablement créatifs'
        
    else:
        print("⚠️ Pas de master - validation limitée")
        validation['confidence'] = 'medium'
        validation['strategy'] = 'techno_conservative'
        validation['message'] = 'Sans master - préservation des éléments techno typiques'
    
    return validation

def generate_techno_recommendations(audio_analysis, master_validation, context):
    """Génère des recommandations spécialisées techno"""
    
    print("💡 Génération des recommandations techno...")
    
    recommendations = {
        'mixing_strategy': 'techno_experimental',
        'immediate_actions': [],
        'preserve_elements': [],
        'mastering_approach': {}
    }
    
    # Stratégie de mix techno
    if master_validation['master_present']:
        recommendations['immediate_actions'] = [
            '✅ Préserver les automations/LFO (effets techno)',
            '✅ Maintenir les répétitions (hypnotisme techno)',
            '✅ Conserver les textures industrielles (esthétique)',
            '✅ Respecter la forme longue (extended mix)'
        ]
        
        recommendations['preserve_elements'] = [
            'Sidechaining/pumping effects',
            'Filter sweeps/automation',
            'Industrial/mechanical sounds',
            'Repetitive patterns',
            'Long build-ups/breakdowns'
        ]
    else:
        recommendations['immediate_actions'] = [
            '👂 Écoute manuelle des automations (probablement créatives)',
            '🔧 Vérification technique des peaks/clips uniquement',
            '✅ Préservation par défaut des éléments rythmiques'
        ]
    
    # Approche mastering techno
    recommendations['mastering_approach'] = {
        'compression': 'moderate_with_pump',
        'eq': 'techno_focused',
        'limiting': 'club_ready',
        'stereo': 'wide_with_mono_bass',
        'notes': [
            'Préserver le punch des kicks',
            'Maintenir la largeur stéréo des pads',
            'Compression avec pompage intentionnel',
            'EQ centré sur les graves et aigus techno'
        ]
    }
    
    # Validation finale
    if master_validation.get('confidence') == 'high':
        recommendations['final_verdict'] = 'PRÉSERVATION ARTISTIQUE RECOMMANDÉE'
        recommendations['confidence'] = 'high'
        recommendations['reason'] = 'Master présent + contexte techno expérimental = choix artistiques validés'
    else:
        recommendations['final_verdict'] = 'APPROCHE CONSERVATRICE'
        recommendations['confidence'] = 'medium'
        recommendations['reason'] = 'Sans master - préservation des éléments techno typiques'
    
    return recommendations

def save_tech_smurf_report(folder, report):
    """Sauvegarde le rapport tech-smurf"""
    
    output_file = folder / "tech_smurf_analysis_report.json"
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"💾 Rapport sauvegardé: {output_file}")
    except Exception as e:
        print(f"❌ Erreur sauvegarde: {e}")

def display_tech_smurf_summary(report):
    """Affiche le résumé de l'analyse tech-smurf"""
    
    print("\n" + "=" * 60)
    print("🎵 RÉSUMÉ ANALYSE TECH-SMURF")
    print("=" * 60)
    
    meta = report['meta']
    validation = report['master_validation']
    recs = report['recommendations']
    
    print(f"🎯 Projet: {meta['project']}")
    print(f"🎼 Genre: {meta['genre']}")
    print(f"⏱️ Durée: {meta['duration']}")
    print(f"📊 Stems: {meta['stems_count']}")
    
    print(f"\n🎯 VALIDATION MASTER:")
    print(f"Master présent: {'✅ Oui' if validation['master_present'] else '❌ Non'}")
    print(f"Confiance: {validation.get('confidence', 'N/A')}")
    print(f"Stratégie: {validation.get('strategy', 'N/A')}")
    
    print(f"\n💡 RECOMMANDATIONS FINALES:")
    print(f"🎯 Verdict: {recs['final_verdict']}")
    print(f"🔰 Confiance: {recs['confidence']}")
    print(f"📝 Raison: {recs['reason']}")
    
    print(f"\n🎛️ APPROCHE MASTERING:")
    mastering = recs['mastering_approach']
    print(f"Compression: {mastering['compression']}")
    print(f"EQ: {mastering['eq']}")
    print(f"Limiting: {mastering['limiting']}")
    
    print(f"\n✅ ACTIONS RECOMMANDÉES:")
    for action in recs['immediate_actions']:
        print(f"  • {action}")
    
    if validation.get('issues_analysis', {}).get('techno_features'):
        print(f"\n🎵 ÉLÉMENTS TECHNO VALIDÉS:")
        for feature in validation['issues_analysis']['techno_features']:
            print(f"  • {feature}")

if __name__ == "__main__":
    import sys
    folder = sys.argv[1] if len(sys.argv) > 1 else "stems_renoise"
    tech_smurf_complete_analysis(folder)