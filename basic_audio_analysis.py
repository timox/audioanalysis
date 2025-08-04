#!/usr/bin/env python3
"""
Analyse Audio Basique - Sans dépendances lourdes
Analyse la structure des fichiers audio sans librosa/matplotlib
"""

import os
import json
import wave
import struct
from pathlib import Path
import statistics

class BasicAudioAnalyzer:
    """Analyseur audio basique utilisant seulement wave et struct"""
    
    def __init__(self, folder_path="."):
        self.folder_path = Path(folder_path)
        self.results = {
            'meta': {
                'analysis_type': 'basic_audio_analysis',
                'total_files': 0,
                'analysis_timestamp': None
            },
            'files': {},
            'project_summary': {}
        }
    
    def analyze_wav_file(self, file_path):
        """Analyse basique d'un fichier WAV"""
        
        try:
            with wave.open(str(file_path), 'rb') as wav_file:
                # Métadonnées de base
                frames = wav_file.getnframes()
                sample_rate = wav_file.getframerate()
                channels = wav_file.getnchannels()
                sample_width = wav_file.getsampwidth()
                duration = frames / sample_rate
                
                # Lecture d'échantillons pour analyse
                # Limite à 1 million d'échantillons pour la performance
                max_samples = min(frames, 1000000)
                wav_file.setpos(0)
                
                # Lecture des données
                raw_audio = wav_file.readframes(max_samples)
                
                # Conversion selon la largeur d'échantillon
                if sample_width == 1:
                    samples = struct.unpack(f'{max_samples * channels}B', raw_audio)
                    samples = [(s - 128) / 128.0 for s in samples]  # Normalisation
                elif sample_width == 2:
                    samples = struct.unpack(f'{max_samples * channels}h', raw_audio)
                    samples = [s / 32768.0 for s in samples]  # Normalisation
                elif sample_width == 3:
                    # 24-bit samples - lecture par chunks de 3 bytes
                    samples = []
                    for i in range(0, len(raw_audio), 3):
                        if i + 2 < len(raw_audio):
                            # Lecture little-endian 24-bit
                            sample = struct.unpack('<I', raw_audio[i:i+3] + b'\x00')[0]
                            # Conversion en signed 24-bit
                            if sample & 0x800000:
                                sample -= 0x1000000
                            samples.append(sample / 8388608.0)  # Normalisation 24-bit
                elif sample_width == 4:
                    samples = struct.unpack(f'{max_samples * channels}i', raw_audio)
                    samples = [s / 2147483648.0 for s in samples]  # Normalisation
                else:
                    samples = []
                
                # Analyses basiques
                analysis = self._analyze_samples(samples, sample_rate, duration, channels)
                
                return {
                    'file_info': {
                        'duration': duration,
                        'sample_rate': sample_rate,
                        'channels': channels,
                        'sample_width': sample_width,
                        'total_frames': frames,
                        'file_size_mb': file_path.stat().st_size / (1024 * 1024)
                    },
                    'audio_analysis': analysis,
                    'status': 'success'
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'file_info': {
                    'file_size_mb': file_path.stat().st_size / (1024 * 1024) if file_path.exists() else 0
                }
            }
    
    def _analyze_samples(self, samples, sample_rate, duration, channels):
        """Analyse les échantillons audio"""
        
        if not samples:
            return {'status': 'no_samples'}
        
        # Statistiques de base
        abs_samples = [abs(s) for s in samples]
        
        # Niveau RMS approximatif
        rms = (sum(s*s for s in samples) / len(samples)) ** 0.5
        
        # Pic maximum
        peak = max(abs_samples) if abs_samples else 0
        
        # Détection de silence (seuil très bas)
        silence_threshold = 0.001
        silent_samples = sum(1 for s in abs_samples if s < silence_threshold)
        silence_ratio = silent_samples / len(abs_samples)
        
        # Détection de clipping (seuil très élevé)
        clipping_threshold = 0.95
        clipped_samples = sum(1 for s in abs_samples if s > clipping_threshold)
        clipping_ratio = clipped_samples / len(abs_samples)
        
        # Analyse de dynamique simple
        # Divise en segments pour analyser les variations
        segment_size = len(samples) // 100  # 100 segments
        if segment_size > 0:
            segment_rms = []
            for i in range(0, len(samples) - segment_size, segment_size):
                segment = samples[i:i + segment_size]
                seg_rms = (sum(s*s for s in segment) / len(segment)) ** 0.5
                segment_rms.append(seg_rms)
            
            dynamic_range = max(segment_rms) - min(segment_rms) if segment_rms else 0
            rms_variation = statistics.stdev(segment_rms) if len(segment_rms) > 1 else 0
        else:
            dynamic_range = 0
            rms_variation = 0
        
        # Détection d'activité (changements brusques)
        activity_threshold = 0.1
        activity_changes = 0
        if len(abs_samples) > 1:
            for i in range(1, len(abs_samples)):
                if abs(abs_samples[i] - abs_samples[i-1]) > activity_threshold:
                    activity_changes += 1
        
        activity_ratio = activity_changes / len(abs_samples) if abs_samples else 0
        
        return {
            'rms_level': rms,
            'peak_level': peak,
            'dynamic_range': dynamic_range,
            'rms_variation': rms_variation,
            'silence_ratio': silence_ratio,
            'clipping_ratio': clipping_ratio,
            'activity_ratio': activity_ratio,
            'is_likely_silent': silence_ratio > 0.9,
            'has_clipping': clipping_ratio > 0.001,
            'is_highly_dynamic': dynamic_range > 0.3,
            'is_active': activity_ratio > 0.05
        }
    
    def analyze_all_files(self):
        """Analyse tous les fichiers WAV du dossier"""
        
        print(f"🔍 Analyse des fichiers dans: {self.folder_path}")
        
        # Trouve tous les fichiers WAV
        wav_files = list(self.folder_path.glob("*.wav"))
        
        if not wav_files:
            print("❌ Aucun fichier WAV trouvé")
            return None
        
        print(f"📊 {len(wav_files)} fichiers WAV trouvés")
        self.results['meta']['total_files'] = len(wav_files)
        
        # Analyse chaque fichier
        for i, wav_file in enumerate(wav_files, 1):
            print(f"  🎵 {i:2d}/{len(wav_files)} - {wav_file.name}")
            
            analysis = self.analyze_wav_file(wav_file)
            self.results['files'][wav_file.name] = analysis
        
        # Génère un résumé du projet
        self._generate_project_summary()
        
        return self.results
    
    def _generate_project_summary(self):
        """Génère un résumé du projet"""
        
        successful_analyses = [
            data for data in self.results['files'].values() 
            if data.get('status') == 'success' and 'audio_analysis' in data and 'rms_level' in data['audio_analysis']
        ]
        
        if not successful_analyses:
            self.results['project_summary'] = {'status': 'no_successful_analysis'}
            return
        
        # Statistiques globales
        durations = [data['file_info']['duration'] for data in successful_analyses]
        sample_rates = [data['file_info']['sample_rate'] for data in successful_analyses]
        rms_levels = [data['audio_analysis']['rms_level'] for data in successful_analyses]
        peak_levels = [data['audio_analysis']['peak_level'] for data in successful_analyses]
        
        # Classification des stems
        silent_files = [
            name for name, data in self.results['files'].items()
            if data.get('status') == 'success' and data['audio_analysis']['is_likely_silent']
        ]
        
        clipped_files = [
            name for name, data in self.results['files'].items()
            if data.get('status') == 'success' and data['audio_analysis']['has_clipping']
        ]
        
        dynamic_files = [
            name for name, data in self.results['files'].items()
            if data.get('status') == 'success' and data['audio_analysis']['is_highly_dynamic']
        ]
        
        active_files = [
            name for name, data in self.results['files'].items()
            if data.get('status') == 'success' and data['audio_analysis']['is_active']
        ]
        
        # Détection du master
        master_candidates = [
            name for name in self.results['files'].keys()
            if 'master' in name.lower() or 'mix' in name.lower() or 'final' in name.lower()
        ]
        
        self.results['project_summary'] = {
            'status': 'analysis_complete',
            'global_stats': {
                'total_duration': sum(durations),
                'average_duration': statistics.mean(durations),
                'consistent_sample_rate': len(set(sample_rates)) == 1,
                'main_sample_rate': statistics.mode(sample_rates) if sample_rates else None,
                'average_rms': statistics.mean(rms_levels),
                'max_peak': max(peak_levels),
                'overall_dynamic_range': max(peak_levels) - min(rms_levels)
            },
            'file_classification': {
                'silent_files': silent_files,
                'clipped_files': clipped_files,
                'dynamic_files': dynamic_files,
                'active_files': active_files,
                'master_candidates': master_candidates,
                'total_stems': len(successful_analyses) - len(master_candidates)
            },
            'project_characteristics': self._analyze_project_characteristics(successful_analyses)
        }
    
    def _analyze_project_characteristics(self, analyses):
        """Analyse les caractéristiques du projet"""
        
        # Calcul des moyennes
        avg_rms = statistics.mean([a['audio_analysis']['rms_level'] for a in analyses])
        avg_peak = statistics.mean([a['audio_analysis']['peak_level'] for a in analyses])
        avg_dynamic = statistics.mean([a['audio_analysis']['dynamic_range'] for a in analyses])
        avg_activity = statistics.mean([a['audio_analysis']['activity_ratio'] for a in analyses])
        
        # Classification du style de projet
        characteristics = []
        
        if avg_rms < 0.1:
            characteristics.append("low_levels")
        elif avg_rms > 0.5:
            characteristics.append("high_levels")
        
        if avg_dynamic > 0.3:
            characteristics.append("highly_dynamic")
        elif avg_dynamic < 0.1:
            characteristics.append("compressed")
        
        if avg_activity > 0.1:
            characteristics.append("highly_active")
        elif avg_activity < 0.02:
            characteristics.append("static")
        
        if avg_peak > 0.9:
            characteristics.append("loud_mix")
        
        # Estimation du genre basique
        if "highly_dynamic" in characteristics and "highly_active" in characteristics:
            estimated_genre = "experimental_complex"
        elif "compressed" in characteristics and "highly_active" in characteristics:
            estimated_genre = "electronic_dance"
        elif "low_levels" in characteristics:
            estimated_genre = "ambient_minimal"
        else:
            estimated_genre = "unknown"
        
        return {
            'characteristics': characteristics,
            'estimated_genre': estimated_genre,
            'complexity_level': 'high' if len(characteristics) > 3 else 'medium' if len(characteristics) > 1 else 'low',
            'audio_metrics': {
                'average_rms': avg_rms,
                'average_peak': avg_peak,
                'average_dynamic_range': avg_dynamic,
                'average_activity': avg_activity
            }
        }
    
    def save_results(self, output_file="basic_audio_analysis.json"):
        """Sauvegarde les résultats"""
        
        output_path = self.folder_path / output_file
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(self.results, f, indent=2, ensure_ascii=False)
            print(f"💾 Résultats sauvegardés: {output_path}")
            return True
        except Exception as e:
            print(f"❌ Erreur sauvegarde: {e}")
            return False
    
    def display_summary(self):
        """Affiche un résumé des résultats"""
        
        if not self.results.get('project_summary'):
            print("❌ Aucun résumé disponible")
            return
        
        summary = self.results['project_summary']
        
        print("\n" + "=" * 50)
        print("📊 RÉSUMÉ DE L'ANALYSE AUDIO BASIQUE")
        print("=" * 50)
        
        # Vérifier si l'analyse a réussi
        if summary.get('status') == 'no_successful_analysis':
            print("❌ Aucune analyse réussie")
            print("💡 Vérifiez que les fichiers audio sont valides et accessibles")
            return
        
        # Stats globales
        stats = summary['global_stats']
        print(f"⏱️  Durée totale: {stats['total_duration']:.1f}s")
        print(f"🎵 Sample rate: {stats['main_sample_rate']}Hz ({'✅ Cohérent' if stats['consistent_sample_rate'] else '⚠️ Incohérent'})")
        print(f"📊 RMS moyen: {stats['average_rms']:.3f}")
        print(f"📈 Pic maximum: {stats['max_peak']:.3f}")
        
        # Classification des fichiers
        classification = summary['file_classification']
        print(f"\n📂 CLASSIFICATION DES FICHIERS:")
        print(f"🔇 Silencieux: {len(classification['silent_files'])}")
        print(f"⚡ Clippés: {len(classification['clipped_files'])}")
        print(f"🎛️ Dynamiques: {len(classification['dynamic_files'])}")
        print(f"🎵 Actifs: {len(classification['active_files'])}")
        print(f"🎯 Masters: {len(classification['master_candidates'])}")
        print(f"🎼 Stems: {classification['total_stems']}")
        
        # Caractéristiques du projet
        characteristics = summary['project_characteristics']
        print(f"\n🎨 CARACTÉRISTIQUES DU PROJET:")
        print(f"Genre estimé: {characteristics['estimated_genre']}")
        print(f"Complexité: {characteristics['complexity_level']}")
        print(f"Attributs: {', '.join(characteristics['characteristics'])}")

def run_basic_audio_analysis(folder_path="."):
    """Point d'entrée principal"""
    
    print("🚀 ANALYSE AUDIO BASIQUE")
    print("=" * 30)
    
    analyzer = BasicAudioAnalyzer(folder_path)
    results = analyzer.analyze_all_files()
    
    if results:
        analyzer.display_summary()
        analyzer.save_results()
        return results
    else:
        print("❌ Échec de l'analyse")
        return None

if __name__ == "__main__":
    import sys
    folder = sys.argv[1] if len(sys.argv) > 1 else "."
    run_basic_audio_analysis(folder)