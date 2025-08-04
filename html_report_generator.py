#!/usr/bin/env python3
"""
Générateur de Rapports HTML pour l'Analyse Audio
Convertit les rapports JSON en pages HTML interactives
"""

import json
import os
from pathlib import Path
from datetime import datetime
import webbrowser

class HTMLReportGenerator:
    """Générateur de rapports HTML interactifs"""
    
    def __init__(self):
        self.template_path = Path(__file__).parent / "audio_report_viewer.html"
        self.output_dir = Path("reports_html")
        self.output_dir.mkdir(exist_ok=True)
    
    def generate_report(self, json_file_path, auto_open=True):
        """Génère un rapport HTML à partir d'un fichier JSON"""
        
        json_path = Path(json_file_path)
        if not json_path.exists():
            print(f"❌ Fichier JSON introuvable: {json_path}")
            return None
        
        # Chargement des données
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Détection du type de rapport
        report_type = self._detect_report_type(data)
        
        # Génération du HTML
        html_content = self._generate_html_content(data, report_type, json_path.name)
        
        # Sauvegarde
        output_file = self.output_dir / f"{json_path.stem}_report.html"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✅ Rapport HTML généré: {output_file}")
        
        if auto_open:
            webbrowser.open(f"file://{output_file.absolute()}")
        
        return output_file
    
    def _detect_report_type(self, data):
        """Détecte le type de rapport basé sur la structure des données"""
        
        if "traditional_band_comparison" in data:
            return "comparison"
        elif "project_summary" in data:
            return "project"
        elif "files" in data and "meta" in data:
            return "basic_analysis"
        else:
            return "generic"
    
    def _generate_html_content(self, data, report_type, filename):
        """Génère le contenu HTML complet"""
        
        # Template HTML de base
        html_template = """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Rapport Audio - {filename}</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(45deg, #2c3e50, #3498db);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .content {{
            padding: 30px;
        }}
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .metric-card {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
            border-left: 4px solid #3498db;
        }}
        .metric-value {{
            font-size: 2em;
            font-weight: bold;
            color: #2c3e50;
        }}
        .metric-label {{
            color: #7f8c8d;
            margin-top: 5px;
        }}
        .chart-container {{
            position: relative;
            height: 400px;
            margin: 30px 0;
            background: white;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .alert {{
            padding: 15px;
            margin: 20px 0;
            border-radius: 10px;
            border-left: 4px solid;
        }}
        .alert-success {{
            background: #d4edda;
            border-color: #28a745;
            color: #155724;
        }}
        .alert-warning {{
            background: #fff3cd;
            border-color: #ffc107;
            color: #856404;
        }}
        .alert-danger {{
            background: #f8d7da;
            border-color: #dc3545;
            color: #721c24;
        }}
        .recommendations {{
            background: #e3f2fd;
            padding: 20px;
            border-radius: 10px;
            margin: 20px 0;
        }}
        .band-analysis {{
            margin: 20px 0;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 10px;
            border-left: 5px solid #3498db;
        }}
        .frequency-badge {{
            display: inline-block;
            background: #3498db;
            color: white;
            padding: 4px 8px;
            border-radius: 12px;
            font-size: 0.8em;
            margin-right: 10px;
        }}
        .progress-bar {{
            width: 100%;
            height: 8px;
            background: #ecf0f1;
            border-radius: 4px;
            overflow: hidden;
            margin: 10px 0;
        }}
        .progress-fill {{
            height: 100%;
            background: linear-gradient(90deg, #e74c3c, #f39c12, #27ae60);
            transition: width 0.3s ease;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎵 Rapport d'Analyse Audio</h1>
            <p>Fichier: {filename}</p>
            <p>Généré le: {timestamp}</p>
        </div>
        
        <div class="content">
            {content}
        </div>
    </div>
    
    <script>
        {script}
    </script>
</body>
</html>"""
        
        # Génération du contenu spécifique au type de rapport
        if report_type == "comparison":
            content, script = self._generate_comparison_content(data)
        elif report_type == "project":
            content, script = self._generate_project_content(data)
        elif report_type == "basic_analysis":
            content, script = self._generate_basic_analysis_content(data)
        else:
            content, script = self._generate_generic_content(data)
        
        return html_template.format(
            filename=filename,
            timestamp=datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            content=content,
            script=script
        )
    
    def _generate_comparison_content(self, data):
        """Génère le contenu pour un rapport de comparaison"""
        
        traditional = data.get("traditional_band_comparison", {})
        global_analysis = traditional.get("global_analysis", {})
        bands = traditional.get("band_comparison", {})
        
        # Résumé principal
        content = f"""
        <h2>🎛️ Analyse Comparative Multi-Bandes</h2>
        
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-value">{global_analysis.get('overall_similarity_score', 'N/A')}</div>
                <div class="metric-label">Score de Similarité</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{global_analysis.get('average_energy_difference_db', 'N/A')} dB</div>
                <div class="metric-label">Différence Moyenne</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{global_analysis.get('significant_differences_count', 'N/A')}</div>
                <div class="metric-label">Bandes Problématiques</div>
            </div>
        </div>
        
        <div class="alert alert-{'success' if global_analysis.get('balance_quality') == 'excellent' else 'warning'}">
            <strong>Qualité d'équilibre:</strong> {global_analysis.get('balance_quality', 'N/A')}
        </div>
        
        <div class="chart-container">
            <canvas id="frequencyChart"></canvas>
        </div>
        
        <div class="chart-container">
            <canvas id="energyChart"></canvas>
        </div>
        """
        
        # Analyse détaillée par bande
        for band_key, band_data in bands.items():
            band_info = band_data.get("band_info", {})
            freq_range = band_info.get("frequency_range", [0, 0])
            
            content += f"""
            <div class="band-analysis">
                <h3>
                    <span class="frequency-badge">{freq_range[0]}-{freq_range[1]} Hz</span>
                    {band_info.get('name', band_key)}
                </h3>
                
                <div class="metrics-grid">
                    <div class="metric-card">
                        <div class="metric-value">{band_data.get('energy_difference_db', 'N/A')} dB</div>
                        <div class="metric-label">Différence d'Énergie</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{band_data.get('temporal_correlation', 'N/A')}</div>
                        <div class="metric-label">Corrélation Temporelle</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{band_data.get('overall_similarity', 'N/A')}</div>
                        <div class="metric-label">Similarité Globale</div>
                    </div>
                </div>
                
                {"<div class='alert alert-warning'><strong>Attention requise:</strong> " + ', '.join(band_data.get('recommended_action', [])) + "</div>" if band_data.get('needs_attention') == 'True' else ""}
            </div>
            """
        
        # Recommandations
        problem_bands = global_analysis.get('problem_bands', [])
        if problem_bands:
            content += """
            <div class="recommendations">
                <h3>💡 Recommandations</h3>
                <ul>
            """
            for band in problem_bands:
                direction = "trop élevé" if band.get('direction') == 'increase' else "trop faible"
                content += f"<li><strong>{band.get('band', 'Unknown')}:</strong> Niveau {direction} ({band.get('difference_db', 'N/A')} dB)</li>"
            content += "</ul></div>"
        
        # Script JavaScript pour les graphiques
        script = f"""
        const reportData = {json.dumps(data)};
        
        // Graphique de réponse en fréquence
        const ctx1 = document.getElementById('frequencyChart').getContext('2d');
        const bands = reportData.traditional_band_comparison.band_comparison;
        
        const labels = [];
        const energyDiffs = [];
        const colors = [];
        
        Object.keys(bands).forEach(bandKey => {{
            const band = bands[bandKey];
            labels.push(band.band_info.name);
            energyDiffs.push(parseFloat(band.energy_difference_db));
            colors.push(band.energy_difference_db > 0 ? '#e74c3c' : '#27ae60');
        }});
        
        new Chart(ctx1, {{
            type: 'bar',
            data: {{
                labels: labels,
                datasets: [{{
                    label: 'Différence d\\'énergie (dB)',
                    data: energyDiffs,
                    backgroundColor: colors,
                    borderColor: colors,
                    borderWidth: 1
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    title: {{
                        display: true,
                        text: 'Différences d\\'Énergie par Bande de Fréquence'
                    }}
                }},
                scales: {{
                    y: {{
                        beginAtZero: true,
                        title: {{
                            display: true,
                            text: 'Différence (dB)'
                        }}
                    }}
                }}
            }}
        }});
        
        // Graphique radar de similarité
        const ctx2 = document.getElementById('energyChart').getContext('2d');
        const similarities = [];
        
        Object.keys(bands).forEach(bandKey => {{
            const band = bands[bandKey];
            similarities.push((parseFloat(band.overall_similarity) * 100).toFixed(1));
        }});
        
        new Chart(ctx2, {{
            type: 'radar',
            data: {{
                labels: labels,
                datasets: [{{
                    label: 'Similarité (%)',
                    data: similarities,
                    backgroundColor: 'rgba(52, 152, 219, 0.2)',
                    borderColor: 'rgba(52, 152, 219, 1)',
                    borderWidth: 2,
                    pointBackgroundColor: 'rgba(52, 152, 219, 1)',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                    pointRadius: 5
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    title: {{
                        display: true,
                        text: 'Similarité par Bande de Fréquence'
                    }}
                }},
                scales: {{
                    r: {{
                        beginAtZero: true,
                        max: 100,
                        ticks: {{
                            stepSize: 20
                        }}
                    }}
                }}
            }}
        }});
        """
        
        return content, script
    
    def _generate_project_content(self, data):
        """Génère le contenu pour un rapport de projet"""
        
        project_summary = data.get("project_summary", {})
        global_stats = project_summary.get("global_stats", {})
        classification = project_summary.get("file_classification", {})
        characteristics = project_summary.get("project_characteristics", {})
        
        content = f"""
        <h2>📊 Analyse de Projet</h2>
        
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-value">{int(global_stats.get('total_duration', 0) / 60)}</div>
                <div class="metric-label">Minutes Totales</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{global_stats.get('main_sample_rate', 0) / 1000:.1f}</div>
                <div class="metric-label">kHz Sample Rate</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{global_stats.get('average_rms', 0):.3f}</div>
                <div class="metric-label">RMS Moyen</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{classification.get('total_stems', 0)}</div>
                <div class="metric-label">Stems Détectés</div>
            </div>
        </div>
        
        <div class="alert alert-{'success' if global_stats.get('consistent_sample_rate') else 'warning'}">
            <strong>Sample Rate:</strong> {'Cohérent' if global_stats.get('consistent_sample_rate') else 'Incohérent'}
        </div>
        
        <div class="chart-container">
            <canvas id="fileClassificationChart"></canvas>
        </div>
        
        <div class="band-analysis">
            <h3>🎨 Caractéristiques du Projet</h3>
            <p><strong>Genre estimé:</strong> {characteristics.get('estimated_genre', 'N/A')}</p>
            <p><strong>Complexité:</strong> {characteristics.get('complexity_level', 'N/A')}</p>
            <p><strong>Attributs:</strong> {', '.join(characteristics.get('characteristics', []))}</p>
        </div>
        """
        
        script = f"""
        const classification = {json.dumps(classification)};
        
        const ctx = document.getElementById('fileClassificationChart').getContext('2d');
        
        new Chart(ctx, {{
            type: 'doughnut',
            data: {{
                labels: ['Actifs', 'Silencieux', 'Clippés', 'Dynamiques', 'Masters'],
                datasets: [{{
                    data: [
                        classification.active_files.length,
                        classification.silent_files.length,
                        classification.clipped_files.length,
                        classification.dynamic_files.length,
                        classification.master_candidates.length
                    ],
                    backgroundColor: [
                        '#27ae60',
                        '#95a5a6',
                        '#e74c3c',
                        '#f39c12',
                        '#9b59b6'
                    ]
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    title: {{
                        display: true,
                        text: 'Classification des Fichiers Audio'
                    }},
                    legend: {{
                        position: 'bottom'
                    }}
                }}
            }}
        }});
        """
        
        return content, script
    
    def _generate_basic_analysis_content(self, data):
        """Génère le contenu pour une analyse basique"""
        
        meta = data.get("meta", {})
        files = data.get("files", {})
        
        content = f"""
        <h2>📋 Analyse Basique</h2>
        
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-value">{meta.get('total_files', 0)}</div>
                <div class="metric-label">Fichiers Analysés</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{len([f for f in files.values() if f.get('status') == 'success'])}</div>
                <div class="metric-label">Analyses Réussies</div>
            </div>
        </div>
        
        <div class="alert alert-info">
            <strong>Type d'analyse:</strong> {meta.get('analysis_type', 'N/A')}
        </div>
        
        <h3>📁 Fichiers Analysés</h3>
        """
        
        for filename, file_data in files.items():
            if file_data.get('status') == 'success':
                file_info = file_data.get('file_info', {})
                audio_analysis = file_data.get('audio_analysis', {})
                
                content += f"""
                <div class="band-analysis">
                    <h4>{filename}</h4>
                    <div class="metrics-grid">
                        <div class="metric-card">
                            <div class="metric-value">{file_info.get('duration', 0):.1f}s</div>
                            <div class="metric-label">Durée</div>
                        </div>
                        <div class="metric-card">
                            <div class="metric-value">{file_info.get('sample_rate', 0)}</div>
                            <div class="metric-label">Sample Rate</div>
                        </div>
                        <div class="metric-card">
                            <div class="metric-value">{audio_analysis.get('rms_level', 0):.3f}</div>
                            <div class="metric-label">RMS Level</div>
                        </div>
                        <div class="metric-card">
                            <div class="metric-value">{audio_analysis.get('peak_level', 0):.3f}</div>
                            <div class="metric-label">Peak Level</div>
                        </div>
                    </div>
                    
                    {"<div class='alert alert-warning'>⚠️ Clipping détecté</div>" if audio_analysis.get('has_clipping') else ""}
                    {"<div class='alert alert-info'>🔇 Fichier silencieux</div>" if audio_analysis.get('is_likely_silent') else ""}
                </div>
                """
        
        script = "// Pas de graphiques pour l'analyse basique"
        
        return content, script
    
    def _generate_generic_content(self, data):
        """Génère le contenu pour un rapport générique"""
        
        content = f"""
        <h2>📋 Rapport Générique</h2>
        <div class="alert alert-warning">
            <strong>Type de rapport non reconnu.</strong> Affichage des données brutes disponibles.
        </div>
        <pre style="background: #f8f9fa; padding: 20px; border-radius: 10px; overflow-x: auto; white-space: pre-wrap;">
{json.dumps(data, indent=2, ensure_ascii=False)}
        </pre>
        """
        
        script = "// Rapport générique"
        
        return content, script
    
    def batch_generate(self, json_folder, pattern="*.json"):
        """Génère des rapports pour tous les fichiers JSON d'un dossier"""
        
        json_folder = Path(json_folder)
        json_files = list(json_folder.glob(pattern))
        
        if not json_files:
            print(f"❌ Aucun fichier JSON trouvé dans {json_folder}")
            return []
        
        print(f"🔄 Génération de {len(json_files)} rapport(s)...")
        
        generated_reports = []
        for json_file in json_files:
            try:
                report_file = self.generate_report(json_file, auto_open=False)
                if report_file:
                    generated_reports.append(report_file)
            except Exception as e:
                print(f"❌ Erreur lors de la génération pour {json_file}: {e}")
        
        print(f"✅ {len(generated_reports)} rapport(s) HTML généré(s)")
        return generated_reports

def main():
    """Interface en ligne de commande"""
    
    import argparse
    
    parser = argparse.ArgumentParser(description="Générateur de rapports HTML pour l'analyse audio")
    parser.add_argument("json_file", help="Fichier JSON à convertir")
    parser.add_argument("--no-open", action="store_true", help="Ne pas ouvrir automatiquement le rapport")
    parser.add_argument("--batch", action="store_true", help="Traiter tous les JSON du dossier")
    
    args = parser.parse_args()
    
    generator = HTMLReportGenerator()
    
    if args.batch:
        json_path = Path(args.json_file)
        if json_path.is_dir():
            generator.batch_generate(json_path)
        else:
            print("❌ Pour le mode batch, spécifiez un dossier")
    else:
        generator.generate_report(args.json_file, auto_open=not args.no_open)

if __name__ == "__main__":
    main()