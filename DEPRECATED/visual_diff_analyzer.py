#!/usr/bin/env python3
"""
Analyseur visuel de différences systématiques entre morceaux similaires
Détecte les déformations VST et traitements par visualisation graphique
"""

import json
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import argparse
from datetime import datetime
from error_logger import log_info, log_error

class VisualDifferenceAnalyzer:
    """Analyseur visuel pour détecter les différences systématiques"""
    
    def __init__(self):
        self.setup_style()
        self.band_mapping = {
            # Mapping pour extended (7-way)
            'sub_bass': 'Sub-Bass (20-60Hz)',
            'bass_fundamental': 'Bass Fondamental (60-250Hz)', 
            'low_mid': 'Bas-Mediums (250-500Hz)',
            'mid_presence': 'Mediums Présence (500-2000Hz)',
            'high_mid': 'Hauts-Mediums (2000-4000Hz)',
            'presence': 'Présence (4000-8000Hz)',
            'brilliance': 'Brillance (8000-20000Hz)',
            # Mapping pour traditional (3-way)
            'bass': 'Graves (20-250Hz)',
            'mid': 'Mediums (250-4000Hz)',
            'treble': 'Aigus (4000-20000Hz)'
        }
        
    def setup_style(self):
        """Configure le style graphique"""
        plt.style.use('seaborn-v0_8')
        sns.set_palette("husl")
        
    def load_comparison_data(self, json_path):
        """Charge les données de comparaison depuis JSON"""
        try:
            with open(json_path, 'r') as f:
                data = json.load(f)
            log_info(f"Données chargées depuis {json_path}")
            return data
        except Exception as e:
            log_error(f"Erreur chargement {json_path}", e)
            return None
    
    def extract_frequency_response(self, comparison_data):
        """Extrait la réponse fréquentielle depuis les données de comparaison"""
        
        # Gérer différentes structures de données
        band_comparison = None
        
        # Structure 1: direct band_comparison (fichiers demo)
        if 'band_comparison' in comparison_data:
            band_comparison = comparison_data['band_comparison']
        # Structure 2: extended_band_comparison.band_comparison (option 23)
        elif 'extended_band_comparison' in comparison_data and 'band_comparison' in comparison_data['extended_band_comparison']:
            band_comparison = comparison_data['extended_band_comparison']['band_comparison']
        # Structure 3: traditional_band_comparison.band_comparison (option 23)
        elif 'traditional_band_comparison' in comparison_data and 'band_comparison' in comparison_data['traditional_band_comparison']:
            band_comparison = comparison_data['traditional_band_comparison']['band_comparison']
        
        if not band_comparison:
            return None
            
        bands = []
        energy_diffs = []
        correlations = []
        
        for band_key, band_name in self.band_mapping.items():
            if band_key in band_comparison:
                band_data = band_comparison[band_key]
                bands.append(band_name.split('(')[0].strip())  # Nom court
                
                # Conversion string -> float pour compatibilité
                energy_diff = band_data.get('energy_difference_db', 0)
                correlation = band_data.get('correlation', 0)
                
                energy_diffs.append(float(energy_diff) if isinstance(energy_diff, str) else energy_diff)
                correlations.append(float(correlation) if isinstance(correlation, str) else correlation)
        
        return {
            'bands': bands,
            'energy_differences': energy_diffs,
            'correlations': correlations,
            'frequencies': [40, 155, 375, 1250, 3000, 6000, 14000]  # Fréquences centrales
        }
    
    def create_frequency_response_plot(self, freq_data, title="Profil de Différences Fréquentielles"):
        """Crée le graphique de réponse fréquentielle différentielle"""
        
        if not freq_data:
            return None
            
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
        
        # Graphique 1: Différences d'énergie
        colors = ['red' if diff > 3 else 'orange' if abs(diff) > 1 else 'green' 
                 for diff in freq_data['energy_differences']]
        
        bars = ax1.bar(freq_data['bands'], freq_data['energy_differences'], 
                      color=colors, alpha=0.7, edgecolor='black')
        
        ax1.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        ax1.axhline(y=3, color='red', linestyle='--', alpha=0.5, label='Seuil significatif (+3dB)')
        ax1.axhline(y=-3, color='red', linestyle='--', alpha=0.5, label='Seuil significatif (-3dB)')
        
        ax1.set_title(f'{title} - Différences d\'Énergie', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Différence (dB)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Annotations des valeurs
        for bar, value in zip(bars, freq_data['energy_differences']):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + (0.5 if height >= 0 else -0.8),
                    f'{value:.1f}dB', ha='center', va='bottom' if height >= 0 else 'top',
                    fontweight='bold')
        
        # Graphique 2: Corrélations
        correlation_colors = ['red' if corr < 0.3 else 'orange' if corr < 0.7 else 'green' 
                            for corr in freq_data['correlations']]
        
        bars2 = ax2.bar(freq_data['bands'], freq_data['correlations'], 
                       color=correlation_colors, alpha=0.7, edgecolor='black')
        
        ax2.axhline(y=0.7, color='green', linestyle='--', alpha=0.5, label='Corrélation forte (0.7)')
        ax2.axhline(y=0.3, color='red', linestyle='--', alpha=0.5, label='Corrélation faible (0.3)')
        
        ax2.set_title('Corrélations par Bande de Fréquence', fontsize=14, fontweight='bold')
        ax2.set_ylabel('Corrélation')
        ax2.set_xlabel('Bandes de Fréquence')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        ax2.set_ylim(0, 1)
        
        # Annotations des corrélations
        for bar, value in zip(bars2, freq_data['correlations']):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + 0.02,
                    f'{value:.2f}', ha='center', va='bottom',
                    fontweight='bold')
        
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        return fig
    
    def create_radar_chart(self, freq_data, title="Profil Spectral Différentiel"):
        """Crée un radar chart des différences par bande"""
        
        if not freq_data:
            return None
            
        # Normalisation des données pour le radar (0-1)
        energy_diffs = np.array(freq_data['energy_differences'])
        
        # Conversion en valeurs absolues normalisées
        abs_diffs = np.abs(energy_diffs)
        max_diff = max(abs_diffs) if len(abs_diffs) > 0 and max(abs_diffs) > 0 else 1
        normalized_diffs = abs_diffs / max_diff if len(abs_diffs) > 0 else np.array([0])
        
        # Setup du radar
        angles = np.linspace(0, 2 * np.pi, len(freq_data['bands']), endpoint=False)
        angles = np.concatenate((angles, [angles[0]]))  # Fermer le cercle
        values = np.concatenate((normalized_diffs, [normalized_diffs[0]]))
        
        fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
        
        # Tracé du radar
        ax.plot(angles, values, 'o-', linewidth=2, label='Intensité des différences')
        ax.fill(angles, values, alpha=0.25)
        
        # Configuration des axes
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(freq_data['bands'])
        ax.set_ylim(0, 1)
        ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_yticklabels(['Faible', 'Modéré', 'Notable', 'Important', 'Majeur'])
        ax.grid(True)
        
        # Annotations des valeurs réelles
        for angle, value, orig_value in zip(angles[:-1], values[:-1], energy_diffs):
            ax.text(angle, value + 0.1, f'{orig_value:.1f}dB', 
                   ha='center', va='center', fontweight='bold')
        
        ax.set_title(title, pad=20, fontsize=14, fontweight='bold')
        
        return fig
    
    def create_difference_heatmap(self, freq_data, title="Carte des Différences Systématiques"):
        """Crée une heatmap des différences pour visualisation rapide"""
        
        if not freq_data:
            return None
            
        # Matrice des données
        data_matrix = np.array([
            freq_data['energy_differences'],
            [abs(diff) for diff in freq_data['energy_differences']],
            freq_data['correlations'],
            [1-corr for corr in freq_data['correlations']]  # Décorrélation
        ])
        
        row_labels = ['Différence Énergie (dB)', 'Intensité |Différence|', 
                     'Corrélation', 'Décorrélation']
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Création de la heatmap
        im = ax.imshow(data_matrix, cmap='RdYlGn_r', aspect='auto')
        
        # Configuration des axes
        ax.set_xticks(range(len(freq_data['bands'])))
        ax.set_xticklabels(freq_data['bands'], rotation=45, ha='right')
        ax.set_yticks(range(len(row_labels)))
        ax.set_yticklabels(row_labels)
        
        # Annotations des valeurs
        for i in range(len(row_labels)):
            for j in range(len(freq_data['bands'])):
                text = ax.text(j, i, f'{data_matrix[i, j]:.2f}',
                             ha="center", va="center", color="black", fontweight='bold')
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        
        # Colorbar
        cbar = plt.colorbar(im)
        cbar.set_label('Intensité des différences')
        
        plt.tight_layout()
        
        return fig
    
    def detect_vst_patterns(self, freq_data):
        """Détecte les patterns typiques de traitements VST"""
        
        if not freq_data:
            return []
            
        patterns = []
        energy_diffs = freq_data['energy_differences']
        correlations = freq_data['correlations']
        
        # Détection compression/limiting
        if all(abs(diff) < 2 for diff in energy_diffs) and all(corr > 0.8 for corr in correlations):
            patterns.append("🎛️ COMPRESSION légère détectée (réduction homogène)")
        
        # Détection EQ/boost
        high_freq_boost = sum(energy_diffs[4:])  # Hauts-mediums + présence + brillance
        if high_freq_boost > 10:
            patterns.append("📈 BRIGHTENING/EQ haute fréquence détecté")
        
        low_freq_boost = sum(energy_diffs[:3])  # Sub + bass + bas-mediums
        if low_freq_boost > 8:
            patterns.append("📉 ENHANCEMENT basses fréquences détecté")
        
        # Détection saturation/excitation
        if any(diff > 5 for diff in energy_diffs[2:5]) and any(corr < 0.6 for corr in correlations[2:5]):
            patterns.append("🔥 SATURATION/EXCITATION détectée (mediums affectés)")
        
        # Détection filtering
        if any(abs(diff) > 10 for diff in energy_diffs):
            worst_band = freq_data['bands'][energy_diffs.index(max(energy_diffs, key=abs))]
            patterns.append(f"🔧 FILTRAGE agressif détecté ({worst_band})")
        
        # Détection déphase/stereo
        if any(corr < 0.3 for corr in correlations):
            patterns.append("🌐 EFFET STÉRÉO/PHASE détecté (faible corrélation)")
        
        return patterns
    
    def generate_analysis_report(self, comparison_data, json_path):
        """Génère un rapport d'analyse visuelle complet"""
        
        log_info(f"Génération rapport d'analyse pour {json_path}")
        
        freq_data = self.extract_frequency_response(comparison_data)
        if not freq_data:
            log_error("Impossible d'extraire les données fréquentielles")
            return None
        
        # Détection des patterns
        vst_patterns = self.detect_vst_patterns(freq_data)
        
        # Génération des graphiques
        base_name = Path(json_path).stem
        
        # 1. Profil fréquentiel différentiel
        fig1 = self.create_frequency_response_plot(freq_data, f"Analyse Différentielle - {base_name}")
        if fig1:
            output1 = f"visual_diff_{base_name}_frequency_response.png"
            fig1.savefig(output1, dpi=300, bbox_inches='tight')
            plt.close(fig1)
            log_info(f"Graphique fréquentiel sauvé: {output1}")
        
        # 2. Radar chart
        fig2 = self.create_radar_chart(freq_data, f"Profil Radar - {base_name}")
        if fig2:
            output2 = f"visual_diff_{base_name}_radar.png"
            fig2.savefig(output2, dpi=300, bbox_inches='tight')
            plt.close(fig2)
            log_info(f"Radar chart sauvé: {output2}")
        
        # 3. Heatmap
        fig3 = self.create_difference_heatmap(freq_data, f"Carte Différentielle - {base_name}")
        if fig3:
            output3 = f"visual_diff_{base_name}_heatmap.png"
            fig3.savefig(output3, dpi=300, bbox_inches='tight')
            plt.close(fig3)
            log_info(f"Heatmap sauvée: {output3}")
        
        # 4. Rapport textuel
        report = {
            'analysis_timestamp': datetime.now().isoformat(),
            'source_file': str(json_path),
            'frequency_data': freq_data,
            'detected_patterns': vst_patterns,
            'summary': {
                'max_energy_difference': max(freq_data['energy_differences'], key=abs),
                'min_correlation': min(freq_data['correlations']),
                'affected_bands': len([d for d in freq_data['energy_differences'] if abs(d) > 3]),
                'pattern_count': len(vst_patterns)
            },
            'generated_visuals': [output1, output2, output3] if fig1 and fig2 and fig3 else []
        }
        
        report_file = f"visual_diff_{base_name}_report.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        log_info(f"Rapport complet sauvé: {report_file}")
        
        # Affichage console
        print(f"\n🎯 ANALYSE VISUELLE DIFFÉRENTIELLE - {base_name}")
        print("=" * 60)
        print(f"📊 Différence énergétique max: {report['summary']['max_energy_difference']:.1f} dB")
        print(f"🔗 Corrélation minimale: {report['summary']['min_correlation']:.3f}")
        print(f"⚠️  Bandes affectées (>3dB): {report['summary']['affected_bands']}/{len(freq_data['bands'])}")
        
        if vst_patterns:
            print(f"\n🔍 PATTERNS VST DÉTECTÉS ({len(vst_patterns)}):")
            for pattern in vst_patterns:
                print(f"  • {pattern}")
        else:
            print(f"\n✅ Aucun pattern VST majeur détecté")
        
        print(f"\n📁 Graphiques générés:")
        for visual in report['generated_visuals']:
            print(f"  • {visual}")
        
        return report

def main():
    """Point d'entrée principal"""
    
    parser = argparse.ArgumentParser(description='Analyseur visuel de différences systématiques')
    parser.add_argument('json_file', help='Fichier JSON de comparaison à analyser')
    parser.add_argument('--output-dir', help='Répertoire de sortie (défaut: répertoire courant)')
    
    args = parser.parse_args()
    
    if args.output_dir:
        import os
        os.chdir(args.output_dir)
    
    analyzer = VisualDifferenceAnalyzer()
    
    # Chargement et analyse
    comparison_data = analyzer.load_comparison_data(args.json_file)
    if not comparison_data:
        print(f"❌ Erreur: impossible de charger {args.json_file}")
        return 1
    
    # Génération du rapport
    report = analyzer.generate_analysis_report(comparison_data, args.json_file)
    if report:
        print(f"\n✅ Analyse terminée avec succès!")
        return 0
    else:
        print(f"\n❌ Erreur durant l'analyse")
        return 1

if __name__ == "__main__":
    exit(main())