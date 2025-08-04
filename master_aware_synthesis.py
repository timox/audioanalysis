#!/usr/bin/env python3
"""
Synthèse Intelligente avec Référence Master
Analyse les stems en utilisant le master comme référence contextuelle
"""

import os
import json
import librosa
import numpy as np
from pathlib import Path

class MasterAwareSynthesis:
    """Analyse intelligente avec master comme référence"""
    
    def __init__(self, stems_folder="./stems_renoise"):
        self.stems_folder = Path(stems_folder)
        self.master_file = None
        self.master_data = None
        self.master_sr = None
        self.stems_data = {}
        
        # Recherche automatique du master
        self._find_master_file()
    
    def _find_master_file(self):
        """Trouve automatiquement le fichier master"""
        
        master_patterns = ['master*.wav', '*master*.wav', '*final*.wav', '*mix*.wav']
        
        for pattern in master_patterns:
            master_files = list(self.stems_folder.glob(pattern))
            if master_files:
                # Prend le plus récent si plusieurs
                self.master_file = max(master_files, key=os.path.getmtime)
                print(f"🎯 Master trouvé: {self.master_file.name}")
                return
        
        print("❌ Aucun fichier master trouvé")

    def load_master(self):
        """Charge le master en mémoire"""
        
        if not self.master_file or not self.master_file.exists():
            print("❌ Fichier master introuvable")
            return False
        
        try:
            print(f"📂 Chargement du master: {self.master_file.name}")
            self.master_data, self.master_sr = librosa.load(self.master_file, sr=None)
            
            duration = len(self.master_data) / self.master_sr
            print(f"✅ Master chargé: {duration:.1f}s, {self.master_sr}Hz")
            return True
            
        except Exception as e:
            print(f"❌ Erreur chargement master: {e}")
            return False

    def load_stems(self):
        """Charge tous les stems pour comparaison"""
        
        print("📂 Chargement des stems...")
        
        stem_files = list(self.stems_folder.glob("*.wav"))
        stem_files = [f for f in stem_files if f != self.master_file]  # Exclut le master
        
        for stem_file in stem_files:
            try:
                stem_data, stem_sr = librosa.load(stem_file, sr=self.master_sr)  # Même SR que master
                
                # Ajuste la longueur au master
                if len(stem_data) > len(self.master_data):
                    stem_data = stem_data[:len(self.master_data)]
                elif len(stem_data) < len(self.master_data):
                    stem_data = np.pad(stem_data, (0, len(self.master_data) - len(stem_data)))
                
                self.stems_data[stem_file.name] = {
                    'data': stem_data,
                    'sr': stem_sr,
                    'file': stem_file
                }
                
            except Exception as e:
                print(f"❌ Erreur stem {stem_file.name}: {e}")
        
        print(f"✅ {len(self.stems_data)} stems chargés")

    def analyze_stem_contribution(self, stem_name, stem_data):
        """Analyse la contribution d'un stem au master final"""
        
        if self.master_data is None:
            return None
        
        # Corrélation avec le master
        correlation = np.corrcoef(stem_data, self.master_data)[0, 1]
        
        # Analyse spectrale comparative
        stem_stft = librosa.stft(stem_data)
        master_stft = librosa.stft(self.master_data)
        
        # Puissance spectrale relative
        stem_power = np.mean(np.abs(stem_stft) ** 2)
        master_power = np.mean(np.abs(master_stft) ** 2)
        power_ratio = stem_power / master_power if master_power > 0 else 0
        
        # Détection de présence dans le master
        # Soustraction pour voir ce qui reste
        residual = self.master_data - stem_data
        residual_power = np.mean(residual ** 2)
        original_power = np.mean(self.master_data ** 2)
        contribution_strength = 1 - (residual_power / original_power) if original_power > 0 else 0
        
        # Analyse des pics d'activité
        stem_envelope = np.abs(librosa.stft(stem_data))
        master_envelope = np.abs(librosa.stft(self.master_data))
        
        # Synchronisme des pics
        stem_peaks = librosa.onset.onset_detect(y=stem_data, sr=self.master_sr)
        master_peaks = librosa.onset.onset_detect(y=self.master_data, sr=self.master_sr)
        
        # Analyse de la pertinence du stem
        return {
            'correlation': correlation,
            'power_ratio': power_ratio,
            'contribution_strength': contribution_strength,
            'stem_peaks_count': len(stem_peaks),
            'master_peaks_count': len(master_peaks),
            'is_significant': contribution_strength > 0.05,  # Seuil de signification
            'is_audible_in_master': power_ratio > 0.01,
            'seems_intentional': correlation > 0.1
        }

    def validate_issues_against_master(self, issues_report):
        """Valide les problèmes détectés contre le master"""
        
        print("🔍 Validation des problèmes contre le master...")
        
        if not hasattr(self, 'master_data') or self.master_data is None:
            print("❌ Master non chargé")
            return issues_report
        
        validated_issues = {
            'technical_problems': [],
            'artistic_choices': [],
            'false_positives': [],
            'master_validation': {
                'total_issues_analyzed': 0,
                'confirmed_problems': 0,
                'artistic_validated': 0,
                'false_positives': 0
            }
        }
        
        # Charge le rapport d'issues existant
        if isinstance(issues_report, str):
            try:
                with open(issues_report, 'r') as f:
                    issues_data = json.load(f)
            except:
                print("❌ Impossible de charger le rapport d'issues")
                return validated_issues
        else:
            issues_data = issues_report
        
        # Analyse chaque issue contre le master
        all_issues = issues_data.get('critical_problems', []) + issues_data.get('artistic_elements', [])
        
        for issue in all_issues:
            validated_issues['master_validation']['total_issues_analyzed'] += 1
            
            # Analyse contextuelle avec master
            validation_result = self._validate_single_issue(issue)
            
            if validation_result['is_real_problem']:
                validated_issues['technical_problems'].append({
                    **issue,
                    'master_validation': validation_result
                })
                validated_issues['master_validation']['confirmed_problems'] += 1
                
            elif validation_result['is_artistic_choice']:
                validated_issues['artistic_choices'].append({
                    **issue,
                    'master_validation': validation_result
                })
                validated_issues['master_validation']['artistic_validated'] += 1
                
            else:
                validated_issues['false_positives'].append({
                    **issue,
                    'master_validation': validation_result
                })
                validated_issues['master_validation']['false_positives'] += 1
        
        return validated_issues

    def _validate_single_issue(self, issue):
        """Valide une issue spécifique contre le master"""
        
        # Extraction des informations de l'issue
        stem_name = issue.get('stem', '')
        issue_type = issue.get('type', '')
        timestamp = issue.get('timestamp', 0)
        severity = issue.get('severity', 'unknown')
        
        # Analyse temporelle de la zone problématique
        time_window = 2.0  # 2 secondes autour de l'issue
        start_sample = max(0, int((timestamp - time_window/2) * self.master_sr))
        end_sample = min(len(self.master_data), int((timestamp + time_window/2) * self.master_sr))
        
        master_segment = self.master_data[start_sample:end_sample]
        
        # Récupère le stem correspondant
        stem_data = None
        for stem_file_name, stem_info in self.stems_data.items():
            if stem_name.lower() in stem_file_name.lower():
                stem_segment = stem_info['data'][start_sample:end_sample]
                stem_data = stem_segment
                break
        
        if stem_data is None:
            return {
                'is_real_problem': False,
                'is_artistic_choice': False,
                'confidence': 0.0,
                'reason': 'Stem data not found'
            }
        
        # Analyses comparatives
        
        # 1. L'issue est-elle audible dans le master ?
        master_rms = np.sqrt(np.mean(master_segment ** 2))
        stem_rms = np.sqrt(np.mean(stem_data ** 2))
        
        audible_in_master = master_rms > stem_rms * 0.1  # Le master contient cette zone
        
        # 2. Analyse spectrale de la zone
        if len(master_segment) > 1024:
            master_spectrum = np.abs(librosa.stft(master_segment))
            stem_spectrum = np.abs(librosa.stft(stem_data))
            
            # Corrélation spectrale
            spectral_correlation = np.corrcoef(
                np.mean(master_spectrum, axis=1),
                np.mean(stem_spectrum, axis=1)
            )[0, 1] if len(np.mean(master_spectrum, axis=1)) > 1 else 0
        else:
            spectral_correlation = 0
        
        # 3. Détection d'artefacts vs effets créatifs
        creative_indicators = [
            'reverb' in issue.get('description', '').lower(),
            'delay' in issue.get('description', '').lower(),
            'effect' in issue.get('description', '').lower(),
            'automation' in issue.get('description', '').lower(),
            spectral_correlation > 0.5,  # Bonne corrélation = intentionnel
            audible_in_master  # Présent dans le master = voulu
        ]
        
        technical_indicators = [
            'clip' in issue.get('description', '').lower(),
            'distortion' in issue.get('description', '').lower(),
            'artifact' in issue.get('description', '').lower(),
            spectral_correlation < 0.2,  # Mauvaise corrélation = problème
            stem_rms > master_rms * 2  # Stem plus fort que master = bug
        ]
        
        creative_score = sum(creative_indicators) / len(creative_indicators)
        technical_score = sum(technical_indicators) / len(technical_indicators)
        
        # Décision finale
        if technical_score > 0.6:
            return {
                'is_real_problem': True,
                'is_artistic_choice': False,
                'confidence': technical_score,
                'reason': f'Technical indicators: {technical_score:.2f}',
                'master_analysis': {
                    'audible_in_master': audible_in_master,
                    'spectral_correlation': spectral_correlation,
                    'master_rms': float(master_rms),
                    'stem_rms': float(stem_rms)
                }
            }
        elif creative_score > 0.4:
            return {
                'is_real_problem': False,
                'is_artistic_choice': True,
                'confidence': creative_score,
                'reason': f'Creative indicators: {creative_score:.2f}',
                'master_analysis': {
                    'audible_in_master': audible_in_master,
                    'spectral_correlation': spectral_correlation,
                    'master_rms': float(master_rms),
                    'stem_rms': float(stem_rms)
                }
            }
        else:
            return {
                'is_real_problem': False,
                'is_artistic_choice': False,
                'confidence': max(creative_score, technical_score),
                'reason': 'Insufficient evidence',
                'master_analysis': {
                    'audible_in_master': audible_in_master,
                    'spectral_correlation': spectral_correlation,
                    'master_rms': float(master_rms),
                    'stem_rms': float(stem_rms)
                }
            }

    def generate_master_aware_report(self):
        """Génère un rapport complet avec analyse master"""
        
        print("📊 Génération du rapport master-aware...")
        
        report = {
            'meta': {
                'analysis_type': 'master_aware_synthesis',
                'master_file': str(self.master_file.name) if self.master_file else None,
                'stems_count': len(self.stems_data),
                'master_duration': len(self.master_data) / self.master_sr if self.master_data is not None else 0
            },
            'master_analysis': self._analyze_master(),
            'stems_contributions': {},
            'synthesis': {
                'significant_stems': [],
                'ghost_stems': [],
                'creative_stems': [],
                'problematic_stems': []
            }
        }
        
        # Analyse de chaque stem
        for stem_name, stem_info in self.stems_data.items():
            contribution = self.analyze_stem_contribution(stem_name, stem_info['data'])
            report['stems_contributions'][stem_name] = contribution
            
            # Classification des stems
            if contribution:
                if contribution['is_significant'] and contribution['is_audible_in_master']:
                    report['synthesis']['significant_stems'].append(stem_name)
                elif not contribution['is_audible_in_master'] and contribution['power_ratio'] > 0.001:
                    report['synthesis']['ghost_stems'].append(stem_name)
                elif contribution['seems_intentional'] and contribution['correlation'] > 0.3:
                    report['synthesis']['creative_stems'].append(stem_name)
                elif contribution['power_ratio'] > 0.1 and not contribution['seems_intentional']:
                    report['synthesis']['problematic_stems'].append(stem_name)
        
        return report

    def _analyze_master(self):
        """Analyse détaillée du master"""
        
        if self.master_data is None:
            return None
        
        # Analyse basique
        duration = len(self.master_data) / self.master_sr
        rms = np.sqrt(np.mean(self.master_data ** 2))
        peak = np.max(np.abs(self.master_data))
        
        # Analyse spectrale
        stft = librosa.stft(self.master_data)
        spectrum = np.abs(stft)
        spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=self.master_data, sr=self.master_sr))
        
        # Analyse dynamique
        onset_frames = librosa.onset.onset_detect(y=self.master_data, sr=self.master_sr)
        
        return {
            'duration': duration,
            'rms_level': float(rms),
            'peak_level': float(peak),
            'dynamic_range': float(peak - rms),
            'spectral_centroid': float(spectral_centroid),
            'onset_count': len(onset_frames),
            'estimated_genre': self._estimate_genre_from_master()
        }

    def _estimate_genre_from_master(self):
        """Estimation du genre basée sur l'analyse du master"""
        
        # Analyse tempo
        tempo, _ = librosa.beat.beat_track(y=self.master_data, sr=self.master_sr)
        
        # Analyse spectrale
        spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=self.master_data, sr=self.master_sr))
        
        # Analyse dynamique
        rms = librosa.feature.rms(y=self.master_data)[0]
        dynamic_variation = np.std(rms)
        
        # Estimation basique du genre
        if tempo < 90 and dynamic_variation < 0.05:
            return 'ambient/drone'
        elif tempo > 140 and spectral_centroid > 3000:
            return 'electronic_dance'
        elif dynamic_variation > 0.1:
            return 'experimental'
        else:
            return 'unknown'

def run_master_aware_analysis(stems_folder="./stems_renoise"):
    """Point d'entrée principal"""
    
    print("🚀 ANALYSE MASTER-AWARE")
    print("=" * 40)
    
    analyzer = MasterAwareSynthesis(stems_folder)
    
    # Chargement du master
    if not analyzer.load_master():
        print("❌ Impossible de continuer sans master")
        return None
    
    # Chargement des stems
    analyzer.load_stems()
    
    # Génération du rapport
    report = analyzer.generate_master_aware_report()
    
    # Sauvegarde
    output_file = Path(stems_folder) / "master_aware_analysis.json"
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"💾 Rapport sauvegardé: {output_file}")
    except Exception as e:
        print(f"❌ Erreur sauvegarde: {e}")
    
    # Affichage du résumé
    print("\n📊 RÉSUMÉ MASTER-AWARE:")
    print(f"Master: {report['meta']['master_file']}")
    print(f"Durée: {report['meta']['master_duration']:.1f}s")
    print(f"Stems significatifs: {len(report['synthesis']['significant_stems'])}")
    print(f"Ghost stems: {len(report['synthesis']['ghost_stems'])}")
    print(f"Stems créatifs: {len(report['synthesis']['creative_stems'])}")
    print(f"Stems problématiques: {len(report['synthesis']['problematic_stems'])}")
    
    if report['master_analysis']:
        print(f"Genre estimé: {report['master_analysis']['estimated_genre']}")
    
    return report

if __name__ == "__main__":
    report = run_master_aware_analysis()