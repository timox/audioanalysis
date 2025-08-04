#!/usr/bin/env python3
"""
Analyseur de Matrice de Corrélation
Génère des matrices de corrélation complètes entre stems et avec le master
"""

import json
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import wave
from datetime import datetime

# Imports optionnels
try:
    import librosa
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False
    print("⚠️ librosa non disponible - analyse limitée")

class CorrelationMatrixAnalyzer:
    def __init__(self, project_path):
        self.project_path = Path(project_path)
        self.stems_data = {}
        self.master_data = None
        self.correlation_matrix = None
        self.stems_to_master_correlation = {}
        
    def load_audio_files(self):
        """Charger tous les stems et le master"""
        
        print("🔍 Chargement des fichiers audio...")
        
        # Charger le master
        master_file = self.project_path / "master.wav"
        if master_file.exists():
            print(f"📁 Chargement master : {master_file.name}")
            if LIBROSA_AVAILABLE:
                self.master_data, sr = librosa.load(master_file, sr=None)
                print(f"   ✅ Master chargé : {len(self.master_data)} samples, {sr}Hz")
            else:
                # Fallback simple avec wave
                with wave.open(str(master_file), 'rb') as w:
                    frames = w.readframes(w.getnframes())
                    self.master_data = np.frombuffer(frames, dtype=np.int16).astype(float)
                print(f"   ✅ Master chargé (mode simple) : {len(self.master_data)} samples")
        
        # Charger tous les stems
        stem_files = list(self.project_path.glob("*Track*.wav"))
        print(f"🎵 Trouvé {len(stem_files)} stems à analyser")
        
        for i, stem_file in enumerate(stem_files):
            stem_name = stem_file.stem
            print(f"   📄 {i+1}/{len(stem_files)} : {stem_name}")
            
            try:
                if LIBROSA_AVAILABLE:
                    audio, sr = librosa.load(stem_file, sr=None)
                    # Normaliser la longueur avec le master
                    if self.master_data is not None:
                        min_length = min(len(audio), len(self.master_data))
                        audio = audio[:min_length]
                    self.stems_data[stem_name] = audio
                else:
                    # Fallback simple
                    with wave.open(str(stem_file), 'rb') as w:
                        frames = w.readframes(w.getnframes())
                        audio = np.frombuffer(frames, dtype=np.int16).astype(float)
                        if self.master_data is not None:
                            min_length = min(len(audio), len(self.master_data))
                            audio = audio[:min_length]
                        self.stems_data[stem_name] = audio
                
            except Exception as e:
                print(f"   ❌ Erreur chargement {stem_name}: {e}")
        
        print(f"✅ Chargement terminé : {len(self.stems_data)} stems + master")
        
    def calculate_correlation_matrix(self):
        """Calculer la matrice de corrélation entre tous les stems"""
        
        print("📊 Calcul de la matrice de corrélation stems...")
        
        stem_names = list(self.stems_data.keys())
        n_stems = len(stem_names)
        
        # Initialiser la matrice
        self.correlation_matrix = np.zeros((n_stems, n_stems))
        
        # Calculer toutes les corrélations
        for i, stem1_name in enumerate(stem_names):
            for j, stem2_name in enumerate(stem_names):
                if i == j:
                    self.correlation_matrix[i, j] = 1.0  # Autocorrélation = 1
                else:
                    # Calculer la corrélation entre stem1 et stem2
                    stem1 = self.stems_data[stem1_name]
                    stem2 = self.stems_data[stem2_name]
                    
                    # Normaliser la longueur
                    min_length = min(len(stem1), len(stem2))
                    stem1_norm = stem1[:min_length]
                    stem2_norm = stem2[:min_length]
                    
                    # Corrélation de Pearson
                    correlation = np.corrcoef(stem1_norm, stem2_norm)[0, 1]
                    
                    # Gérer les NaN
                    if np.isnan(correlation):
                        correlation = 0.0
                    
                    self.correlation_matrix[i, j] = correlation
        
        print(f"✅ Matrice de corrélation calculée : {n_stems}x{n_stems}")
        return stem_names
    
    def calculate_stems_to_master_correlation(self):
        """Calculer les corrélations individuelles stems → master"""
        
        print("🎯 Calcul des corrélations stems → master...")
        
        if self.master_data is None:
            print("❌ Pas de master disponible")
            return
        
        for stem_name, stem_data in self.stems_data.items():
            # Normaliser la longueur
            min_length = min(len(stem_data), len(self.master_data))
            stem_norm = stem_data[:min_length]
            master_norm = self.master_data[:min_length]
            
            # Corrélation
            correlation = np.corrcoef(stem_norm, master_norm)[0, 1]
            
            if np.isnan(correlation):
                correlation = 0.0
            
            self.stems_to_master_correlation[stem_name] = {
                "correlation": float(correlation),
                "contribution_strength": abs(correlation),
                "phase_relationship": "in_phase" if correlation > 0 else "out_of_phase" if correlation < -0.1 else "weak_correlation"
            }
        
        print(f"✅ Corrélations stems→master calculées : {len(self.stems_to_master_correlation)} stems")
    
    def analyze_correlation_patterns(self, stem_names):
        """Analyser les patterns dans la matrice de corrélation"""
        
        print("🔍 Analyse des patterns de corrélation...")
        
        analysis = {
            "highly_correlated_pairs": [],
            "negatively_correlated_pairs": [],
            "stem_groups": [],
            "outlier_stems": [],
            "phase_issues": []
        }
        
        n_stems = len(stem_names)
        
        # Chercher les paires fortement corrélées
        for i in range(n_stems):
            for j in range(i+1, n_stems):
                correlation = self.correlation_matrix[i, j]
                stem1 = stem_names[i]
                stem2 = stem_names[j]
                
                if correlation > 0.7:
                    analysis["highly_correlated_pairs"].append({
                        "stem1": stem1,
                        "stem2": stem2,
                        "correlation": float(correlation),
                        "interpretation": "Possiblement redondants ou même famille d'instruments"
                    })
                
                elif correlation < -0.3:
                    analysis["negatively_correlated_pairs"].append({
                        "stem1": stem1,
                        "stem2": stem2,
                        "correlation": float(correlation),
                        "interpretation": "Possibles problèmes de phase ou instruments complémentaires"
                    })
        
        # Chercher les stems outliers (faible corrélation avec tous les autres)
        for i, stem_name in enumerate(stem_names):
            avg_correlation = np.mean(np.abs(self.correlation_matrix[i, :]))
            if avg_correlation < 0.2:
                analysis["outlier_stems"].append({
                    "stem": stem_name,
                    "avg_correlation": float(avg_correlation),
                    "interpretation": "Stem unique ou isolé dans le mix"
                })
        
        # Problèmes de phase avec le master
        for stem_name, correlation_data in self.stems_to_master_correlation.items():
            if correlation_data["correlation"] < -0.2:
                analysis["phase_issues"].append({
                    "stem": stem_name,
                    "master_correlation": correlation_data["correlation"],
                    "interpretation": "Possible problème de phase avec le master"
                })
        
        print(f"✅ Analyse terminée :")
        print(f"   • {len(analysis['highly_correlated_pairs'])} paires fortement corrélées")
        print(f"   • {len(analysis['negatively_correlated_pairs'])} paires négativement corrélées")
        print(f"   • {len(analysis['outlier_stems'])} stems outliers")
        print(f"   • {len(analysis['phase_issues'])} problèmes de phase potentiels")
        
        return analysis
    
    def generate_visualizations(self, stem_names, output_dir=None):
        """Générer les visualisations de la matrice"""
        
        if output_dir is None:
            output_dir = self.project_path
        
        print("📈 Génération des visualisations...")
        
        # 1. Heatmap de la matrice de corrélation complète
        plt.figure(figsize=(12, 10))
        
        # Simplifier les noms pour l'affichage
        display_names = [name.split('_')[-1][:10] for name in stem_names]
        
        sns.heatmap(self.correlation_matrix, 
                   annot=True, 
                   fmt='.2f',
                   xticklabels=display_names,
                   yticklabels=display_names,
                   cmap='RdBu_r',
                   center=0,
                   square=True)
        
        plt.title('Matrice de Corrélation - Stems entre eux', fontsize=16)
        plt.tight_layout()
        
        heatmap_path = output_dir / "correlation_matrix_heatmap.png"
        plt.savefig(heatmap_path, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"   ✅ Heatmap sauvée : {heatmap_path}")
        
        # 2. Graphique en barres des corrélations stems → master
        if self.stems_to_master_correlation:
            fig, ax = plt.subplots(figsize=(14, 8))
            
            stem_names_short = [name.split('_')[-1][:15] for name in self.stems_to_master_correlation.keys()]
            correlations = [data["correlation"] for data in self.stems_to_master_correlation.values()]
            
            bars = ax.bar(range(len(correlations)), correlations)
            
            # Colorer selon la corrélation
            for i, (bar, corr) in enumerate(zip(bars, correlations)):
                if corr > 0.3:
                    bar.set_color('#27ae60')  # Vert pour forte corrélation positive
                elif corr < -0.2:
                    bar.set_color('#e74c3c')  # Rouge pour corrélation négative (problème de phase)
                else:
                    bar.set_color('#3498db')  # Bleu pour corrélation faible
            
            ax.set_xlabel('Stems')
            ax.set_ylabel('Corrélation avec Master')
            ax.set_title('Corrélations Stems → Master')
            ax.set_xticks(range(len(stem_names_short)))
            ax.set_xticklabels(stem_names_short, rotation=45, ha='right')
            ax.axhline(y=0, color='black', linestyle='-', alpha=0.3)
            ax.axhline(y=0.3, color='green', linestyle='--', alpha=0.5, label='Bonne corrélation')
            ax.axhline(y=-0.2, color='red', linestyle='--', alpha=0.5, label='Problème de phase')
            ax.legend()
            
            plt.tight_layout()
            
            stems_master_path = output_dir / "stems_to_master_correlations.png"
            plt.savefig(stems_master_path, dpi=150, bbox_inches='tight')
            plt.close()
            print(f"   ✅ Graphique stems→master sauvé : {stems_master_path}")
        
        return {
            "heatmap": str(heatmap_path),
            "stems_to_master": str(stems_master_path) if self.stems_to_master_correlation else None
        }
    
    def save_correlation_data(self, stem_names, analysis, output_dir=None):
        """Sauvegarder toutes les données de corrélation en JSON"""
        
        if output_dir is None:
            output_dir = self.project_path
        
        correlation_data = {
            "meta": {
                "analysis_type": "correlation_matrix",
                "generated_at": datetime.now().isoformat(),
                "stems_count": len(stem_names),
                "master_included": self.master_data is not None
            },
            "stem_names": stem_names,
            "correlation_matrix": self.correlation_matrix.tolist(),
            "stems_to_master_correlations": self.stems_to_master_correlation,
            "correlation_analysis": analysis,
            "summary": {
                "avg_inter_stem_correlation": float(np.mean(self.correlation_matrix[np.triu_indices_from(self.correlation_matrix, k=1)])),
                "max_correlation": float(np.max(self.correlation_matrix[np.triu_indices_from(self.correlation_matrix, k=1)])),
                "min_correlation": float(np.min(self.correlation_matrix[np.triu_indices_from(self.correlation_matrix, k=1)])),
                "avg_stem_to_master_correlation": float(np.mean([abs(data["correlation"]) for data in self.stems_to_master_correlation.values()])) if self.stems_to_master_correlation else 0
            }
        }
        
        output_file = output_dir / "correlation_matrix_analysis.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(correlation_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Données de corrélation sauvées : {output_file}")
        return str(output_file)
    
    def run_complete_analysis(self):
        """Exécuter l'analyse complète de corrélation"""
        
        print("🚀 ANALYSE COMPLÈTE DE CORRÉLATION")
        print("=" * 50)
        
        # 1. Charger les fichiers
        self.load_audio_files()
        
        if len(self.stems_data) == 0:
            print("❌ Aucun stem trouvé - arrêt de l'analyse")
            return None
        
        # 2. Calculer les matrices
        stem_names = self.calculate_correlation_matrix()
        self.calculate_stems_to_master_correlation()
        
        # 3. Analyser les patterns
        analysis = self.analyze_correlation_patterns(stem_names)
        
        # 4. Générer les visualisations
        visualizations = self.generate_visualizations(stem_names)
        
        # 5. Sauvegarder les données
        json_file = self.save_correlation_data(stem_names, analysis)
        
        print("\n🎉 ANALYSE TERMINÉE")
        print(f"📊 Matrice {len(stem_names)}x{len(stem_names)} générée")
        print(f"📈 Visualisations créées")
        print(f"💾 Données sauvées")
        
        return {
            "correlation_matrix": self.correlation_matrix,
            "stems_to_master": self.stems_to_master_correlation,
            "analysis": analysis,
            "visualizations": visualizations,
            "json_file": json_file
        }

if __name__ == "__main__":
    # Test avec le projet stems_renoise
    analyzer = CorrelationMatrixAnalyzer("stems_renoise")
    results = analyzer.run_complete_analysis()
    
    if results:
        print("\n📋 RÉSUMÉ :")
        if results["analysis"]["highly_correlated_pairs"]:
            print("🔗 Paires fortement corrélées :")
            for pair in results["analysis"]["highly_correlated_pairs"][:3]:
                print(f"   • {pair['stem1']} ↔ {pair['stem2']} : {pair['correlation']:.3f}")
        
        if results["analysis"]["phase_issues"]:
            print("⚠️ Problèmes de phase potentiels :")
            for issue in results["analysis"]["phase_issues"][:3]:
                print(f"   • {issue['stem']} : {issue['master_correlation']:.3f}")