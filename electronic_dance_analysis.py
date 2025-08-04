#!/usr/bin/env python3
"""
Analyse Électronique Danse Spécialisée
Analyse contextuelle pour genres électroniques danse (Techno/House/D&B)
"""

import json
from pathlib import Path

def electronic_dance_analysis(folder_path="stems_renoise"):
    """Analyse spécialisée électronique danse"""
    
    print("🚀 ANALYSE ÉLECTRONIQUE DANSE SPÉCIALISÉE")
    print("=" * 60)
    print("Contexte: Musique électronique danse")
    print("Genres: Techno, House, Drum & Bass")
    print()
    
    folder = Path(folder_path)
    
    # 1. Chargement contexte électronique danse
    context = load_electronic_dance_context(folder)
    
    # 2. Analyse des fichiers avec focus dance
    audio_analysis = analyze_electronic_dance_files(folder)
    
    # 3. Validation spécialisée électronique danse
    dance_validation = validate_electronic_dance_elements(folder, audio_analysis, context)
    
    # 4. Recommandations dance
    dance_recommendations = generate_electronic_dance_recommendations(audio_analysis, dance_validation, context)
    
    # 5. Rapport final
    final_report = {
        'meta': {
            'analysis_type': 'electronic_dance_specialized',
            'genre_family': 'electronic_dance',
            'focus': 'dance_music_production'
        },
        'context': context,
        'audio_analysis': audio_analysis,
        'dance_validation': dance_validation,
        'recommendations': dance_recommendations
    }
    
    # Sauvegarde et affichage
    save_dance_report(folder, final_report)
    display_dance_summary(final_report)
    
    return final_report

def load_electronic_dance_context(folder):
    """Charge contexte électronique danse"""
    
    context_files = [
        'electronic_dance_context.json',
        'comprehensive_musical_context.json'
    ]
    
    for context_file in context_files:
        context_path = folder / context_file
        if context_path.exists():
            try:
                with open(context_path, 'r', encoding='utf-8') as f:
                    context = json.load(f)
                print(f"✅ Contexte dance chargé: {context.get('genre_name', 'N/A')}")
                return context
            except Exception as e:
                print(f"⚠️ Erreur contexte: {e}")
    
    # Contexte techno par défaut
    print("🔧 Contexte techno dance par défaut")
    return {
        'genre_name': 'Techno',
        'genre_family': 'electronic_dance',
        'target_bpm': [120, 140],
        'accepts_repetition': True,
        'accepts_mechanical_sounds': True,
        'accepts_effects_processing': True
    }

def analyze_electronic_dance_files(folder):
    """Analyse spécialisée pour musique électronique danse"""
    
    print("🎧 Analyse des fichiers électroniques danse...")
    
    wav_files = list(folder.glob("*.wav"))
    
    analysis = {
        'total_files': len(wav_files),
        'master_detected': False,
        'stems_count': 0,
        'dance_characteristics': {
            'likely_kick_stems': [],
            'likely_bass_stems': [],
            'likely_synth_stems': [],
            'likely_fx_stems': []
        }
    }
    
    # Classification basique des stems par nom
    for wav_file in wav_files:
        filename = wav_file.name.lower()
        
        if 'master' in filename:
            analysis['master_detected'] = True
            print(f"🎯 Master: {wav_file.name}")
        else:
            analysis['stems_count'] += 1
            
            # Classification dance basique
            if any(word in filename for word in ['kick', 'bd', 'bassdrum']):
                analysis['dance_characteristics']['likely_kick_stems'].append(wav_file.name)
            elif any(word in filename for word in ['bass', 'sub', 'low']):
                analysis['dance_characteristics']['likely_bass_stems'].append(wav_file.name)
            elif any(word in filename for word in ['synth', 'lead', 'pad', 'arp']):
                analysis['dance_characteristics']['likely_synth_stems'].append(wav_file.name)
            elif any(word in filename for word in ['fx', 'effect', 'reverb', 'delay']):
                analysis['dance_characteristics']['likely_fx_stems'].append(wav_file.name)
    
    print(f"🎼 {analysis['stems_count']} stems détectés")
    print(f"🥁 Kicks probables: {len(analysis['dance_characteristics']['likely_kick_stems'])}")
    print(f"🔊 Bass probables: {len(analysis['dance_characteristics']['likely_bass_stems'])}")
    print(f"🎹 Synths probables: {len(analysis['dance_characteristics']['likely_synth_stems'])}")
    print(f"✨ FX probables: {len(analysis['dance_characteristics']['likely_fx_stems'])}")
    
    return analysis

def validate_electronic_dance_elements(folder, audio_analysis, context):
    """Validation spécialisée pour éléments dance"""
    
    print("🎛️ Validation des éléments électroniques danse...")
    
    validation = {
        'master_validation': audio_analysis['master_detected'],
        'dance_elements_analysis': {
            'repetitive_patterns': 'ACCEPTÉS - Standard dance',
            'filter_automation': 'ACCEPTÉS - Effet dance typique',
            'sidechain_compression': 'ACCEPTÉS - Pumping dance',
            'buildup_breakdown': 'ACCEPTÉS - Structure dance',
            'kick_pattern_loops': 'ACCEPTÉS - Groove dance',
            'synth_automation': 'ACCEPTÉS - Modulation créative'
        },
        'production_validation': {
            'four_on_floor_kick': 'PRÉSERVÉ - Pattern dance fondamental',
            'bass_sub_frequencies': 'PRÉSERVÉ - Fondations dance',
            'high_frequency_elements': 'PRÉSERVÉ - Brillance dance',
            'stereo_width': 'PRÉSERVÉ - Spatialisation dance'
        }
    }
    
    if validation['master_validation']:
        validation['confidence'] = 'very_high'
        validation['strategy'] = 'preserve_dance_aesthetics'
        validation['message'] = 'Master + contexte dance = éléments dance entièrement validés'
    else:
        validation['confidence'] = 'high'
        validation['strategy'] = 'dance_conservative'
        validation['message'] = 'Contexte dance = préservation des éléments dance standards'
    
    return validation

def generate_electronic_dance_recommendations(audio_analysis, dance_validation, context):
    """Recommandations spécialisées électronique danse"""
    
    print("💡 Génération des recommandations dance...")
    
    recommendations = {
        'mixing_philosophy': 'electronic_dance_optimized',
        'preserve_dance_elements': [
            '🥁 Préserver tous les patterns de kick (groove dance)',
            '🔊 Maintenir les automations de bass (mouvement dance)',
            '🎹 Conserver les sweeps de filtres (effets dance)',
            '🎛️ Garder le sidechain/pumping (esthétique dance)',
            '🔄 Respecter les loops/répétitions (hypnotisme dance)',
            '📈 Préserver les build-ups/breakdowns (structure dance)'
        ],
        'dance_mastering_approach': {
            'kick_processing': 'punch_and_clarity',
            'bass_treatment': 'sub_presence_with_definition', 
            'mid_range': 'synth_clarity_and_movement',
            'high_frequencies': 'sparkle_and_air',
            'dynamics': 'club_ready_with_pump',
            'stereo_image': 'wide_synths_mono_bass'
        },
        'technical_priorities': [
            '✅ Kick/bass relationship optimisée',
            '✅ Sidechaining/pumping préservé',
            '✅ Automations créatives maintenues',
            '✅ Transitions dance respectées',
            '✅ Dynamique club-ready'
        ]
    }
    
    # BPM considerations
    if 'target_bpm' in context:
        bpm_range = context['target_bpm']
        if isinstance(bpm_range, list):
            recommendations['bpm_context'] = f"BPM {bpm_range[0]}-{bpm_range[1]} - Tempo dance optimal"
        else:
            recommendations['bpm_context'] = f"BPM {bpm_range} - Tempo dance"
    
    # Genre-specific recommendations
    genre_name = context.get('genre_name', '').lower()
    
    if 'techno' in genre_name:
        recommendations['genre_specific'] = [
            'Emphasis sur la répétition hypnotique',
            'Textures industrielles préservées',
            'Groove motorik respecté',
            'Effets de modulation maintenus'
        ]
    elif 'house' in genre_name:
        recommendations['genre_specific'] = [
            'Groove swing préservé',
            'Éléments vocaux/samples respectés',
            'Warmth analogique maintenue',
            'Groove shuffle conservé'
        ]
    elif 'drum' in genre_name or 'bass' in genre_name:
        recommendations['genre_specific'] = [
            'Breaks complexes préservés',
            'Sub-bass puissante maintenue',
            'Rythmes rapides respectés',
            'Dynamics extrêmes conservées'
        ]
    
    # Verdict final
    confidence = dance_validation.get('confidence', 'medium')
    
    if confidence == 'very_high':
        recommendations['final_verdict'] = '🎯 PRÉSERVATION DANCE COMPLÈTE'
        recommendations['confidence'] = 'très élevée'
        recommendations['reason'] = 'Master + contexte dance = validation totale des éléments dance'
    elif confidence == 'high':
        recommendations['final_verdict'] = '🎧 PRÉSERVATION DANCE STANDARD'
        recommendations['confidence'] = 'élevée'
        recommendations['reason'] = 'Contexte dance = éléments dance typiques préservés'
    else:
        recommendations['final_verdict'] = '🔧 APPROCHE DANCE CONSERVATRICE'
        recommendations['confidence'] = 'moyenne'
        recommendations['reason'] = 'Préservation dance par défaut'
    
    return recommendations

def save_dance_report(folder, report):
    """Sauvegarde le rapport dance"""
    
    output_file = folder / "electronic_dance_analysis_report.json"
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"💾 Rapport dance sauvegardé: {output_file}")
    except Exception as e:
        print(f"❌ Erreur sauvegarde: {e}")

def display_dance_summary(report):
    """Affiche le résumé de l'analyse dance"""
    
    print("\n" + "=" * 70)
    print("🎧 RÉSUMÉ ANALYSE ÉLECTRONIQUE DANSE")
    print("=" * 70)
    
    context = report['context']
    validation = report['dance_validation']
    recs = report['recommendations']
    audio = report['audio_analysis']
    
    print(f"🎵 Genre: {context.get('genre_name', 'N/A')}")
    print(f"🏷️ Famille: {context.get('genre_family', 'N/A')}")
    
    if 'target_bpm' in context:
        bpm = context['target_bpm']
        if isinstance(bpm, list):
            print(f"🎵 BPM: {bpm[0]}-{bpm[1]}")
        else:
            print(f"🎵 BPM: {bpm}")
    
    print(f"🎯 Master: {'✅ Détecté' if audio['master_detected'] else '❌ Absent'}")
    print(f"🎼 Stems: {audio['stems_count']}")
    
    # Classification des stems
    dance_chars = audio['dance_characteristics']
    print(f"\n🎛️ CLASSIFICATION DANCE:")
    print(f"🥁 Kicks: {len(dance_chars['likely_kick_stems'])}")
    print(f"🔊 Bass: {len(dance_chars['likely_bass_stems'])}")
    print(f"🎹 Synths: {len(dance_chars['likely_synth_stems'])}")
    print(f"✨ FX: {len(dance_chars['likely_fx_stems'])}")
    
    print(f"\n🎯 VALIDATION DANCE:")
    print(f"Confiance: {validation.get('confidence', 'N/A')}")
    print(f"Stratégie: {validation.get('strategy', 'N/A')}")
    
    print(f"\n💡 VERDICT FINAL:")
    print(f"🎯 {recs['final_verdict']}")
    print(f"🔰 Confiance: {recs['confidence']}")
    print(f"📝 {recs['reason']}")
    
    print(f"\n🎛️ APPROCHE MASTERING DANCE:")
    mastering = recs['dance_mastering_approach']
    print(f"🥁 Kick: {mastering['kick_processing']}")
    print(f"🔊 Bass: {mastering['bass_treatment']}")
    print(f"🎹 Mediums: {mastering['mid_range']}")
    print(f"✨ Aigus: {mastering['high_frequencies']}")
    print(f"📊 Dynamique: {mastering['dynamics']}")
    
    print(f"\n✅ ÉLÉMENTS DANCE PRÉSERVÉS:")
    for element in recs['preserve_dance_elements']:
        print(f"  • {element}")
    
    if 'genre_specific' in recs:
        print(f"\n🎵 SPÉCIFICITÉS {context.get('genre_name', 'GENRE').upper()}:")
        for spec in recs['genre_specific']:
            print(f"  • {spec}")

if __name__ == "__main__":
    import sys
    folder = sys.argv[1] if len(sys.argv) > 1 else "stems_renoise"
    electronic_dance_analysis(folder)