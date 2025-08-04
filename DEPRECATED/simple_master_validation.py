#!/usr/bin/env python3
"""
Validation Intelligente avec Master - Version Simple
Valide les issues existantes contre la présence du master
"""

import json
import os
from pathlib import Path

class SimpleMasterValidation:
    """Validation simple basée sur l'existence et les métadonnées du master"""
    
    def __init__(self, stems_folder="./stems_renoise"):
        self.stems_folder = Path(stems_folder)
        self.master_file = None
        self.master_stats = None
        
        # Recherche du master
        self._find_master_file()
    
    def _find_master_file(self):
        """Trouve le fichier master"""
        
        master_patterns = ['master*.wav', '*master*.wav']
        
        for pattern in master_patterns:
            master_files = list(self.stems_folder.glob(pattern))
            if master_files:
                self.master_file = master_files[0]
                print(f"🎯 Master trouvé: {self.master_file.name}")
                self._get_master_stats()
                return
        
        print("❌ Aucun fichier master trouvé")
    
    def _get_master_stats(self):
        """Récupère les stats basiques du master"""
        
        if not self.master_file or not self.master_file.exists():
            return
        
        stat = self.master_file.stat()
        self.master_stats = {
            'size_mb': stat.st_size / (1024 * 1024),
            'exists': True,
            'name': self.master_file.name
        }
        
        print(f"📊 Master: {self.master_stats['size_mb']:.1f} MB")

    def load_existing_analysis(self):
        """Charge les analyses existantes"""
        
        reports = {}
        
        # Rapport d'analyse avancée
        advanced_report = self.stems_folder / "advanced_classification_report.json"
        if advanced_report.exists():
            try:
                with open(advanced_report, 'r') as f:
                    reports['advanced'] = json.load(f)
                print("✅ Rapport avancé chargé")
            except Exception as e:
                print(f"❌ Erreur chargement rapport avancé: {e}")
        
        # Rapport de synthèse intelligente
        synthesis_report = self.stems_folder / "final_intelligent_synthesis.json"
        if synthesis_report.exists():
            try:
                with open(synthesis_report, 'r') as f:
                    reports['synthesis'] = json.load(f)
                print("✅ Rapport de synthèse chargé")
            except Exception as e:
                print(f"❌ Erreur chargement synthèse: {e}")
        
        return reports

    def validate_with_master_context(self, reports):
        """Valide les problèmes en tenant compte de l'existence du master"""
        
        if not self.master_file:
            print("⚠️ Validation limitée sans master")
            return self._create_fallback_validation(reports)
        
        print("🔍 Validation avec contexte master...")
        
        validation = {
            'meta': {
                'validation_type': 'master_context_aware',
                'master_file': self.master_stats['name'] if self.master_stats else None,
                'master_exists': bool(self.master_file),
                'total_issues_analyzed': 0
            },
            'validated_issues': {
                'definitely_technical': [],
                'probably_artistic': [],
                'requires_listening': [],
                'false_positives': []
            },
            'recommendations': {
                'immediate_fixes': [],
                'listen_and_decide': [],
                'preserve_as_creative': []
            }
        }
        
        # Analyse des rapports existants
        all_issues = self._extract_all_issues(reports)
        validation['meta']['total_issues_analyzed'] = len(all_issues)
        
        for issue in all_issues:
            validated_issue = self._validate_issue_with_context(issue)
            
            category = validated_issue['validation_category']
            validation['validated_issues'][category].append(validated_issue)
            
            # Recommandations
            if category == 'definitely_technical':
                validation['recommendations']['immediate_fixes'].append(
                    f"Corriger: {issue.get('description', 'Issue technique')} dans {issue.get('stem', 'N/A')}"
                )
            elif category == 'probably_artistic':
                validation['recommendations']['preserve_as_creative'].append(
                    f"Préserver: {issue.get('description', 'Choix artistique')} dans {issue.get('stem', 'N/A')}"
                )
            else:
                validation['recommendations']['listen_and_decide'].append(
                    f"Écouter: {issue.get('description', 'À vérifier')} dans {issue.get('stem', 'N/A')}"
                )
        
        return validation

    def _extract_all_issues(self, reports):
        """Extrait toutes les issues des rapports"""
        
        all_issues = []
        
        # Issues du rapport avancé
        if 'advanced' in reports:
            for stem_name, stem_data in reports['advanced'].items():
                if isinstance(stem_data, dict) and 'problems' in stem_data:
                    for problem in stem_data['problems']:
                        all_issues.append({
                            'stem': stem_name,
                            'source': 'advanced_analysis',
                            **problem
                        })
        
        # Issues du rapport de synthèse
        if 'synthesis' in reports:
            synthesis = reports['synthesis']
            
            if 'problem_analysis' in synthesis:
                prob_analysis = synthesis['problem_analysis']
                
                # Problèmes critiques
                for problem in prob_analysis.get('critical_problems', []):
                    all_issues.append({
                        'source': 'synthesis_critical',
                        'severity': 'critical',
                        **problem
                    })
                
                # Éléments artistiques
                for element in prob_analysis.get('artistic_elements', []):
                    all_issues.append({
                        'source': 'synthesis_artistic',
                        'severity': 'artistic',
                        **element
                    })
        
        print(f"📋 {len(all_issues)} issues extraites pour validation")
        return all_issues

    def _validate_issue_with_context(self, issue):
        """Valide une issue avec le contexte master"""
        
        # Indicateurs techniques forts (probablement à corriger)
        technical_keywords = [
            'clip', 'clipping', 'distortion', 'artifact', 'corruption',
            'error', 'bug', 'glitch', 'dropout', 'noise burst'
        ]
        
        # Indicateurs artistiques (probablement intentionnels)
        artistic_keywords = [
            'reverb', 'delay', 'echo', 'effect', 'automation', 'fade',
            'pan', 'filter', 'creative', 'artistic', 'intentional'
        ]
        
        # Indicateurs ambigus (nécessitent écoute)
        ambiguous_keywords = [
            'transition', 'change', 'variation', 'unusual', 'unexpected'
        ]
        
        description = issue.get('description', '').lower()
        severity = issue.get('severity', 'unknown')
        source = issue.get('source', 'unknown')
        
        # Analyse textuelle
        technical_score = sum(1 for keyword in technical_keywords if keyword in description)
        artistic_score = sum(1 for keyword in artistic_keywords if keyword in description)
        ambiguous_score = sum(1 for keyword in ambiguous_keywords if keyword in description)
        
        # Logique de validation avec master
        validation_context = {
            'master_exists': bool(self.master_file),
            'issue_severity': severity,
            'source_analysis': source,
            'technical_indicators': technical_score,
            'artistic_indicators': artistic_score,
            'ambiguous_indicators': ambiguous_score
        }
        
        # Décision de validation
        if self.master_file:
            # Si le master existe, on assume que l'artiste a validé le résultat final
            if technical_score >= 2:
                category = 'definitely_technical'
                confidence = 0.8
                reason = f"Indicateurs techniques forts ({technical_score}) - probable bug"
            elif artistic_score >= 1:
                category = 'probably_artistic'
                confidence = 0.7
                reason = f"Indicateurs artistiques ({artistic_score}) + master existe - probable choix créatif"
            elif severity == 'critical':
                category = 'requires_listening'
                confidence = 0.5
                reason = "Sévérité critique mais contexte ambigu - écoute requise"
            else:
                category = 'probably_artistic'
                confidence = 0.6
                reason = "Master existe - probablement validé par l'artiste"
        else:
            # Sans master, on est plus conservateur
            if technical_score >= 1:
                category = 'definitely_technical'
                confidence = 0.9
                reason = "Indicateurs techniques sans validation master"
            else:
                category = 'requires_listening'
                confidence = 0.3
                reason = "Pas de master pour validation - écoute nécessaire"
        
        return {
            **issue,
            'validation_category': category,
            'validation_confidence': confidence,
            'validation_reason': reason,
            'validation_context': validation_context
        }

    def _create_fallback_validation(self, reports):
        """Validation de base sans master"""
        
        return {
            'meta': {
                'validation_type': 'no_master_fallback',
                'master_exists': False,
                'warning': 'Validation limitée sans master'
            },
            'recommendation': 'Écoute manuelle recommandée pour tous les problèmes détectés'
        }

    def generate_validation_report(self):
        """Génère le rapport de validation complet"""
        
        print("📊 Génération du rapport de validation...")
        
        # Charge les analyses existantes
        reports = self.load_existing_analysis()
        
        if not reports:
            print("❌ Aucun rapport d'analyse trouvé")
            return None
        
        # Valide avec le contexte master
        validation = self.validate_with_master_context(reports)
        
        # Statistiques
        stats = {
            'total_issues': validation['meta']['total_issues_analyzed'],
            'technical_fixes': len(validation['validated_issues']['definitely_technical']),
            'artistic_preserve': len(validation['validated_issues']['probably_artistic']),
            'manual_review': len(validation['validated_issues']['requires_listening']),
            'false_positives': len(validation['validated_issues']['false_positives'])
        }
        
        validation['statistics'] = stats
        
        return validation

    def save_validation_report(self, validation):
        """Sauvegarde le rapport de validation"""
        
        if not validation:
            return False
        
        output_file = self.stems_folder / "master_validation_report.json"
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(validation, f, indent=2, ensure_ascii=False)
            print(f"💾 Rapport de validation sauvegardé: {output_file}")
            return True
        except Exception as e:
            print(f"❌ Erreur sauvegarde: {e}")
            return False

    def display_validation_summary(self, validation):
        """Affiche un résumé de la validation"""
        
        if not validation:
            return
        
        print("\n🎯 RÉSUMÉ DE VALIDATION MASTER-AWARE")
        print("=" * 50)
        
        meta = validation['meta']
        stats = validation.get('statistics', {})
        
        print(f"Master: {'✅ Présent' if meta['master_exists'] else '❌ Absent'}")
        if meta['master_exists']:
            print(f"Fichier: {meta['master_file']}")
        
        print(f"\n📊 STATISTIQUES:")
        print(f"Issues analysées: {stats.get('total_issues', 0)}")
        print(f"🔧 À corriger immédiatement: {stats.get('technical_fixes', 0)}")
        print(f"🎨 À préserver (artistique): {stats.get('artistic_preserve', 0)}")
        print(f"👂 Nécessite écoute manuelle: {stats.get('manual_review', 0)}")
        
        if 'recommendations' in validation:
            recs = validation['recommendations']
            
            if recs['immediate_fixes']:
                print(f"\n🔧 CORRECTIONS IMMÉDIATES:")
                for fix in recs['immediate_fixes'][:5]:  # Top 5
                    print(f"  • {fix}")
                if len(recs['immediate_fixes']) > 5:
                    print(f"  ... et {len(recs['immediate_fixes']) - 5} autres")
            
            if recs['preserve_as_creative']:
                print(f"\n🎨 À PRÉSERVER (CRÉATIF):")
                for preserve in recs['preserve_as_creative'][:3]:  # Top 3
                    print(f"  • {preserve}")
                if len(recs['preserve_as_creative']) > 3:
                    print(f"  ... et {len(recs['preserve_as_creative']) - 3} autres")

def run_master_validation(stems_folder="./stems_renoise"):
    """Point d'entrée principal"""
    
    print("🚀 VALIDATION MASTER-AWARE")
    print("=" * 40)
    
    validator = SimpleMasterValidation(stems_folder)
    
    # Génère le rapport de validation
    validation = validator.generate_validation_report()
    
    if validation:
        # Sauvegarde
        validator.save_validation_report(validation)
        
        # Affichage
        validator.display_validation_summary(validation)
        
        return validation
    else:
        print("❌ Impossible de générer le rapport de validation")
        return None

if __name__ == "__main__":
    validation = run_master_validation()