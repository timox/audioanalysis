#!/usr/bin/env python3
"""
Détecteur de parasites cachés et bruits inaudibles persistants
Identifie les problèmes plus subtils que les pistes fantômes évidentes
"""

import numpy as np
import librosa
from pathlib import Path
import matplotlib.pyplot as plt
from scipy import signal
from scipy.fft import fft, fftfreq
from collections import defaultdict

class ParasiteDetector:
    """Détecteur spécialisé dans les parasites cachés"""
    
    def __init__(self, audio_file, noise_floor_db=-70):
        self.audio_file = audio_file
        self.y, self.sr = librosa.load(audio_file, sr=None)
        self.duration = len(self.y) / self.sr
        self.noise_floor_db = noise_floor_db
        
    def detect_persistent_noise(self, continuity_threshold=0.8, min_duration=10.0):
        """Détecte les bruits persistants inaudibles qui peuvent causer des interférences"""
        
        issues = []
        
        # Analyse par fenêtres courtes pour détecter la persistance
        window_size = int(0.5 * self.sr)  # 0.5s
        hop_size = window_size // 4
        
        times = []
        rms_values = []
        spectral_profiles = []
        
        for i in range(0, len(self.y) - window_size, hop_size):
            segment = self.y[i:i + window_size]
            
            # RMS du segment
            rms = np.sqrt(np.mean(segment**2))
            rms_db = 20 * np.log10(rms + 1e-10)
            
            times.append(i / self.sr)
            rms_values.append(rms_db)
            
            # Profil spectral pour détecter des fréquences constantes
            if len(segment) >= 512:
                spectrum = np.abs(fft(segment))
                freqs = fftfreq(len(segment), 1/self.sr)
                
                # Focus sur les basses et moyennes fréquences (plus problématiques)
                low_mid_mask = (freqs >= 20) & (freqs <= 5000)
                spectral_profiles.append(spectrum[low_mid_mask])
        
        times = np.array(times)
        rms_values = np.array(rms_values)
        
        # 1. Détection de bruit de fond persistant faible mais constant
        persistent_noise_mask = (rms_values > self.noise_floor_db + 10) & (rms_values < -40)
        
        if np.any(persistent_noise_mask):
            # Vérifier la continuité
            persistent_segments = self._find_continuous_segments(
                times, persistent_noise_mask, min_duration
            )
            
            for segment in persistent_segments:
                if segment['continuity'] > continuity_threshold:
                    # Analyse spectrale du bruit persistant
                    start_idx = int(segment['start'] * self.sr)
                    end_idx = int(segment['end'] * self.sr)
                    noise_segment = self.y[start_idx:end_idx]
                    
                    spectral_analysis = self._analyze_noise_spectrum(noise_segment)
                    
                    issues.append({
                        'type': 'persistent_noise',
                        'severity': self._assess_noise_severity(spectral_analysis, segment),
                        'start_time': segment['start'],
                        'end_time': segment['end'],
                        'duration': segment['duration'],
                        'continuity': segment['continuity'],
                        'avg_level': segment['avg_level'],
                        'spectral_signature': spectral_analysis,
                        'message': f"Bruit persistant {segment['duration']:.1f}s à {segment['avg_level']:.1f}dB",
                        'suggestion': self._suggest_noise_treatment(spectral_analysis)
                    })
        
        # 2. Détection de fréquences parasites fixes
        parasite_freqs = self._detect_parasite_frequencies(spectral_profiles, times)
        issues.extend(parasite_freqs)
        
        # 3. Détection de modulation involontaire (bruit 50Hz, etc.)
        modulation_issues = self._detect_unwanted_modulation()
        issues.extend(modulation_issues)
        
        return issues
    
    def _find_continuous_segments(self, times, mask, min_duration):
        """Trouve les segments continus de bruit"""
        segments = []
        
        if not np.any(mask):
            return segments
        
        # Trouver les transitions
        diff_mask = np.diff(mask.astype(int))
        starts = np.where(diff_mask == 1)[0] + 1
        ends = np.where(diff_mask == -1)[0]
        
        # Gérer les cas limites
        if mask[0]:
            starts = np.concatenate([[0], starts])
        if mask[-1]:
            ends = np.concatenate([ends, [len(mask) - 1]])
        
        for start_idx, end_idx in zip(starts, ends):
            start_time = times[start_idx]
            end_time = times[end_idx]
            duration = end_time - start_time
            
            if duration >= min_duration:
                # Calculer la continuité (pourcentage de temps avec bruit)
                segment_mask = mask[start_idx:end_idx+1]
                continuity = np.sum(segment_mask) / len(segment_mask)
                
                # Niveau moyen
                segment_rms = self._calculate_segment_rms(start_time, end_time)
                
                segments.append({
                    'start': start_time,
                    'end': end_time,
                    'duration': duration,
                    'continuity': continuity,
                    'avg_level': segment_rms
                })
        
        return segments
    
    def _calculate_segment_rms(self, start_time, end_time):
        """Calcule le RMS moyen d'un segment temporel"""
        start_idx = int(start_time * self.sr)
        end_idx = int(end_time * self.sr)
        segment = self.y[start_idx:end_idx]
        
        if len(segment) > 0:
            rms = np.sqrt(np.mean(segment**2))
            return 20 * np.log10(rms + 1e-10)
        return -100
    
    def _analyze_noise_spectrum(self, noise_segment):
        """Analyse le spectre du bruit pour identifier sa nature"""
        
        if len(noise_segment) < 1024:
            return {'type': 'unknown', 'dominant_freq': 0, 'spectral_peak_ratio': 0}
        
        # FFT du bruit
        spectrum = np.abs(fft(noise_segment))
        freqs = fftfreq(len(noise_segment), 1/self.sr)
        
        # Focus sur les fréquences positives
        positive_mask = freqs > 0
        spectrum = spectrum[positive_mask]
        freqs = freqs[positive_mask]
        
        # Analyse des pics
        peak_threshold = np.mean(spectrum) + 2 * np.std(spectrum)
        peaks = freqs[spectrum > peak_threshold]
        
        # Fréquence dominante
        dominant_idx = np.argmax(spectrum)
        dominant_freq = freqs[dominant_idx]
        
        # Ratio pic/moyenne (pour détecter les tonalités parasites)
        spectral_peak_ratio = spectrum[dominant_idx] / np.mean(spectrum)
        
        # Classification du type de bruit
        noise_type = self._classify_noise_type(dominant_freq, peaks, spectral_peak_ratio)
        
        return {
            'type': noise_type,
            'dominant_freq': dominant_freq,
            'spectral_peak_ratio': spectral_peak_ratio,
            'peak_frequencies': peaks[:5].tolist() if len(peaks) > 0 else [],
            'spectrum_flatness': self._calculate_spectral_flatness(spectrum)
        }
    
    def _classify_noise_type(self, dominant_freq, peaks, peak_ratio):
        """Classifie le type de bruit selon ses caractéristiques spectrales"""
        
        # Bruit secteur (50/60Hz et harmoniques)
        if any(abs(peak - 50) < 2 for peak in peaks) or any(abs(peak - 60) < 2 for peak in peaks):
            return 'mains_hum'  # Ronflette secteur
        
        # Bruit numérique (fréquences liées au sample rate)
        if any(abs(peak - self.sr/2) < 100 for peak in peaks):
            return 'digital_noise'
        
        # Bruit tonale pure (pic très marqué)
        if peak_ratio > 10:
            return 'tonal_noise'
        
        # Bruit large bande
        if peak_ratio < 3:
            return 'broadband_noise'
        
        # Bruit basse fréquence
        if dominant_freq < 100:
            return 'low_freq_rumble'
        
        # Bruit haute fréquence
        if dominant_freq > 8000:
            return 'high_freq_hiss'
        
        return 'unknown'
    
    def _calculate_spectral_flatness(self, spectrum):
        """Calcule la platitude spectrale (Wiener entropy)"""
        # Éviter les valeurs nulles
        spectrum_safe = spectrum + 1e-10
        
        # Moyenne géométrique / moyenne arithmétique
        geometric_mean = np.exp(np.mean(np.log(spectrum_safe)))
        arithmetic_mean = np.mean(spectrum_safe)
        
        return geometric_mean / arithmetic_mean
    
    def _assess_noise_severity(self, spectral_analysis, segment):
        """Évalue la sévérité du bruit selon ses caractéristiques"""
        
        severity_score = 0
        
        # Durée (plus c'est long, plus c'est grave)
        if segment['duration'] > 60:
            severity_score += 2
        elif segment['duration'] > 20:
            severity_score += 1
        
        # Continuité
        if segment['continuity'] > 0.9:
            severity_score += 2
        elif segment['continuity'] > 0.7:
            severity_score += 1
        
        # Type de bruit
        if spectral_analysis['type'] in ['mains_hum', 'tonal_noise']:
            severity_score += 2  # Très audibles en mastering
        elif spectral_analysis['type'] in ['digital_noise', 'low_freq_rumble']:
            severity_score += 1
        
        # Niveau
        if segment['avg_level'] > -50:
            severity_score += 1
        
        if severity_score >= 4:
            return 'high'
        elif severity_score >= 2:
            return 'medium'
        else:
            return 'low'
    
    def _suggest_noise_treatment(self, spectral_analysis):
        """Suggère un traitement selon le type de bruit"""
        
        noise_type = spectral_analysis['type']
        
        suggestions = {
            'mains_hum': "Filtre coupe-bande à 50/60Hz + harmoniques",
            'digital_noise': "Vérifier la chaîne numérique, dithering",
            'tonal_noise': f"EQ coupure étroite à {spectral_analysis['dominant_freq']:.0f}Hz",
            'broadband_noise': "Gate ou de-noise spectral",
            'low_freq_rumble': "High-pass progressif sous 80Hz",
            'high_freq_hiss': "Low-pass doux au-dessus de 16kHz",
            'unknown': "Analyse spectrale détaillée recommandée"
        }
        
        return suggestions.get(noise_type, "Traitement spécialisé requis")
    
    def _detect_parasite_frequencies(self, spectral_profiles, times):
        """Détecte les fréquences parasites constantes dans le temps"""
        
        if not spectral_profiles:
            return []
        
        issues = []
        
        # Moyennage temporel des spectres
        mean_spectrum = np.mean(spectral_profiles, axis=0)
        std_spectrum = np.std(spectral_profiles, axis=0)
        
        # Détection de pics anormalement stables
        stability_ratio = std_spectrum / (mean_spectrum + 1e-10)
        stable_mask = stability_ratio < 0.1  # Très peu de variation
        
        if np.any(stable_mask):
            # Fréquences correspondantes (approximatif)
            freq_resolution = 5000 / len(mean_spectrum)  # Approximation
            stable_freqs = np.where(stable_mask)[0] * freq_resolution + 20
            
            # Filtrage des fréquences significatives
            threshold = np.mean(mean_spectrum) + np.std(mean_spectrum)
            significant_stable = []
            
            for i, freq in enumerate(stable_freqs):
                if mean_spectrum[i] > threshold:
                    significant_stable.append(freq)
            
            if significant_stable:
                issues.append({
                    'type': 'parasite_frequencies',
                    'severity': 'medium',
                    'frequencies': significant_stable[:5],  # Top 5
                    'message': f"{len(significant_stable)} fréquences parasites constantes",
                    'suggestion': "EQ coupures multiples ou de-noise spectral"
                })
        
        return issues
    
    def _detect_unwanted_modulation(self):
        """Détecte les modulations involontaires (50Hz, alimentation, etc.)"""
        
        issues = []
        
        # Analyse de l'envelope RMS pour détecter des modulations
        rms_window = int(0.1 * self.sr)  # 100ms
        rms_envelope = []
        
        for i in range(0, len(self.y) - rms_window, rms_window // 4):
            segment = self.y[i:i + rms_window]
            rms = np.sqrt(np.mean(segment**2))
            rms_envelope.append(rms)
        
        if len(rms_envelope) < 20:
            return issues
        
        rms_envelope = np.array(rms_envelope)
        
        # Suppression de la composante continue
        rms_detrended = rms_envelope - np.mean(rms_envelope)
        
        # FFT de l'envelope pour détecter des modulations
        envelope_spectrum = np.abs(fft(rms_detrended))
        envelope_freqs = fftfreq(len(rms_detrended), rms_window / 4 / self.sr)
        
        # Focus sur les basses fréquences de modulation (0.1 à 100 Hz)
        mod_mask = (envelope_freqs > 0.1) & (envelope_freqs < 100)
        
        if np.any(mod_mask):
            mod_spectrum = envelope_spectrum[mod_mask]
            mod_freqs = envelope_freqs[mod_mask]
            
            # Détection de pics de modulation
            mod_threshold = np.mean(mod_spectrum) + 3 * np.std(mod_spectrum)
            significant_mods = mod_freqs[mod_spectrum > mod_threshold]
            
            if len(significant_mods) > 0:
                # Vérification des fréquences problématiques courantes
                problematic_mods = []
                
                for freq in significant_mods:
                    if abs(freq - 50) < 1 or abs(freq - 60) < 1:
                        problematic_mods.append(('secteur', freq))
                    elif abs(freq - 100) < 2 or abs(freq - 120) < 2:
                        problematic_mods.append(('harmonique_secteur', freq))
                    elif freq < 10:
                        problematic_mods.append(('basse_freq', freq))
                
                if problematic_mods:
                    issues.append({
                        'type': 'unwanted_modulation',
                        'severity': 'medium',
                        'modulations': problematic_mods,
                        'message': f"Modulations involontaires détectées: {len(problematic_mods)}",
                        'suggestion': "Vérifier l'alimentation et l'isolation des équipements"
                    })
        
        return issues

def analyze_all_tracks_for_parasites(tracks_folder):
    """Analyse complète de toutes les pistes pour détecter les parasites"""
    
    tracks_folder = Path(tracks_folder)
    audio_files = list(tracks_folder.glob("*.wav"))
    
    if not audio_files:
        print("❌ Aucun fichier audio trouvé")
        return
    
    print("🔍 DÉTECTION DE PARASITES CACHÉS")
    print("=" * 50)
    print(f"📁 Analyse de {len(audio_files)} pistes...")
    
    all_issues = {}
    parasite_summary = {
        'persistent_noise': [],
        'parasite_frequencies': [],
        'unwanted_modulation': [],
        'clean_tracks': []
    }
    
    for audio_file in audio_files:
        track_name = audio_file.stem
        print(f"\n🔬 {track_name[:40]}...")
        
        try:
            detector = ParasiteDetector(str(audio_file))
            issues = detector.detect_persistent_noise()
            
            if issues:
                all_issues[track_name] = issues
                
                for issue in issues:
                    issue_type = issue['type']
                    if issue_type in parasite_summary:
                        parasite_summary[issue_type].append((track_name, issue))
                
                print(f"  ⚠️  {len(issues)} problème(s) détecté(s)")
                for issue in issues:
                    print(f"    • {issue['type']}: {issue['message']}")
            else:
                parasite_summary['clean_tracks'].append(track_name)
                print(f"  ✅ Aucun parasite détecté")
            
        except Exception as e:
            print(f"  ❌ Erreur: {e}")
            continue
    
    # Résumé global
    print(f"\n📊 RÉSUMÉ GLOBAL DES PARASITES")
    print("=" * 40)
    
    if parasite_summary['persistent_noise']:
        print(f"\n🔊 BRUITS PERSISTANTS ({len(parasite_summary['persistent_noise'])}):")
        for track_name, issue in parasite_summary['persistent_noise']:
            print(f"  • {track_name[:30]}...")
            print(f"    Durée: {issue['duration']:.1f}s, Niveau: {issue['avg_level']:.1f}dB")
            print(f"    Type: {issue['spectral_signature']['type']}")
            print(f"    💡 {issue['suggestion']}")
    
    if parasite_summary['parasite_frequencies']:
        print(f"\n📡 FRÉQUENCES PARASITES ({len(parasite_summary['parasite_frequencies'])}):")
        for track_name, issue in parasite_summary['parasite_frequencies']:
            print(f"  • {track_name[:30]}...")
            print(f"    Fréquences: {issue['frequencies'][:3]}Hz...")
            print(f"    💡 {issue['suggestion']}")
    
    if parasite_summary['unwanted_modulation']:
        print(f"\n📳 MODULATIONS INVOLONTAIRES ({len(parasite_summary['unwanted_modulation'])}):")
        for track_name, issue in parasite_summary['unwanted_modulation']:
            print(f"  • {track_name[:30]}...")
            print(f"    Modulations: {[f'{t}@{f:.1f}Hz' for t, f in issue['modulations']]}")
            print(f"    💡 {issue['suggestion']}")
    
    print(f"\n✅ PISTES PROPRES ({len(parasite_summary['clean_tracks'])}):")
    for track_name in parasite_summary['clean_tracks'][:5]:
        print(f"  • {track_name[:40]}...")
    if len(parasite_summary['clean_tracks']) > 5:
        print(f"  ... et {len(parasite_summary['clean_tracks']) - 5} autres")
    
    # Recommandations prioritaires
    print(f"\n🎯 ACTIONS PRIORITAIRES:")
    
    high_priority = []
    for track_name, issues in all_issues.items():
        for issue in issues:
            if issue['severity'] == 'high':
                high_priority.append((track_name, issue))
    
    if high_priority:
        print("  🚨 URGENT:")
        for track_name, issue in high_priority[:3]:
            print(f"    • {track_name}: {issue['message']}")
            print(f"      → {issue['suggestion']}")
    else:
        print("  ✅ Aucun problème urgent détecté")
    
    return all_issues, parasite_summary

if __name__ == "__main__":
    # Test sur le dossier stems
    analyze_all_tracks_for_parasites("./stems_renoise")