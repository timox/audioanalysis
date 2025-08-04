#!/usr/bin/env python3
"""
Analyseur de Comparaison Simplifié
Version sans dépendances externes (wave + math uniquement)
Compatible avec votre environnement actuel
"""

import wave
import math
import json
import subprocess
import tempfile
from pathlib import Path
from .base_analyzer import BaseAnalyzer

class SimpleComparisonAnalyzer(BaseAnalyzer):
    """Analyseur de comparaison utilisant uniquement wave et math"""
    
    def __init__(self):
        super().__init__(analyzer_name="comparison_analyzer", version="1.0")
        # Définition des bandes simplifiées
        self.frequency_bands = {
            'bass': {'range': (20, 250), 'name': 'Graves'},
            'mid': {'range': (250, 4000), 'name': 'Mediums'},
            'treble': {'range': (4000, 20000), 'name': 'Aigus'}
        }
        
        # Seuils de comparaison
        self.thresholds = {
            'significant_difference_db': 3.0,
            'major_difference_db': 6.0
        }
    
    def convert_mp3_to_wav_temp(self, mp3_path):
        """Convertit un MP3 vers WAV temporaire avec ffmpeg"""
        temp_wav = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
        temp_wav.close()
        
        try:
            cmd = ['ffmpeg', '-i', str(mp3_path), '-y', temp_wav.name]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                raise Exception(f"Erreur ffmpeg: {result.stderr}")
            return temp_wav.name
        except Exception as e:
            Path(temp_wav.name).unlink(missing_ok=True)
            raise e
    
    def analyze_audio_file(self, file_path):
        """Analyse un fichier audio (WAV ou MP3)"""
        file_path = Path(file_path)
        
        if file_path.suffix.lower() == '.mp3':
            # Conversion MP3 -> WAV temporaire
            temp_wav = None
            try:
                temp_wav = self.convert_mp3_to_wav_temp(file_path)
                return self.analyze_wav_file(temp_wav)
            finally:
                if temp_wav and Path(temp_wav).exists():
                    Path(temp_wav).unlink()
        else:
            return self.analyze_wav_file(file_path)

    def analyze_wav_file(self, file_path):
        """Analyse basique d'un fichier WAV"""
        
        file_path = Path(file_path)  # Assurer que c'est un Path
        
        try:
            with wave.open(str(file_path), 'rb') as wf:
                frames = wf.getnframes()
                sample_rate = wf.getframerate()
                channels = wf.getnchannels()
                sample_width = wf.getsampwidth()
                duration = frames / sample_rate if sample_rate > 0 else 0
                
                # Lecture des données audio (premiers 10 secondes max)
                max_frames = min(frames, sample_rate * 10)
                audio_bytes = wf.readframes(max_frames)
                
                # Analyse basique
                analysis = {
                    'file_info': {
                        'name': file_path.name,
                        'duration_seconds': duration,
                        'sample_rate': sample_rate,
                        'channels': channels,
                        'bit_depth': sample_width * 8,
                        'size_mb': file_path.stat().st_size / (1024 * 1024)
                    },
                    'audio_analysis': self._analyze_audio_data(audio_bytes, sample_width, sample_rate, max_frames)
                }
                
                return analysis
                
        except Exception as e:
            print(f"❌ Erreur analyse {file_path.name}: {e}")
            return None
    
    def _analyze_audio_data(self, audio_bytes, sample_width, sample_rate, num_frames):
        """Analyse les données audio brutes"""
        
        # Conversion en valeurs numériques
        if sample_width == 1:  # 8-bit
            max_val = 128
            samples = [b - 128 for b in audio_bytes]
        elif sample_width == 2:  # 16-bit
            max_val = 32768
            samples = []
            for i in range(0, len(audio_bytes), 2):
                if i + 1 < len(audio_bytes):
                    val = int.from_bytes(audio_bytes[i:i+2], byteorder='little', signed=True)
                    samples.append(val)
        else:  # 24-bit ou 32-bit
            max_val = 2**(sample_width * 8 - 1)
            samples = []
            for i in range(0, len(audio_bytes), sample_width):
                if i + sample_width <= len(audio_bytes):
                    val = int.from_bytes(audio_bytes[i:i+sample_width], byteorder='little', signed=True)
                    samples.append(val)
        
        if not samples:
            return {'error': 'Impossible de lire les échantillons audio'}
        
        # Calculs basiques
        num_samples = len(samples)
        
        # Niveau RMS
        sum_squares = sum(s * s for s in samples)
        rms = math.sqrt(sum_squares / num_samples) if num_samples > 0 else 0
        rms_db = 20 * math.log10(rms / max_val) if rms > 0 else -96
        
        # Niveau de crête
        peak = max(abs(s) for s in samples)
        peak_db = 20 * math.log10(peak / max_val) if peak > 0 else -96
        
        # Range dynamique approximatif
        dynamic_range_db = peak_db - rms_db
        
        # Détection de silences
        silence_threshold = max_val * 0.01  # -40 dB environ
        silent_samples = sum(1 for s in samples if abs(s) < silence_threshold)
        silence_ratio = silent_samples / num_samples
        
        # Analyse d'activité (approximative)
        # Divise en segments et analyse l'activité
        segment_size = max(1, num_samples // 100)  # 100 segments
        active_segments = 0
        
        for i in range(0, num_samples, segment_size):
            segment = samples[i:i+segment_size]
            if segment:
                segment_rms = math.sqrt(sum(s * s for s in segment) / len(segment))
                if segment_rms > max_val * 0.01:  # Au-dessus du seuil de silence
                    active_segments += 1
        
        activity_ratio = active_segments / (num_samples // segment_size) if num_samples > segment_size else 1
        
        return {
            'rms_db': rms_db,
            'peak_db': peak_db,
            'dynamic_range_db': dynamic_range_db,
            'silence_ratio': silence_ratio,
            'activity_ratio': activity_ratio,
            'num_samples_analyzed': num_samples,
            'is_mostly_silent': silence_ratio > 0.8,
            'is_very_dynamic': dynamic_range_db > 20,
            'is_compressed': dynamic_range_db < 8
        }
    
    def compare_two_files(self, file1_path, file2_path):
        """Compare deux fichiers audio"""
        
        print(f"\n🔍 COMPARAISON: {file1_path.name} vs {file2_path.name}")
        print("=" * 60)
        
        # Analyse des deux fichiers
        analysis1 = self.analyze_audio_file(file1_path)
        analysis2 = self.analyze_audio_file(file2_path)
        
        if not analysis1 or not analysis2:
            print("❌ Impossible d'analyser un ou plusieurs fichiers")
            return None
        
        # Comparaison des métadonnées
        meta_comparison = self._compare_metadata(analysis1['file_info'], analysis2['file_info'])
        
        # Comparaison audio
        audio_comparison = self._compare_audio_analysis(
            analysis1['audio_analysis'], 
            analysis2['audio_analysis']
        )
        
        # Résultats
        comparison_results = {
            'files': {
                'file1': analysis1['file_info'],
                'file2': analysis2['file_info']
            },
            'metadata_comparison': meta_comparison,
            'audio_comparison': audio_comparison,
            'overall_assessment': self._assess_comparison(meta_comparison, audio_comparison)
        }
        
        self._display_comparison_results(comparison_results)
        
        return comparison_results
    
    def _compare_metadata(self, meta1, meta2):
        """Compare les métadonnées des fichiers"""
        
        return {
            'sample_rate_match': meta1['sample_rate'] == meta2['sample_rate'],
            'channels_match': meta1['channels'] == meta2['channels'],
            'bit_depth_match': meta1['bit_depth'] == meta2['bit_depth'],
            'duration_difference_seconds': abs(meta1['duration_seconds'] - meta2['duration_seconds']),
            'size_difference_mb': abs(meta1['size_mb'] - meta2['size_mb']),
            'format_compatibility': 'excellent' if all([
                meta1['sample_rate'] == meta2['sample_rate'],
                meta1['channels'] == meta2['channels'],
                meta1['bit_depth'] == meta2['bit_depth']
            ]) else 'partial'
        }
    
    def _compare_audio_analysis(self, audio1, audio2):
        """Compare l'analyse audio des deux fichiers"""
        
        # Différences de niveaux
        rms_diff_db = audio2['rms_db'] - audio1['rms_db']
        peak_diff_db = audio2['peak_db'] - audio1['peak_db']
        dr_diff_db = audio2['dynamic_range_db'] - audio1['dynamic_range_db']
        
        # Différences d'activité
        silence_diff = audio2['silence_ratio'] - audio1['silence_ratio']
        activity_diff = audio2['activity_ratio'] - audio1['activity_ratio']
        
        return {
            'level_differences': {
                'rms_difference_db': rms_diff_db,
                'peak_difference_db': peak_diff_db,
                'rms_significant': abs(rms_diff_db) > self.thresholds['significant_difference_db'],
                'peak_significant': abs(peak_diff_db) > self.thresholds['significant_difference_db'],
                'file2_louder': rms_diff_db > 0
            },
            'dynamic_differences': {
                'dynamic_range_difference_db': dr_diff_db,
                'file2_more_dynamic': dr_diff_db > 0,
                'significant_dr_change': abs(dr_diff_db) > self.thresholds['significant_difference_db'],
                'compression_applied': dr_diff_db < -self.thresholds['significant_difference_db']
            },
            'activity_differences': {
                'silence_ratio_difference': silence_diff,
                'activity_ratio_difference': activity_diff,
                'file2_more_active': activity_diff > 0,
                'significant_activity_change': abs(activity_diff) > 0.2
            },
            'character_assessment': {
                'file1_character': self._assess_character(audio1),
                'file2_character': self._assess_character(audio2)
            }
        }
    
    def _assess_character(self, audio_analysis):
        """Évalue le caractère du fichier audio"""
        
        character = []
        
        if audio_analysis['is_mostly_silent']:
            character.append('silencieux')
        elif audio_analysis['activity_ratio'] > 0.8:
            character.append('très actif')
        elif audio_analysis['activity_ratio'] < 0.3:
            character.append('sporadique')
        
        if audio_analysis['is_very_dynamic']:
            character.append('très dynamique')
        elif audio_analysis['is_compressed']:
            character.append('compressé')
        
        if audio_analysis['rms_db'] > -12:
            character.append('fort')
        elif audio_analysis['rms_db'] < -24:
            character.append('faible')
        
        return character if character else ['neutre']
    
    def _assess_comparison(self, meta_comp, audio_comp):
        """Évaluation globale de la comparaison"""
        
        assessment = {
            'compatibility_score': 0,
            'similarity_score': 0,
            'main_differences': [],
            'recommendations': []
        }
        
        # Score de compatibilité (format)
        if meta_comp['format_compatibility'] == 'excellent':
            assessment['compatibility_score'] = 100
        elif meta_comp['sample_rate_match']:
            assessment['compatibility_score'] = 80
        else:
            assessment['compatibility_score'] = 50
        
        # Score de similarité (contenu)
        level_diff = audio_comp['level_differences']
        dynamic_diff = audio_comp['dynamic_differences'] 
        activity_diff = audio_comp['activity_differences']
        
        similarity_factors = []
        
        # Facteur niveau
        rms_similarity = max(0, 1 - abs(level_diff['rms_difference_db']) / 20)
        similarity_factors.append(rms_similarity)
        
        # Facteur dynamique
        dr_similarity = max(0, 1 - abs(dynamic_diff['dynamic_range_difference_db']) / 30)
        similarity_factors.append(dr_similarity)
        
        # Facteur activité
        activity_similarity = max(0, 1 - abs(activity_diff['activity_ratio_difference']))
        similarity_factors.append(activity_similarity)
        
        assessment['similarity_score'] = int(sum(similarity_factors) / len(similarity_factors) * 100)
        
        # Identification des différences principales
        if level_diff['rms_significant']:
            diff_type = 'plus fort' if level_diff['file2_louder'] else 'plus faible'
            assessment['main_differences'].append(f"Niveau: fichier 2 {diff_type} ({level_diff['rms_difference_db']:+.1f} dB)")
        
        if dynamic_diff['significant_dr_change']:
            diff_type = 'plus dynamique' if dynamic_diff['file2_more_dynamic'] else 'plus compressé'
            assessment['main_differences'].append(f"Dynamique: fichier 2 {diff_type} ({dynamic_diff['dynamic_range_difference_db']:+.1f} dB)")
        
        if activity_diff['significant_activity_change']:
            diff_type = 'plus actif' if activity_diff['file2_more_active'] else 'moins actif'
            assessment['main_differences'].append(f"Activité: fichier 2 {diff_type}")
        
        # Recommandations
        if not meta_comp['sample_rate_match']:
            assessment['recommendations'].append("Harmoniser les sample rates pour une comparaison précise")
        
        if level_diff['rms_significant']:
            assessment['recommendations'].append("Normaliser les niveaux pour comparer le contenu")
        
        if dynamic_diff['compression_applied']:
            assessment['recommendations'].append("Compression détectée - vérifier les traitements de mastering")
        
        if not assessment['main_differences']:
            assessment['main_differences'].append("Fichiers très similaires")
        
        if not assessment['recommendations']:
            assessment['recommendations'].append("Aucune action particulière nécessaire")
        
        return assessment
    
    def _display_comparison_results(self, results):
        """Affiche les résultats de comparaison"""
        
        print("📊 RÉSULTATS DE COMPARAISON")
        print("-" * 30)
        
        # Métadonnées
        meta = results['metadata_comparison']
        print("📁 COMPATIBILITÉ FORMAT:")
        print(f"  Sample Rate: {'✅' if meta['sample_rate_match'] else '❌'}")
        print(f"  Canaux: {'✅' if meta['channels_match'] else '❌'}")
        print(f"  Bit Depth: {'✅' if meta['bit_depth_match'] else '❌'}")
        print(f"  Compatibilité: {meta['format_compatibility']}")
        
        # Audio
        audio = results['audio_comparison']
        level = audio['level_differences']
        dynamic = audio['dynamic_differences']
        
        print(f"\n🔊 DIFFÉRENCES AUDIO:")
        print(f"  Niveau RMS: {level['rms_difference_db']:+.1f} dB")
        print(f"  Niveau crête: {level['peak_difference_db']:+.1f} dB")
        print(f"  Range dynamique: {dynamic['dynamic_range_difference_db']:+.1f} dB")
        
        # Évaluation globale
        assessment = results['overall_assessment']
        print(f"\n🎯 ÉVALUATION GLOBALE:")
        print(f"  Score compatibilité: {assessment['compatibility_score']}%")
        print(f"  Score similarité: {assessment['similarity_score']}%")
        
        print(f"\n🔍 DIFFÉRENCES PRINCIPALES:")
        for diff in assessment['main_differences']:
            print(f"  • {diff}")
        
        print(f"\n💡 RECOMMANDATIONS:")
        for rec in assessment['recommendations']:
            print(f"  • {rec}")
    
    def compare_project_files(self, project_folder):
        """Compare tous les fichiers d'un projet"""
        
        project_path = Path(project_folder)
        print(f"\n📂 ANALYSE DU PROJET: {project_path.name}")
        print("=" * 50)
        
        # Recherche des fichiers WAV
        audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
        
        if len(audio_files) < 2:
            print(f"❌ Besoin d'au moins 2 fichiers audio (trouvé: {len(audio_files)})")
            return None
        
        print(f"🎵 {len(audio_files)} fichiers audio trouvés")
        
        # Classification automatique avec nouvelle norme
        from smart_file_classifier import SmartFileClassifier
        
        classifier = SmartFileClassifier()
        classification = classifier.classify_files(project_path)
        
        # Convertir en format compatible avec le code existant
        masters = [item['path'] for item in classification['masters']]
        refs = [item['path'] for item in classification['references']]
        stems = [item['path'] for item in classification['stems']]
        
        # Afficher les suggestions de renommage si nécessaire
        suggestions = classifier.suggest_new_names(classification)
        if suggestions:
            print(f"\n💡 SUGGESTIONS DE RENOMMAGE DISPONIBLES :")
            print(f"   Exécutez: python3 smart_file_classifier.py")
            print(f"   pour voir les suggestions détaillées")
        
        print(f"🎯 Masters: {len(masters)}")
        print(f"📚 Références: {len(refs)}")
        print(f"🎼 Stems: {len(stems)}")
        
        project_analysis = {
            'project_info': {
                'folder': str(project_path),
                'total_files': len(audio_files),
                'masters': [f.name for f in masters],
                'references': [f.name for f in refs],
                'stems': [f.name for f in stems]
            },
            'comparisons': {}
        }
        
        # Comparaisons prioritaires
        if masters and refs:
            print(f"\n🎯 COMPARAISON MASTER vs RÉFÉRENCE")
            master_vs_ref = self.compare_two_files(masters[0], refs[0])
            project_analysis['comparisons']['master_vs_reference'] = master_vs_ref
        
        if masters and stems:
            print(f"\n🔀 COMPARAISON MASTER vs PREMIER STEM")
            master_vs_stem = self.compare_two_files(masters[0], stems[0])
            project_analysis['comparisons']['master_vs_stem'] = master_vs_stem
        
        if len(stems) >= 2:
            print(f"\n🎼 COMPARAISON ENTRE STEMS")
            stem_vs_stem = self.compare_two_files(stems[0], stems[1])
            project_analysis['comparisons']['stem_comparison'] = stem_vs_stem
        
        return project_analysis
    
    def save_comparison_report(self, results, output_folder="./", filename="comparison_report.json"):
        """Sauvegarde le rapport de comparaison"""
        
        output_path = Path(output_folder) / filename
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Rapport sauvegardé: {output_path}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur sauvegarde: {e}")
            return False

def main():
    """Test de l'analyseur simplifié"""
    
    print("🎛️ ANALYSEUR DE COMPARAISON SIMPLIFIÉ")
    print("Version compatible sans dépendances externes")
    print("=" * 50)

if __name__ == "__main__":
    main()