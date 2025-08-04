#!/usr/bin/env python3
"""
Classificateur Avancé - Intelligence Artificielle pour distinguer
les intentions artistiques des bugs techniques avec haute précision
"""

import numpy as np
import re
from pathlib import Path
from collections import defaultdict, Counter
import json

class AdvancedArtisticClassifier:
    """Classificateur avancé utilisant l'analyse contextuelle multi-critères"""
    
    def __init__(self):
        # Base de connaissances des patterns artistiques vs techniques
        self.knowledge_base = {
            'technical_signatures': {
                'impossible_values': ['+[7-9][0-9]dB', '+1[0-9][0-9]dB', '-[8-9][0-9]dB', '-1[0-9][0-9]dB'],
                'corruption_patterns': ['en 0.0[0-3]s', 'en 0.00s', '+0.0dB en', '-0.0dB en'],
                'digital_artifacts': ['44100Hz', '22050Hz', 'nyquist', 'aliasing'],
                'automation_glitches': ['volume rapide.*+[5-9][0-9]', 'instantané', 'saut brutal'],
                'lfo_bugs': ['période 0\.[0-1]s', 'modulation.*100Hz', 'oscillation.*> 20Hz']
            },
            'artistic_signatures': {
                'intentional_dynamics': ['fade', 'swell', 'crescendo', 'diminuendo'],
                'creative_effects': ['stutter', 'glitch', 'granular', 'texture'],
                'minimal_aesthetic': ['sparse', 'space', 'silence', 'ambient'],
                'experimental_techniques': ['noise', 'drone', 'field recording', 'prepared'],
                'rhythmic_intention': ['syncope', 'polyrhythm', 'metric modulation']
            },
            'genre_contexts': {
                'ambient': {
                    'accepts_low_activity': True,
                    'accepts_long_silences': True,
                    'accepts_slow_changes': True,
                    'rejects_rapid_automation': True
                },
                'glitch': {
                    'accepts_rapid_changes': True,
                    'accepts_digital_artifacts': True,
                    'accepts_impossible_values': False,
                    'accepts_stutter_effects': True
                },
                'minimal': {
                    'accepts_repetition': True,
                    'accepts_sparse_arrangement': True,
                    'accepts_subtle_changes': True,
                    'rejects_extreme_values': True
                },
                'experimental': {
                    'accepts_unusual_patterns': True,
                    'accepts_non_musical_sounds': True,
                    'accepts_unconventional_structure': True,
                    'rejects_technical_corruption': True
                }
            }
        }
        
        # Poids de confiance pour chaque critère
        self.confidence_weights = {
            'physics_violation': 0.95,      # Violation des lois physiques
            'pattern_consistency': 0.85,    # Cohérence des patterns
            'contextual_fit': 0.75,         # Adéquation au contexte
            'musical_logic': 0.70,          # Logique musicale
            'temporal_coherence': 0.65,     # Cohérence temporelle
            'statistical_outlier': 0.60     # Anomalie statistique
        }
        
        # Contexte utilisateur (sera configuré via _integrate_user_context)
        self.user_context = None
    
    def _integrate_user_context(self, user_context):
        """Intègre le contexte utilisateur dans la classification"""
        self.user_context = user_context
        
        # Ajuste les critères d'acceptation selon le contexte
        if user_context.get('genre') == 'experimental':
            # Mode expérimental : plus permissif
            self.knowledge_base['genre_contexts']['experimental'].update({
                'accepts_extreme_automation': user_context.get('accepts_extreme_automation', True),
                'accepts_unusual_patterns': True,
                'accepts_non_musical_sounds': user_context.get('accepts_noise', True)
            })
        
        elif user_context.get('genre') == 'ambient':
            # Mode ambient : focus sur l'atmosphère
            self.knowledge_base['genre_contexts']['ambient'].update({
                'accepts_long_silences': True,
                'accepts_slow_changes': True,
                'accepts_low_activity': True
            })
        
        print(f"✅ Contexte intégré: {user_context.get('genre', 'unknown')} mode")
    
    def advanced_classify(self, reports_data):
        """Classification avancée avec analyse multi-critères"""
        
        print("🧠 CLASSIFICATEUR AVANCÉ - ANALYSE MULTI-CRITÈRES")
        print("=" * 55)
        
        # 1. Analyse du style et contexte global
        project_context = self._analyze_project_context(reports_data)
        print(f"🎨 Contexte détecté: {project_context['primary_style']}")
        
        # 2. Classification fine par critères multiples
        detailed_classification = self._multi_criteria_classification(reports_data, project_context)
        
        # 3. Analyse de cohérence temporelle
        temporal_coherence = self._analyze_temporal_coherence(reports_data)
        
        # 4. Scoring de confiance final
        final_scores = self._calculate_confidence_scores(detailed_classification, temporal_coherence, project_context)
        
        # 5. Génération des recommandations expertes
        expert_recommendations = self._generate_expert_recommendations(final_scores, project_context)
        
        return {
            'project_context': project_context,
            'detailed_classification': detailed_classification,
            'temporal_coherence': temporal_coherence,
            'confidence_scores': final_scores,
            'expert_recommendations': expert_recommendations
        }
    
    def _analyze_project_context(self, reports_data):
        """Analyse approfondie du contexte artistique du projet"""
        
        context = {
            'primary_style': 'unknown',
            'secondary_styles': [],
            'complexity_level': 'medium',
            'arrangement_philosophy': 'unknown',
            'production_style': 'unknown',
            'temporal_structure': {},
            'sonic_characteristics': {}
        }
        
        if 'temporal' not in reports_data:
            return context
        
        temporal_data = reports_data['temporal']
        
        # Analyse de la distribution d'activité
        activities = []
        ghost_tracks = 0
        sparse_tracks = 0
        dense_tracks = 0
        
        for track, data in temporal_data.items():
            activity_info = data.get('activity_info', {})
            if 'percentage' in activity_info:
                activity = activity_info['percentage']
                activities.append(activity)
                
                if activity < 2:
                    ghost_tracks += 1
                elif activity < 15:
                    sparse_tracks += 1
                elif activity > 60:
                    dense_tracks += 1
        
        if not activities:
            return context
        
        total_tracks = len(activities)
        activity_mean = np.mean(activities)
        activity_std = np.std(activities)
        ghost_ratio = ghost_tracks / total_tracks
        sparse_ratio = sparse_tracks / total_tracks
        dense_ratio = dense_tracks / total_tracks
        
        # Classification stylistique avancée
        context['sonic_characteristics'] = {
            'activity_mean': activity_mean,
            'activity_std': activity_std,
            'ghost_ratio': ghost_ratio,
            'sparse_ratio': sparse_ratio,
            'dense_ratio': dense_ratio
        }
        
        # Détection de style primaire
        if ghost_ratio > 0.3:
            if activity_std > 25:
                context['primary_style'] = 'ambient_experimental'
                context['arrangement_philosophy'] = 'textural_layers'
            else:
                context['primary_style'] = 'minimal_composition'
                context['arrangement_philosophy'] = 'selective_instrumentation'
        
        elif sparse_ratio > 0.4:
            context['primary_style'] = 'sparse_electronic'
            context['arrangement_philosophy'] = 'rhythmic_focus'
        
        elif dense_ratio > 0.3 and activity_std < 15:
            context['primary_style'] = 'dense_layered'
            context['arrangement_philosophy'] = 'full_arrangement'
        
        elif activity_std > 30:
            context['primary_style'] = 'dynamic_composition'
            context['arrangement_philosophy'] = 'sectional_changes'
        
        # Analyse des patterns d'automations pour détecter le style de production
        if 'automations' in reports_data:
            automation_data = reports_data['automations']
            
            total_automations = 0
            rapid_automations = 0
            extreme_automations = 0
            subtle_automations = 0
            
            for track, data in automation_data.items():
                for automation in data.get('automations', []):
                    total_automations += 1
                    desc = automation['description'].lower()
                    
                    if 'rapide' in desc:
                        rapid_automations += 1
                    
                    if any(extreme in desc for extreme in ['+7', '+8', '+9', '+10']):
                        extreme_automations += 1
                    
                    if any(subtle in desc for subtle in ['+0.', '+1.', '+2.', '-0.', '-1.', '-2.']):
                        subtle_automations += 1
            
            if total_automations > 0:
                rapid_ratio = rapid_automations / total_automations
                extreme_ratio = extreme_automations / total_automations
                subtle_ratio = subtle_automations / total_automations
                
                if extreme_ratio > 0.3:
                    context['production_style'] = 'corrupted_project'
                elif rapid_ratio > 0.5:
                    context['production_style'] = 'glitch_electronic'
                elif subtle_ratio > 0.7:
                    context['production_style'] = 'organic_mixing'
                else:
                    context['production_style'] = 'standard_production'
        
        # Détection de genres secondaires
        if context['primary_style'] == 'ambient_experimental':
            if sparse_ratio > 0.2:
                context['secondary_styles'].append('minimalism')
            if ghost_ratio > 0.4:
                context['secondary_styles'].append('drone')
        
        elif context['primary_style'] == 'dense_layered':
            if activity_std > 10:
                context['secondary_styles'].append('orchestral')
            else:
                context['secondary_styles'].append('wall_of_sound')
        
        # Niveau de complexité
        complexity_score = activity_std + (total_tracks * 2) + (ghost_ratio * 10)
        
        if complexity_score > 50:
            context['complexity_level'] = 'high'
        elif complexity_score > 25:
            context['complexity_level'] = 'medium'
        else:
            context['complexity_level'] = 'low'
        
        return context
    
    def _multi_criteria_classification(self, reports_data, project_context):
        """Classification multi-critères sophistiquée"""
        
        classification = {
            'definite_technical': [],
            'likely_technical': [],
            'contextually_ambiguous': [],
            'likely_artistic': [],
            'definite_artistic': []
        }
        
        # Analyse des automations
        if 'automations' in reports_data:
            for track, data in reports_data['automations'].items():
                for automation in data.get('automations', []):
                    analysis = self._analyze_single_automation(automation, track, project_context)
                    
                    # Classification basée sur le score de confiance
                    if analysis['technical_confidence'] > 0.9:
                        classification['definite_technical'].append(analysis)
                    elif analysis['technical_confidence'] > 0.7:
                        classification['likely_technical'].append(analysis)
                    elif analysis['artistic_confidence'] > 0.7:
                        classification['likely_artistic'].append(analysis)
                    elif analysis['artistic_confidence'] > 0.9:
                        classification['definite_artistic'].append(analysis)
                    else:
                        classification['contextually_ambiguous'].append(analysis)
        
        # Analyse des problèmes temporels
        if 'temporal' in reports_data:
            for track, data in reports_data['temporal'].items():
                for issue in data.get('issues', []):
                    analysis = self._analyze_temporal_issue(issue, track, data, project_context)
                    
                    if analysis['technical_confidence'] > 0.8:
                        classification['likely_technical'].append(analysis)
                    elif analysis['artistic_confidence'] > 0.8:
                        classification['likely_artistic'].append(analysis)
                    else:
                        classification['contextually_ambiguous'].append(analysis)
        
        return classification
    
    def _analyze_single_automation(self, automation, track, project_context):
        """Analyse détaillée d'une automation individuelle"""
        
        desc = automation['description'].lower()
        analysis = {
            'track': track,
            'automation': automation,
            'technical_confidence': 0.0,
            'artistic_confidence': 0.0,
            'criteria_scores': {},
            'reasoning': []
        }
        
        # Critère 1: Violation des lois physiques
        physics_score = 0.0
        if re.search(r'\+[8-9][0-9]db|\+1[0-9][0-9]db', desc):
            physics_score = 1.0
            analysis['reasoning'].append("Valeur d'automation physiquement impossible")
        elif re.search(r'\+[5-7][0-9]db', desc):
            physics_score = 0.8
            analysis['reasoning'].append("Valeur d'automation très suspecte")
        elif re.search(r'en 0\.0[0-3]s', desc):
            physics_score = 0.9
            analysis['reasoning'].append("Transition impossiblement rapide")
        
        # Critère 2: Cohérence avec le style du projet
        style_score = 0.0
        primary_style = project_context['primary_style']
        
        if primary_style == 'glitch_electronic' and 'rapide' in desc:
            style_score = 0.8
            analysis['reasoning'].append("Cohérent avec style glitch/électronique")
        elif primary_style in ['ambient_experimental', 'minimal_composition'] and 'rapide' in desc:
            style_score = 0.2
            analysis['reasoning'].append("Incohérent avec style ambient/minimal")
        elif 'lfo' in desc and primary_style == 'ambient_experimental':
            style_score = 0.9
            analysis['reasoning'].append("LFO typique de l'ambient/expérimental")
        
        # Critère 3: Pattern de répétition (bug vs intention)
        pattern_score = 0.0
        if automation['severity'] == 'high' and re.search(r'\+[0-9]+db en [0-1]\.[0-3]s', desc):
            # Automation rapide et forte = probablement bug
            pattern_score = 0.1
            analysis['reasoning'].append("Pattern typique de bug d'automation")
        elif re.search(r'période [0-9]+\.[0-9]+s', desc):
            # LFO avec période cohérente = probablement intentionnel
            pattern_score = 0.8
            analysis['reasoning'].append("Période de LFO dans une gamme musicale")
        
        # Critère 4: Contexte temporel
        temporal_score = 0.5  # Neutre par défaut
        if automation['time'] < 1.0:  # Très tôt dans la piste
            if '+' in desc and 'db' in desc:
                temporal_score = 0.2
                analysis['reasoning'].append("Gain brutal en début de piste suspect")
        
        # Calcul des scores finaux
        analysis['criteria_scores'] = {
            'physics_violation': physics_score,
            'style_coherence': 1.0 - style_score,  # Inverse pour technical
            'pattern_analysis': 1.0 - pattern_score,  # Inverse pour technical
            'temporal_context': temporal_score
        }
        
        # Calcul pondéré
        technical_weight = (
            physics_score * self.confidence_weights['physics_violation'] +
            (1.0 - style_score) * self.confidence_weights['contextual_fit'] +
            (1.0 - pattern_score) * self.confidence_weights['pattern_consistency'] +
            temporal_score * self.confidence_weights['temporal_coherence']
        ) / 4
        
        artistic_weight = 1.0 - technical_weight
        
        analysis['technical_confidence'] = technical_weight
        analysis['artistic_confidence'] = artistic_weight
        
        return analysis
    
    def _analyze_temporal_issue(self, issue, track, track_data, project_context):
        """Analyse des problèmes temporels (pistes fantômes, etc.)"""
        
        desc = issue['description'].lower()
        analysis = {
            'track': track,
            'issue': issue,
            'track_data': track_data,
            'technical_confidence': 0.0,
            'artistic_confidence': 0.0,
            'reasoning': []
        }
        
        activity_info = track_data.get('activity_info', {})
        activity_pct = activity_info.get('percentage', 50)
        
        # Analyse contextuelle des pistes fantômes
        if 'fantôme' in desc or activity_pct < 5:
            primary_style = project_context['primary_style']
            ghost_ratio = project_context['sonic_characteristics'].get('ghost_ratio', 0)
            
            if activity_pct < 1:
                # Moins de 1% = très probablement oubli technique
                analysis['technical_confidence'] = 0.9
                analysis['reasoning'].append("Activité < 1% suggère un oubli technique")
            
            elif primary_style in ['ambient_experimental', 'minimal_composition']:
                # Dans un contexte ambient/minimal, les pistes sparses sont normales
                if ghost_ratio > 0.3:  # Beaucoup de pistes fantômes = style cohérent
                    analysis['artistic_confidence'] = 0.8
                    analysis['reasoning'].append("Cohérent avec l'esthétique ambient/minimale")
                else:
                    analysis['technical_confidence'] = 0.6
                    analysis['reasoning'].append("Piste fantôme isolée dans un contexte ambient")
            
            elif primary_style == 'dense_layered':
                # Dans un arrangement dense, une piste fantôme est suspecte
                analysis['technical_confidence'] = 0.8
                analysis['reasoning'].append("Incohérent avec l'arrangement dense global")
        
        # Analyse des segments courts
        elif 'segments courts' in desc:
            segment_count = self._extract_number_from_description(desc)
            
            if segment_count and segment_count > 100:
                analysis['technical_confidence'] = 0.8
                analysis['reasoning'].append("Trop de segments courts suggère des fuites/parasites")
            elif project_context['primary_style'] == 'glitch_electronic':
                analysis['artistic_confidence'] = 0.7
                analysis['reasoning'].append("Segments courts cohérents avec style glitch")
            else:
                analysis['technical_confidence'] = 0.6
                analysis['reasoning'].append("Segments courts suspects dans ce contexte")
        
        return analysis
    
    def _extract_number_from_description(self, desc):
        """Extrait un nombre d'une description"""
        match = re.search(r'(\d+)', desc)
        return int(match.group(1)) if match else None
    
    def _analyze_temporal_coherence(self, reports_data):
        """Analyse la cohérence temporelle globale du projet"""
        
        coherence = {
            'timeline_consistency': 0.0,
            'automation_clustering': {},
            'problematic_timeframes': [],
            'coherence_score': 0.0
        }
        
        if 'automations' not in reports_data:
            return coherence
        
        # Collecte des automations par tranche temporelle
        time_bins = defaultdict(list)
        
        for track, data in reports_data['automations'].items():
            for automation in data.get('automations', []):
                time_bin = int(automation['time'] // 30)  # Tranches de 30s
                time_bins[time_bin].append(automation)
        
        # Analyse des clusters d'automations
        problematic_bins = []
        for time_bin, automations in time_bins.items():
            if len(automations) > 20:  # Beaucoup d'automations dans une courte période
                extreme_count = sum(1 for auto in automations 
                                  if any(extreme in auto['description'].lower() 
                                        for extreme in ['+7', '+8', '+9', '+10']))
                
                if extreme_count > 5:
                    problematic_bins.append({
                        'time_range': f"{time_bin*30}-{(time_bin+1)*30}s",
                        'automation_count': len(automations),
                        'extreme_count': extreme_count,
                        'suspicion_level': 'high' if extreme_count > 10 else 'medium'
                    })
        
        coherence['problematic_timeframes'] = problematic_bins
        coherence['automation_clustering'] = dict(time_bins)
        
        # Score de cohérence basé sur la distribution
        if time_bins:
            bin_counts = [len(automations) for automations in time_bins.values()]
            coherence_std = np.std(bin_counts)
            coherence_mean = np.mean(bin_counts)
            
            # Plus la distribution est uniforme, plus c'est cohérent
            if coherence_mean > 0:
                coherence['coherence_score'] = max(0, 1 - (coherence_std / coherence_mean))
        
        return coherence
    
    def _calculate_confidence_scores(self, classification, temporal_coherence, project_context):
        """Calcule les scores de confiance finaux"""
        
        scores = {
            'overall_technical_confidence': 0.0,
            'overall_artistic_confidence': 0.0,
            'classification_certainty': 0.0,
            'recommendation_strength': 'low'
        }
        
        total_items = 0
        technical_weight_sum = 0.0
        artistic_weight_sum = 0.0
        
        # Agrégation des scores individuels
        for category, items in classification.items():
            for item in items:
                total_items += 1
                technical_weight_sum += item.get('technical_confidence', 0)
                artistic_weight_sum += item.get('artistic_confidence', 0)
        
        if total_items > 0:
            scores['overall_technical_confidence'] = technical_weight_sum / total_items
            scores['overall_artistic_confidence'] = artistic_weight_sum / total_items
            
            # Certitude basée sur la différence entre les deux scores
            confidence_diff = abs(scores['overall_technical_confidence'] - scores['overall_artistic_confidence'])
            scores['classification_certainty'] = confidence_diff
        
        # Force de recommandation
        if scores['classification_certainty'] > 0.6:
            scores['recommendation_strength'] = 'high'
        elif scores['classification_certainty'] > 0.3:
            scores['recommendation_strength'] = 'medium'
        else:
            scores['recommendation_strength'] = 'low'
        
        return scores
    
    def _generate_expert_recommendations(self, confidence_scores, project_context):
        """Génère des recommandations expertes basées sur l'analyse complète"""
        
        recommendations = {
            'primary_strategy': '',
            'specific_actions': [],
            'mastering_adjustments': {},
            'creative_considerations': [],
            'technical_priorities': []
        }
        
        tech_confidence = confidence_scores['overall_technical_confidence']
        art_confidence = confidence_scores['overall_artistic_confidence']
        certainty = confidence_scores['classification_certainty']
        
        # Stratégie primaire
        if tech_confidence > 0.7 and certainty > 0.5:
            recommendations['primary_strategy'] = 'aggressive_technical_correction'
            recommendations['specific_actions'].append("Corriger massivement les automations corrompues")
            recommendations['technical_priorities'] = [
                "Éliminer les valeurs d'automation > +50dB",
                "Fixer les transitions de 0.00s",
                "Nettoyer les LFO corrompus"
            ]
        
        elif art_confidence > 0.6 and project_context['primary_style'] in ['ambient_experimental', 'glitch_electronic']:
            recommendations['primary_strategy'] = 'preserve_artistic_intent'
            recommendations['creative_considerations'] = [
                "Respecter l'esthétique experimentale détectée",
                "Préserver les effets intentionnels",
                "Mastering minimal pour conserver la dynamique"
            ]
        
        elif certainty < 0.3:
            recommendations['primary_strategy'] = 'collaborative_evaluation'
            recommendations['specific_actions'].append("Évaluation case-by-case avec l'artiste")
            recommendations['creative_considerations'] = [
                "Écoute attentive pour distinguer intention vs bug",
                "Test A/B avant/après correction",
                "Validation artistique requise"
            ]
        
        else:
            recommendations['primary_strategy'] = 'balanced_approach'
            recommendations['specific_actions'] = [
                "Correction sélective des problèmes techniques évidents",
                "Préservation des éléments artistiquement cohérents"
            ]
        
        # Ajustements mastering
        style = project_context['primary_style']
        if style == 'ambient_experimental':
            recommendations['mastering_adjustments'] = {
                'compression': 'minimal',
                'eq': 'correctif_uniquement',
                'limiting': 'transparent',
                'stereo_width': 'preserve'
            }
        elif style == 'glitch_electronic':
            recommendations['mastering_adjustments'] = {
                'compression': 'multiband_conservative',
                'eq': 'high_freq_control',
                'limiting': 'aggressive_safe',
                'transient_shaping': 'preserve_attacks'
            }
        else:
            recommendations['mastering_adjustments'] = {
                'compression': 'moderate',
                'eq': 'balanced_correction',
                'limiting': 'standard',
                'dynamics': 'contextual'
            }
        
        return recommendations

def run_advanced_classification(reports_folder="./stems_renoise", user_context=None):
    """Lance la classification avancée avec contexte utilisateur optionnel"""
    
    # Chargement des rapports (réutilise la logique de intelligent_synthesis)
    from intelligent_synthesis import IntelligentSynthesis
    
    basic_synthesizer = IntelligentSynthesis(reports_folder)
    reports = basic_synthesizer._load_all_reports()
    
    if not reports:
        print("❌ Aucun rapport trouvé")
        return None
    
    # Classification avancée avec contexte utilisateur
    classifier = AdvancedArtisticClassifier()
    
    # Intégration du contexte utilisateur si fourni
    if user_context:
        print(f"🎯 Utilisation du contexte: {user_context.get('genre', 'N/A')} - {user_context.get('sub_genre', 'N/A')}")
        classifier._integrate_user_context(user_context)
    
    advanced_result = classifier.advanced_classify(reports)
    
    # Sauvegarde des résultats
    output_file = Path(reports_folder) / "advanced_classification_report.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(advanced_result, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"💾 Classification avancée sauvegardée: {output_file}")
    
    # Affichage des résultats
    _display_advanced_results(advanced_result)
    
    return advanced_result

def _display_advanced_results(result):
    """Affiche les résultats de la classification avancée"""
    
    context = result['project_context']
    scores = result['confidence_scores']
    recommendations = result['expert_recommendations']
    
    print(f"\n🎨 CONTEXTE ARTISTIQUE DÉTECTÉ:")
    print(f"  Style primaire: {context['primary_style']}")
    print(f"  Philosophie arrangement: {context['arrangement_philosophy']}")
    print(f"  Style production: {context['production_style']}")
    print(f"  Complexité: {context['complexity_level']}")
    
    print(f"\n📊 SCORES DE CONFIANCE:")
    print(f"  Confiance technique: {scores['overall_technical_confidence']*100:.1f}%")
    print(f"  Confiance artistique: {scores['overall_artistic_confidence']*100:.1f}%")
    print(f"  Certitude classification: {scores['classification_certainty']*100:.1f}%")
    print(f"  Force recommandation: {scores['recommendation_strength']}")
    
    print(f"\n🎯 STRATÉGIE EXPERTE:")
    print(f"  {recommendations['primary_strategy']}")
    
    if recommendations['technical_priorities']:
        print(f"\n🔧 PRIORITÉS TECHNIQUES:")
        for priority in recommendations['technical_priorities']:
            print(f"    • {priority}")
    
    if recommendations['creative_considerations']:
        print(f"\n🎨 CONSIDÉRATIONS CRÉATIVES:")
        for consideration in recommendations['creative_considerations']:
            print(f"    • {consideration}")
    
    print(f"\n🎛️ AJUSTEMENTS MASTERING:")
    for param, value in recommendations['mastering_adjustments'].items():
        print(f"    {param}: {value}")

if __name__ == "__main__":
    print("🧠 Classification Avancée - Intelligence Artificielle")
    result = run_advanced_classification()
    
    if result:
        print("\n✅ Classification avancée terminée!")
    else:
        print("\n❌ Erreur lors de la classification")