#!/usr/bin/env python3
"""
Analyseur de Comparaison Avancé
Indicateurs détaillés pour comparer stems/master/références avec analyse multi-bandes
"""

import json
from pathlib import Path
from error_logger import log_error, log_warning, log_info, log_analysis_start, log_analysis_end

# Imports optionnels avec gestion d'erreur
try:
    import librosa
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False
    print("⚠️ librosa non disponible - fonctionnalités limitées")

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    print("⚠️ numpy non disponible - utilisation de math standard")

try:
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

try:
    from scipy import signal
    from scipy.stats import pearsonr
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False

class AdvancedComparisonAnalyzer:
    """Analyseur avancé avec indicateurs de comparaison multi-bandes"""
    
    def __init__(self, sample_rate=44100):
        self.sr = sample_rate
        
        # Vérification des dépendances critiques
        if not NUMPY_AVAILABLE:
            raise ImportError("numpy est requis pour les calculs d'analyse")
        
        self.has_advanced_features = LIBROSA_AVAILABLE and SCIPY_AVAILABLE
        
        # Définition des bandes de fréquences
        self.frequency_bands = {
            # Bandes traditionnelles 3-way
            'bass': {'range': (20, 250), 'name': 'Graves', 'color': '#FF6B6B'},
            'mid': {'range': (250, 4000), 'name': 'Mediums', 'color': '#4ECDC4'},
            'treble': {'range': (4000, 20000), 'name': 'Aigus', 'color': '#45B7D1'},
            
            # Bandes étendues 7-way pour analyse fine
            'sub_bass': {'range': (20, 60), 'name': 'Sub-Bass', 'color': '#8B0000'},
            'bass_fundamental': {'range': (60, 250), 'name': 'Bass Fondamental', 'color': '#FF4500'},
            'low_mid': {'range': (250, 500), 'name': 'Bas-Mediums', 'color': '#FFD700'},
            'mid_presence': {'range': (500, 2000), 'name': 'Mediums Présence', 'color': '#32CD32'},
            'high_mid': {'range': (2000, 4000), 'name': 'Hauts-Mediums', 'color': '#00CED1'},
            'presence': {'range': (4000, 8000), 'name': 'Présence', 'color': '#4169E1'},
            'brilliance': {'range': (8000, 20000), 'name': 'Brillance', 'color': '#9370DB'},
            
            # Bandes spécialisées par genre
            'kick_fundamental': {'range': (40, 100), 'name': 'Kick Fondamental', 'color': '#800000'},
            'snare_body': {'range': (150, 300), 'name': 'Corps Snare', 'color': '#B22222'},
            'snare_crack': {'range': (2000, 5000), 'name': 'Claque Snare', 'color': '#DC143C'},
            'vocal_intelligibility': {'range': (1000, 3000), 'name': 'Intelligibilité Vocale', 'color': '#FF1493'},
            'cymbal_shimmer': {'range': (8000, 16000), 'name': 'Brillance Cymbales', 'color': '#FFB6C1'},
            'air_band': {'range': (12000, 20000), 'name': 'Bande Air', 'color': '#F0F8FF'}
        }
        
        # Seuils de comparaison
        self.comparison_thresholds = {
            'energy_difference_significant': 3.0,  # dB
            'correlation_strong': 0.7,
            'correlation_moderate': 0.4,
            'correlation_weak': 0.2,
            'phase_coherence_good': 0.8,
            'spectral_similarity_high': 0.85,
            'dynamic_range_similar': 2.0  # dB
        }
    
    def analyze_frequency_bands(self, audio_data, band_set='traditional'):
        """Analyse par bandes de fréquences avec métriques détaillées"""
        
        if band_set == 'traditional':
            bands_to_analyze = ['bass', 'mid', 'treble']
        elif band_set == 'extended':
            bands_to_analyze = ['sub_bass', 'bass_fundamental', 'low_mid', 'mid_presence', 
                              'high_mid', 'presence', 'brilliance']
        elif band_set == 'genre_specific':
            bands_to_analyze = ['kick_fundamental', 'snare_body', 'vocal_intelligibility', 
                              'snare_crack', 'cymbal_shimmer', 'air_band']
        else:
            bands_to_analyze = list(self.frequency_bands.keys())
        
        # Calcul de la STFT
        stft = librosa.stft(audio_data, n_fft=2048, hop_length=512)
        magnitude = np.abs(stft)
        freqs = librosa.fft_frequencies(sr=self.sr, n_fft=2048)
        
        band_analysis = {}
        
        for band_name in bands_to_analyze:
            band_info = self.frequency_bands[band_name]
            freq_min, freq_max = band_info['range']
            
            # Masque de fréquences pour cette bande
            freq_mask = (freqs >= freq_min) & (freqs <= freq_max)
            
            if not np.any(freq_mask):
                continue
            
            # Extraction de l'énergie de la bande
            band_magnitude = magnitude[freq_mask, :]
            
            # Métriques par bande
            band_analysis[band_name] = {
                'frequency_range': band_info['range'],
                'name': band_info['name'],
                'color': band_info['color'],
                
                # Énergie et niveau
                'total_energy': np.sum(band_magnitude ** 2),
                'rms_level': np.sqrt(np.mean(band_magnitude ** 2)),
                'peak_level': np.max(band_magnitude),
                'average_level': np.mean(band_magnitude),
                
                # Dynamique
                'dynamic_range_db': 20 * np.log10(np.max(band_magnitude) / (np.mean(band_magnitude) + 1e-10)),
                'crest_factor': np.max(band_magnitude) / (np.sqrt(np.mean(band_magnitude ** 2)) + 1e-10),
                
                # Répartition temporelle
                'energy_envelope': np.sum(band_magnitude, axis=0),
                'activity_ratio': np.sum(band_magnitude > np.mean(band_magnitude)) / band_magnitude.shape[1],
                
                # Caractéristiques spectrales
                'spectral_centroid': self._calculate_band_centroid(band_magnitude, freqs[freq_mask]),
                'spectral_spread': self._calculate_band_spread(band_magnitude, freqs[freq_mask]),
                'spectral_rolloff': self._calculate_band_rolloff(band_magnitude, freqs[freq_mask]),
                
                # Statistiques
                'energy_std': np.std(np.sum(band_magnitude, axis=0)),
                'frequency_bins_count': np.sum(freq_mask),
                'dominant_frequency': freqs[freq_mask][np.argmax(np.mean(band_magnitude, axis=1))]
            }
        
        return band_analysis
    
    def compare_frequency_bands(self, audio1, audio2, band_set='traditional', comparison_name="A vs B"):
        """Compare deux signaux audio par bandes de fréquences"""
        
        log_analysis_start(f"frequency_comparison_{band_set}", [f"audio1: {len(audio1)} samples", f"audio2: {len(audio2)} samples"])
        
        print(f"\n🎛️ COMPARAISON PAR BANDES DE FREQUENCES: {comparison_name}")
        print("=" * 60)
        
        # Analyse des deux signaux
        bands_1 = self.analyze_frequency_bands(audio1, band_set)
        bands_2 = self.analyze_frequency_bands(audio2, band_set)
        
        comparison_results = {}
        
        # Comparaison bande par bande
        for band_name in bands_1.keys():
            if band_name not in bands_2:
                continue
            
            band1 = bands_1[band_name]
            band2 = bands_2[band_name]
            
            # Calculs de différences
            energy_ratio = band2['total_energy'] / (band1['total_energy'] + 1e-10)
            energy_diff_db = 20 * np.log10(energy_ratio)
            
            rms_ratio = band2['rms_level'] / (band1['rms_level'] + 1e-10)
            rms_diff_db = 20 * np.log10(rms_ratio)
            
            # Corrélation des enveloppes temporelles
            min_length = min(len(band1['energy_envelope']), len(band2['energy_envelope']))
            envelope1 = band1['energy_envelope'][:min_length]
            envelope2 = band2['energy_envelope'][:min_length]
            
            if len(envelope1) > 1 and len(envelope2) > 1:
                correlation, p_value = pearsonr(envelope1, envelope2)
            else:
                correlation, p_value = 0.0, 1.0
            
            # Différence de centroïde spectral
            centroid_diff = band2['spectral_centroid'] - band1['spectral_centroid']
            
            # Évaluation qualitative
            energy_significance = abs(energy_diff_db) > self.comparison_thresholds['energy_difference_significant']
            correlation_strength = self._classify_correlation(correlation)
            
            comparison_results[band_name] = {
                'band_info': band1,  # Info de la bande
                
                # Différences d'énergie
                'energy_ratio': energy_ratio,
                'energy_difference_db': energy_diff_db,
                'rms_difference_db': rms_diff_db,
                
                # Différences dynamiques
                'dynamic_range_diff_db': band2['dynamic_range_db'] - band1['dynamic_range_db'],
                'crest_factor_ratio': band2['crest_factor'] / (band1['crest_factor'] + 1e-10),
                
                # Corrélation temporelle
                'temporal_correlation': correlation,
                'correlation_p_value': p_value,
                'correlation_strength': correlation_strength,
                
                # Différences spectrales
                'centroid_difference_hz': centroid_diff,
                'centroid_shift_percentage': (centroid_diff / band1['spectral_centroid']) * 100 if band1['spectral_centroid'] > 0 else 0,
                
                # Différences d'activité
                'activity_ratio_diff': band2['activity_ratio'] - band1['activity_ratio'],
                
                # Évaluations qualitatives
                'energy_change_significant': energy_significance,
                'energy_change_direction': 'increase' if energy_diff_db > 0 else 'decrease' if energy_diff_db < 0 else 'stable',
                'overall_similarity': self._calculate_band_similarity(band1, band2),
                
                # Recommandations
                'needs_attention': energy_significance or abs(correlation) < self.comparison_thresholds['correlation_weak'],
                'recommended_action': self._recommend_band_action(energy_diff_db, correlation, centroid_diff)
            }
        
        # Analyse globale
        global_analysis = self._analyze_global_frequency_balance(comparison_results)
        
        # Affichage des résultats
        self._display_frequency_comparison(comparison_results, global_analysis, comparison_name)
        
        # Log de fin avec résultats
        result_summary = {
            'bands_analyzed': len(comparison_results),
            'similarity_score': global_analysis.get('similarity_score', 0),
            'problematic_bands': global_analysis.get('problematic_bands', 0)
        }
        log_analysis_end(f"frequency_comparison_{band_set}", success=True, results=str(result_summary))
        
        return {
            'band_comparison': comparison_results,
            'global_analysis': global_analysis,
            'comparison_summary': self._create_comparison_summary(comparison_results, global_analysis)
        }
    
    def compare_stems_to_master(self, stems_data_dict, master_data):
        """Compare la somme des stems au master avec analyse multi-bandes"""
        
        print("\n🔀 ANALYSE STEMS → MASTER")
        print("=" * 40)
        
        # Reconstruction du master théorique
        stems_sum = np.sum([stem_data for stem_data in stems_data_dict.values()], axis=0)
        
        # Normalisation des longueurs
        min_length = min(len(stems_sum), len(master_data))
        stems_sum = stems_sum[:min_length]
        master_segment = master_data[:min_length]
        
        # Comparaison par bandes
        band_comparison = self.compare_frequency_bands(
            stems_sum, master_segment, 
            band_set='extended',
            comparison_name="Somme Stems vs Master"
        )
        
        # Analyse des traitements de mastering
        mastering_analysis = self._analyze_mastering_treatments(
            stems_sum, master_segment, band_comparison
        )
        
        # Analyse de contribution individuelle des stems
        stem_contributions = {}
        for stem_name, stem_data in stems_data_dict.items():
            stem_segment = stem_data[:min_length]
            contribution = self._analyze_stem_contribution_to_master(
                stem_segment, master_segment, stems_sum
            )
            stem_contributions[stem_name] = contribution
        
        return {
            'frequency_band_comparison': band_comparison,
            'mastering_treatments': mastering_analysis,
            'individual_stem_contributions': stem_contributions,
            'stems_to_master_summary': self._create_stems_master_summary(
                band_comparison, mastering_analysis, stem_contributions
            )
        }
    
    def _create_stems_master_summary(self, band_comparison, mastering_analysis, stem_contributions):
        """Crée un résumé de l'analyse stems → master"""
        
        summary = {
            'total_stems_analyzed': len(stem_contributions),
            'dominant_frequency_band': None,
            'mastering_score': 0,
            'key_observations': []
        }
        
        # Trouve la bande dominante
        if band_comparison:
            max_energy = 0
            for band, data in band_comparison.items():
                if isinstance(data, dict) and 'energy_difference' in data:
                    energy = abs(data['energy_difference'])
                    if energy > max_energy:
                        max_energy = energy
                        summary['dominant_frequency_band'] = band
        
        # Score de mastering (0-100)
        if mastering_analysis:
            treatments = mastering_analysis.get('detected_treatments', {})
            score = 0
            if treatments.get('compression_detected'): score += 30
            if treatments.get('eq_detected'): score += 25
            if treatments.get('limiting_detected'): score += 20
            if treatments.get('stereo_widening'): score += 15
            if treatments.get('harmonic_enhancement'): score += 10
            summary['mastering_score'] = min(score, 100)
        
        # Observations clés
        if summary['mastering_score'] > 70:
            summary['key_observations'].append("Mastering professionnel détecté")
        if summary['total_stems_analyzed'] > 8:
            summary['key_observations'].append("Arrangement complexe avec nombreux stems")
        if summary['dominant_frequency_band']:
            summary['key_observations'].append(f"Dominance dans les {summary['dominant_frequency_band']}")
            
        return summary
    
    def compare_master_to_reference(self, master_data, reference_data):
        """Compare le master à une référence avec analyse détaillée"""
        
        print("\n🎯 ANALYSE MASTER → RÉFÉRENCE")
        print("=" * 40)
        
        # Normalisation des longueurs
        min_length = min(len(master_data), len(reference_data))
        master_segment = master_data[:min_length]
        ref_segment = reference_data[:min_length]
        
        # Comparaison par bandes traditionnelles
        traditional_comparison = self.compare_frequency_bands(
            master_segment, ref_segment,
            band_set='traditional',
            comparison_name="Master vs Référence (3-way)"
        )
        
        # Comparaison par bandes étendues
        extended_comparison = self.compare_frequency_bands(
            master_segment, ref_segment,
            band_set='extended', 
            comparison_name="Master vs Référence (7-way)"
        )
        
        # Analyse de qualité de production
        production_quality = self._analyze_production_quality_comparison(
            master_segment, ref_segment
        )
        
        # Analyse stylistique
        stylistic_analysis = self._analyze_stylistic_differences(
            master_segment, ref_segment, extended_comparison
        )
        
        return {
            'traditional_band_comparison': traditional_comparison,
            'extended_band_comparison': extended_comparison,
            'production_quality_analysis': production_quality,
            'stylistic_analysis': stylistic_analysis,
            'master_to_reference_summary': self._create_comparison_summary(
                traditional_comparison['band_comparison'], 
                traditional_comparison['global_analysis']
            )
        }
    
    def _calculate_band_centroid(self, band_magnitude, band_freqs):
        """Calcule le centroïde spectral d'une bande"""
        if len(band_freqs) == 0 or np.sum(band_magnitude) == 0:
            return 0
        
        weights = np.mean(band_magnitude, axis=1)
        return np.sum(band_freqs * weights) / np.sum(weights)
    
    def _calculate_band_spread(self, band_magnitude, band_freqs):
        """Calcule la dispersion spectrale d'une bande"""
        centroid = self._calculate_band_centroid(band_magnitude, band_freqs)
        weights = np.mean(band_magnitude, axis=1)
        if np.sum(weights) == 0:
            return 0
        return np.sqrt(np.sum(weights * (band_freqs - centroid) ** 2) / np.sum(weights))
    
    def _calculate_band_rolloff(self, band_magnitude, band_freqs, rolloff_percent=0.85):
        """Calcule la fréquence de rolloff d'une bande"""
        weights = np.mean(band_magnitude, axis=1)
        total_energy = np.sum(weights)
        
        if total_energy == 0:
            return band_freqs[0] if len(band_freqs) > 0 else 0
        
        cumulative_energy = np.cumsum(weights)
        rolloff_threshold = total_energy * rolloff_percent
        
        rolloff_index = np.where(cumulative_energy >= rolloff_threshold)[0]
        if len(rolloff_index) > 0:
            return band_freqs[rolloff_index[0]]
        else:
            return band_freqs[-1] if len(band_freqs) > 0 else 0
    
    def _classify_correlation(self, correlation):
        """Classifie la force de corrélation"""
        abs_corr = abs(correlation)
        if abs_corr >= self.comparison_thresholds['correlation_strong']:
            return 'forte'
        elif abs_corr >= self.comparison_thresholds['correlation_moderate']:
            return 'modérée'
        elif abs_corr >= self.comparison_thresholds['correlation_weak']:
            return 'faible'
        else:
            return 'très faible'
    
    def _calculate_band_similarity(self, band1, band2):
        """Calcule la similarité globale entre deux bandes"""
        
        # Facteurs de similarité
        energy_similarity = 1 / (1 + abs(np.log10(band2['total_energy'] / (band1['total_energy'] + 1e-10))))
        centroid_similarity = 1 / (1 + abs(band2['spectral_centroid'] - band1['spectral_centroid']) / 1000)
        dynamic_similarity = 1 / (1 + abs(band2['dynamic_range_db'] - band1['dynamic_range_db']) / 10)
        
        # Similarité pondérée
        overall_similarity = (
            energy_similarity * 0.4 +
            centroid_similarity * 0.3 +
            dynamic_similarity * 0.3
        )
        
        return overall_similarity
    
    def _recommend_band_action(self, energy_diff_db, correlation, centroid_diff):
        """Recommande des actions basées sur l'analyse de bande"""
        
        recommendations = []
        
        if abs(energy_diff_db) > 6:
            if energy_diff_db > 0:
                recommendations.append("Réduire le niveau de cette bande")
            else:
                recommendations.append("Augmenter le niveau de cette bande")
        
        if abs(correlation) < 0.3:
            recommendations.append("Vérifier la cohérence temporelle")
        
        if abs(centroid_diff) > 500:  # 500 Hz
            recommendations.append("Examiner le contenu fréquentiel")
        
        if not recommendations:
            recommendations.append("Bande équilibrée")
        
        return recommendations
    
    def _analyze_global_frequency_balance(self, comparison_results):
        """Analyse l'équilibre fréquentiel global"""
        
        # Calcul de l'équilibre énergétique
        total_energy_diff = 0
        significant_differences = 0
        problem_bands = []
        
        for band_name, band_data in comparison_results.items():
            energy_diff = abs(band_data['energy_difference_db'])
            total_energy_diff += energy_diff
            
            if band_data['energy_change_significant']:
                significant_differences += 1
                problem_bands.append({
                    'band': band_name,
                    'difference_db': band_data['energy_difference_db'],
                    'direction': band_data['energy_change_direction']
                })
        
        # Classification de l'équilibre global
        avg_energy_diff = total_energy_diff / len(comparison_results) if comparison_results else 0
        
        if avg_energy_diff < 2:
            balance_quality = 'excellent'
        elif avg_energy_diff < 4:
            balance_quality = 'bon'
        elif avg_energy_diff < 6:
            balance_quality = 'acceptable'
        else:
            balance_quality = 'problématique'
        
        return {
            'average_energy_difference_db': avg_energy_diff,
            'significant_differences_count': significant_differences,
            'problem_bands': problem_bands,
            'balance_quality': balance_quality,
            'overall_similarity_score': 1 / (1 + avg_energy_diff / 10),  # 0-1
            'needs_eq_correction': significant_differences > len(comparison_results) * 0.3
        }
    
    def _analyze_mastering_treatments(self, stems_sum, master, band_comparison):
        """Analyse les traitements de mastering appliqués"""
        
        treatments = {
            'compression_detected': False,
            'eq_applied': False,
            'limiting_detected': False,
            'stereo_processing': False,
            'harmonic_enhancement': False
        }
        
        # Détection de compression par analyse dynamique
        stems_dr = 20 * np.log10(np.max(np.abs(stems_sum)) / (np.sqrt(np.mean(stems_sum**2)) + 1e-10))
        master_dr = 20 * np.log10(np.max(np.abs(master)) / (np.sqrt(np.mean(master**2)) + 1e-10))
        
        if stems_dr - master_dr > 3:  # Réduction de DR > 3dB
            treatments['compression_detected'] = True
            treatments['compression_amount_db'] = stems_dr - master_dr
        
        # Détection d'EQ par analyse des bandes
        eq_changes = []
        for band_name, band_data in band_comparison['band_comparison'].items():
            if abs(band_data['energy_difference_db']) > 2:
                eq_changes.append({
                    'band': band_name,
                    'change_db': band_data['energy_difference_db']
                })
        
        if eq_changes:
            treatments['eq_applied'] = True
            treatments['eq_changes'] = eq_changes
        
        # Détection de limitation
        master_peaks = np.abs(master)
        peak_limit_threshold = 0.95 * np.max(master_peaks)
        limited_samples = np.sum(master_peaks > peak_limit_threshold)
        
        if limited_samples > len(master) * 0.001:  # Plus de 0.1% d'échantillons près du max
            treatments['limiting_detected'] = True
            treatments['limiting_amount'] = limited_samples / len(master)
        
        return treatments
    
    def _analyze_stem_contribution_to_master(self, stem_data, master_data, stems_sum):
        """Analyse la contribution d'un stem individuel au master"""
        
        # Corrélation avec le master
        if len(stem_data) > 1 and len(master_data) > 1:
            correlation, _ = pearsonr(stem_data, master_data)
        else:
            correlation = 0
        
        # Contribution énergétique
        stem_energy = np.sum(stem_data ** 2)
        master_energy = np.sum(master_data ** 2)
        energy_contribution = stem_energy / master_energy if master_energy > 0 else 0
        
        # Test de soustraction (impact sur le master)
        stems_without_this = stems_sum - stem_data
        impact_on_master = np.sqrt(np.mean((master_data - stems_without_this) ** 2))
        
        return {
            'correlation_with_master': correlation,
            'energy_contribution_ratio': energy_contribution,
            'impact_on_master': impact_on_master,
            'is_significant': energy_contribution > 0.01,
            'audibility_in_master': 'high' if correlation > 0.5 else 'medium' if correlation > 0.2 else 'low'
        }
    
    def _display_frequency_comparison(self, comparison_results, global_analysis, comparison_name):
        """Affiche les résultats de comparaison par bandes"""
        
        print(f"\n📊 RÉSULTATS COMPARAISON: {comparison_name}")
        print("-" * 50)
        
        for band_name, band_data in comparison_results.items():
            band_info = band_data['band_info']
            energy_diff = band_data['energy_difference_db']
            correlation = band_data['temporal_correlation']
            
            status = "🔴" if band_data['needs_attention'] else "🟢"
            direction = "📈" if energy_diff > 0 else "📉" if energy_diff < 0 else "➡️"
            
            print(f"{status} {band_info['name']} ({band_info['frequency_range'][0]}-{band_info['frequency_range'][1]}Hz)")
            print(f"   {direction} Énergie: {energy_diff:+.1f} dB")
            print(f"   🔗 Corrélation: {correlation:.3f} ({band_data['correlation_strength']})")
            
            if band_data['needs_attention']:
                print(f"   💡 Action: {', '.join(band_data['recommended_action'])}")
            print()
        
        print(f"🎯 ÉVALUATION GLOBALE:")
        print(f"   Qualité équilibre: {global_analysis['balance_quality']}")
        print(f"   Différence moyenne: {global_analysis['average_energy_difference_db']:.1f} dB")
        print(f"   Score similarité: {global_analysis['overall_similarity_score']:.2f}")
        print(f"   Bandes problématiques: {global_analysis['significant_differences_count']}")
    
    def _create_comparison_summary(self, comparison_results, global_analysis):
        """Crée un résumé de la comparaison"""
        
        return {
            'total_bands_analyzed': len(comparison_results),
            'problematic_bands': global_analysis['significant_differences_count'],
            'average_difference_db': global_analysis['average_energy_difference_db'],
            'overall_quality': global_analysis['balance_quality'],
            'similarity_score': global_analysis['overall_similarity_score'],
            'major_issues': [band['band'] for band in global_analysis['problem_bands'] 
                           if abs(band['difference_db']) > 6],
            'eq_correction_needed': global_analysis['needs_eq_correction']
        }
    
    def _analyze_production_quality_comparison(self, master, reference):
        """Compare la qualité de production entre master et référence"""
        
        # Métriques de qualité
        master_dr = 20 * np.log10(np.max(np.abs(master)) / (np.sqrt(np.mean(master**2)) + 1e-10))
        ref_dr = 20 * np.log10(np.max(np.abs(reference)) / (np.sqrt(np.mean(reference**2)) + 1e-10))
        
        master_rms = 20 * np.log10(np.sqrt(np.mean(master**2)) + 1e-10)
        ref_rms = 20 * np.log10(np.sqrt(np.mean(reference**2)) + 1e-10)
        
        return {
            'dynamic_range_comparison': {
                'master_dr_db': master_dr,
                'reference_dr_db': ref_dr,
                'dr_difference_db': master_dr - ref_dr,
                'master_more_dynamic': master_dr > ref_dr
            },
            'loudness_comparison': {
                'master_rms_db': master_rms,
                'reference_rms_db': ref_rms,
                'loudness_difference_db': master_rms - ref_rms,
                'master_louder': master_rms > ref_rms
            },
            'quality_assessment': self._assess_relative_quality(master_dr, ref_dr, master_rms, ref_rms)
        }
    
    def _assess_relative_quality(self, master_dr, ref_dr, master_rms, ref_rms):
        """Évalue la qualité relative du master par rapport à la référence"""
        
        quality_factors = []
        
        # Évaluation de la dynamique
        if abs(master_dr - ref_dr) < 2:
            quality_factors.append("Dynamique équivalente")
        elif master_dr > ref_dr + 2:
            quality_factors.append("Plus de dynamique (bon)")
        else:
            quality_factors.append("Moins de dynamique (à surveiller)")
        
        # Évaluation du loudness
        loudness_diff = abs(master_rms - ref_rms)
        if loudness_diff < 3:
            quality_factors.append("Loudness comparable")
        elif loudness_diff < 6:
            quality_factors.append("Loudness différent mais acceptable")
        else:
            quality_factors.append("Loudness très différent")
        
        return quality_factors
    
    def _analyze_stylistic_differences(self, master, reference, extended_comparison):
        """Analyse les différences stylistiques entre master et référence"""
        
        # Analyse des caractéristiques stylistiques par bande
        style_indicators = {}
        
        for band_name, band_data in extended_comparison['band_comparison'].items():
            energy_diff = band_data['energy_difference_db']
            
            # Interprétation stylistique des différences
            if band_name == 'sub_bass' and energy_diff > 3:
                style_indicators['bass_heavy_style'] = True
            elif band_name == 'presence' and energy_diff > 3:
                style_indicators['bright_modern_style'] = True
            elif band_name == 'vocal_intelligibility' and energy_diff < -3:
                style_indicators['atmospheric_style'] = True
        
        return {
            'style_indicators': style_indicators,
            'overall_style_difference': self._classify_style_difference(extended_comparison),
            'production_era_assessment': self._assess_production_era(extended_comparison)
        }
    
    def _classify_style_difference(self, extended_comparison):
        """Classifie le type de différence stylistique"""
        
        avg_diff = extended_comparison['global_analysis']['average_energy_difference_db']
        
        if avg_diff < 2:
            return 'style_très_similaire'
        elif avg_diff < 4:
            return 'style_similaire_avec_variations'
        elif avg_diff < 6:
            return 'style_différent'
        else:
            return 'style_très_différent'
    
    def _assess_production_era(self, extended_comparison):
        """Évalue l'époque de production basée sur les caractéristiques fréquentielles"""
        
        # Heuristiques basées sur les tendances de production
        era_indicators = []
        
        band_comp = extended_comparison['band_comparison']
        
        if 'brilliance' in band_comp and band_comp['brilliance']['energy_difference_db'] > 3:
            era_indicators.append('modern_bright')
        
        if 'sub_bass' in band_comp and band_comp['sub_bass']['energy_difference_db'] > 4:
            era_indicators.append('modern_bass_heavy')
        
        if 'mid_presence' in band_comp and band_comp['mid_presence']['energy_difference_db'] < -2:
            era_indicators.append('vintage_scooped')
        
        return era_indicators
    
    def save_comparison_report(self, results, output_folder="./", filename="frequency_comparison_report.json"):
        """Sauvegarde le rapport de comparaison détaillé"""
        
        output_path = Path(output_folder) / filename
        
        # Préparation des données pour JSON
        json_data = {}
        for key, value in results.items():
            if isinstance(value, np.ndarray):
                json_data[key] = value.tolist()
            elif isinstance(value, np.floating):
                json_data[key] = float(value)
            else:
                json_data[key] = value
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(json_data, f, indent=2, ensure_ascii=False, default=str)
            
            print(f"💾 Rapport de comparaison sauvegardé: {output_path}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur sauvegarde: {e}")
            return False

def main():
    """Test de l'analyseur de comparaison"""
    analyzer = AdvancedComparisonAnalyzer()
    
    # Exemple d'utilisation
    print("🎛️ ANALYSEUR DE COMPARAISON AVANCÉ")
    print("Analyse multi-bandes pour stems/master/références")
    print("=" * 50)

if __name__ == "__main__":
    main()