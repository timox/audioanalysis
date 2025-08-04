#!/usr/bin/env python3
"""
Analyseur Multi-Features Avancé (2024-2025)
Combine les méthodes de pointe: MFCC, Chroma, Tonnetz, DTW, Spectral Features
Métriques statistiques par bande + comparaison sophistiquée
"""

import json
import numpy as np
from pathlib import Path
from error_logger import log_error, log_info

try:
    import librosa
    import scipy.signal
    from scipy import stats
    from scipy.spatial.distance import euclidean
    from dtaidistance import dtw  # Plus rapide que scipy pour DTW
    DEPENDENCIES_OK = True
except ImportError as e:
    try:
        import librosa
        import scipy.signal
        from scipy import stats
        from scipy.spatial.distance import euclidean
        # DTW fallback
        DEPENDENCIES_OK = True
        DTW_AVAILABLE = False
    except ImportError:
        DEPENDENCIES_OK = False
        DTW_AVAILABLE = False
    print(f"⚠️ Dépendances partielles: {e}")

class AdvancedMultiFeatureAnalyzer:
    """Analyseur audio multi-features état de l'art 2024-2025"""
    
    def __init__(self, sample_rate=44100):
        self.sr = sample_rate
        
        # Configuration optimisée pour analyse multi-features
        self.n_fft = 2048
        self.hop_length = 512
        self.n_mfcc = 13  # Standard MFCC
        self.n_chroma = 12  # 12 pitch classes
        
        # Bandes fréquentielles optimisées (6 bandes comme demandé)
        self.frequency_bands = {
            'sub_bass': {'range': (20, 80), 'center': 50, 'musical_role': 'foundation'},
            'bass': {'range': (80, 300), 'center': 150, 'musical_role': 'rhythm_body'}, 
            'low_mid': {'range': (300, 1000), 'center': 500, 'musical_role': 'warmth_body'},
            'mid': {'range': (1000, 3000), 'center': 1800, 'musical_role': 'presence_clarity'},
            'high_mid': {'range': (3000, 8000), 'center': 5000, 'musical_role': 'definition_harshness'},
            'presence': {'range': (8000, 20000), 'center': 12000, 'musical_role': 'air_brilliance'}
        }
    
    def extract_comprehensive_features(self, audio_data):
        """Extraction complète de features audio state-of-the-art"""
        
        if not DEPENDENCIES_OK:
            raise ImportError("librosa/scipy requis pour analyse multi-features")
        
        features = {
            'spectral_features': {},
            'mfcc_features': {},
            'chroma_features': {},
            'tonnetz_features': {},
            'temporal_features': {},
            'band_statistics': {},
            'metadata': {
                'sample_rate': self.sr,
                'duration': len(audio_data) / self.sr,
                'n_samples': len(audio_data)
            }
        }
        
        # === FEATURES SPECTRALES CLASSIQUES ===
        
        # Spectral Centroid (brightness)
        spectral_centroids = librosa.feature.spectral_centroid(y=audio_data, sr=self.sr)[0]
        
        # Spectral Rolloff (energy distribution)
        spectral_rolloff = librosa.feature.spectral_rolloff(y=audio_data, sr=self.sr)[0]
        
        # Zero Crossing Rate (roughness)
        zcr = librosa.feature.zero_crossing_rate(audio_data)[0]
        
        # Spectral Contrast (energy différences entre bandes)
        spectral_contrast = librosa.feature.spectral_contrast(y=audio_data, sr=self.sr)
        
        # Stockage features spectrales
        features['spectral_features'] = {
            'centroid_mean': float(np.mean(spectral_centroids)),
            'centroid_std': float(np.std(spectral_centroids)),  # Variabilité brightness
            'rolloff_mean': float(np.mean(spectral_rolloff)),
            'rolloff_std': float(np.std(spectral_rolloff)),
            'zcr_mean': float(np.mean(zcr)),
            'zcr_std': float(np.std(zcr)),
            'contrast_means': spectral_contrast.mean(axis=1).tolist(),
            'contrast_stds': spectral_contrast.std(axis=1).tolist()
        }
        
        # === MFCC FEATURES (Timbral nuances) ===
        
        mfcc = librosa.feature.mfcc(y=audio_data, sr=self.sr, n_mfcc=self.n_mfcc)
        
        features['mfcc_features'] = {
            'mfcc_means': mfcc.mean(axis=1).tolist(),
            'mfcc_stds': mfcc.std(axis=1).tolist(),  # Variabilité timbrale !
            'mfcc_covariance': np.cov(mfcc).flatten().tolist()[:50]  # Limité pour JSON
        }
        
        # === CHROMA FEATURES (Harmonic content) ===
        
        chroma = librosa.feature.chroma_stft(y=audio_data, sr=self.sr, n_chroma=self.n_chroma)
        
        features['chroma_features'] = {
            'chroma_means': chroma.mean(axis=1).tolist(),
            'chroma_stds': chroma.std(axis=1).tolist(),  # Variabilité harmonique
            'key_strength': float(np.max(chroma.mean(axis=1))),  # Force tonale
            'harmonic_complexity': float(np.std(chroma.mean(axis=1)))  # Complexité harmonique
        }
        
        # === TONNETZ FEATURES (Harmonic network) ===
        
        tonnetz = librosa.feature.tonnetz(y=librosa.effects.harmonic(audio_data), sr=self.sr)
        
        features['tonnetz_features'] = {
            'tonnetz_means': tonnetz.mean(axis=1).tolist(),
            'tonnetz_stds': tonnetz.std(axis=1).tolist(),  # Variabilité réseau harmonique
            'harmonic_stability': float(1 / (1 + np.mean(tonnetz.std(axis=1))))
        }
        
        # === FEATURES TEMPORELLES AVANCÉES ===
        
        # Onset detection (events)
        onset_frames = librosa.onset.onset_detect(y=audio_data, sr=self.sr)
        onset_times = librosa.frames_to_time(onset_frames, sr=self.sr)
        
        # Tempo estimation
        tempo, beat_frames = librosa.beat.beat_track(y=audio_data, sr=self.sr)
        
        # RMS Energy
        rms = librosa.feature.rms(y=audio_data)[0]
        
        features['temporal_features'] = {
            'tempo': float(tempo),
            'onset_density': len(onset_times) / (len(audio_data) / self.sr),  # Onsets/sec
            'rms_mean': float(np.mean(rms)),
            'rms_std': float(np.std(rms)),  # Dynamique temporelle
            'dynamic_range': float(np.max(rms) - np.min(rms)),
            'beat_consistency': float(np.std(np.diff(librosa.frames_to_time(beat_frames, sr=self.sr))))
        }
        
        # === STATISTIQUES PAR BANDE (votre demande originale) ===
        
        # STFT pour analyse par bandes
        stft = librosa.stft(audio_data, n_fft=self.n_fft, hop_length=self.hop_length)
        magnitude = np.abs(stft)
        power = magnitude ** 2
        freqs = librosa.fft_frequencies(sr=self.sr, n_fft=self.n_fft)
        
        for band_name, band_info in self.frequency_bands.items():
            freq_min, freq_max = band_info['range']
            freq_mask = (freqs >= freq_min) & (freqs <= freq_max)
            
            if not np.any(freq_mask):
                continue
            
            # Énergie par bande dans le temps
            band_power = power[freq_mask, :]
            band_energy_over_time = np.sum(band_power, axis=0)
            
            # Statistiques complètes
            features['band_statistics'][band_name] = {
                'energy_mean': float(np.mean(band_energy_over_time)),
                'energy_std': float(np.std(band_energy_over_time)),  # ÉCART-TYPE demandé
                'energy_variance': float(np.var(band_energy_over_time)),
                'energy_skewness': float(stats.skew(band_energy_over_time)),
                'energy_kurtosis': float(stats.kurtosis(band_energy_over_time)),
                'energy_range': float(np.max(band_energy_over_time) - np.min(band_energy_over_time)),
                'coefficient_variation': float(np.std(band_energy_over_time) / np.mean(band_energy_over_time)) if np.mean(band_energy_over_time) > 0 else 0,
                'percentile_25': float(np.percentile(band_energy_over_time, 25)),
                'percentile_75': float(np.percentile(band_energy_over_time, 75)),
                'frequency_range': band_info['range'],
                'musical_role': band_info['musical_role']
            }
        
        return features
    
    def calculate_multi_feature_similarity(self, features1, features2):
        """Calcule similarité multi-dimensionnelle entre deux sets de features"""
        
        similarities = {}
        
        # === SIMILARITÉ SPECTRALE ===
        
        # Distance euclidienne normalisée pour features spectrales
        spec1 = np.array([features1['spectral_features']['centroid_mean'],
                         features1['spectral_features']['rolloff_mean'],
                         features1['spectral_features']['zcr_mean']])
        spec2 = np.array([features2['spectral_features']['centroid_mean'],
                         features2['spectral_features']['rolloff_mean'],
                         features2['spectral_features']['zcr_mean']])
        
        spectral_distance = euclidean(spec1, spec2)
        spectral_similarity = 1 / (1 + spectral_distance / 1000)  # Normalisé
        
        similarities['spectral_similarity'] = float(spectral_similarity)
        
        # === SIMILARITÉ MFCC (Timbral) ===
        
        mfcc1 = np.array(features1['mfcc_features']['mfcc_means'])
        mfcc2 = np.array(features2['mfcc_features']['mfcc_means'])
        
        # Corrélation de Pearson pour MFCC
        mfcc_correlation, _ = stats.pearsonr(mfcc1, mfcc2)
        similarities['mfcc_similarity'] = float(mfcc_correlation)
        
        # === SIMILARITÉ CHROMA (Harmonique) ===
        
        chroma1 = np.array(features1['chroma_features']['chroma_means'])
        chroma2 = np.array(features2['chroma_features']['chroma_means'])
        
        chroma_correlation, _ = stats.pearsonr(chroma1, chroma2)
        similarities['chroma_similarity'] = float(chroma_correlation)
        
        # === SIMILARITÉ TONNETZ ===
        
        tonnetz1 = np.array(features1['tonnetz_features']['tonnetz_means'])
        tonnetz2 = np.array(features2['tonnetz_features']['tonnetz_means'])
        
        tonnetz_correlation, _ = stats.pearsonr(tonnetz1, tonnetz2)
        similarities['tonnetz_similarity'] = float(tonnetz_correlation)
        
        # === SIMILARITÉ TEMPORELLE ===
        
        tempo_diff = abs(features1['temporal_features']['tempo'] - features2['temporal_features']['tempo'])
        tempo_similarity = 1 / (1 + tempo_diff / 50)  # Normalisé par 50 BPM
        
        rms_diff = abs(features1['temporal_features']['rms_mean'] - features2['temporal_features']['rms_mean'])
        rms_similarity = 1 / (1 + rms_diff * 10)
        
        similarities['tempo_similarity'] = float(tempo_similarity)
        similarities['dynamics_similarity'] = float(rms_similarity)
        
        # === SIMILARITÉ PAR BANDE (ÉCART-TYPE) ===
        
        band_similarities = {}
        for band_name in features1['band_statistics'].keys():
            if band_name in features2['band_statistics']:
                std1 = features1['band_statistics'][band_name]['energy_std']
                std2 = features2['band_statistics'][band_name]['energy_std']
                
                # Ratio de similarité des écarts-types
                std_ratio = min(std1, std2) / max(std1, std2) if max(std1, std2) > 0 else 1
                band_similarities[band_name] = float(std_ratio)
        
        similarities['band_std_similarities'] = band_similarities
        
        # === SCORE GLOBAL PONDÉRÉ ===
        
        weights = {
            'spectral': 0.2,
            'mfcc': 0.25,
            'chroma': 0.2,
            'tonnetz': 0.15,
            'temporal': 0.1,
            'bands': 0.1
        }
        
        global_score = (
            weights['spectral'] * spectral_similarity +
            weights['mfcc'] * abs(mfcc_correlation) +
            weights['chroma'] * abs(chroma_correlation) +
            weights['tonnetz'] * abs(tonnetz_correlation) +
            weights['temporal'] * (tempo_similarity + rms_similarity) / 2 +
            weights['bands'] * np.mean(list(band_similarities.values()))
        )
        
        similarities['global_similarity_score'] = float(global_score)
        
        return similarities
    
    def dtw_similarity_analysis(self, features1, features2):
        """Analyse DTW pour séquences temporelles (si disponible)"""
        
        if not DTW_AVAILABLE:
            return {"dtw_available": False, "message": "DTW library not available"}
        
        try:
            # DTW sur MFCC (séquences temporelles)
            mfcc1 = np.array(features1['mfcc_features']['mfcc_means'])
            mfcc2 = np.array(features2['mfcc_features']['mfcc_means'])
            
            # Distance DTW
            dtw_distance = dtw.distance(mfcc1, mfcc2)
            dtw_similarity = 1 / (1 + dtw_distance)
            
            return {
                "dtw_available": True,
                "dtw_distance": float(dtw_distance),
                "dtw_similarity": float(dtw_similarity)
            }
            
        except Exception as e:
            log_error(f"Erreur DTW: {e}")
            return {"dtw_available": False, "error": str(e)}
    
    def comprehensive_comparison(self, audio1, audio2, comparison_name="Advanced Multi-Feature Comparison", 
                                track1_name="Audio 1", track2_name="Audio 2"):
        """Comparaison complète multi-features"""
        
        print(f"\n🚀 ANALYSE MULTI-FEATURES AVANCÉE: {comparison_name}")
        print("=" * 80)
        print(f"📁 MORCEAUX COMPARÉS:")
        print(f"   🎵 Track A: {track1_name}")
        print(f"   🎵 Track B: {track2_name}")
        print("-" * 80)
        
        # Extraction des features
        print("📊 Extraction features audio 1...")
        features1 = self.extract_comprehensive_features(audio1)
        
        print("📊 Extraction features audio 2...")
        features2 = self.extract_comprehensive_features(audio2)
        
        # Calcul similarités
        print("🔍 Calcul similarités multi-dimensionnelles...")
        similarities = self.calculate_multi_feature_similarity(features1, features2)
        
        # Analyse DTW optionnelle
        dtw_results = self.dtw_similarity_analysis(features1, features2)
        
        # Résultats consolidés
        results = {
            'comparison_name': comparison_name,
            'track1_name': track1_name,
            'track2_name': track2_name,
            'features_track1': features1,
            'features_track2': features2,
            'similarity_analysis': similarities,
            'dtw_analysis': dtw_results,
            'analysis_method': 'advanced_multi_feature_2025'
        }
        
        # Affichage résultats
        self._display_comparison_results(similarities, features1, features2, track1_name, track2_name)
        
        return results
    
    def _display_comparison_results(self, similarities, features1, features2, track1_name, track2_name):
        """Affiche résultats de comparaison formatés"""
        
        print(f"\n📋 RÉSULTATS DE SIMILARITÉ")
        print("-" * 50)
        print(f"🎵 Similarité MFCC (timbrale): {similarities['mfcc_similarity']:.3f}")
        print(f"🎶 Similarité Chroma (harmonique): {similarities['chroma_similarity']:.3f}")
        print(f"🔊 Similarité Spectrale: {similarities['spectral_similarity']:.3f}")
        print(f"⏱️  Similarité Tempo: {similarities['tempo_similarity']:.3f}")
        print(f"🎯 SCORE GLOBAL: {similarities['global_similarity_score']:.3f}")
        
        print(f"\n📊 ÉCARTS-TYPES PAR BANDE:")
        print(f"{'Bande':>12} | {track1_name:<15} | {track2_name:<15} | Similarité")
        print("-" * 65)
        for band_name, similarity in similarities['band_std_similarities'].items():
            std1 = features1['band_statistics'][band_name]['energy_std']
            std2 = features2['band_statistics'][band_name]['energy_std']
            print(f"{band_name:>12} | {std1:<15.3f} | {std2:<15.3f} | {similarity:.3f}")

def demo_advanced_analysis():
    """Démonstration complète de l'analyse multi-features"""
    
    if not DEPENDENCIES_OK:
        print("❌ Dépendances manquantes pour la démo avancée")
        return
    
    print("🧪 DÉMONSTRATION ANALYSE MULTI-FEATURES AVANCÉE")
    print("=" * 60)
    
    analyzer = AdvancedMultiFeatureAnalyzer()
    
    try:
        # Chargement des fichiers
        audio1, sr = librosa.load("stems_renoise/master.wav", sr=None)
        audio2, sr = librosa.load("stems_renoise/reference_05 Tunox.mp3", sr=None)
        
        # Limitation pour performance
        duration = min(len(audio1), len(audio2), sr * 30)
        audio1 = audio1[:duration]
        audio2 = audio2[:duration]
        
        # Analyse complète
        results = analyzer.comprehensive_comparison(
            audio1, audio2,
            "Master vs Reference (Multi-Features 2025)",
            "Master (stems_renoise)", "Reference (Tunox)"
        )
        
        # Sauvegarde
        output_file = "advanced_multi_feature_comparison.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Analyse complète sauvegardée: {output_file}")
        
    except Exception as e:
        log_error(f"Erreur dans demo_advanced_analysis: {e}")
        print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    demo_advanced_analysis()