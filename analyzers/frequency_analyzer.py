#!/usr/bin/env python3
"""
Analyseur Fréquentiel 6 Bandes - Détection de Compression Sélective
Analyse la compression par bandes de fréquences pour détecter les traitements ciblés
"""
import numpy as np
import wave
import subprocess
from pathlib import Path
from scipy import signal
from .base_analyzer import BaseAnalyzer

class FrequencyAnalyzer(BaseAnalyzer):
    """Analyseur fréquentiel pour détecter la compression par bandes"""
    
    def __init__(self, window_size_ms=50, overlap=0.75):
        super().__init__(analyzer_name="frequency_analyzer", version="1.0")
        
        # Paramètres d'analyse
        self.window_size_ms = window_size_ms
        self.overlap = overlap
        
        # Définition des 6 bandes de fréquences critiques
        self.frequency_bands = {
            'sub_bass': {
                'range': (20, 60),
                'name': 'Sub Bass',
                'description': 'Fondamentales kicks, basses synth'
            },
            'bass': {
                'range': (60, 250), 
                'name': 'Bass',
                'description': 'Harmoniques basses, body des instruments'
            },
            'low_mid': {
                'range': (250, 500),
                'name': 'Low Mid',
                'description': 'Fondamentales voix, warmth'
            },
            'mid': {
                'range': (500, 2000),
                'name': 'Mid',
                'description': 'Présence voix, clarté'
            },
            'high_mid': {
                'range': (2000, 6000),
                'name': 'High Mid', 
                'description': 'Intelligibilité, attaque'
            },
            'high': {
                'range': (6000, 20000),
                'name': 'High',
                'description': 'Air, brillance, cymbales'
            }
        }
        
        # Seuils de détection compression
        self.compression_thresholds = {
            'mild': 1.5,      # Compression légère (ratio 2:1 équivalent)
            'moderate': 3.0,  # Compression modérée (ratio 4:1)
            'heavy': 6.0      # Compression lourde (ratio 8:1+)
        }
    
    def analyze(self, audio_file_path):
        """Analyse principale des bandes fréquentielles"""
        # Chargement audio
        audio_data, sample_rate = self._load_audio(audio_file_path)
        
        # Métadonnées
        metadata = self.create_metadata(
            audio_file_path,
            parameters={
                'window_size_ms': self.window_size_ms,
                'overlap': self.overlap,
                'frequency_bands': self.frequency_bands
            }
        )
        
        # Analyse spectrale par bandes
        results = self._analyze_frequency_bands(audio_data, sample_rate)
        
        # Détection compression par bande
        compression_analysis = self._detect_compression_per_band(results)
        
        # Analyse temporelle pour détecter le pumping
        pumping_analysis = self._analyze_pumping_per_band(audio_data, sample_rate)
        
        # Analyse spécifique des patterns de compression irrégulière
        irregularity_analysis = self._analyze_compression_irregularity(results)
        
        # Résultats complets
        full_results = {
            'frequency_bands': results,
            'compression_detection': compression_analysis,
            'pumping_analysis': pumping_analysis,
            'irregularity_analysis': irregularity_analysis,
            'global_assessment': self._assess_global_compression(compression_analysis, pumping_analysis, irregularity_analysis)
        }
        
        # Summary
        summary = self._create_summary(full_results)
        
        # Visualization hints
        visualization_hints = {
            'chart_type': 'multi_band_analyzer',
            'recommended_display': 'Spectrogramme 6 bandes + indicateurs compression temps réel',
            'band_colors': {
                'sub_bass': '#8B0000',      # Rouge foncé
                'bass': '#FF4500',          # Orange rouge
                'low_mid': '#FFD700',       # Or
                'mid': '#00FF00',           # Vert
                'high_mid': '#00BFFF',      # Bleu ciel
                'high': '#9932CC'           # Violet
            },
            'compression_indicators': {
                'none': 'green',
                'mild': 'yellow', 
                'moderate': 'orange',
                'heavy': 'red'
            }
        }
        
        return self.format_results(
            raw_results=full_results,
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
    
    def _analyze_frequency_bands(self, audio_data, sample_rate):
        """Analyse spectrale par bandes de fréquences"""
        # Paramètres STFT
        window_samples = int(sample_rate * self.window_size_ms / 1000)
        hop_samples = int(window_samples * (1 - self.overlap))
        
        # STFT (Short-Time Fourier Transform)
        frequencies, times, Zxx = signal.stft(
            audio_data,
            fs=sample_rate,
            window='hann',
            nperseg=window_samples,
            noverlap=window_samples - hop_samples
        )
        
        # Magnitude spectrale
        magnitude = np.abs(Zxx)
        
        # Analyse par bande
        band_results = {}
        
        for band_name, band_info in self.frequency_bands.items():
            freq_min, freq_max = band_info['range']
            
            # Indices de fréquence pour cette bande
            freq_mask = (frequencies >= freq_min) & (frequencies <= freq_max)
            
            if not np.any(freq_mask):
                continue
            
            # Énergie dans cette bande pour chaque fenêtre temporelle
            band_energy = np.sum(magnitude[freq_mask, :], axis=0)
            
            # Conversion en dB
            band_energy_db = 20 * np.log10(band_energy + 1e-12)
            
            # Statistiques temporelles
            band_results[band_name] = {
                'times_ms': (times * 1000).tolist(),
                'energy_db': band_energy_db.tolist(),
                'mean_level_db': float(np.mean(band_energy_db)),
                'peak_level_db': float(np.max(band_energy_db)),
                'rms_level_db': float(20 * np.log10(np.sqrt(np.mean(band_energy**2)) + 1e-12)),
                'dynamic_range_db': float(np.max(band_energy_db) - np.min(band_energy_db)),
                'variance': float(np.var(band_energy_db)),
                'freq_range': band_info['range'],
                'description': band_info['description']
            }
        
        return band_results
    
    def _detect_compression_per_band(self, band_results):
        """Détecte la compression dans chaque bande"""
        compression_results = {}
        
        for band_name, band_data in band_results.items():
            # Analyse de la dynamique pour détecter la compression
            dynamic_range = band_data['dynamic_range_db']
            variance = band_data['variance']
            
            # Score de compression basé sur la réduction de dynamique
            # Plus la dynamique est réduite, plus la compression est détectée
            
            # Compression level estimation
            if dynamic_range > 20:
                compression_level = 'none'
                compression_ratio = 1.0
            elif dynamic_range > 15:
                compression_level = 'mild'
                compression_ratio = 2.0
            elif dynamic_range > 10:
                compression_level = 'moderate' 
                compression_ratio = 4.0
            else:
                compression_level = 'heavy'
                compression_ratio = 8.0
            
            # Analyse des transients (attaque/release)
            energy_db = np.array(band_data['energy_db'])
            transient_recovery = self._analyze_transient_recovery(energy_db)
            
            compression_results[band_name] = {
                'compression_level': compression_level,
                'estimated_ratio': compression_ratio,
                'dynamic_range_db': dynamic_range,
                'variance_reduction': max(0, 50 - variance),  # Réduction par rapport à un signal non compressé
                'transient_recovery_ms': transient_recovery,
                'needs_attention': compression_level in ['heavy'] or transient_recovery > 200,
                'recommendations': self._get_band_recommendations(compression_level, transient_recovery, band_name)
            }
        
        return compression_results
    
    def _analyze_pumping_per_band(self, audio_data, sample_rate):
        """Analyse le pumping (respiration) par bande"""
        pumping_results = {}
        
        # Analyse RMS par bande avec des filtres passe-bande
        for band_name, band_info in self.frequency_bands.items():
            freq_min, freq_max = band_info['range']
            
            # Filtrage passe-bande
            try:
                # Design du filtre Butterworth
                nyquist = sample_rate / 2
                low = max(freq_min / nyquist, 0.001)  # Éviter 0
                high = min(freq_max / nyquist, 0.999)  # Éviter 1
                
                if low >= high:
                    continue
                
                sos = signal.butter(4, [low, high], btype='band', output='sos')
                filtered_audio = signal.sosfilt(sos, audio_data)
                
                # Analyse RMS avec fenêtre glissante
                window_samples = int(sample_rate * 0.1)  # 100ms
                rms_envelope = self._compute_rms_envelope(filtered_audio, window_samples)
                
                # Détection du pumping
                pumping_score = self._detect_pumping_in_envelope(rms_envelope, sample_rate)
                
                pumping_results[band_name] = {
                    'pumping_score': pumping_score,
                    'pumping_detected': pumping_score > 0.3,
                    'envelope_variance': float(np.var(rms_envelope)),
                    'recommendation': 'Réduire ratio compression' if pumping_score > 0.5 else 'Acceptable'
                }
                
            except Exception as e:
                # En cas d'erreur de filtrage
                pumping_results[band_name] = {
                    'pumping_score': 0,
                    'pumping_detected': False,
                    'error': str(e)
                }
        
        return pumping_results
    
    def _analyze_transient_recovery(self, energy_db):
        """Analyse le temps de recovery après transients"""
        # Détection des transients (pics rapides)
        if len(energy_db) < 10:
            return 0
        
        # Détection des pics
        peaks, _ = signal.find_peaks(energy_db, height=np.mean(energy_db) + np.std(energy_db))
        
        if len(peaks) == 0:
            return 0
        
        recovery_times = []
        
        for peak_idx in peaks[:5]:  # Analyser les 5 premiers pics
            if peak_idx + 20 < len(energy_db):  # Assurer qu'on a assez de données après
                post_peak = energy_db[peak_idx:peak_idx+20]
                peak_level = energy_db[peak_idx]
                
                # Chercher quand le signal revient à 90% du niveau pré-pic
                pre_peak_level = np.mean(energy_db[max(0, peak_idx-5):peak_idx])
                target_level = pre_peak_level + (peak_level - pre_peak_level) * 0.1
                
                # Trouver le point de recovery
                recovery_points = np.where(post_peak <= target_level)[0]
                if len(recovery_points) > 0:
                    recovery_samples = recovery_points[0]
                    recovery_time_ms = recovery_samples * self.window_size_ms
                    recovery_times.append(recovery_time_ms)
        
        return float(np.mean(recovery_times)) if recovery_times else 0
    
    def _compute_rms_envelope(self, audio_data, window_size):
        """Calcule l'enveloppe RMS"""
        squared = audio_data**2
        window = np.ones(window_size) / window_size
        rms_squared = np.convolve(squared, window, mode='same')
        return np.sqrt(rms_squared)
    
    def _detect_pumping_in_envelope(self, envelope, sample_rate):
        """
        Détecte le pumping (compression irrégulière) dans une enveloppe RMS
        Une compression irrégulière est PLUS audible qu'une compression constante
        """
        if len(envelope) < 100:
            return 0
        
        # 1. Analyse de la modulation de l'enveloppe (pumping rhythmique)
        envelope_fft = np.fft.rfft(envelope - np.mean(envelope))
        envelope_freqs = np.fft.rfftfreq(len(envelope), 1/(sample_rate/len(envelope)))
        
        # Pumping typique: 1-10 Hz (suit le rythme de la musique)
        pumping_band = (envelope_freqs >= 1) & (envelope_freqs <= 10)
        if not np.any(pumping_band):
            return 0
        
        pumping_energy = np.sum(np.abs(envelope_fft[pumping_band])**2)
        total_energy = np.sum(np.abs(envelope_fft)**2)
        rhythmic_pumping = pumping_energy / (total_energy + 1e-12)
        
        # 2. Détection d'irrégularité dans la compression (plus problématique)
        # Calcul des variations brutales d'amplitude
        envelope_diff = np.diff(envelope)
        
        # Variations anormalement grandes (compression qui "accroche")
        large_variations = np.abs(envelope_diff) > (3 * np.std(envelope_diff))
        irregularity_ratio = np.sum(large_variations) / len(envelope_diff)
        
        # 3. Analyse de la consistance temporelle
        # Une bonne compression doit être prévisible
        envelope_smooth = signal.savgol_filter(envelope, 5, 2)  # Lissage
        consistency_error = np.mean(np.abs(envelope - envelope_smooth))
        
        # 4. Score de pumping composite
        # L'irrégularité est plus pénalisante que le pumping rhythmique
        irregular_score = irregularity_ratio * 10  # Pénalité forte pour irrégularité
        rhythmic_score = rhythmic_pumping * 3      # Moins pénalisant si régulier
        consistency_penalty = consistency_error * 5
        
        total_pumping_score = irregular_score + rhythmic_score + consistency_penalty
        
        return float(min(total_pumping_score, 1.0))  # Cap à 1.0
    
    def _analyze_compression_irregularity(self, band_results):
        """
        Analyse spécifiquement les patterns de compression irrégulière
        Une compression irrégulière est plus audible et désagréable
        """
        irregularity_results = {}
        
        for band_name, band_data in band_results.items():
            energy_db = np.array(band_data['energy_db'])
            
            # 1. Coefficient de variation (CV) - mesure la régularité
            mean_energy = np.mean(energy_db)
            std_energy = np.std(energy_db)
            cv = std_energy / (abs(mean_energy) + 1e-12)
            
            # 2. Analyse des transitions abruptes
            energy_diff = np.diff(energy_db)
            abrupt_changes = np.abs(energy_diff) > (2 * np.std(energy_diff))
            abrupt_ratio = np.sum(abrupt_changes) / len(energy_diff)
            
            # 3. Analyse de la périodicité (compression qui suit le beat vs chaotique)
            autocorr = np.correlate(energy_diff, energy_diff, mode='full')
            autocorr = autocorr[autocorr.size // 2:]
            
            # Si compression régulière, l'autocorrélation montrera de la périodicité
            periodicity_score = np.max(autocorr[1:20]) / autocorr[0] if len(autocorr) > 20 else 0
                        
            # 4. Pattern de compression irrégulière vs régulière
            if cv > 0.5 and abrupt_ratio > 0.1:
                pattern_type = 'irregular'
                audibility_impact = 'high'  # Plus désagréable
            elif cv > 0.3:
                pattern_type = 'semi_regular'
                audibility_impact = 'medium'
            elif periodicity_score > 0.3:
                pattern_type = 'rhythmic'
                audibility_impact = 'low'  # Suit le rythme, moins dérangeant
            else:
                pattern_type = 'constant'
                audibility_impact = 'minimal'  # Le moins audible
            
            irregularity_results[band_name] = {
                'pattern_type': pattern_type,
                'audibility_impact': audibility_impact,
                'coefficient_variation': float(cv),
                'abrupt_changes_ratio': float(abrupt_ratio),
                'periodicity_score': float(periodicity_score),
                'regularity_score': float(1 - cv),  # Plus proche de 1 = plus régulier
                'recommendation': self._get_irregularity_recommendation(pattern_type, band_name)
            }
        
        return irregularity_results
    
    def _get_irregularity_recommendation(self, pattern_type, band_name):
        """Recommandations spécifiques pour la régularité de compression"""
        if pattern_type == 'irregular':
            return f"Compression irrégulière en {band_name} - PRIORITÉ: Ajuster attack/release pour plus de constance"
        elif pattern_type == 'semi_regular':
            return f"Compression un peu chaotique en {band_name} - Lisser les paramètres de compression"
        elif pattern_type == 'rhythmic':
            return f"Compression suit le rythme en {band_name} - Acceptable si volontaire, sinon utiliser lookahead"
        else:
            return f"Compression constante en {band_name} - Excellent pour la transparence"
    
    def _get_band_recommendations(self, compression_level, recovery_time, band_name):
        """Génère des recommandations pour chaque bande"""
        recommendations = []
        
        if compression_level == 'heavy':
            recommendations.append(f"Compression excessive en {band_name} - Réduire ratio ou threshold")
        
        if recovery_time > 150:
            recommendations.append(f"Release trop lent en {band_name} - Accélérer pour préserver punch")
        elif recovery_time < 20:
            recommendations.append(f"Release trop rapide en {band_name} - Peut créer de la distorsion")
        
        if compression_level == 'none' and band_name in ['mid', 'high_mid']:
            recommendations.append(f"Bande {band_name} non traitée - Considérer compression légère pour contrôle")
        
        return recommendations
    
    def _assess_global_compression(self, compression_analysis, pumping_analysis, irregularity_analysis):
        """Évaluation globale de la compression incluant l'irrégularité"""
        # Comptage des bandes avec compression
        compressed_bands = sum(1 for band_data in compression_analysis.values() 
                              if band_data['compression_level'] != 'none')
        
        heavy_compression_bands = sum(1 for band_data in compression_analysis.values()
                                     if band_data['compression_level'] == 'heavy')
        
        pumping_bands = sum(1 for band_data in pumping_analysis.values()
                           if band_data.get('pumping_detected', False))
        
        # Analyse de l'irrégularité (CRITIQUE pour l'audibilité)
        irregular_bands = sum(1 for band_data in irregularity_analysis.values()
                             if band_data['pattern_type'] == 'irregular')
        
        high_impact_bands = sum(1 for band_data in irregularity_analysis.values()
                               if band_data['audibility_impact'] in ['high', 'medium'])
        
        # Score de base
        base_score = 100
        
        # Pénalités (l'irrégularité est plus pénalisante que la compression elle-même)
        base_score -= heavy_compression_bands * 15  # Compression lourde
        base_score -= pumping_bands * 10           # Pumping
        base_score -= irregular_bands * 25         # Irrégularité (TRÈS pénalisant)
        base_score -= high_impact_bands * 5       # Impact auditif général
        
        # Évaluation globale avec focus sur la régularité
        if irregular_bands >= 2:
            assessment = 'irregular_compression'  # Nouveau type plus critique
            score = min(base_score, 40)
        elif heavy_compression_bands >= 3:
            assessment = 'over_compressed'
            score = min(base_score, 50)
        elif compressed_bands >= 4 and pumping_bands >= 2:
            assessment = 'moderately_compressed'
            score = min(base_score, 65)
        elif compressed_bands >= 2:
            assessment = 'lightly_compressed'
            score = min(base_score, 80)
        else:
            assessment = 'natural'
            score = max(base_score, 85)
        
        return {
            'assessment': assessment,
            'transparency_score': max(0, score),
            'compressed_bands_count': compressed_bands,
            'heavy_compression_bands': heavy_compression_bands,
            'pumping_bands_count': pumping_bands,
            'irregular_bands_count': irregular_bands,
            'high_audibility_impact_bands': high_impact_bands,
            'recommendation': self._get_global_recommendation(assessment, heavy_compression_bands, pumping_bands, irregular_bands)
        }
    
    def _get_global_recommendation(self, assessment, heavy_bands, pumping_bands, irregular_bands=0):
        """Recommandation globale basée sur l'analyse"""
        if assessment == 'irregular_compression':
            return "⚠️ CRITIQUE: Compression irrégulière détectée - PRIORITÉ ABSOLUE: Régulariser attack/release, utiliser lookahead"
        elif assessment == 'over_compressed':
            return "Compression excessive détectée - Revoir le mastering, réduire ratios et augmenter thresholds"
        elif assessment == 'moderately_compressed' and pumping_bands > 0:
            return "Pumping détecté sur plusieurs bandes - Utiliser compression multiband plus douce"
        elif irregular_bands > 0:
            return "Compression irrégulière sur certaines bandes - Lisser les paramètres pour plus de constance"
        elif assessment == 'lightly_compressed':
            return "Compression équilibrée - Bon compromis dynamique/contrôle"
        else:
            return "Dynamique naturelle préservée - Excellent travail"
    
    def _create_summary(self, results):
        """Crée le résumé pour le dashboard"""
        global_assess = results['global_assessment']
        
        # Bande la plus compressée
        most_compressed_band = max(
            results['compression_detection'].items(),
            key=lambda x: x[1]['estimated_ratio']
        )
        
        # Bande avec le plus de pumping
        pumping_bands = [(k, v) for k, v in results['pumping_analysis'].items() 
                        if v.get('pumping_detected', False)]
        
        return {
            'overall_assessment': global_assess['assessment'],
            'transparency_score': global_assess['transparency_score'],
            'most_compressed_band': {
                'band': most_compressed_band[0],
                'level': most_compressed_band[1]['compression_level'],
                'ratio': most_compressed_band[1]['estimated_ratio']
            },
            'pumping_issues': len(pumping_bands),
            'needs_attention': global_assess['transparency_score'] < 70,
            'main_recommendation': global_assess['recommendation']
        }