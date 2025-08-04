#!/usr/bin/env python3
"""
Détective d'automations fantômes - Localise précisément les modulations cachées
Identifie les moments exacts où les automations/LFO créent des problèmes
"""

import numpy as np
import librosa
from pathlib import Path
import matplotlib.pyplot as plt
from scipy import signal
from scipy.fft import fft, fftfreq
from datetime import datetime
import matplotlib
matplotlib.use('Agg')

class AutomationDetective:
    """Détecteur spécialisé pour localiser les automations problématiques"""
    
    def __init__(self, audio_file):
        self.audio_file = audio_file
        self.track_name = Path(audio_file).stem
        self.y, self.sr = librosa.load(audio_file, sr=None)
        self.duration = len(self.y) / self.sr
        
    def detect_automation_artifacts(self, precision_window=0.25):
        """Détecte et localise précisément les artifacts d'automation"""
        
        print(f"\n🔍 ANALYSE FINE: {self.track_name[:40]}...")
        
        # Analyse haute précision avec fenêtres courtes
        window_samples = int(precision_window * self.sr)
        hop_samples = window_samples // 8  # Overlap important pour précision
        
        times = []
        rms_envelope = []
        peak_envelope = []
        spectral_centroids = []
        
        # Collecte des données haute résolution
        for i in range(0, len(self.y) - window_samples, hop_samples):
            segment = self.y[i:i + window_samples]
            
            # Enveloppes temporelles
            rms = np.sqrt(np.mean(segment**2))
            peak = np.max(np.abs(segment))
            
            # Centroïde spectral (indicateur de changements timbraux)
            if len(segment) >= 512:
                centroid = librosa.feature.spectral_centroid(y=segment, sr=self.sr)[0][0]
            else:
                centroid = 0
            
            time_pos = i / self.sr
            times.append(time_pos)
            rms_envelope.append(20 * np.log10(rms + 1e-10))
            peak_envelope.append(20 * np.log10(peak + 1e-10))
            spectral_centroids.append(centroid)
        
        times = np.array(times)
        rms_envelope = np.array(rms_envelope)
        peak_envelope = np.array(peak_envelope)
        spectral_centroids = np.array(spectral_centroids)
        
        # Détection des automations par analyse des variations
        automation_events = []
        
        # 1. Détection d'automations de volume (RMS)
        volume_automations = self._detect_volume_automation(times, rms_envelope)
        automation_events.extend(volume_automations)
        
        # 2. Détection d'automations de filtre (centroïde spectral)
        filter_automations = self._detect_filter_automation(times, spectral_centroids)
        automation_events.extend(filter_automations)
        
        # 3. Détection de modulations rythmiques (patterns répétitifs)
        rhythmic_modulations = self._detect_rhythmic_modulation(times, rms_envelope)
        automation_events.extend(rhythmic_modulations)
        
        # 4. Détection de LFO résiduels
        lfo_artifacts = self._detect_lfo_artifacts(times, rms_envelope, spectral_centroids)
        automation_events.extend(lfo_artifacts)
        
        # Tri chronologique
        automation_events.sort(key=lambda x: x['start_time'])
        
        # Création du rapport temporel détaillé
        temporal_report = self._create_temporal_report(automation_events, times, rms_envelope)
        
        return {
            'track_name': self.track_name,
            'automation_events': automation_events,
            'temporal_data': {
                'times': times,
                'rms_envelope': rms_envelope,
                'peak_envelope': peak_envelope,
                'spectral_centroids': spectral_centroids
            },
            'temporal_report': temporal_report
        }
    
    def _detect_volume_automation(self, times, rms_envelope):
        """Détecte les automations de volume suspectes"""
        
        events = []
        
        # Calcul des variations de RMS
        rms_diff = np.diff(rms_envelope)
        time_diff = np.diff(times)
        rms_rate = rms_diff / (time_diff + 1e-10)  # dB/seconde
        
        # Détection de variations anormalement rapides
        rapid_changes = np.where(np.abs(rms_rate) > 5)[0]  # Plus de 5dB/s
        
        if len(rapid_changes) > 0:
            # Groupement des changements rapides
            change_groups = self._group_consecutive_indices(rapid_changes)
            
            for group in change_groups:
                start_idx = group[0]
                end_idx = group[-1] + 1
                
                if end_idx < len(times):
                    start_time = times[start_idx]
                    end_time = times[end_idx]
                    duration = end_time - start_time
                    
                    # Calcul de l'intensité du changement
                    rms_change = rms_envelope[end_idx] - rms_envelope[start_idx]
                    max_rate = np.max(np.abs(rms_rate[start_idx:end_idx]))
                    
                    if duration < 2.0:  # Changement rapide (< 2s)
                        events.append({
                            'type': 'volume_automation',
                            'subtype': 'rapid_change',
                            'start_time': start_time,
                            'end_time': end_time,
                            'duration': duration,
                            'rms_change': rms_change,
                            'max_rate': max_rate,
                            'severity': 'high' if max_rate > 15 else 'medium',
                            'message': f"Automation volume rapide: {rms_change:+.1f}dB en {duration:.2f}s",
                            'suggestion': "Vérifier l'automation de volume/gain dans Renoise"
                        })
        
        # Détection d'oscillations de volume (LFO sur volume)
        # Utilisation d'un filtre passe-haut pour isoler les variations
        if len(rms_envelope) > 20:
            # Suppression de la tendance générale
            rms_detrended = signal.detrend(rms_envelope)
            
            # Recherche d'oscillations périodiques
            if len(rms_detrended) > 100:
                autocorr = np.correlate(rms_detrended, rms_detrended, mode='full')
                autocorr = autocorr[len(autocorr)//2:]
                
                # Recherche de pics dans l'autocorrélation (périodicité)
                peaks, _ = signal.find_peaks(autocorr[10:], height=np.max(autocorr) * 0.3)
                
                if len(peaks) > 0:
                    # Calcul de la période dominante
                    peak_idx = peaks[0] + 10
                    period_samples = peak_idx
                    period_time = period_samples * np.mean(np.diff(times))
                    
                    if 0.1 <= period_time <= 10:  # Période entre 0.1s et 10s
                        oscillation_strength = np.std(rms_detrended)
                        
                        if oscillation_strength > 0.5:  # Oscillation significative
                            events.append({
                                'type': 'volume_automation',
                                'subtype': 'lfo_volume',
                                'start_time': times[0],
                                'end_time': times[-1],
                                'duration': self.duration,
                                'period': period_time,
                                'strength': oscillation_strength,
                                'severity': 'medium',
                                'message': f"LFO volume détecté: période {period_time:.2f}s",
                                'suggestion': "Vérifier les LFO assignés au volume/gain"
                            })
        
        return events
    
    def _detect_filter_automation(self, times, spectral_centroids):
        """Détecte les automations de filtre par analyse du centroïde spectral"""
        
        events = []
        
        if len(spectral_centroids) < 10:
            return events
        
        # Suppression des valeurs nulles
        valid_centroids = spectral_centroids[spectral_centroids > 0]
        valid_times = times[spectral_centroids > 0]
        
        if len(valid_centroids) < 10:
            return events
        
        # Normalisation log pour mieux détecter les variations relatives
        log_centroids = np.log10(valid_centroids + 1)
        centroid_diff = np.diff(log_centroids)
        time_diff = np.diff(valid_times)
        centroid_rate = centroid_diff / (time_diff + 1e-10)
        
        # Détection de variations spectrales rapides
        rapid_spectral_changes = np.where(np.abs(centroid_rate) > 0.5)[0]
        
        if len(rapid_spectral_changes) > 0:
            change_groups = self._group_consecutive_indices(rapid_spectral_changes)
            
            for group in change_groups:
                start_idx = group[0]
                end_idx = group[-1] + 1
                
                if end_idx < len(valid_times):
                    start_time = valid_times[start_idx]
                    end_time = valid_times[end_idx]
                    duration = end_time - start_time
                    
                    centroid_change = valid_centroids[end_idx] - valid_centroids[start_idx]
                    centroid_change_pct = (centroid_change / valid_centroids[start_idx]) * 100
                    
                    if duration < 3.0 and abs(centroid_change_pct) > 20:  # Changement > 20%
                        events.append({
                            'type': 'filter_automation',
                            'subtype': 'spectral_change',
                            'start_time': start_time,
                            'end_time': end_time,
                            'duration': duration,
                            'centroid_change': centroid_change,
                            'centroid_change_pct': centroid_change_pct,
                            'severity': 'medium',
                            'message': f"Automation filtre: {centroid_change_pct:+.0f}% en {duration:.2f}s",
                            'suggestion': "Vérifier les automations de filtre/EQ dans Renoise"
                        })
        
        # Détection d'oscillations spectrales (LFO sur filtre)
        if len(log_centroids) > 50:
            spectral_detrended = signal.detrend(log_centroids)
            spectral_std = np.std(spectral_detrended)
            
            if spectral_std > 0.05:  # Variation spectrale significative
                # Recherche de périodicité
                if len(spectral_detrended) > 100:
                    autocorr = np.correlate(spectral_detrended, spectral_detrended, mode='full')
                    autocorr = autocorr[len(autocorr)//2:]
                    
                    peaks, _ = signal.find_peaks(autocorr[5:], height=np.max(autocorr) * 0.4)
                    
                    if len(peaks) > 0:
                        peak_idx = peaks[0] + 5
                        period_time = peak_idx * np.mean(np.diff(valid_times))
                        
                        if 0.2 <= period_time <= 8:
                            events.append({
                                'type': 'filter_automation',
                                'subtype': 'lfo_filter',
                                'start_time': valid_times[0],
                                'end_time': valid_times[-1],
                                'duration': valid_times[-1] - valid_times[0],
                                'period': period_time,
                                'spectral_variation': spectral_std,
                                'severity': 'medium',
                                'message': f"LFO filtre détecté: période {period_time:.2f}s",
                                'suggestion': "Vérifier les LFO assignés aux filtres/EQ"
                            })
        
        return events
    
    def _detect_rhythmic_modulation(self, times, rms_envelope):
        """Détecte les modulations rythmiques non-musicales"""
        
        events = []
        
        if len(rms_envelope) < 50:
            return events
        
        # Analyse fréquentielle des variations RMS
        rms_detrended = signal.detrend(rms_envelope)
        
        if len(rms_detrended) >= 128:
            # FFT pour détecter les fréquences de modulation
            fft_rms = np.abs(fft(rms_detrended))
            fft_freqs = fftfreq(len(rms_detrended), np.mean(np.diff(times)))
            
            # Focus sur les basses fréquences de modulation (0.1 à 20 Hz)
            mod_mask = (fft_freqs > 0.1) & (fft_freqs < 20)
            
            if np.any(mod_mask):
                mod_spectrum = fft_rms[mod_mask]
                mod_freqs = fft_freqs[mod_mask]
                
                # Détection de pics significatifs
                threshold = np.mean(mod_spectrum) + 2 * np.std(mod_spectrum)
                peak_indices = np.where(mod_spectrum > threshold)[0]
                
                if len(peak_indices) > 0:
                    for peak_idx in peak_indices[:5]:  # Top 5 pics
                        freq = mod_freqs[peak_idx]
                        amplitude = mod_spectrum[peak_idx]
                        
                        # Classification du type de modulation
                        if 0.1 <= freq <= 2:
                            mod_type = "lente"
                            severity = "medium"
                        elif 2 < freq <= 8:
                            mod_type = "rythmique"
                            severity = "low"
                        else:
                            mod_type = "rapide"
                            severity = "low"
                        
                        events.append({
                            'type': 'rhythmic_modulation',
                            'subtype': mod_type,
                            'start_time': times[0],
                            'end_time': times[-1],
                            'duration': self.duration,
                            'frequency': freq,
                            'amplitude': amplitude,
                            'severity': severity,
                            'message': f"Modulation {mod_type} à {freq:.2f}Hz",
                            'suggestion': f"Vérifier les LFO/automation à {freq:.2f}Hz"
                        })
        
        return events
    
    def _detect_lfo_artifacts(self, times, rms_envelope, spectral_centroids):
        """Détection spécialisée des artifacts de LFO"""
        
        events = []
        
        # Recherche de signatures typiques de LFO
        # 1. Oscillations sinusoïdales dans l'envelope
        if len(rms_envelope) > 100:
            # Test sur différentes fenêtres temporelles
            window_sizes = [50, 100, 200]  # Différentes tailles de fenêtre
            
            for window_size in window_sizes:
                if len(rms_envelope) >= window_size:
                    for start_idx in range(0, len(rms_envelope) - window_size, window_size // 2):
                        end_idx = start_idx + window_size
                        
                        window_rms = rms_envelope[start_idx:end_idx]
                        window_times = times[start_idx:end_idx]
                        
                        # Test de sinusoïdalité
                        sinusoidality_score = self._test_sinusoidality(window_rms)
                        
                        if sinusoidality_score > 0.7:  # Très sinusoïdal
                            # Estimation de la fréquence
                            estimated_freq = self._estimate_frequency(window_rms, np.mean(np.diff(window_times)))
                            
                            if 0.1 <= estimated_freq <= 10:  # Fréquence typique de LFO
                                events.append({
                                    'type': 'lfo_artifact',
                                    'subtype': 'sinusoidal_envelope',
                                    'start_time': window_times[0],
                                    'end_time': window_times[-1],
                                    'duration': window_times[-1] - window_times[0],
                                    'estimated_frequency': estimated_freq,
                                    'sinusoidality_score': sinusoidality_score,
                                    'severity': 'high' if sinusoidality_score > 0.85 else 'medium',
                                    'message': f"LFO sinusoïdal détecté: {estimated_freq:.2f}Hz",
                                    'suggestion': "Désactiver/supprimer le LFO dans Renoise"
                                })
        
        return events
    
    def _group_consecutive_indices(self, indices, max_gap=3):
        """Groupe les indices consécutifs avec tolérance de gap"""
        if len(indices) == 0:
            return []
        
        groups = []
        current_group = [indices[0]]
        
        for i in range(1, len(indices)):
            if indices[i] - indices[i-1] <= max_gap:
                current_group.append(indices[i])
            else:
                groups.append(current_group)
                current_group = [indices[i]]
        
        groups.append(current_group)
        return groups
    
    def _test_sinusoidality(self, signal_data):
        """Test la ressemblance à une sinusoïde"""
        if len(signal_data) < 10:
            return 0
        
        # Normalisation
        signal_norm = (signal_data - np.mean(signal_data)) / (np.std(signal_data) + 1e-10)
        
        # Test sur différentes fréquences
        best_correlation = 0
        
        for freq_ratio in np.linspace(0.05, 0.5, 20):  # Fréquences testées
            t = np.linspace(0, 1, len(signal_norm))
            test_sin = np.sin(2 * np.pi * freq_ratio * len(signal_norm) * t)
            
            correlation = abs(np.corrcoef(signal_norm, test_sin)[0, 1])
            if not np.isnan(correlation):
                best_correlation = max(best_correlation, correlation)
        
        return best_correlation
    
    def _estimate_frequency(self, signal_data, dt):
        """Estime la fréquence dominante d'un signal"""
        if len(signal_data) < 10:
            return 0
        
        # FFT simple
        fft_signal = np.abs(fft(signal_data - np.mean(signal_data)))
        freqs = fftfreq(len(signal_data), dt)
        
        # Recherche du pic (fréquences positives seulement)
        positive_mask = freqs > 0
        if np.any(positive_mask):
            positive_fft = fft_signal[positive_mask]
            positive_freqs = freqs[positive_mask]
            
            peak_idx = np.argmax(positive_fft)
            return positive_freqs[peak_idx]
        
        return 0
    
    def _create_temporal_report(self, automation_events, times, rms_envelope):
        """Crée un rapport temporel détaillé"""
        
        # Division en tranches de 30 secondes
        time_slices = []
        slice_duration = 30.0
        
        num_slices = int(np.ceil(self.duration / slice_duration))
        
        for slice_idx in range(num_slices):
            start_time = slice_idx * slice_duration
            end_time = min((slice_idx + 1) * slice_duration, self.duration)
            
            # Événements dans cette tranche
            slice_events = [
                event for event in automation_events
                if event['start_time'] < end_time and event['end_time'] > start_time
            ]
            
            # Calcul de l'activité RMS moyenne
            time_mask = (times >= start_time) & (times < end_time)
            if np.any(time_mask):
                avg_rms = np.mean(rms_envelope[time_mask])
                rms_variation = np.std(rms_envelope[time_mask])
            else:
                avg_rms = -100
                rms_variation = 0
            
            time_slices.append({
                'slice_index': slice_idx,
                'start_time': start_time,
                'end_time': end_time,
                'events': slice_events,
                'avg_rms': avg_rms,
                'rms_variation': rms_variation,
                'event_count': len(slice_events)
            })
        
        return time_slices

def analyze_project_automations(tracks_folder, max_tracks=None):
    """Analyse les automations de tout le projet"""
    
    tracks_folder = Path(tracks_folder)
    audio_files = list(tracks_folder.glob("*.wav"))
    
    if max_tracks:
        audio_files = audio_files[:max_tracks]
    
    print("🕵️ DÉTECTIVE D'AUTOMATIONS FANTÔMES")
    print("=" * 50)
    print(f"📁 Analyse de {len(audio_files)} pistes...")
    
    all_results = []
    project_summary = {
        'total_tracks': len(audio_files),
        'tracks_with_automations': 0,
        'automation_types': {},
        'problematic_tracks': [],
        'timeline_report': []
    }
    
    for audio_file in audio_files:
        try:
            detective = AutomationDetective(str(audio_file))
            result = detective.detect_automation_artifacts()
            all_results.append(result)
            
            if result['automation_events']:
                project_summary['tracks_with_automations'] += 1
                
                # Comptage par type
                for event in result['automation_events']:
                    event_type = event['type']
                    if event_type not in project_summary['automation_types']:
                        project_summary['automation_types'][event_type] = 0
                    project_summary['automation_types'][event_type] += 1
                
                # Identification des pistes problématiques
                high_severity_events = [e for e in result['automation_events'] if e['severity'] == 'high']
                if high_severity_events:
                    project_summary['problematic_tracks'].append({
                        'track_name': result['track_name'],
                        'high_severity_count': len(high_severity_events),
                        'total_events': len(result['automation_events'])
                    })
        
        except Exception as e:
            print(f"  ❌ Erreur sur {audio_file.name}: {e}")
            continue
    
    # Génération du rapport final
    _generate_automation_report(all_results, project_summary, tracks_folder)
    
    return all_results, project_summary

def _generate_automation_report(all_results, project_summary, output_folder):
    """Génère le rapport final d'automations"""
    
    print(f"\n📋 RAPPORT D'AUTOMATIONS FANTÔMES")
    print("=" * 45)
    
    print(f"📊 Statistiques globales:")
    print(f"  • {project_summary['total_tracks']} pistes analysées")
    print(f"  • {project_summary['tracks_with_automations']} pistes avec automations détectées")
    
    if project_summary['automation_types']:
        print(f"\n🎛️ Types d'automations détectées:")
        for auto_type, count in project_summary['automation_types'].items():
            print(f"  • {auto_type}: {count} occurrences")
    
    if project_summary['problematic_tracks']:
        print(f"\n🚨 PISTES HAUTEMENT PROBLÉMATIQUES:")
        for track_info in project_summary['problematic_tracks'][:5]:
            print(f"  • {track_info['track_name'][:35]}...")
            print(f"    {track_info['high_severity_count']} problèmes critiques")
    
    # Recommandations par tranche temporelle
    print(f"\n⏰ TIMELINE DES PROBLÈMES (par tranches de 30s):")
    
    # Compilation des événements par tranche temporelle
    timeline_events = {}
    
    for result in all_results:
        if result['automation_events']:
            for event in result['automation_events']:
                # Calcul de la tranche de 30s
                time_slice = int(event['start_time'] // 30)
                
                if time_slice not in timeline_events:
                    timeline_events[time_slice] = []
                
                timeline_events[time_slice].append({
                    'track': result['track_name'][:20],
                    'type': event['type'],
                    'time': event['start_time'],
                    'message': event['message']
                })
    
    # Affichage des tranches les plus problématiques
    sorted_slices = sorted(timeline_events.items(), key=lambda x: len(x[1]), reverse=True)
    
    for slice_idx, events in sorted_slices[:10]:  # Top 10 tranches
        start_time = slice_idx * 30
        end_time = (slice_idx + 1) * 30
        print(f"\n  🕐 {start_time:3d}s-{end_time:3d}s ({len(events)} problèmes):")
        
        for event in events[:3]:  # Max 3 par tranche
            print(f"    • {event['track']}: {event['message']}")
        
        if len(events) > 3:
            print(f"    ... et {len(events) - 3} autres")
    
    # Sauvegarde du rapport détaillé
    report_file = output_folder / "automation_detective_report.txt"
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("RAPPORT DÉTECTEUR D'AUTOMATIONS FANTÔMES\n")
        f.write("=" * 40 + "\n\n")
        f.write(f"Généré le: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        for result in all_results:
            if result['automation_events']:
                f.write(f"PISTE: {result['track_name']}\n")
                f.write("-" * 40 + "\n")
                
                for event in result['automation_events']:
                    f.write(f"[{event['severity']}] {event['start_time']:.1f}s: {event['message']}\n")
                    f.write(f"  → {event['suggestion']}\n")
                
                f.write("\n")
    
    print(f"\n💾 Rapport détaillé sauvegardé: {report_file}")

if __name__ == "__main__":
    # Analyse complète de toutes les pistes
    analyze_project_automations("./stems_renoise", max_tracks=None)