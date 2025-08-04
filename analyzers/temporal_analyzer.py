#!/usr/bin/env python3
"""
Analyseur Temporel Audio - Timeline avec Pic, RMS, Variance, Écart-type
Analyse par fenêtres temporelles pour visualiser l'évolution dynamique
"""
import wave
import numpy as np
import json
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime
import struct
import subprocess
import os
from .base_analyzer import BaseAnalyzer

class TemporalAnalyzer(BaseAnalyzer):
    def __init__(self, window_size_ms=100):
        """
        window_size_ms: Taille de la fenêtre d'analyse en millisecondes
        """
        super().__init__(analyzer_name="temporal_analyzer", version="1.0")
        self.window_size_ms = window_size_ms
        
    def load_audio(self, filepath):
        """Charge un fichier audio (WAV ou MP3 via conversion)"""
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
                temp_wav.unlink()  # Supprime le fichier temporaire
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
            
            # Lecture des données
            frames = wav.readframes(n_frames)
            
            # Conversion en numpy array
            if sample_width == 1:
                dtype = np.uint8
                data = np.frombuffer(frames, dtype=dtype)
                data = (data - 128) / 128.0  # Conversion en float [-1, 1]
            elif sample_width == 2:
                dtype = np.int16
                data = np.frombuffer(frames, dtype=dtype)
                data = data / 32768.0  # Conversion en float [-1, 1]
            else:
                raise ValueError(f"Sample width {sample_width} non supporté")
            
            # Reshape pour avoir channels x samples
            if channels > 1:
                data = data.reshape(-1, channels)
                # Conversion en mono (moyenne des canaux)
                data = np.mean(data, axis=1)
                
            return data, framerate
    
    def analyze_temporal(self, audio_data, sample_rate):
        """Analyse temporelle par fenêtres"""
        # Calcul du nombre d'échantillons par fenêtre
        window_samples = int(sample_rate * self.window_size_ms / 1000)
        
        # Nombre de fenêtres
        n_windows = len(audio_data) // window_samples
        
        # Initialisation des résultats
        results = {
            'time_ms': [],
            'peak': [],
            'rms': [],
            'variance': [],
            'std_dev': [],
            'dynamic_range': []
        }
        
        # Analyse par fenêtre
        for i in range(n_windows):
            start_idx = i * window_samples
            end_idx = start_idx + window_samples
            window_data = audio_data[start_idx:end_idx]
            
            # Temps en millisecondes
            time_ms = (start_idx / sample_rate) * 1000
            results['time_ms'].append(time_ms)
            
            # Valeur pic (absolue)
            peak = np.max(np.abs(window_data))
            results['peak'].append(peak)
            
            # RMS (Root Mean Square)
            rms = np.sqrt(np.mean(window_data**2))
            results['rms'].append(rms)
            
            # Variance
            variance = np.var(window_data)
            results['variance'].append(variance)
            
            # Écart-type
            std_dev = np.std(window_data)
            results['std_dev'].append(std_dev)
            
            # Plage dynamique (ratio peak/RMS)
            dynamic_range = peak / rms if rms > 0 else 0
            results['dynamic_range'].append(dynamic_range)
        
        # Calcul des statistiques globales
        results['global_stats'] = {
            'peak_max': float(np.max(results['peak'])),
            'peak_mean': float(np.mean(results['peak'])),
            'rms_mean': float(np.mean(results['rms'])),
            'rms_max': float(np.max(results['rms'])),
            'variance_mean': float(np.mean(results['variance'])),
            'std_dev_mean': float(np.mean(results['std_dev'])),
            'dynamic_range_mean': float(np.mean(results['dynamic_range'])),
            'duration_ms': results['time_ms'][-1] if results['time_ms'] else 0,
            'window_size_ms': self.window_size_ms,
            'sample_rate': sample_rate
        }
        
        return results
    
    def plot_timeline(self, results, output_path=None, title="Analyse Temporelle Audio"):
        """Génère les graphiques temporels"""
        fig, axes = plt.subplots(5, 1, figsize=(14, 12), sharex=True)
        fig.suptitle(title, fontsize=16)
        
        time_seconds = [t/1000 for t in results['time_ms']]
        
        # 1. Valeurs Pic
        axes[0].plot(time_seconds, results['peak'], color='red', linewidth=1)
        axes[0].set_ylabel('Pic (Amplitude)')
        axes[0].grid(True, alpha=0.3)
        axes[0].set_ylim(0, 1.1)
        
        # 2. RMS
        axes[1].plot(time_seconds, results['rms'], color='blue', linewidth=1)
        axes[1].set_ylabel('RMS')
        axes[1].grid(True, alpha=0.3)
        axes[1].set_ylim(0, max(results['rms']) * 1.1 if results['rms'] else 1)
        
        # 3. Variance
        axes[2].plot(time_seconds, results['variance'], color='green', linewidth=1)
        axes[2].set_ylabel('Variance')
        axes[2].grid(True, alpha=0.3)
        
        # 4. Écart-type
        axes[3].plot(time_seconds, results['std_dev'], color='purple', linewidth=1)
        axes[3].set_ylabel('Écart-type')
        axes[3].grid(True, alpha=0.3)
        
        # 5. Plage Dynamique (Peak/RMS)
        axes[4].plot(time_seconds, results['dynamic_range'], color='orange', linewidth=1)
        axes[4].set_ylabel('Plage Dynamique')
        axes[4].set_xlabel('Temps (secondes)')
        axes[4].grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if output_path:
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            print(f"✅ Graphique sauvegardé: {output_path}")
        
        return fig
    
    def _assess_quality(self, stats):
        """Évalue la qualité audio basée sur les statistiques"""
        issues = []
        
        if stats['peak_max'] < 0.1:
            issues.append("Niveau très faible")
        elif stats['peak_max'] > 0.99:
            issues.append("Risque de clipping")
            
        if stats['dynamic_range_mean'] < 1.5:
            issues.append("Dynamique très compressée")
        elif stats['dynamic_range_mean'] > 10:
            issues.append("Dynamique excessive")
            
        if stats['rms_mean'] < 0.05:
            issues.append("Signal trop faible")
            
        return {
            'status': 'good' if not issues else 'warning',
            'issues': issues
        }
    
    def analyze(self, audio_file_path):
        """Analyse complète d'un fichier audio"""
        filepath = Path(audio_file_path)
        
        if not filepath.exists():
            raise FileNotFoundError(f"Fichier non trouvé: {filepath}")
        
        # Chargement audio
        print("   📊 Chargement de l'audio...")
        audio_data, sample_rate = self.load_audio(filepath)
        
        # Analyse
        print("   🔍 Analyse temporelle en cours...")
        results = self.analyze_temporal(audio_data, sample_rate)
        
        # Création des métadonnées standardisées
        metadata = self.create_metadata(
            audio_file_path,
            parameters={'window_size_ms': self.window_size_ms}
        )
        
        # Création du summary
        summary = {
            'duration_seconds': results['global_stats']['duration_ms'] / 1000,
            'peak_max': results['global_stats']['peak_max'],
            'rms_mean': results['global_stats']['rms_mean'],
            'dynamic_range_mean': results['global_stats']['dynamic_range_mean'],
            'quality_assessment': self._assess_quality(results['global_stats'])
        }
        
        # Hints de visualisation
        visualization_hints = {
            'chart_type': 'multi_line_temporal',
            'recommended_display': '5 graphiques temporels synchronisés (peak, rms, variance, std_dev, dynamic_range)',
            'interactive_features': ['zoom', 'pan', 'cursor_values']
        }
        
        # Format standardisé
        return self.format_results(
            raw_results=results,
            metadata=metadata,
            summary=summary,
            visualization_hints=visualization_hints
        )


def main():
    """Test de l'analyseur temporel"""
    analyzer = TemporalAnalyzer(window_size_ms=100)  # Fenêtres de 100ms
    
    # Test avec des fichiers du projet
    test_files = [
        "stems_renoise/SB_01_kick.wav",
        "stems_renoise/reference_05 Tunox.mp3"
    ]
    
    for filepath in test_files:
        filepath = Path(filepath)
        if filepath.exists():
            try:
                print(f"\n{'='*60}")
                analyzer.analyze_file(filepath)
            except Exception as e:
                print(f"❌ Erreur avec {filepath}: {e}")
        else:
            print(f"⚠️ Fichier non trouvé: {filepath}")


if __name__ == "__main__":
    main()