#!/usr/bin/env python3
"""
Synthèse Intelligente - Distingue les problèmes techniques des choix artistiques
Analyse contextuelle pour éviter les faux positifs et respecter l'intention créative
"""

import json
import numpy as np
from pathlib import Path
from collections import defaultdict, Counter
import re

class IntelligentSynthesis:
    """Analyseur de synthèse avec intelligence contextuelle"""
    
    def __init__(self, reports_folder):
        self.reports_folder = Path(reports_folder)
        self.synthesis_data = {
            'technical_issues': [],
            'artistic_choices': [], 
            'uncertain_cases': [],
            'project_patterns': {},
            'severity_assessment': {},
            'recommendations': {}
        }
        
    def analyze_reports(self):
        """Analyse intelligente de tous les rapports générés"""
        
        print("🧠 SYNTHÈSE INTELLIGENTE - ANALYSE CONTEXTUELLE")
        print("=" * 55)
        
        # Chargement des rapports
        reports = self._load_all_reports()
        
        if not reports:
            print("❌ Aucun rapport trouvé pour la synthèse")
            return None
        
        # 1. Analyse des patterns globaux du projet
        project_patterns = self._analyze_project_patterns(reports)
        
        # 2. Classification intelligence technique vs artistique
        classification = self._classify_issues(reports, project_patterns)
        
        # 3. Évaluation de la cohérence artistique
        artistic_coherence = self._assess_artistic_coherence(reports)
        
        # 4. Priorisation des problèmes réels
        priority_matrix = self._create_priority_matrix(classification, artistic_coherence)
        
        # 5. Génération de la synthèse finale
        final_synthesis = self._generate_intelligent_synthesis(
            project_patterns, classification, artistic_coherence, priority_matrix
        )
        
        # Sauvegarde et affichage
        self._save_synthesis_report(final_synthesis)
        self._display_synthesis(final_synthesis)
        
        return final_synthesis
    
    def _load_all_reports(self):
        """Charge tous les rapports d'analyse disponibles"""
        
        reports = {}
        
        # Rapport temporel
        temporal_file = self.reports_folder / "enhanced_mastering_report.txt"
        if temporal_file.exists():
            reports['temporal'] = self._parse_temporal_report(temporal_file)
        
        # Rapport d'automations
        automation_file = self.reports_folder / "automation_detective_report.txt"
        if automation_file.exists():
            reports['automations'] = self._parse_automation_report(automation_file)
        
        # Rapport standard
        standard_file = self.reports_folder / "mastering_analysis_report.txt"
        if standard_file.exists():
            reports['standard'] = self._parse_standard_report(standard_file)
        
        print(f"📄 Rapports chargés: {list(reports.keys())}")
        return reports
    
    def _parse_temporal_report(self, file_path):
        """Parse le rapport temporel"""
        
        tracks_data = {}
        current_track = None
        
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                
                # Détection d'une nouvelle piste
                if line.startswith("PISTE:"):
                    current_track = line.replace("PISTE: ", "")
                    tracks_data[current_track] = {
                        'activity_info': {},
                        'issues': []
                    }
                
                # Activité de la piste
                elif current_track and "Activité:" in line:
                    # Parse "Activité: 13.3% (46.2s sur 347.1s)"
                    match = re.search(r'Activité: ([\d.]+)% \(([\d.]+)s sur ([\d.]+)s\)', line)
                    if match:
                        tracks_data[current_track]['activity_info'] = {
                            'percentage': float(match.group(1)),
                            'active_duration': float(match.group(2)),
                            'total_duration': float(match.group(3))
                        }
                
                # Problèmes détectés
                elif current_track and line.startswith("["):
                    # Parse "[medium] Piste très faible: RMS médian -43.1dB"
                    severity_match = re.search(r'\[(high|medium|low)\] (.+)', line)
                    if severity_match:
                        tracks_data[current_track]['issues'].append({
                            'severity': severity_match.group(1),
                            'description': severity_match.group(2)
                        })
        
        return tracks_data
    
    def _parse_automation_report(self, file_path):
        """Parse le rapport d'automations"""
        
        tracks_data = {}
        current_track = None
        
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                
                if line.startswith("PISTE:"):
                    current_track = line.replace("PISTE: ", "")
                    tracks_data[current_track] = {
                        'automations': []
                    }
                
                elif current_track and line.startswith("["):
                    # Parse "[high] 0.0s: Automation volume rapide: +79.8dB en 0.66s"
                    automation_match = re.search(r'\[(high|medium|low)\] ([\d.]+)s: (.+)', line)
                    if automation_match:
                        tracks_data[current_track]['automations'].append({
                            'severity': automation_match.group(1),
                            'time': float(automation_match.group(2)),
                            'description': automation_match.group(3)
                        })
        
        return tracks_data
    
    def _parse_standard_report(self, file_path):
        """Parse le rapport standard"""
        
        tracks_data = {}
        current_track = None
        
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                
                if line.startswith("PISTE:"):
                    current_track = line.replace("PISTE: ", "")
                    tracks_data[current_track] = {
                        'mastering_issues': []
                    }
                
                elif current_track and line.startswith("["):
                    severity_match = re.search(r'\[(high|medium|low)\] (.+)', line)
                    if severity_match:
                        tracks_data[current_track]['mastering_issues'].append({
                            'severity': severity_match.group(1),
                            'description': severity_match.group(2)
                        })
        
        return tracks_data
    
    def _analyze_project_patterns(self, reports):
        """Analyse les patterns globaux du projet pour détecter l'intention artistique"""
        
        patterns = {
            'track_count': 0,
            'activity_distribution': [],
            'common_issues': Counter(),
            'automation_patterns': [],
            'temporal_structure': {},
            'dynamic_philosophy': None
        }
        
        if 'temporal' in reports:
            temporal_data = reports['temporal']
            patterns['track_count'] = len(temporal_data)
            
            # Distribution d'activité
            for track, data in temporal_data.items():
                if 'activity_info' in data and 'percentage' in data['activity_info']:
                    patterns['activity_distribution'].append(data['activity_info']['percentage'])
                
                # Comptage des types de problèmes
                for issue in data.get('issues', []):
                    patterns['common_issues'][issue['description']] += 1
        
        if 'automations' in reports:
            automation_data = reports['automations']
            
            # Patterns d'automations
            extreme_automations = 0
            total_automations = 0
            
            for track, data in automation_data.items():
                for automation in data.get('automations', []):
                    total_automations += 1
                    
                    # Détection d'automations extrêmes (possiblement bugs)
                    if any(extreme in automation['description'] for extreme in ['+7', '+8', '+9', '+1']):
                        if any(val in automation['description'] for val in ['dB', 'Hz']):
                            extreme_automations += 1
            
            patterns['automation_patterns'] = {
                'total': total_automations,
                'extreme_ratio': extreme_automations / max(total_automations, 1)
            }
        
        # Détermination de la "philosophie dynamique"
        if patterns['activity_distribution']:
            activity_std = np.std(patterns['activity_distribution'])
            activity_mean = np.mean(patterns['activity_distribution'])
            
            if activity_std > 25:
                patterns['dynamic_philosophy'] = 'sparse_arrangement'  # Arrangement épars
            elif activity_mean < 20:
                patterns['dynamic_philosophy'] = 'ambient_minimal'    # Ambient/minimal
            elif activity_std < 10:
                patterns['dynamic_philosophy'] = 'dense_layered'      # Dense et layeré
            else:
                patterns['dynamic_philosophy'] = 'balanced_mix'       # Mix équilibré
        
        return patterns
    
    def _classify_issues(self, reports, project_patterns):
        """Classifie les problèmes entre techniques et artistiques"""
        
        classification = {
            'definite_technical': [],     # Problèmes purement techniques
            'likely_technical': [],       # Probablement techniques
            'ambiguous': [],              # Incertain
            'likely_artistic': [],        # Probablement artistiques
            'definite_artistic': []       # Choix artistiques clairs
        }
        
        # Critères de classification
        technical_keywords = [
            'corruption', 'bug', 'erreur', '+1', 'dB en 0.', 
            'impossible', '> 50dB', '< -80dB'
        ]
        
        artistic_keywords = [
            'faible activité', 'sparse', 'minimal', 'ambient',
            'segments courts', 'fade'
        ]
        
        # Classification des automations
        if 'automations' in reports:
            for track, data in reports['automations'].items():
                for automation in data.get('automations', []):
                    desc = automation['description'].lower()
                    
                    # Automations clairement bugguées
                    if any(keyword in desc for keyword in ['+70db', '+80db', '+90db', '+100db']):
                        classification['definite_technical'].append({
                            'track': track,
                            'issue': automation,
                            'reason': 'Valeur d\'automation impossible physiquement'
                        })
                    
                    # Automations rapides mais possiblement intentionnelles
                    elif 'rapide' in desc and automation['severity'] == 'high':
                        if 'en 0.0' in desc or 'en 0.1' in desc:
                            classification['likely_technical'].append({
                                'track': track,
                                'issue': automation,
                                'reason': 'Transition trop rapide pour être intentionnelle'
                            })
                        else:
                            classification['ambiguous'].append({
                                'track': track,
                                'issue': automation,
                                'reason': 'Automation rapide - possible choix artistique ou bug'
                            })
        
        # Classification des problèmes temporels
        if 'temporal' in reports:
            for track, data in reports['temporal'].items():
                for issue in data.get('issues', []):
                    desc = issue['description'].lower()
                    
                    # Pistes fantômes - contexte important
                    if 'fantôme' in desc or 'activité' in desc:
                        activity_pct = data.get('activity_info', {}).get('percentage', 50)
                        
                        if activity_pct < 1:  # Moins de 1% = probablement oubli
                            classification['likely_technical'].append({
                                'track': track,
                                'issue': issue,
                                'reason': 'Activité trop faible - piste probablement oubliée'
                            })
                        elif activity_pct < 10 and project_patterns['dynamic_philosophy'] == 'dense_layered':
                            classification['ambiguous'].append({
                                'track': track,
                                'issue': issue,
                                'reason': 'Faible activité dans un arrangement dense'
                            })
                        elif project_patterns['dynamic_philosophy'] == 'ambient_minimal':
                            classification['likely_artistic'].append({
                                'track': track,
                                'issue': issue,
                                'reason': 'Cohérent avec un style ambient/minimal'
                            })
        
        return classification
    
    def _assess_artistic_coherence(self, reports):
        """Évalue la cohérence artistique globale du projet"""
        
        coherence = {
            'style_indicators': [],
            'consistency_score': 0,
            'anomaly_patterns': [],
            'genre_guess': 'unknown'
        }
        
        if 'temporal' in reports:
            temporal_data = reports['temporal']
            
            # Analyse de la distribution d'activité
            activities = []
            very_sparse_tracks = 0
            
            for track, data in temporal_data.items():
                activity_info = data.get('activity_info', {})
                if activity_info:
                    activity_pct = activity_info['percentage']
                    activities.append(activity_pct)
                    
                    if activity_pct < 5:
                        very_sparse_tracks += 1
            
            if activities:
                activity_std = np.std(activities)
                sparse_ratio = very_sparse_tracks / len(activities)
                
                # Détection de style musical
                if sparse_ratio > 0.3 and activity_std > 20:
                    coherence['genre_guess'] = 'ambient/experimental'
                    coherence['style_indicators'].append('Nombreuses pistes éparses suggèrent un style ambient')
                
                elif activity_std < 10:
                    coherence['genre_guess'] = 'dense/electronic'
                    coherence['style_indicators'].append('Activité homogène suggère un style électronique dense')
                
                # Score de cohérence (0-100)
                coherence['consistency_score'] = max(0, 100 - (activity_std * 2))
        
        return coherence
    
    def _create_priority_matrix(self, classification, artistic_coherence):
        """Crée une matrice de priorité pour les corrections"""
        
        priority_matrix = {
            'urgent': [],          # À corriger immédiatement
            'important': [],       # À corriger avant mastering
            'minor': [],           # Peut attendre
            'ignore': []           # Ne pas toucher (artistique)
        }
        
        # Priorité URGENT - problèmes techniques certains
        priority_matrix['urgent'].extend(classification['definite_technical'])
        
        # Priorité IMPORTANT - probablement techniques
        priority_matrix['important'].extend(classification['likely_technical'])
        
        # Priorité MINOR - cas ambigus, dépend du contexte
        for item in classification['ambiguous']:
            if artistic_coherence['genre_guess'] == 'ambient/experimental':
                priority_matrix['ignore'].append({
                    **item,
                    'reason': f"{item['reason']} - Cohérent avec style {artistic_coherence['genre_guess']}"
                })
            else:
                priority_matrix['minor'].append(item)
        
        # IGNORE - choix artistiques
        priority_matrix['ignore'].extend(classification['likely_artistic'])
        priority_matrix['ignore'].extend(classification['definite_artistic'])
        
        return priority_matrix
    
    def _generate_intelligent_synthesis(self, project_patterns, classification, artistic_coherence, priority_matrix):
        """Génère la synthèse finale intelligente"""
        
        synthesis = {
            'executive_summary': {},
            'project_analysis': project_patterns,
            'artistic_assessment': artistic_coherence,
            'technical_issues': priority_matrix,
            'recommendations': {},
            'mastering_strategy': {}
        }
        
        # Résumé exécutif
        total_issues = sum(len(priority_matrix[key]) for key in ['urgent', 'important', 'minor'])
        technical_ratio = (len(priority_matrix['urgent']) + len(priority_matrix['important'])) / max(total_issues, 1)
        
        synthesis['executive_summary'] = {
            'total_tracks': project_patterns['track_count'],
            'detected_style': artistic_coherence['genre_guess'],
            'coherence_score': artistic_coherence['consistency_score'],
            'technical_issues_count': len(priority_matrix['urgent']) + len(priority_matrix['important']),
            'artistic_choices_count': len(priority_matrix['ignore']),
            'technical_confidence': technical_ratio * 100
        }
        
        # Recommandations stratégiques
        if len(priority_matrix['urgent']) > 5:
            strategy = 'correction_massive'
            message = "Corrections techniques majeures requises avant mastering"
        elif len(priority_matrix['important']) > 10:
            strategy = 'correction_selective'
            message = "Corrections sélectives recommandées"
        elif artistic_coherence['consistency_score'] > 70:
            strategy = 'preserve_artistic'
            message = "Projet cohérent - préserver les choix artistiques"
        else:
            strategy = 'mixed_approach'
            message = "Approche mixte : corrections techniques + respect artistique"
        
        synthesis['recommendations'] = {
            'strategy': strategy,
            'message': message,
            'priority_actions': self._generate_priority_actions(priority_matrix),
            'mastering_approach': self._suggest_mastering_approach(project_patterns, artistic_coherence)
        }
        
        return synthesis
    
    def _generate_priority_actions(self, priority_matrix):
        """Génère la liste d'actions prioritaires"""
        
        actions = []
        
        # Actions urgentes
        if priority_matrix['urgent']:
            actions.append({
                'priority': 'URGENT',
                'action': f"Corriger {len(priority_matrix['urgent'])} problèmes techniques critiques",
                'details': [item['reason'] for item in priority_matrix['urgent'][:3]]
            })
        
        # Actions importantes
        if priority_matrix['important']:
            actions.append({
                'priority': 'IMPORTANT', 
                'action': f"Examiner {len(priority_matrix['important'])} problèmes techniques probables",
                'details': [item['reason'] for item in priority_matrix['important'][:3]]
            })
        
        # Actions mineures
        if priority_matrix['minor']:
            actions.append({
                'priority': 'MINEUR',
                'action': f"Évaluer {len(priority_matrix['minor'])} cas ambigus selon l'intention artistique",
                'details': [item['reason'] for item in priority_matrix['minor'][:2]]
            })
        
        return actions
    
    def _suggest_mastering_approach(self, project_patterns, artistic_coherence):
        """Suggère une approche de mastering adaptée"""
        
        genre = artistic_coherence['genre_guess']
        automation_ratio = project_patterns.get('automation_patterns', {}).get('extreme_ratio', 0)
        
        if genre == 'ambient/experimental':
            return {
                'approach': 'minimal_mastering',
                'description': "Mastering minimal pour préserver la dynamique et l'espace",
                'settings': "Compression douce, limiting léger, préservation des transitoires"
            }
        elif automation_ratio > 0.3:
            return {
                'approach': 'technical_correction',
                'description': "Correction technique avant mastering standard",
                'settings': "Nettoyage automations → Mastering équilibré"
            }
        else:
            return {
                'approach': 'balanced_mastering', 
                'description': "Mastering équilibré respectant l'intention artistique",
                'settings': "Compression modérée, EQ correctif, limiting standard"
            }
    
    def _save_synthesis_report(self, synthesis):
        """Sauvegarde le rapport de synthèse"""
        
        report_file = self.reports_folder / "intelligent_synthesis_report.txt"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("SYNTHÈSE INTELLIGENTE - ANALYSE CONTEXTUELLE\n")
            f.write("=" * 50 + "\n\n")
            
            # Résumé exécutif
            exec_sum = synthesis['executive_summary']
            f.write("📊 RÉSUMÉ EXÉCUTIF\n")
            f.write("-" * 20 + "\n")
            f.write(f"Pistes analysées: {exec_sum['total_tracks']}\n")
            f.write(f"Style détecté: {exec_sum['detected_style']}\n")
            f.write(f"Cohérence artistique: {exec_sum['coherence_score']:.0f}%\n")
            f.write(f"Problèmes techniques: {exec_sum['technical_issues_count']}\n")
            f.write(f"Choix artistiques respectés: {exec_sum['artistic_choices_count']}\n")
            f.write(f"Confiance technique: {exec_sum['technical_confidence']:.0f}%\n\n")
            
            # Recommandations
            reco = synthesis['recommendations']
            f.write("🎯 RECOMMANDATIONS STRATÉGIQUES\n")
            f.write("-" * 30 + "\n")
            f.write(f"Stratégie: {reco['strategy']}\n")
            f.write(f"Message: {reco['message']}\n\n")
            
            # Actions prioritaires
            f.write("📋 ACTIONS PRIORITAIRES\n")
            f.write("-" * 22 + "\n")
            for action in reco['priority_actions']:
                f.write(f"[{action['priority']}] {action['action']}\n")
                for detail in action['details']:
                    f.write(f"  • {detail}\n")
                f.write("\n")
            
            # Approche mastering
            mastering = reco['mastering_approach']
            f.write("🎛️ APPROCHE MASTERING RECOMMANDÉE\n")
            f.write("-" * 35 + "\n")
            f.write(f"Type: {mastering['approach']}\n")
            f.write(f"Description: {mastering['description']}\n")
            f.write(f"Réglages: {mastering['settings']}\n")
        
        print(f"💾 Synthèse sauvegardée: {report_file}")
    
    def _display_synthesis(self, synthesis):
        """Affiche la synthèse à l'écran"""
        
        exec_sum = synthesis['executive_summary']
        
        print(f"\n📊 SYNTHÈSE INTELLIGENTE FINALE")
        print("=" * 35)
        
        print(f"\n🎨 ANALYSE ARTISTIQUE:")
        print(f"  Style détecté: {exec_sum['detected_style']}")
        print(f"  Cohérence: {exec_sum['coherence_score']:.0f}%")
        print(f"  Confiance technique: {exec_sum['technical_confidence']:.0f}%")
        
        print(f"\n⚖️ BILAN PROBLÈMES:")
        print(f"  🔧 Techniques à corriger: {exec_sum['technical_issues_count']}")
        print(f"  🎨 Choix artistiques respectés: {exec_sum['artistic_choices_count']}")
        
        # Recommandations
        reco = synthesis['recommendations']
        print(f"\n🎯 STRATÉGIE RECOMMANDÉE:")
        print(f"  {reco['message']}")
        
        print(f"\n📋 ACTIONS PRIORITAIRES:")
        for action in reco['priority_actions']:
            print(f"  [{action['priority']}] {action['action']}")
        
        mastering = reco['mastering_approach']
        print(f"\n🎛️ MASTERING:")
        print(f"  {mastering['description']}")

def run_intelligent_synthesis(reports_folder="./stems_renoise"):
    """Lance la synthèse intelligente"""
    
    synthesizer = IntelligentSynthesis(reports_folder)
    result = synthesizer.analyze_reports()
    
    return result

if __name__ == "__main__":
    print("🧠 Lancement de la synthèse intelligente...")
    synthesis = run_intelligent_synthesis()
    
    if synthesis:
        print("\n✅ Synthèse intelligente terminée!")
    else:
        print("\n❌ Erreur lors de la synthèse")