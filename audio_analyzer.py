import librosa
import numpy as np
import matplotlib.pyplot as plt
from scipy import signal
import soundfile as sf
from scipy.stats import zscore, pearsonr
import pandas as pd
import os
import glob
from pathlib import Path
from scipy.fft import fft, fftfreq
import warnings

# Suppression des warnings pour une sortie plus propre
warnings.filterwarnings("ignore", category=RuntimeWarning)
warnings.filterwarnings("ignore", category=UserWarning)

class AudioAnalyzer:
    def __init__(self, audio_file):
        self.audio_file = audio_file
        self.y, self.sr = librosa.load(audio_file, sr=None)
        self.duration = len(self.y) / self.sr
        
    def analyze_dynamic_range_timeline(self, window_size=2.0):
        """Analyse la dynamique sur une timeline pour détecter les zones problématiques"""
        
        window_samples = int(window_size * self.sr)
        hop_samples = window_samples // 4
        
        times = []
        rms_values = []
        peak_values = []
        crest_factors = []
        
        for i in range(0, len(self.y) - window_samples, hop_samples):
            segment = self.y[i:i + window_samples]
            
            # Calculs par segment avec protection contre division par zéro
            rms = np.sqrt(np.mean(segment**2))
            peak = np.max(np.abs(segment))
            
            # Protection contre RMS = 0 (silence complet)
            if rms < 1e-10:
                crest = 0  # Silence = pas de crest factor
                rms_db = -60  # Silence à -60dB
            else:
                crest = 20 * np.log10(peak / rms)
                rms_db = 20 * np.log10(rms)
            
            peak_db = 20 * np.log10(peak + 1e-10)
            
            times.append(i / self.sr)
            rms_values.append(rms_db)
            peak_values.append(peak_db)
            crest_factors.append(crest)
        
        # Détection des anomalies avec protection
        crest_factors_valid = [cf for cf in crest_factors if not np.isnan(cf) and np.isfinite(cf)]
        rms_values_valid = [rms for rms in rms_values if not np.isnan(rms) and np.isfinite(rms)]
        
        if len(crest_factors_valid) > 3:  # Besoin d'au moins quelques valeurs
            crest_z = zscore(crest_factors_valid)
            rms_z = zscore(rms_values_valid) if len(rms_values_valid) > 3 else [0] * len(rms_values_valid)
        else:
            crest_z = [0] * len(crest_factors)
            rms_z = [0] * len(rms_values)
        
        problematic_zones = []
        for i, (time, crest_z_val, rms_z_val) in enumerate(zip(times, crest_z[:len(times)], rms_z[:len(times)])):
            if abs(crest_z_val) > 2 or abs(rms_z_val) > 2:
                # Vérification que les valeurs sont valides
                if i < len(crest_factors) and not np.isnan(crest_factors[i]):
                    problematic_zones.append({
                        'time': time,
                        'crest_factor': crest_factors[i],
                        'rms_db': rms_values[i] if i < len(rms_values) else -60,
                        'issue_type': 'low_dynamics' if crest_z_val < -2 else 'high_dynamics'
                    })
        
        return {
            'timeline': {
                'times': times,
                'rms_db': rms_values,
                'peak_db': peak_values,
                'crest_factors': crest_factors
            },
            'problematic_zones': problematic_zones,
            'global_dr': np.mean(crest_factors_valid) if crest_factors_valid else 0
        }
    
    def analyze_frequency_masking(self, n_bands=10):
        """Détecte les masquages fréquentiels qui nécessitent un traitement spécifique"""
        
        # Calcul du spectrogramme
        D = librosa.stft(self.y, n_fft=2048, hop_length=512)
        magnitude = np.abs(D)
        
        # Division en bandes fréquentielles
        freqs = librosa.fft_frequencies(sr=self.sr, n_fft=2048)
        
        # Bandes logarithmiques
        freq_bands = np.logspace(np.log10(80), np.log10(self.sr/2), n_bands)
        
        masking_issues = []
        
        for i in range(len(freq_bands) - 1):
            # Indices des fréquences dans cette bande
            freq_mask = (freqs >= freq_bands[i]) & (freqs < freq_bands[i+1])
            
            if np.any(freq_mask):
                band_magnitude = magnitude[freq_mask, :]
                
                # Énergie moyenne de la bande dans le temps
                band_energy = np.mean(band_magnitude, axis=0)
                
                # Détection de variations brutales (masquage)
                energy_diff = np.diff(20 * np.log10(band_energy + 1e-10))
                
                # Zones avec variations > 10dB
                large_variations = np.where(np.abs(energy_diff) > 10)[0]
                
                if len(large_variations) > 0:
                    for var_idx in large_variations:
                        time_pos = var_idx * 512 / self.sr
                        masking_issues.append({
                            'time': time_pos,
                            'freq_band': f"{freq_bands[i]:.0f}-{freq_bands[i+1]:.0f}Hz",
                            'energy_jump': energy_diff[var_idx],
                            'severity': 'high' if abs(energy_diff[var_idx]) > 15 else 'medium'
                        })
        
        return masking_issues
    
    def detect_pumping_artifacts(self, threshold_db=3.0, min_duration=0.1):
        """Détecte les artéfacts de pompage dus à la compression"""
        
        # RMS avec fenêtre très courte pour détecter le pompage
        frame_length = int(0.02 * self.sr)  # 20ms
        hop_length = frame_length // 4
        
        rms_short = librosa.feature.rms(
            y=self.y, 
            frame_length=frame_length, 
            hop_length=hop_length
        )[0]
        
        rms_db = 20 * np.log10(rms_short + 1e-10)
        times = librosa.frames_to_time(np.arange(len(rms_db)), sr=self.sr, hop_length=hop_length)
        
        # Détection des variations rapides
        rms_diff = np.diff(rms_db)
        
        # Recherche de cycles de pompage
        pumping_events = []
        i = 0
        while i < len(rms_diff) - 1:
            if abs(rms_diff[i]) > threshold_db:
                # Début d'un événement potentiel
                event_start = i
                event_duration = 0
                max_variation = abs(rms_diff[i])
                
                # Mesure de la durée et intensité
                j = i + 1
                while j < len(rms_diff) and abs(rms_diff[j]) > threshold_db/2:
                    event_duration = j - event_start
                    max_variation = max(max_variation, abs(rms_diff[j]))
                    j += 1
                
                time_duration = event_duration * hop_length / self.sr
                
                if time_duration >= min_duration:
                    pumping_events.append({
                        'time': times[event_start],
                        'duration': time_duration,
                        'intensity': max_variation,
                        'severity': 'high' if max_variation > 6 else 'medium'
                    })
                
                i = j
            else:
                i += 1
        
        return pumping_events
    
    def analyze_loudness_distribution(self):
        """Analyse la distribution de loudness pour optimiser le mastering"""
        
        # LUFS instantané (approximation)
        window_size = int(0.4 * self.sr)  # 400ms
        hop_size = window_size // 4
        
        lufs_values = []
        times = []
        
        for i in range(0, len(self.y) - window_size, hop_size):
            segment = self.y[i:i + window_size]
            
            # Filtre pré-emphasis simplifié
            # Dans un vrai calcul LUFS, il faudrait un filtre plus complexe
            b, a = signal.butter(2, 1681, btype='high', fs=self.sr)
            filtered = signal.filtfilt(b, a, segment)
            
            # Mean square avec pondération
            ms = np.mean(filtered**2)
            lufs_approx = -0.691 + 10 * np.log10(ms + 1e-10)
            
            lufs_values.append(lufs_approx)
            times.append(i / self.sr)
        
        lufs_values = np.array(lufs_values)
        
        # Statistiques
        lufs_integrated = np.mean(lufs_values)
        lufs_range = np.percentile(lufs_values, 95) - np.percentile(lufs_values, 10)
        
        # Détection des zones trop fortes/faibles
        quiet_zones = np.where(lufs_values < lufs_integrated - 6)[0]
        loud_zones = np.where(lufs_values > lufs_integrated + 3)[0]
        
        return {
            'lufs_integrated': lufs_integrated,
            'lufs_range': lufs_range,
            'timeline': {'times': times, 'lufs': lufs_values.tolist()},
            'quiet_zones': [{'time': times[i], 'lufs': lufs_values[i]} for i in quiet_zones],
            'loud_zones': [{'time': times[i], 'lufs': lufs_values[i]} for i in loud_zones]
        }
    
    def generate_mastering_recommendations(self):
        """Génère des recommandations basées sur l'analyse"""
        
        # Lancement des analyses
        dynamic_analysis = self.analyze_dynamic_range_timeline()
        masking_issues = self.analyze_frequency_masking()
        pumping_events = self.detect_pumping_artifacts()
        loudness_analysis = self.analyze_loudness_distribution()
        
        recommendations = []
        
        # Recommandations basées sur la dynamique
        if dynamic_analysis['global_dr'] < 8:
            recommendations.append({
                'type': 'dynamics',
                'severity': 'high',
                'message': 'Mix déjà très compressé - utiliser un mastering léger',
                'suggestion': 'Limiter à -1dB avec ratio faible, éviter la compression supplémentaire'
            })
        elif dynamic_analysis['global_dr'] > 20:
            recommendations.append({
                'type': 'dynamics',
                'severity': 'medium',
                'message': 'Mix très dynamique - compression douce recommandée',
                'suggestion': 'Compresseur multibande avec ratio 2:1 à 3:1'
            })
        
        # Recommandations loudness
        if loudness_analysis['lufs_integrated'] < -23:
            recommendations.append({
                'type': 'loudness',
                'severity': 'high',
                'message': 'Mix trop faible - nécessite plus de gain',
                'suggestion': f"Augmenter de {-23 - loudness_analysis['lufs_integrated']:.1f} LUFS"
            })
        
        # Recommandations masquage
        if len(masking_issues) > 5:
            recommendations.append({
                'type': 'frequency',
                'severity': 'medium',
                'message': 'Masquages fréquentiels détectés',
                'suggestion': 'EQ multibande ou de-esser selon les fréquences affectées'
            })
        
        # Recommandations pumping
        if len(pumping_events) > 0:
            recommendations.append({
                'type': 'compression',
                'severity': 'high',
                'message': 'Pompage détecté - éviter la compression agressive',
                'suggestion': 'Utiliser un compresseur avec attack/release plus lents'
            })
        
        return {
            'recommendations': recommendations,
            'detailed_analysis': {
                'dynamic_range': dynamic_analysis,
                'masking_issues': masking_issues,
                'pumping_events': pumping_events,
                'loudness_analysis': loudness_analysis
            }
        }

# Fonction d'analyse multi-pistes
class MultiTrackAnalyzer:
    def __init__(self, tracks_folder, expected_level_db=-12):
        self.tracks_folder = Path(tracks_folder)
        self.expected_level_db = expected_level_db
        self.track_analyses = {}
        self.problematic_tracks = []
        
    def analyze_all_tracks(self):
        """Analyse toutes les pistes du dossier"""
        
        # Recherche des fichiers audio
        audio_extensions = ['*.wav', '*.aiff', '*.flac', '*.mp3']
        audio_files = []
        
        for ext in audio_extensions:
            audio_files.extend(glob.glob(str(self.tracks_folder / ext)))
        
        if not audio_files:
            print(f"Aucun fichier audio trouvé dans {self.tracks_folder}")
            return None
        
        print(f"Analyse de {len(audio_files)} pistes...")
        
        for audio_file in audio_files:
            track_name = Path(audio_file).stem
            print(f"  Analyse: {track_name}")
            
            try:
                analyzer = AudioAnalyzer(audio_file)
                analysis = analyzer.generate_mastering_recommendations()
                
                # Ajout d'analyses spécifiques aux pistes individuelles
                track_specific = self._analyze_track_specific_issues(analyzer, track_name)
                analysis.update(track_specific)
                
                self.track_analyses[track_name] = analysis
                
            except Exception as e:
                print(f"    Erreur sur {track_name}: {e}")
                continue
        
        # Analyse comparative entre pistes
        self._analyze_track_interactions()
        
        return self.track_analyses
    
    def _analyze_track_specific_issues(self, analyzer, track_name):
        """Analyses spécifiques aux pistes individuelles"""
        
        # Vérification du niveau par rapport à -12dB
        peak_level = 20 * np.log10(np.max(np.abs(analyzer.y)) + 1e-10)
        rms_level = 20 * np.log10(np.sqrt(np.mean(analyzer.y**2)) + 1e-10)
        
        level_issues = []
        if peak_level > self.expected_level_db + 3:
            level_issues.append({
                'type': 'peak_too_high',
                'severity': 'high',
                'message': f"Peak à {peak_level:.1f}dB (attendu ~{self.expected_level_db}dB)",
                'suggestion': f"Réduire de {peak_level - self.expected_level_db:.1f}dB"
            })
        
        if rms_level < self.expected_level_db - 20:
            level_issues.append({
                'type': 'signal_too_quiet',
                'severity': 'medium', 
                'message': f"Signal très faible: RMS à {rms_level:.1f}dB",
                'suggestion': "Vérifier si la piste contribue vraiment au mix"
            })
        
        # Détection du type de contenu
        content_type = self._detect_content_type(analyzer)
        
        # Analyse de la densité spectrale
        spectral_issues = self._analyze_spectral_density(analyzer, content_type)
        
        # Détection des transitoires problématiques
        transient_issues = self._analyze_transients(analyzer, content_type)
        
        # Ajout d'analyses spécifiques aux samples
        sample_artifacts = self._analyze_sample_artifacts(analyzer, track_name)
        
        return {
            'track_name': track_name,
            'peak_level_db': peak_level,
            'rms_level_db': rms_level,
            'content_type': content_type,
            'level_issues': level_issues,
            'spectral_issues': spectral_issues,
            'transient_issues': transient_issues,
            'sample_artifacts': sample_artifacts  # Nouveau
        }
    
    def _analyze_sample_artifacts(self, analyzer, track_name):
        """Détecte les artifacts cachés dans les samples"""
        
        artifacts = []
        
        # 1. Détection DC Offset
        dc_offset = np.mean(analyzer.y)
        if abs(dc_offset) > 0.001:  # > 0.1%
            artifacts.append({
                'type': 'dc_offset',
                'severity': 'medium',
                'value': dc_offset,
                'message': f"DC offset de {dc_offset:.4f}",
                'suggestion': "High-pass à 20Hz ou correction DC"
            })
        
        # 2. Détection de clipping caché
        clipping_threshold = 0.95
        clipped_samples = np.sum(np.abs(analyzer.y) > clipping_threshold)
        if clipped_samples > 0:
            clipping_percentage = (clipped_samples / len(analyzer.y)) * 100
            artifacts.append({
                'type': 'hidden_clipping',
                'severity': 'high',
                'samples': clipped_samples,
                'percentage': clipping_percentage,
                'message': f"Clipping sur {clipping_percentage:.3f}% des échantillons",
                'suggestion': "Sample déjà dégradé - remplacer ou traiter en amont"
            })
        
        # 3. Détection de bruit de fond / hiss
        # Analyse des zones "silencieuses"
        rms_envelope = librosa.feature.rms(y=analyzer.y, frame_length=2048, hop_length=512)[0]
        silence_threshold = np.percentile(rms_envelope, 10)  # 10% plus faible
        
        silent_indices = rms_envelope < silence_threshold
        if np.any(silent_indices):
            # Analyse spectrale du "silence"
            silent_audio = analyzer.y[rms_envelope.flatten() < silence_threshold]
            if len(silent_audio) > analyzer.sr:  # Au moins 1 seconde
                noise_spectrum = np.abs(fft(silent_audio[:analyzer.sr]))
                freqs = fftfreq(analyzer.sr, 1/analyzer.sr)
                
                # Détection de bruit haute fréquence
                hf_energy = np.mean(noise_spectrum[freqs > 8000])
                total_energy = np.mean(noise_spectrum)
                
                if hf_energy > total_energy * 0.3:  # 30% de l'énergie en HF
                    artifacts.append({
                        'type': 'background_hiss',
                        'severity': 'medium',
                        'hf_ratio': hf_energy / total_energy,
                        'message': "Bruit de fond haute fréquence détecté",
                        'suggestion': "Gate ou de-noise, low-pass à 16kHz"
                    })
        
        return artifacts
    
    def _detect_content_type(self, analyzer):
        """Détecte le type de contenu (kick, snare, bass, lead, etc.)"""
        
        # Analyse spectrale pour classification
        S = np.abs(librosa.stft(analyzer.y))
        freqs = librosa.fft_frequencies(sr=analyzer.sr)
        
        # Énergie par bandes
        low_energy = np.mean(S[freqs < 250])      # Basses
        mid_energy = np.mean(S[(freqs >= 250) & (freqs < 2000)])  # Médiums  
        high_energy = np.mean(S[freqs >= 2000])   # Aigus
        
        total_energy = low_energy + mid_energy + high_energy
        
        if total_energy == 0:
            return "silence"
        
        # Ratios d'énergie
        low_ratio = low_energy / total_energy
        mid_ratio = mid_energy / total_energy
        high_ratio = high_energy / total_energy
        
        # Détection de transitoires
        onset_envelope = librosa.onset.onset_strength(y=analyzer.y, sr=analyzer.sr)
        onset_density = len(librosa.onset.onset_detect(y=analyzer.y, sr=analyzer.sr)) / analyzer.duration
        
        # Classification simple
        if low_ratio > 0.6 and onset_density > 0.5:
            return "kick/bass_drum"
        elif low_ratio > 0.5:
            return "bass/sub"
        elif high_ratio > 0.4 and onset_density > 2:
            return "hihat/cymbals"
        elif mid_ratio > 0.5 and onset_density > 1:
            return "snare/perc"
        elif high_ratio > 0.3:
            return "lead/melody" 
        elif onset_density < 0.1:
            return "pad/ambient"
        else:
            return "mixed/unknown"
    
    def _analyze_spectral_density(self, analyzer, content_type):
        """Analyse la densité spectrale selon le type de contenu"""
        
        issues = []
        
        # Calcul du spectrogramme
        S = np.abs(librosa.stft(analyzer.y, n_fft=2048))
        freqs = librosa.fft_frequencies(sr=analyzer.sr, n_fft=2048)
        
        # Détection des pics spectraux isolés (résonances)
        freq_means = np.mean(S, axis=1)
        freq_threshold = np.mean(freq_means) + 2 * np.std(freq_means)
        
        resonant_freqs = freqs[freq_means > freq_threshold]
        
        if len(resonant_freqs) > 0:
            issues.append({
                'type': 'spectral_resonance',
                'severity': 'medium',
                'frequencies': resonant_freqs[:5].tolist(),  # Top 5
                'message': f"Résonances détectées à {len(resonant_freqs)} fréquences",
                'suggestion': "EQ en coupure étroite sur ces fréquences"
            })
        
        return issues
    
    def _analyze_transients(self, analyzer, content_type):
        """Analyse les transitoires selon le type de contenu"""
        
        issues = []
        
        # Détection des transitoires
        onset_envelope = librosa.onset.onset_strength(y=analyzer.y, sr=analyzer.sr)
        onsets = librosa.onset.onset_detect(y=analyzer.y, sr=analyzer.sr, units='time')
        
        if len(onsets) == 0:
            return issues
        
        # Analyse de l'intensité des transitoires
        transient_intensities = []
        for onset_time in onsets:
            onset_sample = int(onset_time * analyzer.sr)
            
            # Fenêtre autour du transitoire
            start = max(0, onset_sample - int(0.01 * analyzer.sr))  # 10ms avant
            end = min(len(analyzer.y), onset_sample + int(0.05 * analyzer.sr))  # 50ms après
            
            if end > start:
                transient_segment = analyzer.y[start:end]
                intensity = np.max(np.abs(transient_segment))
                transient_intensities.append(intensity)
        
        return issues
    
    def _analyze_track_interactions(self):
        """Analyse les interactions problématiques entre pistes"""
        
        print("\n--- ANALYSE DES INTERACTIONS ENTRE PISTES ---")
        
        # Recherche de conflits spectraux
        self._find_spectral_conflicts()
        
        # Détection de pistes problématiques globales
        self._identify_problematic_tracks()
        
        # Analyse de balance générale
        self._analyze_overall_balance()
    
    def _find_spectral_conflicts(self):
        """Trouve les conflits spectraux entre pistes"""
        
        conflicts = []
        track_names = list(self.track_analyses.keys())
        
        print(f"  Analyse de {len(track_names)} pistes pour conflits spectraux")
        
        return conflicts
    
    def _identify_problematic_tracks(self):
        """Identifie les pistes les plus problématiques"""
        
        track_scores = {}
        
        for track_name, analysis in self.track_analyses.items():
            score = 0
            
            # Score basé sur les problèmes détectés
            if 'recommendations' in analysis:
                for rec in analysis['recommendations']:
                    if rec['severity'] == 'high':
                        score += 3
                    elif rec['severity'] == 'medium':
                        score += 1
            
            # Pénalité pour problèmes de niveau
            if 'level_issues' in analysis:
                score += len(analysis['level_issues']) * 2
            
            # Pénalité pour problèmes spectraux
            if 'spectral_issues' in analysis:
                score += len(analysis['spectral_issues'])
            
            # Pénalité pour artifacts de samples
            if 'sample_artifacts' in analysis:
                score += len(analysis['sample_artifacts']) * 2
            
            track_scores[track_name] = score
        
        # Tri par score décroissant
        sorted_tracks = sorted(track_scores.items(), key=lambda x: x[1], reverse=True)
        
        print(f"\n  Pistes les plus problématiques:")
        for track, score in sorted_tracks[:5]:  # Top 5
            if score > 0:
                print(f"    {track}: score {score}")
                self.problematic_tracks.append({
                    'name': track,
                    'score': score,
                    'analysis': self.track_analyses[track]
                })
    
    def _analyze_overall_balance(self):
        """Analyse la balance générale du projet"""
        
        # Comptage par type de contenu
        content_types = {}
        levels = []
        
        for track_name, analysis in self.track_analyses.items():
            content_type = analysis.get('content_type', 'unknown')
            content_types[content_type] = content_types.get(content_type, 0) + 1
            
            if 'rms_level_db' in analysis:
                levels.append(analysis['rms_level_db'])
        
        print(f"\n  Distribution des pistes:")
        for content_type, count in content_types.items():
            print(f"    {content_type}: {count} piste(s)")
        
        if levels:
            print(f"\n  Balance des niveaux:")
            print(f"    RMS moyen: {np.mean(levels):.1f}dB")
            print(f"    Écart-type: {np.std(levels):.1f}dB")
            
            if np.std(levels) > 6:
                print(f"    ⚠️ Écart important entre niveaux des pistes")
    
    def generate_project_report(self):
        """Génère un rapport complet du projet"""
        
        if not self.track_analyses:
            print("Aucune analyse disponible")
            return None
        
        print(f"\n{'='*50}")
        print(f"RAPPORT D'ANALYSE PROJET")
        print(f"{'='*50}")
        
        print(f"\n📁 Dossier: {self.tracks_folder}")
        print(f"🎵 Nombre de pistes: {len(self.track_analyses)}")
        
        # Résumé des problèmes critiques
        critical_issues = []
        for track_name, analysis in self.track_analyses.items():
            if 'recommendations' in analysis:
                for rec in analysis['recommendations']:
                    if rec['severity'] == 'high':
                        critical_issues.append(f"{track_name}: {rec['message']}")
        
        if critical_issues:
            print(f"\n🚨 PROBLÈMES CRITIQUES ({len(critical_issues)}):")
            for issue in critical_issues[:5]:  # Top 5
                print(f"  • {issue}")
        
        # Recommandations de mastering
        print(f"\n🎛️ RECOMMANDATIONS MASTERING:")
        
        if len(self.problematic_tracks) > 2:
            print("  • Corriger les pistes problématiques avant mastering global")
            print("  • Utiliser un mastering léger (limiting uniquement)")
        else:
            print("  • Mastering standard possible")
        
        # Sauvegarde du rapport
        report_file = self.tracks_folder / "mastering_analysis_report.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("RAPPORT D'ANALYSE MASTERING\n")
            f.write("="*30 + "\n\n")
            
            for track_name, analysis in self.track_analyses.items():
                f.write(f"PISTE: {track_name}\n")
                f.write("-" * 20 + "\n")
                
                if 'recommendations' in analysis:
                    for rec in analysis['recommendations']:
                        f.write(f"[{rec['severity']}] {rec['message']}\n")
                        f.write(f"  → {rec['suggestion']}\n")
                
                f.write("\n")
        
        print(f"\n💾 Rapport sauvegardé: {report_file}")
        
        return {
            'total_tracks': len(self.track_analyses),
            'critical_issues': len(critical_issues),
            'problematic_tracks': self.problematic_tracks,
            'analyses': self.track_analyses
        }
        # Fonction principale d'analyse multi-pistes
def analyze_project_tracks(tracks_folder, expected_level_db=-12):
    """Analyse complète d'un projet multi-pistes"""
    
    analyzer = MultiTrackAnalyzer(tracks_folder, expected_level_db)
    
    # Analyse de toutes les pistes
    analyses = analyzer.analyze_all_tracks()
    
    if analyses:
        # Génération du rapport
        report = analyzer.generate_project_report()
        return report
    else:
        print("Aucune piste analysée")
        return None

# Fonction utilitaire pour l'analyse simple
def analyze_track(audio_file):
    """Analyse complète d'un fichier audio"""
    
    analyzer = AudioAnalyzer(audio_file)
    results = analyzer.generate_mastering_recommendations()
    
    print(f"\n=== ANALYSE DE: {audio_file} ===")
    print(f"Durée: {analyzer.duration:.2f}s")
    
    print("\n--- RECOMMANDATIONS ---")
    for rec in results['recommendations']:
        print(f"[{rec['severity'].upper()}] {rec['type']}: {rec['message']}")
        print(f"  → {rec['suggestion']}")
    
    # Affichage des zones problématiques
    dynamic_data = results['detailed_analysis']['dynamic_range']
    if dynamic_data['problematic_zones']:
        print(f"\n--- ZONES DYNAMIQUES PROBLÉMATIQUES ---")
        for zone in dynamic_data['problematic_zones'][:5]:  # Limite à 5
            print(f"  {zone['time']:.1f}s: {zone['issue_type']} (CF: {zone['crest_factor']:.1f}dB)")
    
    pumping = results['detailed_analysis']['pumping_events']
    if pumping:
        print(f"\n--- POMPAGE DÉTECTÉ ---")
        for event in pumping[:3]:  # Limite à 3
            print(f"  {event['time']:.1f}s: intensité {event['intensity']:.1f}dB ({event['severity']})")
    
    return results
    # Exemples d'utilisation
if __name__ == "__main__":
    
    # ANALYSE SINGLE TRACK
    print("=== ANALYSE PISTE UNIQUE ===")
    try:
        results = analyze_track("votre_mix.wav")
        
        # Sauvegarde des résultats
        import json
        with open("single_track_analysis.json", "w") as f:
            json.dump(results, f, indent=2)
            
    except Exception as e:
        print(f"Erreur single track: {e}")
    
    print("\n" + "="*60)
    
    # ANALYSE MULTI-PISTES (nouveau)
    print("=== ANALYSE PROJET MULTI-PISTES ===")
    
    # Remplacer par le dossier contenant vos pistes exportées de Renoise
    tracks_folder = "./stems_renoise"  # ou "C:/mon_projet/stems"
    
    try:
        project_report = analyze_project_tracks(tracks_folder, expected_level_db=-12)
        
        if project_report:
            print(f"\n✅ Analyse terminée!")
            print(f"📊 {project_report['total_tracks']} pistes analysées")
            print(f"⚠️ {project_report['critical_issues']} problèmes critiques")
            
            # Affichage des pistes les plus problématiques
            if project_report['problematic_tracks']:
                print(f"\n🎯 PISTES À CORRIGER EN PRIORITÉ:")
                for track in project_report['problematic_tracks'][:3]:
                    print(f"  • {track['name']} (score: {track['score']})")
        
    except Exception as e:
        print(f"Erreur multi-pistes: {e}")
        print("Vérifiez que le dossier existe et contient des fichiers audio")

    print("\n" + "="*60)
    print("WORKFLOW RECOMMANDÉ:")
    print("1. Exportez vos pistes Renoise à -12dB dans un dossier")
    print("2. Lancez: analyze_project_tracks('./mon_dossier_stems')")
    print("3. Corrigez les pistes identifiées comme problématiques")  
    print("4. Re-exportez et analysez à nouveau")
    print("5. Procédez au mastering global avec les paramètres suggérés")
        
        
