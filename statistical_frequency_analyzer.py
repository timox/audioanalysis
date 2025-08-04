#!/usr/bin/env python3
"""
Analyseur Statistique de Fréquences - Version Avancée
Calcule écart-type, variance, et métriques statistiques par bande temporelle
Méthodes sophistiquées pour comparaison de morceaux
"""

import json
import numpy as np
from pathlib import Path
from error_logger import log_error, log_info

try:
    import librosa
    import scipy.signal
    from scipy import stats
    DEPENDENCIES_OK = True
except ImportError as e:
    DEPENDENCIES_OK = False
    print(f"⚠️ Dépendances manquantes: {e}")

class StatisticalFrequencyAnalyzer:
    """Analyseur statistique avancé pour comparaison audio sophistiquée"""
    
    def __init__(self, sample_rate=44100):
        self.sr = sample_rate
        
        # Bandes optimisées pour analyse statistique (6 bandes comme demandé)
        self.frequency_bands = {
            'sub_bass': {'range': (20, 80), 'center': 50},
            'bass': {'range': (80, 300), 'center': 150}, 
            'low_mid': {'range': (300, 1000), 'center': 500},
            'mid': {'range': (1000, 3000), 'center': 1800},
            'high_mid': {'range': (3000, 8000), 'center': 5000},
            'presence': {'range': (8000, 20000), 'center': 12000}
        }
        
        # Paramètres d'analyse optimisés
        self.n_fft = 4096  # Plus de résolution fréquentielle
        self.hop_length = 1024  # Plus de frames temporelles
        self.window_length = 2.0  # Fenêtres de 2 secondes pour stats
    
    def extract_statistical_features(self, audio_data):
        """Extrait features statistiques avancées par bande"""
        
        if not DEPENDENCIES_OK:
            raise ImportError("librosa/scipy requis pour analyse statistique")
        
        # STFT avec paramètres optimisés pour statistiques
        stft = librosa.stft(audio_data, 
                           n_fft=self.n_fft, 
                           hop_length=self.hop_length,
                           window='hann')
        
        magnitude = np.abs(stft)
        power = magnitude ** 2
        freqs = librosa.fft_frequencies(sr=self.sr, n_fft=self.n_fft)
        times = librosa.times_like(stft, sr=self.sr, hop_length=self.hop_length)
        
        # Analyse par bande
        band_statistics = {}
        
        for band_name, band_info in self.frequency_bands.items():
            freq_min, freq_max = band_info['range']
            freq_mask = (freqs >= freq_min) & (freqs <= freq_max)
            
            if not np.any(freq_mask):
                continue
            
            # Énergie par bande dans le temps
            band_power = power[freq_mask, :]
            band_energy_over_time = np.sum(band_power, axis=0)  # Énergie totale par frame
            
            # === MÉTRIQUES STATISTIQUES TEMPORELLES ===
            
            # 1. Statistiques de base
            mean_energy = np.mean(band_energy_over_time)
            std_energy = np.std(band_energy_over_time)  # ← ÉCART-TYPE demandé !
            variance_energy = np.var(band_energy_over_time)
            
            # 2. Métriques de distribution
            skewness = stats.skew(band_energy_over_time)  # Asymétrie
            kurtosis = stats.kurtosis(band_energy_over_time)  # Aplatissement
            
            # 3. Métriques de variabilité avancées
            coefficient_variation = std_energy / mean_energy if mean_energy > 0 else 0
            energy_range = np.max(band_energy_over_time) - np.min(band_energy_over_time)
            
            # 4. Percentiles pour robustesse
            q25, q50, q75 = np.percentile(band_energy_over_time, [25, 50, 75])
            iqr = q75 - q25  # Écart interquartile
            
            # 5. Métriques de dynamique temporelle
            peak_to_rms_ratio = np.max(band_energy_over_time) / np.sqrt(mean_energy)
            crest_factor = np.max(band_energy_over_time) / np.mean(band_energy_over_time)
            
            # === ANALYSE SPECTRALE DÉTAILLÉE ===
            
            # Centroïde spectral par frame (position moyenne du spectre)
            band_magnitude = magnitude[freq_mask, :]
            freq_weights = freqs[freq_mask].reshape(-1, 1)
            spectral_centroids = []
            
            for t in range(band_magnitude.shape[1]):
                frame_mag = band_magnitude[:, t]
                if np.sum(frame_mag) > 0:
                    centroid = np.sum(freq_weights.flatten() * frame_mag) / np.sum(frame_mag)
                    spectral_centroids.append(centroid)
                else:
                    spectral_centroids.append(band_info['center'])
            
            spectral_centroids = np.array(spectral_centroids)
            
            # Statistiques du centroïde spectral
            centroid_mean = np.mean(spectral_centroids)
            centroid_std = np.std(spectral_centroids)  # Variabilité spectrale !
            
            # Stockage des résultats
            band_statistics[band_name] = {
                # Énergie temporelle
                'energy_mean': float(mean_energy),
                'energy_std': float(std_energy),  # ← Écart-type principal
                'energy_variance': float(variance_energy),
                'energy_cv': float(coefficient_variation),
                'energy_range': float(energy_range),
                
                # Distribution statistique
                'skewness': float(skewness),
                'kurtosis': float(kurtosis),
                'q25': float(q25),
                'q50': float(q50),
                'q75': float(q75),
                'iqr': float(iqr),
                
                # Dynamique
                'peak_to_rms_ratio': float(peak_to_rms_ratio),
                'crest_factor': float(crest_factor),
                
                # Analyse spectrale
                'spectral_centroid_mean': float(centroid_mean),
                'spectral_centroid_std': float(centroid_std),  # Variabilité spectrale
                
                # Métadonnées
                'frequency_range': band_info['range'],
                'center_frequency': band_info['center'],
                'n_frames': len(band_energy_over_time)
            }
        
        return band_statistics
    
    def compare_statistical_features(self, audio1, audio2, comparison_name="Track A vs B", 
                                   track1_name="Audio 1", track2_name="Audio 2"):
        """Compare deux morceaux avec métriques statistiques avancées"""
        
        print(f"\n📊 COMPARAISON STATISTIQUE AVANCÉE: {comparison_name}")
        print("=" * 70)
        print(f"📁 MORCEAUX COMPARÉS:")
        print(f"   🎵 Track A: {track1_name}")
        print(f"   🎵 Track B: {track2_name}")
        print("-" * 70)
        
        # Extraction des features
        stats1 = self.extract_statistical_features(audio1)
        stats2 = self.extract_statistical_features(audio2)
        
        comparison_results = {
            'comparison_name': comparison_name,
            'track1_name': track1_name,
            'track2_name': track2_name,
            'track1_stats': stats1,
            'track2_stats': stats2,
            'differences': {},
            'similarity_metrics': {},
            'analysis_method': 'statistical_frequency_bands'
        }
        
        # Comparaison par bande
        for band_name in stats1.keys():
            if band_name not in stats2:
                continue
            
            s1 = stats1[band_name]
            s2 = stats2[band_name]
            
            # === DIFFÉRENCES D'ÉCART-TYPE (métrique clé demandée) ===
            std_diff = s2['energy_std'] - s1['energy_std']
            std_ratio = s2['energy_std'] / s1['energy_std'] if s1['energy_std'] > 0 else float('inf')
            
            # === AUTRES DIFFÉRENCES IMPORTANTES ===
            mean_diff = s2['energy_mean'] - s1['energy_mean']
            cv_diff = s2['energy_cv'] - s1['energy_cv']  # Variabilité relative
            centroid_diff = s2['spectral_centroid_mean'] - s1['spectral_centroid_mean']
            centroid_std_diff = s2['spectral_centroid_std'] - s1['spectral_centroid_std']
            
            # === MÉTRIQUES DE SIMILARITÉ AVANCÉES ===
            
            # Corrélation entre distributions d'énergie
            # (On ne peut pas le faire sans les séries temporelles complètes)
            
            # Distance euclidienne normalisée entre features
            features1 = np.array([s1['energy_mean'], s1['energy_std'], s1['spectral_centroid_mean']])
            features2 = np.array([s2['energy_mean'], s2['energy_std'], s2['spectral_centroid_mean']])
            euclidean_distance = np.linalg.norm(features2 - features1)
            
            # Similarité de forme (basée sur skewness/kurtosis)
            shape_similarity = 1 / (1 + abs(s2['skewness'] - s1['skewness']) + abs(s2['kurtosis'] - s1['kurtosis']))
            
            # Stockage des résultats
            comparison_results['differences'][band_name] = {
                'energy_std_difference': float(std_diff),
                'energy_std_ratio': float(std_ratio),
                'energy_mean_difference': float(mean_diff),
                'coefficient_variation_diff': float(cv_diff),
                'spectral_centroid_diff': float(centroid_diff),
                'spectral_centroid_std_diff': float(centroid_std_diff),
                'euclidean_distance': float(euclidean_distance),
                'shape_similarity': float(shape_similarity)
            }
            
            # Affichage console avec noms des tracks
            print(f"\n🎵 {band_name.upper().replace('_', ' ')} ({s1['frequency_range'][0]}-{s1['frequency_range'][1]}Hz)")
            print(f"  📊 Écart-type énergie: {s1['energy_std']:.3f} ({track1_name}) → {s2['energy_std']:.3f} ({track2_name}) (Δ{std_diff:+.3f})")
            print(f"  📈 Ratio variabilité: ×{std_ratio:.2f}")
            print(f"  🎯 Centroïde spectral: {s1['spectral_centroid_mean']:.0f}Hz → {s2['spectral_centroid_mean']:.0f}Hz")
            print(f"  🔄 Variabilité spectrale: {s1['spectral_centroid_std']:.1f} → {s2['spectral_centroid_std']:.1f}")
            
        return comparison_results
    
    def generate_advanced_comparison_report(self, comparison_results, output_file=None):
        """Génère un rapport détaillé de comparaison statistique"""
        
        if output_file is None:
            output_file = f"statistical_comparison_{comparison_results['comparison_name'].replace(' ', '_').lower()}.json"
        
        # Ajout de métriques globales
        global_metrics = self._calculate_global_metrics(comparison_results)
        comparison_results['global_analysis'] = global_metrics
        
        # Sauvegarde
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(comparison_results, f, indent=2, ensure_ascii=False)
        
        log_info(f"Rapport statistique sauvegardé: {output_file}")
        
        # Affichage résumé
        print(f"\n📋 RÉSUMÉ GLOBAL - {comparison_results['comparison_name']}")
        print("=" * 50)
        print(f"📊 Différence d'écart-type moyenne: {global_metrics['avg_std_difference']:.3f}")
        print(f"🎯 Bande la plus variable: {global_metrics['most_variable_band']}")
        print(f"📈 Similarité globale: {global_metrics['overall_similarity']:.2f}")
        
        return output_file
    
    def _calculate_global_metrics(self, comparison_results):
        """Calcule métriques globales de comparaison"""
        
        differences = comparison_results['differences']
        
        # Moyenne des différences d'écart-type
        std_diffs = [d['energy_std_difference'] for d in differences.values()]
        avg_std_diff = np.mean(np.abs(std_diffs))
        
        # Bande avec plus grande différence
        max_std_diff_band = max(differences.keys(), 
                               key=lambda b: abs(differences[b]['energy_std_difference']))
        
        # Similarité globale (inverse de la distance moyenne)
        distances = [d['euclidean_distance'] for d in differences.values()]
        overall_similarity = 1 / (1 + np.mean(distances))
        
        return {
            'avg_std_difference': float(avg_std_diff),
            'most_variable_band': max_std_diff_band,
            'overall_similarity': float(overall_similarity),
            'total_bands_analyzed': len(differences)
        }

def demo_statistical_analysis():
    """Démonstration de l'analyse statistique"""
    
    if not DEPENDENCIES_OK:
        print("❌ Dépendances manquantes pour la démo")
        return
    
    print("🧪 DÉMONSTRATION ANALYSE STATISTIQUE")
    print("=" * 50)
    
    analyzer = StatisticalFrequencyAnalyzer()
    
    # Test avec fichiers demo
    try:
        audio1, sr = librosa.load("stems_renoise/master.wav", sr=None)
        audio2, sr = librosa.load("stems_renoise/reference_05 Tunox.mp3", sr=None)
        
        # Limitons à 30 secondes pour performance
        duration = min(len(audio1), len(audio2), sr * 30)
        audio1 = audio1[:duration]
        audio2 = audio2[:duration]
        
        # Comparaison statistique
        results = analyzer.compare_statistical_features(
            audio1, audio2, 
            "Master vs Reference (Statistical)",
            "Master (stems_renoise)", "Reference (Tunox)"
        )
        
        # Génération du rapport
        report_file = analyzer.generate_advanced_comparison_report(results)
        print(f"\n✅ Rapport généré: {report_file}")
        
    except Exception as e:
        log_error(f"Erreur dans demo_statistical_analysis: {e}")
        print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    demo_statistical_analysis()