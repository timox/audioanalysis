#!/usr/bin/env python3
"""
Analyseur Audio Avancé avec Rapport Temporel
Améliore le système existant avec des visualisations temporelles 
et la détection de pistes fantômes/problématiques
"""

import librosa
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from scipy import signal
import soundfile as sf
from scipy.stats import zscore, pearsonr
import pandas as pd
import os
import glob
from pathlib import Path
from scipy.fft import fft, fftfreq
import warnings
from datetime import datetime, timedelta
import seaborn as sns

# Configuration matplotlib pour de meilleurs graphiques
plt.style.use('default')
sns.set_palette("husl")

warnings.filterwarnings("ignore", category=RuntimeWarning)
warnings.filterwarnings("ignore", category=UserWarning)

class EnhancedAudioAnalyzer:
    """Analyseur audio avec capacités de visualisation temporelle"""
    
    def __init__(self, audio_file):
        self.audio_file = audio_file
        self.y, self.sr = librosa.load(audio_file, sr=None)
        self.duration = len(self.y) / self.sr
        
    def analyze_temporal_activity(self, window_size=0.1, hop_size=0.05):
        """Analyse l'activité temporelle détaillée de la piste"""
        
        window_samples = int(window_size * self.sr)
        hop_samples = int(hop_size * self.sr)
        
        times = []
        rms_values = []
        peak_values = []
        spectral_centroids = []
        zero_crossing_rates = []
        activity_flags = []
        
        for i in range(0, len(self.y) - window_samples, hop_samples):
            segment = self.y[i:i + window_samples]
            
            # Calculs temporels
            rms = np.sqrt(np.mean(segment**2))
            peak = np.max(np.abs(segment))
            
            # Protection contre les valeurs nulles
            rms_db = 20 * np.log10(rms + 1e-10)
            peak_db = 20 * np.log10(peak + 1e-10)
            
            # Analyse spectrale du segment
            if len(segment) > 512:
                centroid = librosa.feature.spectral_centroid(y=segment, sr=self.sr)[0][0]
                zcr = librosa.feature.zero_crossing_rate(segment)[0][0]
            else:
                centroid = 0
                zcr = 0
            
            # Détection d'activité (seuil adaptatif)
            is_active = rms_db > -60 and peak_db > -50
            
            times.append(i / self.sr)
            rms_values.append(rms_db)
            peak_values.append(peak_db)
            spectral_centroids.append(centroid)
            zero_crossing_rates.append(zcr)
            activity_flags.append(is_active)
        
        return {
            'times': np.array(times),
            'rms_db': np.array(rms_values),
            'peak_db': np.array(peak_values),
            'spectral_centroids': np.array(spectral_centroids),
            'zero_crossing_rates': np.array(zero_crossing_rates),
            'activity_flags': np.array(activity_flags),
            'total_duration': self.duration,
            'active_duration': np.sum(activity_flags) * hop_size,
            'activity_ratio': np.sum(activity_flags) * hop_size / self.duration
        }
    
    def detect_ghost_track_issues(self, activity_data):
        """Détecte si une piste est fantôme ou a des problèmes temporels"""
        
        issues = []
        
        # 1. Piste fantôme (très peu d'activité)
        if activity_data['activity_ratio'] < 0.05:  # Moins de 5% du temps
            issues.append({
                'type': 'ghost_track',
                'severity': 'high',
                'message': f"Piste fantôme: seulement {activity_data['activity_ratio']*100:.1f}% d'activité",
                'suggestion': "Vérifier si cette piste doit être supprimée",
                'active_duration': activity_data['active_duration'],
                'total_duration': activity_data['total_duration']
            })
        
        # 2. Piste très faible
        median_rms = np.median(activity_data['rms_db'][activity_data['activity_flags']])
        if len(activity_data['rms_db'][activity_data['activity_flags']]) > 0 and median_rms < -40:
            issues.append({
                'type': 'very_quiet',
                'severity': 'medium',
                'message': f"Piste très faible: RMS médian {median_rms:.1f}dB",
                'suggestion': "Augmenter le gain ou vérifier l'utilité de cette piste",
                'median_rms': median_rms
            })
        
        # 3. Activité sporadique suspecte
        active_segments = self._find_active_segments(activity_data)
        if len(active_segments) > 10 and np.mean([seg['duration'] for seg in active_segments]) < 0.5:
            issues.append({
                'type': 'sporadic_activity',
                'severity': 'medium',
                'message': f"{len(active_segments)} segments courts d'activité",
                'suggestion': "Vérifier s'il y a des fuites ou parasites",
                'segments_count': len(active_segments),
                'avg_segment_duration': np.mean([seg['duration'] for seg in active_segments])
            })
        
        # 4. Début/fin avec parasites
        start_issues = self._check_start_end_artifacts(activity_data, 'start')
        end_issues = self._check_start_end_artifacts(activity_data, 'end')
        issues.extend(start_issues + end_issues)
        
        return issues
    
    def _find_active_segments(self, activity_data):
        """Trouve les segments d'activité continue"""
        segments = []
        in_segment = False
        start_time = 0
        
        for i, (time, active) in enumerate(zip(activity_data['times'], activity_data['activity_flags'])):
            if active and not in_segment:
                # Début d'un segment
                in_segment = True
                start_time = time
            elif not active and in_segment:
                # Fin d'un segment
                in_segment = False
                segments.append({
                    'start': start_time,
                    'end': time,
                    'duration': time - start_time
                })
        
        # Gérer le cas où le dernier segment va jusqu'à la fin
        if in_segment:
            segments.append({
                'start': start_time,
                'end': activity_data['times'][-1],
                'duration': activity_data['times'][-1] - start_time
            })
        
        return segments
    
    def _check_start_end_artifacts(self, activity_data, position='start'):
        """Vérifie les artifacts au début ou à la fin"""
        issues = []
        
        if position == 'start':
            check_duration = min(2.0, activity_data['total_duration'] * 0.1)  # 2s ou 10%
            mask = activity_data['times'] <= check_duration
            zone_name = "début"
        else:  # end
            check_duration = min(2.0, activity_data['total_duration'] * 0.1)
            mask = activity_data['times'] >= (activity_data['total_duration'] - check_duration)
            zone_name = "fin"
        
        if np.any(mask):
            zone_rms = activity_data['rms_db'][mask]
            zone_active = activity_data['activity_flags'][mask]
            
            # Vérifier s'il y a de l'activité très faible au début/fin
            weak_activity = (zone_rms > -60) & (zone_rms < -45) & zone_active
            
            if np.any(weak_activity):
                issues.append({
                    'type': f'{position}_artifacts',
                    'severity': 'low',
                    'message': f"Activité faible suspecte en {zone_name}",
                    'suggestion': f"Vérifier les fades ou couper le {zone_name}",
                    'position': position,
                    'affected_duration': np.sum(weak_activity) * 0.05  # hop_size
                })
        
        return issues

class EnhancedMultiTrackAnalyzer:
    """Analyseur multi-pistes avec visualisation temporelle"""
    
    def __init__(self, tracks_folder, expected_level_db=-12):
        self.tracks_folder = Path(tracks_folder)
        self.expected_level_db = expected_level_db
        self.track_analyses = {}
        self.temporal_data = {}
        self.problematic_tracks = []
        
    def analyze_all_tracks_enhanced(self):
        """Analyse toutes les pistes avec données temporelles"""
        
        # Recherche des fichiers audio
        audio_extensions = ['*.wav', '*.aiff', '*.flac', '*.mp3']
        audio_files = []
        
        for ext in audio_extensions:
            audio_files.extend(glob.glob(str(self.tracks_folder / ext)))
        
        if not audio_files:
            print(f"Aucun fichier audio trouvé dans {self.tracks_folder}")
            return None
        
        print(f"🔍 Analyse temporelle de {len(audio_files)} pistes...")
        
        for audio_file in audio_files:
            track_name = Path(audio_file).stem
            print(f"  📊 Analyse: {track_name}")
            
            try:
                # Analyse standard
                from audio_analyzer import AudioAnalyzer
                standard_analyzer = AudioAnalyzer(audio_file)
                standard_analysis = standard_analyzer.generate_mastering_recommendations()
                
                # Analyse temporelle avancée
                enhanced_analyzer = EnhancedAudioAnalyzer(audio_file)
                temporal_data = enhanced_analyzer.analyze_temporal_activity()
                ghost_issues = enhanced_analyzer.detect_ghost_track_issues(temporal_data)
                
                # Stockage des données
                self.track_analyses[track_name] = standard_analysis
                self.temporal_data[track_name] = {
                    'temporal_analysis': temporal_data,
                    'ghost_issues': ghost_issues,
                    'file_path': audio_file
                }
                
                # Ajout des problèmes de pistes fantômes aux recommandations
                if ghost_issues:
                    if 'recommendations' not in self.track_analyses[track_name]:
                        self.track_analyses[track_name]['recommendations'] = []
                    
                    for issue in ghost_issues:
                        self.track_analyses[track_name]['recommendations'].append({
                            'type': 'temporal',
                            'severity': issue['severity'],
                            'message': issue['message'],
                            'suggestion': issue['suggestion']
                        })
                
            except Exception as e:
                print(f"    ❌ Erreur sur {track_name}: {e}")
                continue
        
        return self.track_analyses
    
    def generate_temporal_visualization(self, output_dir=None):
        """Génère des visualisations temporelles détaillées"""
        
        if output_dir is None:
            output_dir = self.tracks_folder
        
        output_dir = Path(output_dir)
        
        print("📈 Génération des visualisations temporelles...")
        
        # 1. Vue d'ensemble de toutes les pistes
        self._create_overview_timeline(output_dir)
        
        # 2. Analyse détaillée des pistes problématiques
        self._create_problematic_tracks_details(output_dir)
        
        # 3. Matrice d'activité
        self._create_activity_matrix(output_dir)
        
        # 4. Détection de pistes fantômes
        self._create_ghost_tracks_report(output_dir)
        
        print(f"✅ Visualisations sauvegardées dans {output_dir}")
    
    def _create_overview_timeline(self, output_dir):
        """Crée une timeline d'ensemble de toutes les pistes"""
        
        fig, ax = plt.subplots(figsize=(16, max(8, len(self.temporal_data) * 0.8)))
        
        track_names = list(self.temporal_data.keys())
        colors = plt.cm.tab20(np.linspace(0, 1, len(track_names)))
        
        for i, (track_name, data) in enumerate(self.temporal_data.items()):
            temporal = data['temporal_analysis']
            
            # Ligne de base pour chaque piste
            y_pos = i
            
            # Activité (zones colorées)
            active_times = temporal['times'][temporal['activity_flags']]
            active_rms = temporal['rms_db'][temporal['activity_flags']]
            
            if len(active_times) > 0:
                # Normalisation des RMS pour la visualisation
                rms_normalized = (active_rms + 60) / 60  # -60dB = 0, 0dB = 1
                rms_normalized = np.clip(rms_normalized, 0, 1)
                
                # Scatter plot avec intensité basée sur RMS
                scatter = ax.scatter(active_times, [y_pos] * len(active_times), 
                                   c=rms_normalized, cmap='viridis', 
                                   s=20, alpha=0.7, 
                                   label=f"{track_name[:30]}...")
            
            # Détection des problèmes
            ghost_issues = data['ghost_issues']
            for issue in ghost_issues:
                if issue['type'] == 'ghost_track':
                    ax.axhline(y=y_pos, color='red', linestyle='--', alpha=0.5, linewidth=2)
                    ax.text(temporal['total_duration'] + 0.5, y_pos, 
                           '👻 FANTÔME', fontsize=8, color='red', weight='bold')
        
        ax.set_yticks(range(len(track_names)))
        ax.set_yticklabels([name[:30] + "..." if len(name) > 30 else name 
                           for name in track_names], fontsize=8)
        ax.set_xlabel('Temps (secondes)', fontsize=12)
        ax.set_title('Timeline d\'Activité - Vue d\'Ensemble du Projet', fontsize=14, weight='bold')
        ax.grid(True, alpha=0.3)
        
        # Colorbar pour l'intensité RMS
        sm = plt.cm.ScalarMappable(cmap='viridis', norm=plt.Normalize(vmin=-60, vmax=0))
        sm.set_array([])
        cbar = plt.colorbar(sm, ax=ax)
        cbar.set_label('Niveau RMS (dB)', rotation=270, labelpad=15)
        
        plt.tight_layout()
        plt.savefig(output_dir / 'timeline_overview.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def _create_problematic_tracks_details(self, output_dir):
        """Crée des graphiques détaillés pour les pistes problématiques"""
        
        problematic_tracks = []
        
        # Identification des pistes problématiques
        for track_name, data in self.temporal_data.items():
            ghost_issues = data['ghost_issues']
            has_high_severity = any(issue['severity'] == 'high' for issue in ghost_issues)
            
            if ghost_issues and has_high_severity:
                problematic_tracks.append(track_name)
        
        if not problematic_tracks:
            print("  ✅ Aucune piste problématique détectée")
            return
        
        print(f"  🔍 Analyse détaillée de {len(problematic_tracks)} pistes problématiques")
        
        for track_name in problematic_tracks[:5]:  # Limite à 5 pour éviter trop de graphiques
            self._create_single_track_detail(track_name, output_dir)
    
    def _create_single_track_detail(self, track_name, output_dir):
        """Crée un graphique détaillé pour une piste"""
        
        data = self.temporal_data[track_name]
        temporal = data['temporal_analysis']
        ghost_issues = data['ghost_issues']
        
        fig, axes = plt.subplots(3, 1, figsize=(14, 10), sharex=True)
        
        times = temporal['times']
        
        # 1. Niveaux RMS et Peak
        axes[0].plot(times, temporal['rms_db'], label='RMS', color='blue', alpha=0.7)
        axes[0].plot(times, temporal['peak_db'], label='Peak', color='red', alpha=0.7)
        axes[0].fill_between(times, temporal['rms_db'], -80, 
                            where=temporal['activity_flags'], 
                            alpha=0.3, color='green', label='Activité')
        axes[0].set_ylabel('Niveau (dB)')
        axes[0].set_title(f'Analyse Détaillée: {track_name}', weight='bold')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        axes[0].axhline(y=-60, color='orange', linestyle='--', alpha=0.5, label='Seuil silence')
        
        # 2. Centroïde spectral
        axes[1].plot(times, temporal['spectral_centroids'], color='purple', alpha=0.7)
        axes[1].set_ylabel('Centroïde Spectral (Hz)')
        axes[1].grid(True, alpha=0.3)
        axes[1].set_yscale('log')
        
        # 3. Taux de passages par zéro
        axes[2].plot(times, temporal['zero_crossing_rates'], color='orange', alpha=0.7)
        axes[2].set_ylabel('Zero Crossing Rate')
        axes[2].set_xlabel('Temps (secondes)')
        axes[2].grid(True, alpha=0.3)
        
        # Marquage des problèmes détectés
        for issue in ghost_issues:
            if issue['type'] == 'ghost_track':
                for ax in axes:
                    ax.axvspan(0, temporal['total_duration'], alpha=0.1, color='red')
                    ax.text(temporal['total_duration'] * 0.5, ax.get_ylim()[1] * 0.9, 
                           '👻 PISTE FANTÔME', ha='center', fontsize=12, 
                           bbox=dict(boxstyle="round,pad=0.3", facecolor="red", alpha=0.3))
        
        plt.tight_layout()
        safe_name = "".join(c for c in track_name if c.isalnum() or c in (' ', '-', '_')).rstrip()[:50]
        plt.savefig(output_dir / f'detail_{safe_name}.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def _create_activity_matrix(self, output_dir):
        """Crée une matrice d'activité heatmap"""
        
        # Préparation des données
        max_duration = max(data['temporal_analysis']['total_duration'] 
                          for data in self.temporal_data.values())
        
        time_resolution = 0.5  # 0.5 seconde de résolution
        time_bins = np.arange(0, max_duration + time_resolution, time_resolution)
        
        activity_matrix = []
        track_names = []
        
        for track_name, data in self.temporal_data.items():
            temporal = data['temporal_analysis']
            
            # Interpolation de l'activité sur la grille temporelle
            activity_interpolated = np.interp(time_bins[:-1], temporal['times'], 
                                            temporal['activity_flags'].astype(int))
            
            activity_matrix.append(activity_interpolated)
            track_names.append(track_name[:25] + "..." if len(track_name) > 25 else track_name)
        
        activity_matrix = np.array(activity_matrix)
        
        # Création de la heatmap
        fig, ax = plt.subplots(figsize=(max(12, max_duration/2), max(8, len(track_names) * 0.4)))
        
        im = ax.imshow(activity_matrix, aspect='auto', cmap='RdYlGn', 
                      extent=[0, max_duration, 0, len(track_names)])
        
        ax.set_yticks(np.arange(len(track_names)) + 0.5)
        ax.set_yticklabels(track_names, fontsize=8)
        ax.set_xlabel('Temps (secondes)', fontsize=12)
        ax.set_title('Matrice d\'Activité des Pistes', fontsize=14, weight='bold')
        
        # Colorbar
        cbar = plt.colorbar(im, ax=ax)
        cbar.set_label('Activité', rotation=270, labelpad=15)
        
        plt.tight_layout()
        plt.savefig(output_dir / 'activity_matrix.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def _create_ghost_tracks_report(self, output_dir):
        """Crée un rapport visuel des pistes fantômes"""
        
        ghost_tracks = []
        low_activity_tracks = []
        
        for track_name, data in self.temporal_data.items():
            temporal = data['temporal_analysis']
            ghost_issues = data['ghost_issues']
            
            activity_ratio = temporal['activity_ratio']
            
            for issue in ghost_issues:
                if issue['type'] == 'ghost_track':
                    ghost_tracks.append({
                        'name': track_name,
                        'activity_ratio': activity_ratio,
                        'active_duration': temporal['active_duration'],
                        'total_duration': temporal['total_duration']
                    })
                elif issue['type'] == 'very_quiet':
                    low_activity_tracks.append({
                        'name': track_name,
                        'activity_ratio': activity_ratio,
                        'median_rms': issue['median_rms']
                    })
        
        if not ghost_tracks and not low_activity_tracks:
            print("  ✅ Aucune piste fantôme détectée")
            return
        
        # Graphique des ratios d'activité
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
        
        # Graphique 1: Ratios d'activité
        all_tracks = list(self.temporal_data.keys())
        all_ratios = [self.temporal_data[track]['temporal_analysis']['activity_ratio'] 
                     for track in all_tracks]
        
        colors = ['red' if ratio < 0.05 else 'orange' if ratio < 0.2 else 'green' 
                 for ratio in all_ratios]
        
        bars1 = ax1.barh(range(len(all_tracks)), all_ratios, color=colors, alpha=0.7)
        ax1.set_yticks(range(len(all_tracks)))
        ax1.set_yticklabels([name[:25] + "..." if len(name) > 25 else name 
                            for name in all_tracks], fontsize=8)
        ax1.set_xlabel('Ratio d\'Activité')
        ax1.set_title('Détection de Pistes Fantômes', weight='bold')
        ax1.axvline(x=0.05, color='red', linestyle='--', alpha=0.7, label='Seuil fantôme (5%)')
        ax1.axvline(x=0.2, color='orange', linestyle='--', alpha=0.7, label='Seuil faible (20%)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Graphique 2: Durées actives
        all_durations = [self.temporal_data[track]['temporal_analysis']['active_duration'] 
                        for track in all_tracks]
        
        bars2 = ax2.barh(range(len(all_tracks)), all_durations, color=colors, alpha=0.7)
        ax2.set_xlabel('Durée Active (secondes)')
        ax2.set_title('Durées d\'Activité Réelles', weight='bold')
        ax2.grid(True, alpha=0.3)
        
        # Annotations pour les pistes fantômes
        for i, (track, ratio) in enumerate(zip(all_tracks, all_ratios)):
            if ratio < 0.05:
                ax1.annotate('👻', xy=(ratio, i), xytext=(ratio + 0.02, i),
                           fontsize=16, ha='left', va='center')
        
        plt.tight_layout()
        plt.savefig(output_dir / 'ghost_tracks_analysis.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def generate_enhanced_report(self):
        """Génère un rapport amélioré avec informations temporelles"""
        
        if not self.track_analyses:
            print("Aucune analyse disponible")
            return None
        
        print(f"\n{'='*60}")
        print(f"RAPPORT D'ANALYSE AVANCÉ AVEC TIMELINE")
        print(f"{'='*60}")
        
        print(f"\n📁 Dossier: {self.tracks_folder}")
        print(f"🎵 Nombre de pistes: {len(self.track_analyses)}")
        
        # Génération des visualisations
        self.generate_temporal_visualization()
        
        # Statistiques temporelles
        self._print_temporal_statistics()
        
        # Détection de pistes fantômes
        ghost_tracks = self._identify_ghost_tracks()
        
        # Problèmes critiques avec informations temporelles
        self._print_critical_issues_with_timeline()
        
        # Recommandations avec priorités temporelles
        self._print_temporal_recommendations()
        
        # Sauvegarde du rapport enrichi
        self._save_enhanced_report()
        
        return {
            'total_tracks': len(self.track_analyses),
            'ghost_tracks': ghost_tracks,
            'temporal_data': self.temporal_data,
            'analyses': self.track_analyses
        }
    
    def _print_temporal_statistics(self):
        """Affiche les statistiques temporelles"""
        
        print(f"\n📊 STATISTIQUES TEMPORELLES:")
        
        total_duration = max(data['temporal_analysis']['total_duration'] 
                           for data in self.temporal_data.values())
        
        active_tracks_per_second = []
        for t in np.arange(0, total_duration, 1.0):  # Par seconde
            active_count = 0
            for data in self.temporal_data.values():
                temporal = data['temporal_analysis']
                # Vérifier si la piste est active à ce moment
                time_idx = np.searchsorted(temporal['times'], t)
                if time_idx < len(temporal['activity_flags']) and temporal['activity_flags'][time_idx]:
                    active_count += 1
            active_tracks_per_second.append(active_count)
        
        print(f"  🕐 Durée totale du projet: {total_duration:.1f}s")
        print(f"  📈 Pistes actives simultanément (max): {max(active_tracks_per_second)}")
        print(f"  📊 Pistes actives simultanément (moyenne): {np.mean(active_tracks_per_second):.1f}")
        
        # Moments de pic d'activité
        peak_times = np.where(np.array(active_tracks_per_second) == max(active_tracks_per_second))[0]
        if len(peak_times) > 0:
            print(f"  🎯 Pic d'activité à: {peak_times[0]}s-{peak_times[-1]}s")
    
    def _identify_ghost_tracks(self):
        """Identifie et liste les pistes fantômes"""
        
        ghost_tracks = []
        quiet_tracks = []
        
        for track_name, data in self.temporal_data.items():
            ghost_issues = data['ghost_issues']
            
            for issue in ghost_issues:
                if issue['type'] == 'ghost_track':
                    ghost_tracks.append({
                        'name': track_name,
                        'activity_ratio': issue.get('active_duration', 0) / issue.get('total_duration', 1),
                        'issue': issue
                    })
                elif issue['type'] == 'very_quiet':
                    quiet_tracks.append({
                        'name': track_name,
                        'median_rms': issue.get('median_rms', -100),
                        'issue': issue
                    })
        
        if ghost_tracks:
            print(f"\n👻 PISTES FANTÔMES DÉTECTÉES ({len(ghost_tracks)}):")
            for ghost in ghost_tracks:
                print(f"  • {ghost['name']}: {ghost['activity_ratio']*100:.1f}% d'activité")
                print(f"    → {ghost['issue']['suggestion']}")
        
        if quiet_tracks:
            print(f"\n🔇 PISTES TRÈS FAIBLES ({len(quiet_tracks)}):")
            for quiet in quiet_tracks:
                print(f"  • {quiet['name']}: RMS médian {quiet['median_rms']:.1f}dB")
                print(f"    → {quiet['issue']['suggestion']}")
        
        return ghost_tracks
    
    def _print_critical_issues_with_timeline(self):
        """Affiche les problèmes critiques avec informations temporelles"""
        
        critical_issues = []
        for track_name, analysis in self.track_analyses.items():
            if 'recommendations' in analysis:
                for rec in analysis['recommendations']:
                    if rec['severity'] == 'high':
                        # Ajout d'informations temporelles si disponibles
                        temporal_info = ""
                        if track_name in self.temporal_data:
                            temporal = self.temporal_data[track_name]['temporal_analysis']
                            temporal_info = f" (activité: {temporal['activity_ratio']*100:.1f}%)"
                        
                        critical_issues.append(f"{track_name}{temporal_info}: {rec['message']}")
        
        if critical_issues:
            print(f"\n🚨 PROBLÈMES CRITIQUES AVEC TIMELINE ({len(critical_issues)}):")
            for issue in critical_issues[:10]:  # Top 10
                print(f"  • {issue}")
    
    def _print_temporal_recommendations(self):
        """Affiche les recommandations avec priorités basées sur l'analyse temporelle"""
        
        print(f"\n🎛️ RECOMMANDATIONS AVEC PRIORITÉS TEMPORELLES:")
        
        # Tri des pistes par priorité (fantômes d'abord)
        priority_tracks = []
        
        for track_name, data in self.temporal_data.items():
            ghost_issues = data['ghost_issues']
            priority = 0
            
            # Calcul de priorité
            for issue in ghost_issues:
                if issue['type'] == 'ghost_track':
                    priority += 10
                elif issue['severity'] == 'high':
                    priority += 5
                elif issue['severity'] == 'medium':
                    priority += 2
            
            if priority > 0:
                priority_tracks.append((track_name, priority, ghost_issues))
        
        # Tri par priorité décroissante
        priority_tracks.sort(key=lambda x: x[1], reverse=True)
        
        if priority_tracks:
            print("  📋 ORDRE DE PRIORITÉ POUR LES CORRECTIONS:")
            for i, (track_name, priority, issues) in enumerate(priority_tracks[:5]):
                print(f"  {i+1}. {track_name} (score: {priority})")
                for issue in issues[:2]:  # Max 2 problèmes par piste
                    print(f"     → {issue['message']}")
        else:
            print("  ✅ Aucune correction urgente nécessaire")
    
    def _save_enhanced_report(self):
        """Sauvegarde le rapport enrichi"""
        
        report_file = self.tracks_folder / "enhanced_mastering_report.txt"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("RAPPORT D'ANALYSE MASTERING AVANCÉ\n")
            f.write("="*40 + "\n\n")
            f.write(f"Généré le: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Section pistes fantômes
            f.write("👻 PISTES FANTÔMES ET PROBLÉMATIQUES\n")
            f.write("-"*35 + "\n")
            
            for track_name, data in self.temporal_data.items():
                ghost_issues = data['ghost_issues']
                temporal = data['temporal_analysis']
                
                if ghost_issues:
                    f.write(f"\nPISTE: {track_name}\n")
                    f.write(f"Activité: {temporal['activity_ratio']*100:.1f}% ")
                    f.write(f"({temporal['active_duration']:.1f}s sur {temporal['total_duration']:.1f}s)\n")
                    
                    for issue in ghost_issues:
                        f.write(f"[{issue['severity']}] {issue['message']}\n")
                        f.write(f"  → {issue['suggestion']}\n")
            
            # Section analyse standard
            f.write(f"\n\n🎛️ ANALYSE MASTERING STANDARD\n")
            f.write("-"*30 + "\n")
            
            for track_name, analysis in self.track_analyses.items():
                if 'recommendations' in analysis and analysis['recommendations']:
                    f.write(f"\nPISTE: {track_name}\n")
                    f.write("-" * 20 + "\n")
                    
                    for rec in analysis['recommendations']:
                        if rec['type'] != 'temporal':  # Éviter les doublons
                            f.write(f"[{rec['severity']}] {rec['message']}\n")
                            f.write(f"  → {rec['suggestion']}\n")
        
        print(f"\n💾 Rapport enrichi sauvegardé: {report_file}")
        print(f"📈 Graphiques sauvegardés dans: {self.tracks_folder}")

# Fonction principale d'analyse enrichie
def analyze_project_enhanced(tracks_folder, expected_level_db=-12):
    """Analyse complète avec visualisations temporelles"""
    
    analyzer = EnhancedMultiTrackAnalyzer(tracks_folder, expected_level_db)
    
    # Analyse enrichie
    analyses = analyzer.analyze_all_tracks_enhanced()
    
    if analyses:
        # Génération du rapport enrichi
        report = analyzer.generate_enhanced_report()
        return report
    else:
        print("Aucune piste analysée")
        return None

if __name__ == "__main__":
    print("🎵 Analyseur Audio Avancé avec Timeline")
    print("="*45)
    
    # Test sur le dossier stems_renoise
    tracks_folder = "./stems_renoise"
    
    if Path(tracks_folder).exists():
        try:
            report = analyze_project_enhanced(tracks_folder, expected_level_db=-12)
            
            if report:
                print(f"\n✅ Analyse enrichie terminée!")
                print(f"📊 {report['total_tracks']} pistes analysées")
                print(f"👻 {len(report.get('ghost_tracks', []))} pistes fantômes détectées")
                print(f"\n📈 Consultez les graphiques générés dans le dossier stems_renoise/")
            
        except Exception as e:
            print(f"❌ Erreur: {e}")
            import traceback
            traceback.print_exc()
    else:
        print(f"📂 Dossier {tracks_folder} non trouvé")
        print("💡 Placez vos fichiers audio dans ce dossier")