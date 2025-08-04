#!/usr/bin/env python3
"""
Analyseur de Workflow Mixing - Détection des Bonnes Pratiques
Analyse les ancrages, hiérarchie, compression tonale, routing
Basé sur les principes de mixing professionnel en musique électronique
"""
import numpy as np
import wave
import subprocess
from pathlib import Path
from scipy import signal
from .base_analyzer import BaseAnalyzer

class MixingWorkflowAnalyzer(BaseAnalyzer):
    """
    Analyse les aspects workflow du mixing :
    - Ancrages (fondations du mix, typiquement les basses)
    - Compression tonale vs dynamique
    - Hiérarchie des éléments
    - Qualité du routing
    """
    
    def __init__(self):
        super().__init__(analyzer_name="mixing_workflow_analyzer", version="1.0")
        
        # Définition des zones d'ancrage critiques
        self.anchor_zones = {
            'sub_anchor': {
                'range': (20, 80),
                'name': 'Ancrage Sub-Bass',
                'description': 'Fondation principale du mix électronique',
                'importance': 'critical'
            },
            'bass_anchor': {
                'range': (80, 250), 
                'name': 'Ancrage Bass',
                'description': 'Body et punch des éléments bass',
                'importance': 'critical'
            },
            'mid_anchor': {
                'range': (200, 600),
                'name': 'Ancrage Mid',
                'description': 'Fondamentales lead/pad, warmth',
                'importance': 'important'
            },
            'presence_zone': {
                'range': (1000, 4000),
                'name': 'Zone Présence',
                'description': 'Clarté, intelligibilité',
                'importance': 'important'
            },
            'air_zone': {
                'range': (8000, 20000),
                'name': 'Zone Air',
                'description': 'Brillance, ouverture',
                'importance': 'secondary'
            }
        }
        
        # Seuils d'analyse
        self.thresholds = {
            'strong_anchor': -20,      # dB RMS pour un ancrage solide
            'weak_anchor': -35,        # En dessous = ancrage faible
            'tonal_shift_threshold': 2,  # dB de changement tonal significatif
            'hierarchy_ratio': 6       # dB d'écart minimum entre ancrage et détails
        }
    
    def analyze(self, audio_file_path):
        """Analyse principale du workflow mixing"""
        # Chargement audio
        audio_data, sample_rate = self._load_audio(audio_file_path)
        
        # Métadonnées
        metadata = self.create_metadata(
            audio_file_path,
            parameters={
                'anchor_zones': list(self.anchor_zones.keys()),
                'analysis_focus': 'mixing_workflow'
            }
        )
        
        # Analyses
        anchor_analysis = self._analyze_anchors(audio_data, sample_rate)
        hierarchy_analysis = self._analyze_hierarchy(audio_data, sample_rate)
        tonal_compression_analysis = self._analyze_tonal_compression(audio_data, sample_rate)
        routing_quality = self._analyze_routing_quality(audio_data, sample_rate)
        
        # Résultats complets
        full_results = {
            'anchor_analysis': anchor_analysis,
            'hierarchy_analysis': hierarchy_analysis,
            'tonal_compression': tonal_compression_analysis,
            'routing_quality': routing_quality,
            'workflow_assessment': self._assess_mixing_workflow(
                anchor_analysis, hierarchy_analysis, tonal_compression_analysis, routing_quality
            )
        }
        
        # Summary
        summary = self._create_mixing_summary(full_results)
        
        # Visualization hints
        visualization_hints = {
            'chart_type': 'mixing_workflow_dashboard',
            'recommended_display': 'Graphique ancrage + hiérarchie + indicateurs workflow',
            'anchor_visualization': {
                'type': 'foundation_pyramid',
                'layers': ['sub_anchor', 'bass_anchor', 'mid_anchor', 'presence_zone', 'air_zone']
            },
            'hierarchy_display': 'bar_chart_levels',
            'workflow_indicators': {
                'colors': {
                    'excellent': '#00FF00',
                    'good': '#90EE90', 
                    'needs_work': '#FFA500',
                    'poor': '#FF4500'
                }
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
    
    def _analyze_anchors(self, audio_data, sample_rate):
        """
        Analyse les ancrages du mix
        En électronique : les basses sont l'ancrage principal
        """
        anchor_results = {}
        
        # STFT pour analyse fréquentielle
        window_samples = int(sample_rate * 0.1)  # 100ms
        frequencies, times, Zxx = signal.stft(
            audio_data,
            fs=sample_rate,
            window='hann',
            nperseg=window_samples,
            noverlap=int(window_samples * 0.75)
        )
        
        magnitude = np.abs(Zxx)
        
        for zone_name, zone_info in self.anchor_zones.items():
            freq_min, freq_max = zone_info['range']
            
            # Masque fréquentiel pour cette zone
            freq_mask = (frequencies >= freq_min) & (frequencies <= freq_max)
            
            if not np.any(freq_mask):
                continue
            
            # Énergie dans cette zone d'ancrage
            zone_energy = np.sum(magnitude[freq_mask, :], axis=0)
            zone_energy_db = 20 * np.log10(zone_energy + 1e-12)
            
            # Statistiques d'ancrage
            mean_level = np.mean(zone_energy_db)
            consistency = 1 - (np.std(zone_energy_db) / (abs(mean_level) + 1e-12))
            peak_level = np.max(zone_energy_db)
            
            # Évaluation de la force de l'ancrage
            if mean_level > self.thresholds['strong_anchor']:
                anchor_strength = 'strong'
                strength_score = 100
            elif mean_level > self.thresholds['weak_anchor']:
                anchor_strength = 'moderate'
                strength_score = 70
            else:
                anchor_strength = 'weak'
                strength_score = 30
            
            # Évaluation de la consistance (crucial pour un bon ancrage)
            if consistency > 0.8:
                consistency_rating = 'excellent'
            elif consistency > 0.6:
                consistency_rating = 'good'
            elif consistency > 0.4:
                consistency_rating = 'fair'
            else:
                consistency_rating = 'poor'
            
            anchor_results[zone_name] = {
                'mean_level_db': float(mean_level),
                'peak_level_db': float(peak_level),
                'consistency_score': float(consistency),
                'consistency_rating': consistency_rating,
                'anchor_strength': anchor_strength,
                'strength_score': strength_score,
                'importance': zone_info['importance'],
                'recommendation': self._get_anchor_recommendation(
                    anchor_strength, consistency_rating, zone_info['importance']
                )
            }
        
        return anchor_results
    
    def _analyze_hierarchy(self, audio_data, sample_rate):
        """
        Analyse la hiérarchie du mix
        Principe : Ancrage fort -> éléments moyens -> détails subtils
        """
        # Analyse par zones de fréquences avec importance hiérarchique
        zones_hierarchy = [
            ('foundation', (20, 250)),    # Fondation (ancrages)
            ('body', (250, 1000)),        # Corps du mix  
            ('presence', (1000, 4000)),   # Présence
            ('brilliance', (4000, 8000)), # Brillance
            ('air', (8000, 20000))        # Air/détails
        ]
        
        # STFT
        window_samples = int(sample_rate * 0.05)  # 50ms pour plus de détail
        frequencies, times, Zxx = signal.stft(
            audio_data,
            fs=sample_rate,
            window='hann',
            nperseg=window_samples
        )
        
        magnitude = np.abs(Zxx)
        hierarchy_levels = {}
        
        for zone_name, (freq_min, freq_max) in zones_hierarchy:
            freq_mask = (frequencies >= freq_min) & (frequencies <= freq_max)
            
            if np.any(freq_mask):
                zone_energy = np.sum(magnitude[freq_mask, :], axis=0)
                zone_rms_db = 20 * np.log10(np.sqrt(np.mean(zone_energy**2)) + 1e-12)
                hierarchy_levels[zone_name] = zone_rms_db
        
        # Évaluation de la hiérarchie
        hierarchy_assessment = self._assess_hierarchy_balance(hierarchy_levels)
        
        return {
            'zone_levels': hierarchy_levels,
            'hierarchy_balance': hierarchy_assessment,
            'foundation_strength': hierarchy_levels.get('foundation', -100),
            'detail_balance': hierarchy_levels.get('air', -100),
            'recommendations': self._get_hierarchy_recommendations(hierarchy_assessment)
        }
    
    def _analyze_tonal_compression(self, audio_data, sample_rate):
        """
        Analyse l'impact tonal de la compression
        Principe : La compression peut changer la couleur tonale, pas que la dynamique
        """
        # Analyse spectrale avant/après detection de compression
        window_samples = int(sample_rate * 0.1)
        frequencies, times, Zxx = signal.stft(
            audio_data,
            fs=sample_rate,
            window='hann',
            nperseg=window_samples
        )
        
        magnitude = np.abs(Zxx)
        
        # Détection des changements tonaux dus à la compression
        tonal_changes = {}
        
        # Bandes critiques pour analyse tonale
        tonal_bands = {
            'low_warmth': (100, 300),      # Warmth des basses
            'mid_body': (300, 800),        # Body des mids
            'presence': (800, 3000),       # Présence
            'brilliance': (3000, 8000),    # Brillance
            'air': (8000, 20000)           # Air
        }
        
        for band_name, (freq_min, freq_max) in tonal_bands.items():
            freq_mask = (frequencies >= freq_min) & (frequencies <= freq_max)
            
            if np.any(freq_mask):
                band_energy = np.sum(magnitude[freq_mask, :], axis=0)
                
                # Analyse des variations tonales
                energy_variation = np.std(band_energy)
                mean_energy = np.mean(band_energy)
                tonal_variation_ratio = energy_variation / (mean_energy + 1e-12)
                
                # Détection de coloration par compression
                if tonal_variation_ratio > 0.3:
                    coloration_level = 'significant'
                    impact = 'audible'
                elif tonal_variation_ratio > 0.15:
                    coloration_level = 'moderate'
                    impact = 'subtle'
                else:
                    coloration_level = 'minimal'
                    impact = 'transparent'
                
                tonal_changes[band_name] = {
                    'variation_ratio': float(tonal_variation_ratio),
                    'coloration_level': coloration_level,
                    'tonal_impact': impact,
                    'recommendation': self._get_tonal_recommendation(coloration_level, band_name)
                }
        
        return tonal_changes
    
    def _analyze_routing_quality(self, audio_data, sample_rate):
        """
        Analyse la qualité du routing/grouping
        Détecte les problèmes typiques de mauvais routing
        """
        # Analyse des artefacts de routing
        routing_issues = []
        quality_score = 100
        
        # 1. Détection de phase issues (mauvais routing stereo)
        if len(audio_data.shape) > 1:  # Si stéréo
            left = audio_data[:, 0]
            right = audio_data[:, 1]
            correlation = np.corrcoef(left, right)[0, 1]
            
            if correlation < 0.5:
                routing_issues.append("Possible problème de corrélation stéréo")
                quality_score -= 15
        
        # 2. Détection de transients non nettoyés
        # Calcul de l'envelope d'attaque
        envelope = np.abs(signal.hilbert(audio_data))
        envelope_diff = np.diff(envelope)
        
        # Transients anormalement abrupts (non nettoyés)
        harsh_transients = np.sum(envelope_diff > 5 * np.std(envelope_diff))
        if harsh_transients > len(audio_data) * 0.001:  # Plus de 0.1% du signal
            routing_issues.append("Transients non nettoyés détectés")
            quality_score -= 10
        
        # 3. Détection d'effets qui traînent (intentionnels vs oublis)
        tail_analysis = self._analyze_effect_tails(audio_data, sample_rate)
        
        if tail_analysis['problematic_tails']:
            routing_issues.extend(tail_analysis['issues'])
            quality_score -= tail_analysis['penalty']
        
        return {
            'quality_score': max(0, quality_score),
            'routing_issues': routing_issues,
            'recommendations': self._get_routing_recommendations(routing_issues)
        }
    
    def _assess_hierarchy_balance(self, hierarchy_levels):
        """Évalue l'équilibre hiérarchique du mix"""
        if len(hierarchy_levels) < 3:
            return {'status': 'insufficient_data', 'score': 0}
        
        # Vérification que la fondation est plus forte que les détails
        foundation = hierarchy_levels.get('foundation', -100)
        air = hierarchy_levels.get('air', -100)
        
        foundation_dominance = foundation - air
        
        if foundation_dominance > self.thresholds['hierarchy_ratio']:
            balance_status = 'excellent'
            balance_score = 95
        elif foundation_dominance > 3:
            balance_status = 'good'
            balance_score = 80
        elif foundation_dominance > 0:
            balance_status = 'acceptable'
            balance_score = 65
        else:
            balance_status = 'inverted'  # Problème : détails plus forts que fondation
            balance_score = 30
        
        return {
            'status': balance_status,
            'score': balance_score,
            'foundation_dominance_db': foundation_dominance
        }
    
    def _assess_mixing_workflow(self, anchor_analysis, hierarchy_analysis, tonal_compression, routing_quality):
        """Évaluation globale du workflow mixing"""
        
        # Score des ancrages (critique en électronique)
        anchor_scores = [data['strength_score'] for data in anchor_analysis.values() 
                        if data['importance'] in ['critical', 'important']]
        avg_anchor_score = np.mean(anchor_scores) if anchor_scores else 0
        
        # Score hiérarchique  
        hierarchy_score = hierarchy_analysis['hierarchy_balance']['score']
        
        # Score routing
        routing_score = routing_quality['quality_score']
        
        # Score global pondéré (ancrages = 50%, hiérarchie = 30%, routing = 20%)
        global_score = (avg_anchor_score * 0.5 + 
                       hierarchy_score * 0.3 + 
                       routing_score * 0.2)
        
        # Évaluation qualitative
        if global_score >= 90:
            workflow_quality = 'professional'
        elif global_score >= 75:
            workflow_quality = 'good'
        elif global_score >= 60:
            workflow_quality = 'amateur_plus'
        else:
            workflow_quality = 'needs_major_work'
        
        return {
            'global_score': float(global_score),
            'workflow_quality': workflow_quality,
            'anchor_contribution': float(avg_anchor_score),
            'hierarchy_contribution': float(hierarchy_score),
            'routing_contribution': float(routing_score),
            'main_recommendations': self._get_workflow_recommendations(
                workflow_quality, anchor_analysis, hierarchy_analysis
            )
        }
    
    def _get_anchor_recommendation(self, strength, consistency, importance):
        """Recommandations pour les ancrages"""
        if importance == 'critical':
            if strength == 'weak':
                return "🚨 CRITIQUE: Ancrage fondamental faible - Renforcer immédiatement"
            elif consistency == 'poor':
                return "⚠️ Ancrage instable - Améliorer la consistance avant autres traitements"
        
        if strength == 'weak':
            return f"Ancrage faible - Augmenter le niveau ou la présence"
        elif consistency == 'poor':
            return f"Ancrage irrégulier - Utiliser compression douce pour stabiliser"
        else:
            return "Ancrage solide - Bon travail"
    
    def _get_hierarchy_recommendations(self, hierarchy_assessment):
        """Recommandations hiérarchiques"""
        status = hierarchy_assessment['status']
        
        if status == 'inverted':
            return ["🚨 PRIORITÉ: Hiérarchie inversée - Réduire les hautes fréquences, renforcer les fondations"]
        elif status == 'acceptable':
            return ["Hiérarchie correcte mais peut être optimisée - Légère réduction des détails"]
        elif status == 'good':
            return ["Bonne hiérarchie - Peaufiner les niveaux relatifs"]
        else:
            return ["Excellente hiérarchie - Parfait équilibre fondation/détails"]
    
    def _get_tonal_recommendation(self, coloration_level, band_name):
        """Recommandations pour coloration tonale"""
        if coloration_level == 'significant':
            return f"Coloration excessive en {band_name} - Réduire ratio compression ou ajuster EQ"
        elif coloration_level == 'moderate':
            return f"Légère coloration en {band_name} - Surveiller, peut être volontaire"
        else:
            return f"Compression transparente en {band_name}"
    
    def _get_routing_recommendations(self, routing_issues):
        """Recommandations routing"""
        if not routing_issues:
            return ["Routing propre - Excellent travail"]
        
        recommendations = []
        for issue in routing_issues:
            if "corrélation" in issue:
                recommendations.append("Vérifier routing stéréo et phase")
            elif "transients" in issue:
                recommendations.append("Nettoyer les transients avec gating ou EQ")
            elif "réverbération" in issue:
                recommendations.append("Couper les queues de réverb avec gating")
        
        return recommendations
    
    def _get_workflow_recommendations(self, quality, anchor_analysis, hierarchy_analysis):
        """Recommandations workflow globales"""
        recommendations = []
        
        if quality == 'needs_major_work':
            recommendations.append("🔄 REVOIR LE WORKFLOW: Commencer par les ancrages, puis hiérarchie")
        
        # Focus sur les ancrages critiques faibles
        weak_critical_anchors = [
            name for name, data in anchor_analysis.items()
            if data['importance'] == 'critical' and data['anchor_strength'] == 'weak'
        ]
        
        if weak_critical_anchors:
            recommendations.append(f"🎯 PRIORITÉ: Renforcer ancrages {', '.join(weak_critical_anchors)}")
        
        # Problèmes hiérarchiques
        if hierarchy_analysis['hierarchy_balance']['status'] == 'inverted':
            recommendations.append("📊 Inverser la hiérarchie: Basses plus fortes que aigus")
        
        return recommendations
    
    def _analyze_effect_tails(self, audio_data, sample_rate):
        """
        Analyse intelligente des traînées d'effets
        Distingue les effets intentionnels des oublis
        """
        # Analyse optimisée de l'enveloppe 
        envelope = np.abs(audio_data)  # Éviter hilbert pour optimiser
        # Décimation pour traitement plus rapide
        if len(envelope) > 100000:
            decim_factor = len(envelope) // 50000
            envelope = envelope[::decim_factor]
        
        # Lissage plus léger
        if len(envelope) > 1000:
            envelope_smooth = signal.savgol_filter(envelope, min(101, len(envelope)//10), 2)
        else:
            envelope_smooth = envelope
        
        # Détection des zones de silence et des traînées
        max_level = np.max(envelope_smooth)
        silence_threshold = max_level * 0.01  # -40dB relatif
        
        # Trouver les zones de fin de morceau (derniers 10%)
        end_section_start = int(len(audio_data) * 0.9)
        end_section = envelope_smooth[end_section_start:]
        
        # Analyse des traînées en fin de morceau
        tail_characteristics = self._classify_tail_type(end_section, sample_rate)
        
        issues = []
        penalty = 0
        problematic_tails = False
        
        # Classification des traînées
        if tail_characteristics['type'] == 'abrupt_cut':
            # Coupure brutale = souvent intentionnelle en électronique
            pass  # Pas de problème
            
        elif tail_characteristics['type'] == 'natural_decay':
            # Décroissance naturelle = souvent intentionnelle
            if tail_characteristics['duration_seconds'] > 8:
                issues.append("Traînée très longue détectée - Vérifier si intentionnelle")
                penalty = 5  # Pénalité légère
                problematic_tails = True
                
        elif tail_characteristics['type'] == 'reverb_tail':
            # Traînée de réverb = peut être oubli ou effet créatif
            if tail_characteristics['spectral_consistency'] < 0.3:
                # Incohérence spectrale = probablement un oubli
                issues.append("Traînée de réverb incohérente - Possible oubli d'effet")
                penalty = 12
                problematic_tails = True
            elif tail_characteristics['duration_seconds'] > 6:
                # Très long mais cohérent = possiblement intentionnel
                issues.append("Traînée de réverb longue - Si non intentionnelle, couper avec gate")
                penalty = 6
                problematic_tails = True
                
        elif tail_characteristics['type'] == 'delay_feedback':
            # Feedback de delay = souvent créatif, mais peut déraper
            if tail_characteristics['irregularity'] > 0.7:
                issues.append("Feedback de delay chaotique - Contrôler ou couper")
                penalty = 8
                problematic_tails = True
                
        elif tail_characteristics['type'] == 'noise_tail':
            # Bruit résiduel = généralement un problème
            issues.append("Bruit résiduel détecté - Nettoyer avec gate/EQ")
            penalty = 15
            problematic_tails = True
            
        elif tail_characteristics['type'] == 'sustain_pad':
            # Pad qui traîne = peut être voulu pour l'ambiance
            if tail_characteristics['harmonic_content'] < 0.5:
                issues.append("Pad/sustain sans harmoniques - Vérifier routing")
                penalty = 7
                problematic_tails = True
        
        return {
            'problematic_tails': problematic_tails,
            'issues': issues,
            'penalty': penalty,
            'tail_analysis': tail_characteristics,
            'recommendations': self._get_tail_recommendations(tail_characteristics, issues)
        }
    
    def _classify_tail_type(self, end_section, sample_rate):
        """Classifie le type de traînée d'effet"""
        if len(end_section) == 0:
            return {'type': 'no_data', 'duration_seconds': 0}
        
        max_level = np.max(end_section)
        min_level = np.min(end_section)
        
        # Durée de la traînée
        silence_threshold = max_level * 0.1  # -20dB relatif
        above_threshold = end_section > silence_threshold
        
        if not np.any(above_threshold):
            return {'type': 'abrupt_cut', 'duration_seconds': 0}
        
        # Durée effective
        last_significant = np.where(above_threshold)[0][-1] if np.any(above_threshold) else 0
        duration_samples = last_significant
        duration_seconds = duration_samples / (sample_rate / len(end_section) * 10)  # Approximation
        
        # Analyse de la forme de décroissance
        if duration_seconds < 0.5:
            tail_type = 'abrupt_cut'
        elif duration_seconds > 10:
            tail_type = 'very_long_tail'
        else:
            # Analyse plus fine du type de traînée
            decay_section = end_section[:min(len(end_section), int(duration_samples * 1.2))]
            
            # Calcul de la régularité de décroissance
            if len(decay_section) > 10:
                log_decay = np.log(decay_section + 1e-12)
                decay_linearity = abs(np.corrcoef(np.arange(len(log_decay)), log_decay)[0, 1])
                
                # Analyse spectrale (approximation)
                decay_variations = np.std(np.diff(decay_section))
                mean_level = np.mean(decay_section)
                variation_ratio = decay_variations / (mean_level + 1e-12)
                
                # Classification basée sur les caractéristiques
                if decay_linearity > 0.8 and variation_ratio < 0.3:
                    tail_type = 'natural_decay'
                elif decay_linearity > 0.6 and variation_ratio < 0.5:
                    tail_type = 'reverb_tail'
                elif variation_ratio > 0.8:
                    tail_type = 'delay_feedback'
                elif decay_linearity < 0.3:
                    tail_type = 'noise_tail'
                else:
                    tail_type = 'sustain_pad'
            else:
                tail_type = 'short_tail'
        
        # Métriques additionnelles
        spectral_consistency = self._estimate_spectral_consistency(end_section)
        irregularity = np.std(end_section) / (np.mean(end_section) + 1e-12)
        harmonic_content = self._estimate_harmonic_content(end_section)
        
        return {
            'type': tail_type,
            'duration_seconds': duration_seconds,
            'spectral_consistency': spectral_consistency,
            'irregularity': irregularity,
            'harmonic_content': harmonic_content,
            'max_level_db': 20 * np.log10(max_level + 1e-12),
            'dynamic_range_db': 20 * np.log10((max_level / (min_level + 1e-12)))
        }
    
    def _estimate_spectral_consistency(self, signal_section):
        """Estime la cohérence spectrale (approximation sans FFT complète)"""
        if len(signal_section) < 50:
            return 0.5
        
        # Analyse des variations temporelles comme proxy
        # Une traînée cohérente varie de façon prévisible
        diff_signal = np.diff(signal_section)
        diff_consistency = 1 - (np.std(diff_signal) / (np.mean(np.abs(diff_signal)) + 1e-12))
        
        return max(0, min(1, diff_consistency))
    
    def _estimate_harmonic_content(self, signal_section):
        """Estime le contenu harmonique (approximation)"""
        if len(signal_section) < 20:
            return 0.5
        
        # Analyse de la régularité comme proxy du contenu harmonique
        # Signaux harmoniques sont plus réguliers que le bruit
        autocorr = np.correlate(signal_section, signal_section, mode='full')
        autocorr = autocorr[autocorr.size // 2:]
        
        if len(autocorr) > 10:
            # Pic d'autocorrélation = contenu tonal
            peak_ratio = np.max(autocorr[1:10]) / autocorr[0] if autocorr[0] > 0 else 0
            return min(1, peak_ratio)
        
        return 0.5
    
    def _get_tail_recommendations(self, tail_characteristics, issues):
        """Recommandations spécifiques pour les traînées"""
        recommendations = []
        tail_type = tail_characteristics['type']
        
        if not issues:
            if tail_type == 'natural_decay':
                recommendations.append("✅ Décroissance naturelle - Appropriée")
            elif tail_type == 'abrupt_cut':
                recommendations.append("✅ Coupure nette - Typique en électronique")
            else:
                recommendations.append("✅ Traînée d'effet cohérente")
        else:
            # Recommandations correctives
            if tail_type == 'reverb_tail':
                recommendations.append("🔧 Utiliser gate avec attack lent pour préserver la musicalité")
                recommendations.append("🔧 Si effet créatif, EQ la traînée pour cohérence tonale")
            elif tail_type == 'delay_feedback':
                recommendations.append("🔧 Contrôler feedback avec automation ou limiter")
            elif tail_type == 'noise_tail':
                recommendations.append("🔧 Gate agressif + EQ high-cut sur les traînées")
            elif tail_type == 'sustain_pad':
                recommendations.append("🔧 Vérifier routing des pads - Possibles fuites de signal")
            
            # Conseil général
            recommendations.append("💡 Tip: Écouter en contexte - L'effet sert-il la musique ?")
        
        return recommendations
    
    def _create_mixing_summary(self, results):
        """Crée le résumé mixing pour dashboard"""
        workflow_assess = results['workflow_assessment']
        
        # Ancrage le plus critique
        critical_anchors = {k: v for k, v in results['anchor_analysis'].items() 
                           if v['importance'] == 'critical'}
        
        weakest_anchor = min(critical_anchors.items(), 
                           key=lambda x: x[1]['strength_score']) if critical_anchors else None
        
        return {
            'workflow_quality': workflow_assess['workflow_quality'],
            'global_score': workflow_assess['global_score'],
            'anchor_quality': workflow_assess['anchor_contribution'],
            'hierarchy_quality': workflow_assess['hierarchy_contribution'],
            'routing_quality': workflow_assess['routing_contribution'],
            'weakest_critical_anchor': {
                'name': weakest_anchor[0] if weakest_anchor else 'none',
                'score': weakest_anchor[1]['strength_score'] if weakest_anchor else 100
            },
            'main_issues': len(results['routing_quality']['routing_issues']),
            'needs_immediate_attention': workflow_assess['global_score'] < 60,
            'primary_recommendation': workflow_assess['main_recommendations'][0] if workflow_assess['main_recommendations'] else "Workflow excellent"
        }