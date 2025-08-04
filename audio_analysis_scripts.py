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
            
            # Calculs par segment
            rms = np.sqrt(np.mean(segment**2))
            peak = np.max(np.abs(segment))
            crest = 20 * np.log10(peak / (rms + 1e-10))
            
            times.append(i / self.sr)
            rms_values.append(20 * np.log10(rms + 1e-10))
            peak_values.append(20 * np.log10(peak + 1e-10))
            crest_factors.append(crest)
        
        # Détection des anomalies
        crest_z = zscore(crest_factors)
        rms_z = zscore(rms_values)
        
        problematic_zones = []
        for i, (time, crest_z_val, rms_z_val) in enumerate(zip(times, crest_z, rms_z)):
            if abs(crest_z_val) > 2 or abs(rms_z_val) > 2:
                problematic_zones.append({
                    'time': time,
                    'crest_factor': crest_factors[i],
                    'rms_db': rms_values[i],
                    'issue_type': 'low_dynamics' if crest_z_val < -2 else 'high_dynamics'
                })
        
        # Ajout d'analyses spécifiques aux samples
        sample_artifacts = self.analyze_sample_artifacts(analyzer, track_name)
        
        # Analyse des interactions avancées (nouveau)
        interaction_effects = self.analyze_track_interactions_advanced()
        
        return {
            'timeline': {
                'times': times,
                'rms_db': rms_values,
                'peak_db': peak_values,
                'crest_factors': crest_factors
            },
            'problematic_zones': problematic_zones,
            'global_dr': np.mean(crest_factors)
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

# Fonction utilitaire pour l'analyse complète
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
    
    def analyze_sample_artifacts(self, analyzer, track_name):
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
        
        # 4. Détection d'harmoniques non-musicales
        # Analyse des pics spectraux suspects
        S = np.abs(librosa.stft(analyzer.y, n_fft=4096))
        freqs = librosa.fft_frequencies(sr=analyzer.sr, n_fft=4096)
        
        # Moyennage temporel du spectre
        spectrum_mean = np.mean(S, axis=1)
        
        # Recherche de pics isolés (artifacts de compression mp3, etc.)
        from scipy.signal import find_peaks
        peaks, properties = find_peaks(spectrum_mean, height=np.mean(spectrum_mean) * 3, distance=10)
        
        if len(peaks) > 0:
            suspicious_freqs = freqs[peaks]
            # Filtrage des fréquences musicales "normales"
            suspicious_freqs = [f for f in suspicious_freqs if f > 50 and not self._is_musical_frequency(f)]
            
            if suspicious_freqs:
                artifacts.append({
                    'type': 'non_musical_harmonics',
                    'severity': 'medium',
                    'frequencies': suspicious_freqs[:5],
                    'message': f"Harmoniques suspectes détectées: {len(suspicious_freqs)} fréquences",
                    'suggestion': "EQ en coupure étroite sur ces fréquences"
                })
        
        # 5. Détection de modulation/tremolo involontaire
        # Analyse de l'envelope RMS pour détecter des oscillations
        rms_smooth = librosa.feature.rms(y=analyzer.y, frame_length=4096, hop_length=1024)[0]
        
        if len(rms_smooth) > 20:  # Assez de données
            # FFT de l'envelope pour détecter des modulations
            envelope_fft = np.abs(fft(rms_smooth - np.mean(rms_smooth)))
            mod_freqs = fftfreq(len(rms_smooth), 1024/analyzer.sr)
            
            # Recherche de modulations entre 0.5 et 20 Hz
            mod_mask = (mod_freqs > 0.5) & (mod_freqs < 20)
            if np.any(mod_mask):
                max_mod_idx = np.argmax(envelope_fft[mod_mask])
                max_mod_freq = mod_freqs[mod_mask][max_mod_idx]
                mod_strength = envelope_fft[mod_mask][max_mod_idx]
                
                if mod_strength > np.mean(envelope_fft) * 5:  # Modulation significative
                    artifacts.append({
                        'type': 'unwanted_modulation',
                        'severity': 'medium',
                        'frequency': max_mod_freq,
                        'strength': mod_strength,
                        'message': f"Modulation involontaire à {max_mod_freq:.1f}Hz",
                        'suggestion': "Vérifier la source, possiblement un LFO résiduel"
                    })
        
        return artifacts
    
    def _is_musical_frequency(self, freq):
        """Vérifie si une fréquence correspond à une note musicale"""
        # Notes de A0 à C8 (gamme tempérée)
        A4 = 440.0
        
        # Calcul de la note la plus proche
        if freq <= 0:
            return False
            
        # Conversion en numéro de note MIDI
        midi_note = 69 + 12 * np.log2(freq / A4)
        
        # Vérification si proche d'une note entière (tolérance de 50 cents)
        note_error = abs(midi_note - round(midi_note))
        
        return note_error < 0.5  # 50 cents de tolérance
    
    def analyze_track_interactions_advanced(self):
        """Analyse avancée des interactions - détection des effets de bord"""
        
        print("\n--- ANALYSE DES EFFETS DE BORD ENTRE PISTES ---")
        
        interactions = {
            'masking_effects': [],
            'sum_artifacts': [],
            'phase_issues': [],
            'sample_conflicts': []
        }
        
        # Chargement de tous les audios pour analyse croisée
        track_audios = {}
        for track_name, analysis in self.track_analyses.items():
            try:
                audio_path = None
                # Recherche du fichier correspondant
                for ext in ['*.wav', '*.aiff', '*.flac']:
                    matches = glob.glob(str(self.tracks_folder / f"{track_name}.{ext[2:]}"))
                    if matches:
                        audio_path = matches[0]
                        break
                
                if audio_path:
                    y, sr = librosa.load(audio_path, sr=None)
                    track_audios[track_name] = y
                    
            except Exception as e:
                print(f"  Erreur lecture {track_name}: {e}")
                continue
        
        if len(track_audios) < 2:
            print("  Pas assez de pistes pour l'analyse croisée")
            return interactions
        
        # 1. Détection des effets de masquage par corrélation spectrale
        interactions['masking_effects'] = self._detect_spectral_masking(track_audios)
        
        # 2. Simulation de la somme pour détecter les artifacts
        interactions['sum_artifacts'] = self._detect_sum_artifacts(track_audios)
        
        # 3. Détection des problèmes de phase
        interactions['phase_issues'] = self._detect_phase_issues(track_audios)
        
        # 4. Détection des conflits de samples (même source)
        interactions['sample_conflicts'] = self._detect_sample_conflicts(track_audios)
        
        # Affichage des résultats
        self._display_interaction_results(interactions)
        
        return interactions
    
    def _detect_spectral_masking(self, track_audios):
        """Détecte les effets de masquage spectral entre pistes"""
        
        masking_effects = []
        track_names = list(track_audios.keys())
        
        for i, track1 in enumerate(track_names):
            for track2 in track_names[i+1:]:
                
                # Calcul des spectrogrammes
                S1 = np.abs(librosa.stft(track_audios[track1], n_fft=2048))
                S2 = np.abs(librosa.stft(track_audios[track2], n_fft=2048))
                
                # Alignement temporel (prendre le plus court)
                min_frames = min(S1.shape[1], S2.shape[1])
                S1 = S1[:, :min_frames]
                S2 = S2[:, :min_frames]
                
                # Calcul de la corrélation spectrale par bande
                freqs = librosa.fft_frequencies(sr=self.track_analyses[track1].get('sr', 44100), n_fft=2048)
                
                # Division en bandes octaves
                octave_bands = [
                    (80, 160), (160, 320), (320, 640), (640, 1280),
                    (1280, 2560), (2560, 5120), (5120, 10240)
                ]
                
                for low, high in octave_bands:
                    band_mask = (freqs >= low) & (freqs < high)
                    
                    if np.any(band_mask):
                        band_energy1 = np.mean(S1[band_mask, :], axis=0)
                        band_energy2 = np.mean(S2[band_mask, :], axis=0)
                        
                        # Corrélation des énergies
                        if len(band_energy1) > 1 and len(band_energy2) > 1:
                            correlation, p_value = pearsonr(band_energy1, band_energy2)
                            
                            # Détection de masquage (corrélation forte + une piste dominante)
                            if abs(correlation) > 0.7 and p_value < 0.05:
                                energy_ratio = np.mean(band_energy1) / (np.mean(band_energy2) + 1e-10)
                                
                                if energy_ratio > 3 or energy_ratio < 0.33:  # Une piste 3x plus forte
                                    masking_track = track1 if energy_ratio > 3 else track2
                                    masked_track = track2 if energy_ratio > 3 else track1
                                    
                                    masking_effects.append({
                                        'masking_track': masking_track,
                                        'masked_track': masked_track,
                                        'frequency_band': f"{low}-{high}Hz",
                                        'correlation': correlation,
                                        'energy_ratio': energy_ratio,
                                        'severity': 'high' if abs(correlation) > 0.85 else 'medium'
                                    })
        
        return masking_effects
    
    def _detect_sum_artifacts(self, track_audios):
        """Simule la somme des pistes pour détecter les artifacts résultants"""
        
        artifacts = []
        
        # Alignement de toutes les pistes sur la plus courte
        min_length = min(len(audio) for audio in track_audios.values())
        
        # Somme progressive pour identifier la piste responsable
        cumulative_sum = np.zeros(min_length)
        track_order = list(track_audios.keys())
        
        for i, track_name in enumerate(track_order):
            # Ajout de la piste actuelle
            track_audio = track_audios[track_name][:min_length]
            previous_sum = cumulative_sum.copy()
            cumulative_sum += track_audio
            
            # Vérification des artifacts après ajout
            
            # 1. Détection de clipping
            clipping_before = np.sum(np.abs(previous_sum) > 0.95)
            clipping_after = np.sum(np.abs(cumulative_sum) > 0.95)
            
            if clipping_after > clipping_before:
                artifacts.append({
                    'type': 'sum_clipping',
                    'caused_by': track_name,
                    'severity': 'high',
                    'new_clips': clipping_after - clipping_before,
                    'message': f"{track_name} provoque {clipping_after - clipping_before} nouveaux clips"
                })
            
            # 2. Détection d'augmentation de crest factor (perte de dynamique)
            if len(previous_sum) > 0 and np.max(np.abs(previous_sum)) > 0:
                cf_before = 20 * np.log10(np.max(np.abs(previous_sum)) / (np.sqrt(np.mean(previous_sum**2)) + 1e-10))
                cf_after = 20 * np.log10(np.max(np.abs(cumulative_sum)) / (np.sqrt(np.mean(cumulative_sum**2)) + 1e-10))
                
                cf_reduction = cf_before - cf_after
                if cf_reduction > 3:  # Réduction significative
                    artifacts.append({
                        'type': 'dynamics_loss',
                        'caused_by': track_name,
                        'severity': 'medium',
                        'cf_reduction': cf_reduction,
                        'message': f"{track_name} réduit la dynamique de {cf_reduction:.1f}dB"
                    })
            
            # 3. Détection de nouveaux pics spectraux
            if i > 0:  # Pas pour la première piste
                S_before = np.abs(librosa.stft(previous_sum, n_fft=2048))
                S_after = np.abs(librosa.stft(cumulative_sum, n_fft=2048))
                
                # Différence spectrale
                min_frames = min(S_before.shape[1], S_after.shape[1])
                spectral_diff = np.mean(S_after[:, :min_frames], axis=1) - np.mean(S_before[:, :min_frames], axis=1)
                
                # Recherche de nouveaux pics
                freqs = librosa.fft_frequencies(sr=44100, n_fft=2048)
                significant_increases = spectral_diff > np.mean(spectral_diff) + 2 * np.std(spectral_diff)
                
                if np.any(significant_increases):
                    new_peak_freqs = freqs[significant_increases]
                    artifacts.append({
                        'type': 'spectral_buildup',
                        'caused_by': track_name,
                        'severity': 'medium',
                        'frequencies': new_peak_freqs[:5].tolist(),
                        'message': f"{track_name} crée des accumulations spectrales"
                    })
        
        return artifacts
    
    def _detect_phase_issues(self, track_audios):
        """Détecte les problèmes de phase entre pistes"""
        
        phase_issues = []
        track_names = list(track_audios.keys())
        
        for i, track1 in enumerate(track_names):
            for track2 in track_names[i+1:]:
                
                audio1 = track_audios[track1]
                audio2 = track_audios[track2]
                
                # Alignement sur la longueur commune
                min_len = min(len(audio1), len(audio2))
                audio1 = audio1[:min_len]
                audio2 = audio2[:min_len]
                
                if min_len < 1024:  # Trop court pour analyse
                    continue
                
                # Test de corrélation pour détecter les problèmes de phase
                correlation = np.corrcoef(audio1, audio2)[0, 1]
                
                # Test avec inversion de phase
                correlation_inverted = np.corrcoef(audio1, -audio2)[0, 1]
                
                # Si la corrélation est meilleure avec inversion = problème de phase
                if correlation_inverted > correlation and correlation_inverted > 0.3:
                    phase_issues.append({
                        'track1': track1,
                        'track2': track2,
                        'correlation_normal': correlation,
                        'correlation_inverted': correlation_inverted,
                        'severity': 'high' if correlation_inverted > 0.7 else 'medium',
                        'message': f"Opposition de phase détectée entre {track1} et {track2}"
                    })
                
                # Détection d'annulation partielle (sum < individual)
                sum_signal = audio1 + audio2
                rms_sum = np.sqrt(np.mean(sum_signal**2))
                rms_1 = np.sqrt(np.mean(audio1**2))
                rms_2 = np.sqrt(np.mean(audio2**2))
                
                expected_rms = np.sqrt(rms_1**2 + rms_2**2)  # Si parfaitement décorrélées
                
                if rms_sum < expected_rms * 0.7:  # Perte significative
                    phase_issues.append({
                        'track1': track1,
                        'track2': track2,
                        'type': 'partial_cancellation',
                        'energy_loss': 20 * np.log10(rms_sum / expected_rms),
                        'severity': 'medium',
                        'message': f"Annulation partielle: {-20 * np.log10(rms_sum / expected_rms):.1f}dB de perte"
                    })
        
        return phase_issues
    
    def _detect_sample_conflicts(self, track_audios):
        """Détecte si plusieurs pistes utilisent le même sample (ou des variants)"""
        
        conflicts = []
        track_names = list(track_audios.keys())
        
        for i, track1 in enumerate(track_names):
            for track2 in track_names[i+1:]:
                
                audio1 = track_audios[track1]
                audio2 = track_audios[track2]
                
                # Test de similarité par segments
                segment_length = min(len(audio1), len(audio2), 4410)  # 0.1s à 44.1kHz
                
                if segment_length < 1024:
                    continue
                
                # Comparaison par fenêtres glissantes
                max_correlation = 0
                best_offset = 0
                
                for offset in range(0, min(len(audio1), len(audio2)) - segment_length, segment_length // 4):
                    seg1 = audio1[offset:offset + segment_length]
                    
                    # Recherche du meilleur alignement dans track2
                    for offset2 in range(0, min(len(audio2) - segment_length, segment_length * 2), segment_length // 8):
                        seg2 = audio2[offset2:offset2 + segment_length]
                        
                        # Normalisation pour comparaison
                        if np.std(seg1) > 0 and np.std(seg2) > 0:
                            seg1_norm = (seg1 - np.mean(seg1)) / np.std(seg1)
                            seg2_norm = (seg2 - np.mean(seg2)) / np.std(seg2)
                            
                            correlation = np.corrcoef(seg1_norm, seg2_norm)[0, 1]
                            
                            if abs(correlation) > abs(max_correlation):
                                max_correlation = correlation
                                best_offset = offset2 - offset
                
                # Détection de samples identiques ou similaires
                if abs(max_correlation) > 0.8:
                    conflicts.append({
                        'track1': track1,
                        'track2': track2,
                        'correlation': max_correlation,
                        'time_offset': best_offset / 44100,  # En secondes
                        'severity': 'high' if abs(max_correlation) > 0.95 else 'medium',
                        'type': 'identical_sample' if abs(max_correlation) > 0.95 else 'similar_sample',
                        'message': f"Sample {'identique' if abs(max_correlation) > 0.95 else 'similaire'} détecté"
                    })
        
        return conflicts
    
    def _display_interaction_results(self, interactions):
        """Affiche les résultats d'analyse des interactions"""
        
        print(f"\n📊 RÉSULTATS ANALYSE DES EFFETS DE BORD:")
        
        # Masquage spectral
        masking = interactions['masking_effects']
        if masking:
            print(f"\n🎭 EFFETS DE MASQUAGE ({len(masking)}):")
            for effect in masking[:3]:  # Top 3
                print(f"  • {effect['masking_track']} masque {effect['masked_track']}")
                print(f"    Zone: {effect['frequency_band']}, Ratio: {effect['energy_ratio']:.1f}")
        
        # Artifacts de somme
        sum_arts = interactions['sum_artifacts']
        if sum_arts:
            print(f"\n⚠️ ARTIFACTS DE SOMMATION ({len(sum_arts)}):")
            for artifact in sum_arts[:3]:
                print(f"  • {artifact['caused_by']}: {artifact['message']}")
        
        # Problèmes de phase
        phase = interactions['phase_issues']
        if phase:
            print(f"\n🌊 PROBLÈMES DE PHASE ({len(phase)}):")
            for issue in phase[:3]:
                print(f"  • {issue['message']}")
        
        # Conflits de samples
        samples = interactions['sample_conflicts']
        if samples:
            print(f"\n🎵 CONFLITS DE SAMPLES ({len(samples)}):")
            for conflict in samples[:3]:
                print(f"  • {conflict['track1']} vs {conflict['track2']}: {conflict['message']}")
                print(f"    Corrélation: {conflict['correlation']:.3f}")
        
        # Recommandations globales
        print(f"\n💡 RECOMMANDATIONS:")
        
        total_issues = len(masking) + len(sum_arts) + len(phase) + len(samples)
        
        if total_issues == 0:
            print("  ✅ Aucun effet de bord majeur détecté")
        elif total_issues < 3:
            print("  ⚡ Quelques interactions détectées - mastering standard possible")
        else:
            print("  🚨 Nombreux effets de bord - correction des pistes recommandée")
            
            # Identification de la piste la plus problématique
            problem_tracks = {}
            for effect in masking:
                problem_tracks[effect['masking_track']] = problem_tracks.get(effect['masking_track'], 0) + 2
            for artifact in sum_arts:
                problem_tracks[artifact['caused_by']] = problem_tracks.get(artifact['caused_by'], 0) + 3
            for issue in phase:
                for track in [issue['track1'], issue['track2']]:
                    problem_tracks[track] = problem_tracks.get(track, 0) + 1
            
            if problem_tracks:
                worst_track = max(problem_tracks.items(), key=lambda x: x[1])
                print(f"  🎯 Piste la plus problématique: {worst_track[0]} (score: {worst_track[1]})")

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
        
        # Vérification spécifique selon le type
        if content_type == "kick/bass_drum":
            # Recherche de sub-bass excessif
            sub_energy = np.mean(S[freqs < 60])
            kick_energy = np.mean(S[(freqs >= 60) & (freqs < 120)])
            
            if sub_energy > kick_energy * 1.5:
                issues.append({
                    'type': 'excessive_sub',
                    'severity': 'high',
                    'message': "Sub-bass excessif par rapport au kick fondamental",
                    'suggestion': "High-pass à ~40-50Hz ou réduction sub-bass"
                })
        
        elif content_type == "lead/melody":
            # Recherche de fréquences agressives
            harsh_range = S[(freqs >= 2000) & (freqs <= 5000)]
            if np.max(harsh_range) > np.mean(S) * 3:
                issues.append({
                    'type': 'harsh_frequencies',
                    'severity': 'medium',
                    'message': "Fréquences agressives dans les 2-5kHz",
                    'suggestion': "De-esser ou EQ douce dans cette zone"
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
        
        if transient_intensities:
            # Détection de transitoires excessifs
            mean_intensity = np.mean(transient_intensities)
            max_intensity = np.max(transient_intensities)
            
            # Seuils selon le type de contenu
            if content_type in ["kick/bass_drum", "snare/perc"]:
                threshold = 0.8  # Plus tolérant pour percussions
            else:
                threshold = 0.5  # Plus strict pour autres éléments
            
            if max_intensity > threshold:
                excessive_onsets = [onsets[i] for i, intensity in enumerate(transient_intensities) 
                                 if intensity > threshold]
                
                issues.append({
                    'type': 'excessive_transients',
                    'severity': 'high',
                    'times': excessive_onsets[:5],  # Top 5
                    'message': f"Transitoires excessifs détectés ({len(excessive_onsets)} occurrences)",
                    'suggestion': "Compression avec attack rapide ou transient shaper"
                })
        
        return issues
    
    def _analyze_track_interactions(self):
        """Analyse les interactions problématiques entre pistes"""
        
        print("\n--- ANALYSE DES INTERACTIONS ENTRE PISTES ---")
        
        # Recherche de conflits spectraux
        spectral_conflicts = self._find_spectral_conflicts()
        
        # Détection de pistes problématiques globales
        self._identify_problematic_tracks()
        
        # Analyse de balance générale
        self._analyze_overall_balance()
    
    def _find_spectral_conflicts(self):
        """Trouve les conflits spectraux entre pistes"""
        
        conflicts = []
        track_names = list(self.track_analyses.keys())
        
        for i, track1 in enumerate(track_names):
            for track2 in track_names[i+1:]:
                
                analysis1 = self.track_analyses[track1]
                analysis2 = self.track_analyses[track2]
                
                # Vérification des résonances communes
                if 'spectral_issues' in analysis1 and 'spectral_issues' in analysis2:
                    for issue1 in analysis1['spectral_issues']:
                        if issue1['type'] == 'spectral_resonance':
                            for issue2 in analysis2['spectral_issues']:
                                if issue2['type'] == 'spectral_resonance':
                                    # Recherche de fréquences proches
                                    freqs1 = set(issue1.get('frequencies', []))
                                    freqs2 = set(issue2.get('frequencies', []))
                                    
                                    # Tolérance de 50Hz
                                    for f1 in freqs1:
                                        for f2 in freqs2:
                                            if abs(f1 - f2) < 50:
                                                conflicts.append({
                                                    'tracks': [track1, track2],
                                                    'frequency': (f1 + f2) / 2,
                                                    'type': 'spectral_conflict',
                                                    'severity': 'high'
                                                })
        
        if conflicts:
            print(f"  {len(conflicts)} conflits spectraux détectés")
            for conflict in conflicts[:3]:  # Affichage des 3 premiers
                print(f"    {conflict['tracks'][0]} vs {conflict['tracks'][1]} à {conflict['frequency']:.0f}Hz")
        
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
            
            # Pénalité pour transitoires
            if 'transient_issues' in analysis:
                score += len(analysis['transient_issues']) * 2
            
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
            print("  • Attention aux interactions spectrales détectées")
        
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
            'analyses': self.track_analyses,
            'interaction_effects': interaction_effects  # Nouveau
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
