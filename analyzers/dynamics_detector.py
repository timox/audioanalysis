#!/usr/bin/env python3
"""
Détecteur de Traitement Dynamique - Clipper vs Limiter
Analyse les signatures caractéristiques de chaque traitement
"""
import numpy as np
from scipy import signal
from pathlib import Path
import json
import matplotlib.pyplot as plt
from .base_analyzer import BaseAnalyzer
import wave
import subprocess

class DynamicsDetector(BaseAnalyzer):
    def __init__(self):
        super().__init__(analyzer_name="dynamics_detector", version="1.0")
        self.threshold_clip_ratio = 0.98  # Seuil pour détecter un plateau de clipping
        self.window_ms = 10  # Fenêtre d'analyse en ms
        
    def detect_clipping(self, audio_data, sample_rate):
        """Détecte les signatures de clipping (hard et soft)"""
        results = {
            'hard_clip_detected': False,
            'soft_clip_detected': False,
            'clip_ratio': 0,
            'plateau_count': 0,
            'plateau_locations': [],
            'harmonics_thd': 0,
            'flat_top_duration_ms': []
        }
        
        # Normalisation pour analyse
        audio_norm = audio_data / np.max(np.abs(audio_data))
        
        # 1. Détection des plateaux (hard clipping)
        threshold = self.threshold_clip_ratio
        clipped_samples = np.abs(audio_norm) > threshold
        
        # Comptage des échantillons consécutifs au plateau
        if np.any(clipped_samples):
            # Détection des séquences de plateaux
            diff = np.diff(np.concatenate(([False], clipped_samples, [False])).astype(int))
            starts = np.where(diff == 1)[0]
            ends = np.where(diff == -1)[0]
            
            # Durée des plateaux
            plateau_durations = ends - starts
            plateau_durations_ms = (plateau_durations / sample_rate) * 1000
            
            results['plateau_count'] = len(starts)
            results['flat_top_duration_ms'] = plateau_durations_ms.tolist()
            results['clip_ratio'] = np.sum(clipped_samples) / len(audio_norm)
            
            # Hard clip si plateaux > 1ms
            if np.any(plateau_durations_ms > 1):
                results['hard_clip_detected'] = True
                
            # Soft clip si plateaux courts mais nombreux
            elif len(starts) > 10 and np.mean(plateau_durations_ms) < 0.5:
                results['soft_clip_detected'] = True
        
        # 2. Analyse harmonique (THD - Total Harmonic Distortion)
        # Les clippers génèrent des harmoniques impaires caractéristiques
        results['harmonics_thd'] = self._calculate_thd(audio_norm, sample_rate)
        
        # 3. Analyse de la forme d'onde aux pics
        results['waveform_symmetry'] = self._analyze_peak_symmetry(audio_norm)
        
        return results
    
    def detect_limiting(self, audio_data, sample_rate):
        """Détecte les signatures de limiting"""
        results = {
            'limiting_detected': False,
            'pumping_score': 0,
            'gain_reduction_events': 0,
            'envelope_correlation': 0,
            'attack_time_ms': None,
            'release_time_ms': None,
            'compression_artifacts': []
        }
        
        # 1. Analyse de l'enveloppe RMS
        window_samples = int(sample_rate * self.window_ms / 1000)
        rms_envelope = self._compute_rms_envelope(audio_data, window_samples)
        
        # 2. Détection du "pumping" (respiration)
        # Corrélation entre les pics et les baisses de gain suivantes
        peaks = self._find_peaks(audio_data, sample_rate)
        
        if len(peaks) > 1:
            # Analyse de la réduction de gain après chaque pic
            gain_reductions = []
            for peak_idx in peaks:
                if peak_idx + window_samples < len(rms_envelope):
                    pre_peak = rms_envelope[max(0, peak_idx-window_samples):peak_idx]
                    post_peak = rms_envelope[peak_idx:peak_idx+window_samples*5]
                    
                    if len(pre_peak) > 0 and len(post_peak) > 0:
                        gain_drop = np.mean(pre_peak) - np.min(post_peak)
                        if gain_drop > 0.1:  # Seuil de détection
                            gain_reductions.append(gain_drop)
            
            results['gain_reduction_events'] = len(gain_reductions)
            results['pumping_score'] = np.mean(gain_reductions) if gain_reductions else 0
            
            # Limiting détecté si pumping significatif
            if results['pumping_score'] > 0.2:
                results['limiting_detected'] = True
        
        # 3. Analyse temporelle (attack/release)
        if results['limiting_detected']:
            results['attack_time_ms'], results['release_time_ms'] = \
                self._estimate_time_constants(audio_data, rms_envelope, sample_rate)
        
        # 4. Corrélation entre signal et enveloppe
        # Un limiter crée une forte corrélation inverse
        if len(audio_data) == len(rms_envelope):
            results['envelope_correlation'] = np.corrcoef(
                np.abs(audio_data), rms_envelope
            )[0, 1]
        
        return results
    
    def analyze(self, audio_file_path):
        """
        Analyse principale pour détecter clipper/limiter
        """
        # Chargement de l'audio
        audio_data, sample_rate = self._load_audio(audio_file_path)
        
        # Métadonnées
        metadata = self.create_metadata(
            audio_file_path,
            parameters={
                'threshold_clip_ratio': self.threshold_clip_ratio,
                'window_ms': self.window_ms
            }
        )
        
        # Analyse
        results = self._analyze_dynamics_signature(audio_data, sample_rate)
        
        # Summary
        summary = {
            'dominant_processing': results['dominant_processing'],
            'transparency_score': results['transparency_score'],
            'needs_attention': results['transparency_score'] < 70,
            'main_issues': self._get_main_issues(results)
        }
        
        # Visualization hints
        visualization_hints = {
            'chart_type': 'mixed_dynamics',
            'recommended_display': 'Forme d\'onde annotée + barres d\'intensité + score',
            'color_coding': {
                'hard_clip': 'red',
                'soft_clip': 'orange',
                'limiter': 'blue',
                'transparent': 'green'
            }
        }
        
        return self.format_results(
            raw_results=results,
            metadata=metadata,
            summary=summary,
            visualization_hints=visualization_hints
        )
    
    def _load_audio(self, filepath):
        """Charge un fichier audio (WAV ou MP3)"""
        filepath = Path(filepath)
        
        if filepath.suffix.lower() == '.mp3':
            # Conversion MP3 vers WAV temporaire
            temp_wav = filepath.with_suffix('.temp.wav')
            try:
                subprocess.run([
                    'ffmpeg', '-i', str(filepath), 
                    '-acodec', 'pcm_s16le', '-ar', '44100', '-ac', '2',
                    str(temp_wav), '-y'
                ], capture_output=True, check=True)
                
                data, sample_rate = self._load_wav(temp_wav)
                temp_wav.unlink()
                return data, sample_rate
                
            except subprocess.CalledProcessError as e:
                raise Exception(f"Erreur conversion MP3: {e}")
                
        elif filepath.suffix.lower() == '.wav':
            return self._load_wav(filepath)
        else:
            raise ValueError(f"Format non supporté: {filepath.suffix}")
    
    def _load_wav(self, filepath):
        """Charge un fichier WAV"""
        with wave.open(str(filepath), 'rb') as wav:
            channels = wav.getnchannels()
            sample_width = wav.getsampwidth()
            framerate = wav.getframerate()
            n_frames = wav.getnframes()
            
            frames = wav.readframes(n_frames)
            
            if sample_width == 2:
                data = np.frombuffer(frames, dtype=np.int16)
                data = data / 32768.0
            else:
                raise ValueError(f"Sample width {sample_width} non supporté")
            
            if channels > 1:
                data = data.reshape(-1, channels)
                data = np.mean(data, axis=1)
                
            return data, framerate
    
    def _analyze_dynamics_signature(self, audio_data, sample_rate):
        """Analyse complète de la signature dynamique"""
        # Détection clipping
        clip_results = self.detect_clipping(audio_data, sample_rate)
        
        # Détection limiting
        limit_results = self.detect_limiting(audio_data, sample_rate)
        
        # Analyse combinée
        combined_analysis = {
            'clipping': clip_results,
            'limiting': limit_results,
            'dominant_processing': 'none',
            'transparency_score': 100,  # 100 = transparent, 0 = très audible
            'recommendations': []
        }
        
        # Détermination du traitement dominant
        if clip_results['hard_clip_detected']:
            combined_analysis['dominant_processing'] = 'hard_clipper'
            combined_analysis['transparency_score'] -= 40
            combined_analysis['recommendations'].append(
                "Hard clipping détecté - Considérer un soft clipper plus doux"
            )
            
        elif clip_results['soft_clip_detected'] and not limit_results['limiting_detected']:
            combined_analysis['dominant_processing'] = 'soft_clipper'
            combined_analysis['transparency_score'] -= 10
            combined_analysis['recommendations'].append(
                "Soft clipping bien dosé - Préserve la dynamique"
            )
            
        elif limit_results['limiting_detected']:
            combined_analysis['dominant_processing'] = 'limiter'
            combined_analysis['transparency_score'] -= (limit_results['pumping_score'] * 100)
            
            if limit_results['pumping_score'] > 0.3:
                combined_analysis['recommendations'].append(
                    "Limiting excessif détecté - Réduire le gain ou augmenter le threshold"
                )
            else:
                combined_analysis['recommendations'].append(
                    "Limiting modéré - Considérer un soft clipper en amont pour réduire le travail"
                )
        
        # Score de transparence basé sur les artefacts
        if clip_results['harmonics_thd'] > 0.05:  # 5% THD
            combined_analysis['transparency_score'] -= 20
            
        return combined_analysis
    
    def _get_main_issues(self, results):
        """Extrait les problèmes principaux pour le summary"""
        issues = []
        
        if results['clipping']['hard_clip_detected']:
            issues.append("Hard clipping détecté")
        
        if results['limiting']['pumping_score'] > 0.3:
            issues.append("Pompage excessif du limiter")
            
        if results['transparency_score'] < 50:
            issues.append("Traitement très audible")
            
        return issues
    
    def _calculate_thd(self, audio_data, sample_rate):
        """Calcule le THD (Total Harmonic Distortion)"""
        # FFT pour analyse spectrale
        fft = np.fft.rfft(audio_data)
        freqs = np.fft.rfftfreq(len(audio_data), 1/sample_rate)
        
        # Trouve la fréquence fondamentale
        magnitude = np.abs(fft)
        fundamental_idx = np.argmax(magnitude[1:1000]) + 1  # Skip DC
        fundamental_mag = magnitude[fundamental_idx]
        
        if fundamental_mag == 0:
            return 0
        
        # Somme des harmoniques (2f, 3f, 4f, 5f)
        harmonic_sum = 0
        for harmonic in range(2, 6):
            harmonic_freq = freqs[fundamental_idx] * harmonic
            if harmonic_freq < sample_rate / 2:  # Nyquist
                harmonic_idx = np.argmin(np.abs(freqs - harmonic_freq))
                harmonic_sum += magnitude[harmonic_idx]**2
        
        # THD calculation
        thd = np.sqrt(harmonic_sum) / fundamental_mag
        return float(thd)
    
    def _analyze_peak_symmetry(self, audio_data):
        """Analyse la symétrie des pics (clipping affecte la symétrie)"""
        positive_peaks = audio_data[audio_data > 0.9]
        negative_peaks = np.abs(audio_data[audio_data < -0.9])
        
        if len(positive_peaks) > 0 and len(negative_peaks) > 0:
            symmetry_ratio = len(positive_peaks) / len(negative_peaks)
            return float(min(symmetry_ratio, 1/symmetry_ratio))  # 0-1, 1 = parfait
        return 1.0
    
    def _compute_rms_envelope(self, audio_data, window_size):
        """Calcule l'enveloppe RMS"""
        squared = audio_data**2
        window = np.ones(window_size) / window_size
        rms_squared = np.convolve(squared, window, mode='same')
        return np.sqrt(rms_squared)
    
    def _find_peaks(self, audio_data, sample_rate):
        """Trouve les pics significatifs"""
        threshold = np.max(np.abs(audio_data)) * 0.8
        distance = int(sample_rate * 0.1)  # 100ms minimum entre pics
        peaks, _ = signal.find_peaks(np.abs(audio_data), 
                                    height=threshold, 
                                    distance=distance)
        return peaks
    
    def _estimate_time_constants(self, audio_data, envelope, sample_rate):
        """Estime les temps d'attaque et release du limiter"""
        peaks = self._find_peaks(audio_data, sample_rate)
        
        if len(peaks) < 2:
            return None, None
        
        attack_times = []
        release_times = []
        
        for peak_idx in peaks[:10]:  # Analyse des 10 premiers pics
            # Attack time: temps pour atteindre la réduction max
            if peak_idx > 0:
                pre_peak_env = envelope[max(0, peak_idx-100):peak_idx]
                if len(pre_peak_env) > 0:
                    attack_samples = np.argmin(pre_peak_env)
                    attack_times.append(attack_samples / sample_rate * 1000)
            
            # Release time: temps pour revenir à 90% du niveau
            if peak_idx + 1000 < len(envelope):
                post_peak_env = envelope[peak_idx:peak_idx+1000]
                min_level = np.min(post_peak_env[:100])
                target_level = min_level + (envelope[peak_idx] - min_level) * 0.9
                
                recovery_idx = np.where(post_peak_env > target_level)[0]
                if len(recovery_idx) > 0:
                    release_samples = recovery_idx[0]
                    release_times.append(release_samples / sample_rate * 1000)
        
        attack_ms = np.median(attack_times) if attack_times else None
        release_ms = np.median(release_times) if release_times else None
        
        return attack_ms, release_ms
    
    def plot_dynamics_analysis(self, audio_data, analysis_results, output_path=None):
        """Visualise l'analyse dynamique"""
        fig, axes = plt.subplots(3, 1, figsize=(14, 10))
        
        # 1. Forme d'onde avec zones de traitement
        time = np.arange(len(audio_data)) / 44100  # Assume 44.1kHz
        axes[0].plot(time, audio_data, linewidth=0.5)
        axes[0].axhline(y=0.98, color='r', linestyle='--', label='Seuil Clipping')
        axes[0].axhline(y=-0.98, color='r', linestyle='--')
        axes[0].set_ylabel('Amplitude')
        axes[0].set_title('Forme d\'onde et détection de traitement')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        # 2. Indicateurs de traitement
        treatments = []
        values = []
        colors = []
        
        if analysis_results['clipping']['hard_clip_detected']:
            treatments.append('Hard Clip')
            values.append(analysis_results['clipping']['clip_ratio'] * 100)
            colors.append('red')
            
        if analysis_results['clipping']['soft_clip_detected']:
            treatments.append('Soft Clip')
            values.append(analysis_results['clipping']['clip_ratio'] * 100)
            colors.append('orange')
            
        if analysis_results['limiting']['limiting_detected']:
            treatments.append('Limiting')
            values.append(analysis_results['limiting']['pumping_score'] * 100)
            colors.append('blue')
            
        if treatments:
            axes[1].bar(treatments, values, color=colors)
            axes[1].set_ylabel('Intensité (%)')
            axes[1].set_title('Traitements Détectés')
            axes[1].grid(True, alpha=0.3)
        
        # 3. Score de transparence
        score = analysis_results['transparency_score']
        color = 'green' if score > 80 else 'orange' if score > 50 else 'red'
        axes[2].barh(['Transparence'], [score], color=color)
        axes[2].set_xlim(0, 100)
        axes[2].set_xlabel('Score (%)')
        axes[2].set_title(f'Score de Transparence: {score:.0f}%')
        
        # Recommandations
        if analysis_results['recommendations']:
            rec_text = '\n'.join(analysis_results['recommendations'])
            axes[2].text(0.02, 0.02, rec_text, transform=axes[2].transAxes,
                        bbox=dict(boxstyle="round,pad=0.5", facecolor="lightyellow"))
        
        plt.tight_layout()
        
        if output_path:
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            
        return fig