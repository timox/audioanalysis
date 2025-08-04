#!/usr/bin/env python3
"""
Dashboard Complet - Exploite toutes les analyses existantes
Intègre les graphiques, analyses genre-aware, seuils spécifiques
"""

import json
import os
import base64
from pathlib import Path
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse

class ComprehensiveAnalyzer:
    def __init__(self, base_dir="/home/timo/audio_analysis"):
        self.base_dir = Path(base_dir)
        
    def get_project_comprehensive_analysis(self, project_path):
        """Analyser TOUTES les données existantes d'un projet"""
        
        project_path = Path(project_path)
        
        # Scanner tous les JSON disponibles
        analyses = {}
        for json_file in project_path.glob("*.json"):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    analyses[json_file.stem] = json.load(f)
            except Exception as e:
                print(f"Erreur lecture {json_file}: {e}")
        
        # Scanner les graphiques PNG
        graphics = {}
        for png_file in project_path.glob("*.png"):
            graphics[png_file.stem] = str(png_file)
        
        # Construire l'analyse complète
        comprehensive = {
            "project_name": project_path.name,
            "analysis_count": len(analyses),
            "graphics_count": len(graphics),
            "available_analyses": list(analyses.keys()),
            "available_graphics": list(graphics.keys()),
            "genre_context": self.extract_genre_context(analyses),
            "master_analysis": self.extract_master_analysis(analyses),
            "frequency_analysis": self.extract_frequency_analysis(analyses),
            "problems_contextual": self.extract_contextual_problems(analyses),
            "automation_analysis": self.extract_automation_analysis(analyses),
            "graphics_paths": graphics
        }
        
        return comprehensive
    
    def extract_genre_context(self, analyses):
        """Extraire le contexte de genre intelligent"""
        
        # Analyser tech_smurf si disponible
        if "tech_smurf_analysis_report" in analyses:
            tech_data = analyses["tech_smurf_analysis_report"]
            return {
                "genre_family": tech_data.get("context", {}).get("genre_family", "unknown"),
                "genre_name": tech_data.get("context", {}).get("genre_name", "unknown"),
                "characteristics": tech_data.get("context", {}).get("characteristics", []),
                "target_bpm": tech_data.get("context", {}).get("target_bpm", 120),
                "intentional_effects": tech_data.get("context", {}).get("intentional_effects", []),
                "accepts": {
                    "repetition": tech_data.get("context", {}).get("accepts_repetition", False),
                    "mechanical_sounds": tech_data.get("context", {}).get("accepts_mechanical_sounds", False),
                    "industrial_sounds": tech_data.get("context", {}).get("accepts_industrial_sounds", False),
                    "automation": tech_data.get("context", {}).get("accepts_automation", False),
                    "experimental": tech_data.get("context", {}).get("accepts_experimental_techniques", False)
                }
            }
        
        # Analyser electronic_dance si disponible
        elif "electronic_dance_analysis_report" in analyses:
            dance_data = analyses["electronic_dance_analysis_report"]
            return {
                "genre_family": dance_data.get("context", {}).get("genre_family", "electronic_dance"),
                "genre_name": dance_data.get("context", {}).get("genre_name", "Electronic"),
                "characteristics": dance_data.get("context", {}).get("characteristics", []),
                "target_bpm": dance_data.get("context", {}).get("target_bpm", [120, 140]),
                "intentional_effects": dance_data.get("context", {}).get("intentional_effects", []),
                "accepts": {
                    "sidechaining": dance_data.get("context", {}).get("dance_specific", {}).get("accepts_four_on_floor", False),
                    "filter_automation": dance_data.get("context", {}).get("dance_specific", {}).get("accepts_filter_automation", False),
                    "buildup_breakdown": dance_data.get("context", {}).get("dance_specific", {}).get("accepts_buildup_breakdown", False)
                }
            }
        
        return {"genre_family": "unknown", "genre_name": "Analyse générique"}
    
    def extract_frequency_analysis(self, analyses):
        """Extraire l'analyse fréquentielle sophistiquée"""
        
        if "master_to_reference_comparison" not in analyses:
            return {"error": "Pas de comparaison maître/référence"}
        
        comparison = analyses["master_to_reference_comparison"]
        
        if "traditional_band_comparison" not in comparison:
            return {"error": "Pas d'analyse par bandes"}
        
        bands = comparison["traditional_band_comparison"]["band_comparison"]
        
        frequency_detailed = {
            "bands_analyzed": len(bands),
            "bands_data": {},
            "overall_balance": "unknown",
            "critical_issues": [],
            "recommendations": []
        }
        
        for band_name, band_data in bands.items():
            band_info = band_data.get("band_info", {})
            
            # Analyser chaque bande en détail
            band_analysis = {
                "name": band_info.get("name", band_name),
                "frequency_range": band_info.get("frequency_range", [0, 0]),
                "color": band_info.get("color", "#3498db"),
                "energy_ratio": float(band_data.get("energy_ratio", 1)),
                "rms_level": float(band_data.get("rms_level", 0)),
                "dynamic_range_db": float(band_data.get("dynamic_range_diff_db", 0)),
                "correlation": float(band_data.get("temporal_correlation", 1)),
                "similarity": float(band_data.get("overall_similarity", 1)),
                "needs_attention": band_data.get("needs_attention", "False") == "True",
                "recommended_actions": band_data.get("recommended_action", [])
            }
            
            # Évaluation contextuelle
            if band_analysis["energy_ratio"] > 2:
                frequency_detailed["critical_issues"].append(f"{band_analysis['name']}: Trop fort ({band_analysis['energy_ratio']:.1f}x)")
            elif band_analysis["energy_ratio"] < 0.3:
                frequency_detailed["critical_issues"].append(f"{band_analysis['name']}: Trop faible ({band_analysis['energy_ratio']:.1f}x)")
            
            if band_analysis["correlation"] < 0.2:
                frequency_detailed["critical_issues"].append(f"{band_analysis['name']}: Problème de phase ({band_analysis['correlation']:.3f})")
            
            frequency_detailed["bands_data"][band_name] = band_analysis
        
        return frequency_detailed
    
    def extract_contextual_problems(self, analyses):
        """Extraire les problèmes avec le contexte genre"""
        
        problems = []
        genre_context = self.extract_genre_context(analyses)
        frequency_analysis = self.extract_frequency_analysis(analyses)
        
        # Problèmes fréquentiels contextuels
        if "bands_data" in frequency_analysis:
            for band_name, band_data in frequency_analysis["bands_data"].items():
                
                # Pour techno expérimental : certains "défauts" sont acceptables
                if genre_context.get("genre_family") == "electronic_experimental":
                    if band_data["energy_ratio"] > 3 and band_data["name"] == "Aigus":
                        problems.append({
                            "type": "Aigus très énergiques",
                            "severity": "attention",
                            "context": "Acceptable en techno expérimental mais peut fatiguer",
                            "suggestion": "Vérifier si c'est intentionnel pour l'effet industriel",
                            "frequency_band": band_data["name"],
                            "value": f"{band_data['energy_ratio']:.1f}x la référence"
                        })
                    
                    # Problèmes de phase moins critiques en expérimental
                    if 0.1 < band_data["correlation"] < 0.3:
                        problems.append({
                            "type": "Phase légèrement décalée",
                            "severity": "info",
                            "context": "Peut être voulu pour l'effet créatif",
                            "suggestion": "Écouter si ça sert l'esthétique du morceau",
                            "frequency_band": band_data["name"],
                            "value": f"Corrélation: {band_data['correlation']:.3f}"
                        })
                
                # Pour electronic dance : standards plus stricts
                elif genre_context.get("genre_family") == "electronic_dance":
                    if band_data["energy_ratio"] > 1.5:
                        problems.append({
                            "type": "Déséquilibre fréquentiel",
                            "severity": "high",
                            "context": "La danse demande un équilibre précis",
                            "suggestion": "Réduire cette bande pour la mixabilité DJ",
                            "frequency_band": band_data["name"],
                            "value": f"{band_data['energy_ratio']:.1f}x la référence"
                        })
        
        return problems
    
    def extract_automation_analysis(self, analyses):
        """Extraire l'analyse des automations avec contexte"""
        
        if "advanced_classification_report" not in analyses:
            return {"automations": [], "total": 0}
        
        classification = analyses["advanced_classification_report"]
        automations = []
        
        # Analyser les automations contextuellement ambiguës
        if "contextually_ambiguous" in classification.get("detailed_classification", {}):
            for item in classification["detailed_classification"]["contextually_ambiguous"]:
                if "automation" in item:
                    auto = item["automation"]
                    automations.append({
                        "track": item.get("track", "unknown"),
                        "description": auto.get("description", ""),
                        "severity": auto.get("severity", "unknown"),
                        "time": auto.get("time", 0),
                        "technical_confidence": item.get("technical_confidence", 0.5),
                        "artistic_confidence": item.get("artistic_confidence", 0.5),
                        "reasoning": item.get("reasoning", [])
                    })
        
        return {
            "automations": automations,
            "total": len(automations),
            "summary": f"{len(automations)} automations analysées"
        }
    
    def extract_master_analysis(self, analyses):
        """Extraire l'analyse du master"""
        
        if "master_aware_analysis" in analyses:
            master_data = analyses["master_aware_analysis"]["master_analysis"]
            return {
                "duration": master_data.get("duration", 0),
                "rms_level": master_data.get("rms_level", 0),
                "peak_level": master_data.get("peak_level", 0),
                "dynamic_range": master_data.get("dynamic_range", 0),
                "spectral_centroid": master_data.get("spectral_centroid", 0),
                "onset_count": master_data.get("onset_count", 0),
                "estimated_genre": master_data.get("estimated_genre", "unknown")
            }
        
        return {"error": "Pas d'analyse master disponible"}

class ComprehensiveDashboardHandler(BaseHTTPRequestHandler):
    analyzer = ComprehensiveAnalyzer()
    
    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        
        if path == "/":
            self.serve_dashboard()
        elif path.startswith("/analyze_comprehensive/"):
            project_name = urllib.parse.unquote(path.split("/")[-1])
            project_path = self.analyzer.base_dir / project_name
            analysis = self.analyzer.get_project_comprehensive_analysis(project_path)
            self.serve_json(analysis)
        elif path.startswith("/graphic/"):
            # Servir les graphiques PNG existants
            graphic_path = urllib.parse.unquote(path[9:])  # Enlever "/graphic/"
            self.serve_graphic(graphic_path)
        else:
            self.send_error(404)
    
    def serve_graphic(self, graphic_path):
        """Servir un graphique PNG"""
        try:
            full_path = Path(graphic_path)
            if full_path.exists() and full_path.suffix.lower() == '.png':
                with open(full_path, 'rb') as f:
                    self.send_response(200)
                    self.send_header('Content-type', 'image/png')
                    self.end_headers()
                    self.wfile.write(f.read())
            else:
                self.send_error(404, "Graphique non trouvé")
        except Exception as e:
            self.send_error(500, f"Erreur: {e}")
    
    def serve_dashboard(self):
        """Dashboard complet exploitant toutes les analyses"""
        
        html = """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🎵 Dashboard Analyse Complète</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; }
        .container { max-width: 1400px; margin: 0 auto; padding: 20px; }
        
        .header { background: rgba(255,255,255,0.95); padding: 30px; border-radius: 15px; margin-bottom: 30px; text-align: center; }
        .header h1 { color: #2c3e50; font-size: 2.5em; margin-bottom: 10px; }
        
        .controls { background: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
        .btn { background: #3498db; color: white; padding: 12px 24px; border: none; border-radius: 8px; cursor: pointer; font-size: 1em; margin: 5px; }
        .btn:hover { background: #2980b9; }
        .btn.analyze { background: #e74c3c; font-size: 1.1em; }
        .btn.analyze:hover { background: #c0392b; }
        
        .results { display: none; }
        .analysis-section { background: white; border-radius: 15px; padding: 25px; margin: 20px 0; }
        
        .genre-badge { background: #f39c12; color: white; padding: 8px 16px; border-radius: 20px; font-weight: bold; }
        .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin: 20px 0; }
        .stat-box { background: #f8f9fa; padding: 15px; border-radius: 8px; text-align: center; }
        .stat-number { font-size: 1.8em; font-weight: bold; color: #2c3e50; }
        
        .frequency-bands { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0; }
        .band-card { border: 1px solid #ddd; border-radius: 10px; padding: 15px; }
        
        .problem-card { background: #fff3cd; border-left: 5px solid #f39c12; padding: 15px; margin: 10px 0; border-radius: 8px; }
        .problem-high { background: #f8d7da; border-left-color: #dc3545; }
        .problem-info { background: #d1ecf1; border-left-color: #17a2b8; }
        
        .graphics-section { margin: 20px 0; }
        .graphic-thumbnail { max-width: 100%; height: auto; border-radius: 8px; margin: 10px 0; cursor: pointer; }
        .graphic-thumbnail:hover { transform: scale(1.02); transition: transform 0.2s; }
        
        .automation-item { background: #f8f9fa; padding: 10px; margin: 5px 0; border-radius: 6px; border-left: 3px solid #6c757d; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎵 Dashboard Analyse Complète</h1>
            <p>Exploitation intelligente de toutes vos analyses genre-aware</p>
        </div>
        
        <div class="controls">
            <h3>Analyse Complète avec Contexte Genre :</h3>
            <button class="btn analyze" onclick="analyzeComprehensive('stems_renoise')">🎛️ Analyse Complète stems_renoise</button>
            <div style="margin-top: 10px; color: #7f8c8d; font-size: 0.9em;">
                Exploite : analyses genre-aware, graphiques existants, automations contextuelles, seuils spécifiques
            </div>
        </div>
        
        <div class="results" id="results">
            <!-- Résultats chargés dynamiquement -->
        </div>
    </div>

    <script>
        async function analyzeComprehensive(projectName) {
            document.getElementById('results').style.display = 'none';
            
            try {
                const response = await fetch(`/analyze_comprehensive/${projectName}`);
                const analysis = await response.json();
                
                displayComprehensiveResults(analysis, projectName);
                
            } catch (error) {
                console.error('Erreur:', error);
                alert('Erreur lors de l\\'analyse complète');
            }
        }
        
        function displayComprehensiveResults(analysis, projectName) {
            const resultsDiv = document.getElementById('results');
            
            let html = `
                <div class="analysis-section">
                    <h2>📊 Analyse Complète : ${analysis.project_name}</h2>
                    
                    <div style="margin: 20px 0;">
                        <span class="genre-badge">${analysis.genre_context.genre_name}</span>
                        <span style="margin-left: 15px; color: #7f8c8d;">
                            ${analysis.analysis_count} analyses • ${analysis.graphics_count} graphiques
                        </span>
                    </div>
                    
                    <div class="stats-grid">
                        <div class="stat-box">
                            <div class="stat-number">${analysis.frequency_analysis.bands_analyzed || 0}</div>
                            <div>Bandes analysées</div>
                        </div>
                        <div class="stat-box">
                            <div class="stat-number">${analysis.automation_analysis.total}</div>
                            <div>Automations détectées</div>
                        </div>
                        <div class="stat-box">
                            <div class="stat-number">${analysis.problems_contextual.length}</div>
                            <div>Problèmes contextuels</div>
                        </div>
                        <div class="stat-box">
                            <div class="stat-number">${analysis.genre_context.intentional_effects?.length || 0}</div>
                            <div>Effets intentionnels</div>
                        </div>
                    </div>
                </div>
            `;
            
            // Contexte Genre
            if (analysis.genre_context.genre_name !== "unknown") {
                html += `
                    <div class="analysis-section">
                        <h3>🎼 Contexte Genre : ${analysis.genre_context.genre_name}</h3>
                        <div style="margin: 15px 0;">
                            <strong>Caractéristiques :</strong> ${analysis.genre_context.characteristics?.join(', ') || 'Aucune'}
                        </div>
                        <div style="margin: 15px 0;">
                            <strong>Effets intentionnels acceptés :</strong><br>
                            ${(analysis.genre_context.intentional_effects || []).map(effect => `<span style="background: #e8f5e8; padding: 3px 8px; margin: 2px; border-radius: 4px; display: inline-block;">${effect}</span>`).join('')}
                        </div>
                        <div style="margin: 15px 0; color: #7f8c8d;">
                            Ce contexte influence l'interprétation des "défauts" détectés
                        </div>
                    </div>
                `;
            }
            
            // Analyse Fréquentielle Sophistiquée
            if (analysis.frequency_analysis.bands_data) {
                html += `
                    <div class="analysis-section">
                        <h3>📊 Analyse Fréquentielle Sophistiquée</h3>
                        <div class="frequency-bands">
                `;
                
                for (const [bandName, bandData] of Object.entries(analysis.frequency_analysis.bands_data)) {
                    const freqStart = bandData.frequency_range[0];
                    const freqEnd = bandData.frequency_range[1];
                    
                    html += `
                        <div class="band-card" style="border-left: 5px solid ${bandData.color};">
                            <h4>${bandData.name} (${freqStart}-${freqEnd}Hz)</h4>
                            <div style="margin: 10px 0;">
                                <strong>Ratio d'énergie :</strong> ${bandData.energy_ratio.toFixed(2)}x<br>
                                <strong>Corrélation :</strong> ${bandData.correlation.toFixed(3)}<br>
                                <strong>Similarité :</strong> ${(bandData.similarity * 100).toFixed(1)}%
                            </div>
                            ${bandData.needs_attention ? '<div style="color: #dc3545; font-weight: bold;">⚠️ Attention requise</div>' : ''}
                            ${bandData.recommended_actions.length > 0 ? 
                                `<div style="margin-top: 10px; font-size: 0.9em; color: #6c757d;">
                                    Actions : ${bandData.recommended_actions.join(', ')}
                                </div>` : ''}
                        </div>
                    `;
                }
                
                html += `</div></div>`;
            }
            
            // Problèmes Contextuels
            if (analysis.problems_contextual.length > 0) {
                html += `
                    <div class="analysis-section">
                        <h3>🎯 Problèmes Analysés avec Contexte Genre</h3>
                `;
                
                analysis.problems_contextual.forEach(problem => {
                    const cardClass = problem.severity === 'high' ? 'problem-high' : 
                                     problem.severity === 'info' ? 'problem-info' : 'problem-card';
                    
                    html += `
                        <div class="${cardClass}">
                            <h4>${problem.type} (${problem.frequency_band})</h4>
                            <div style="margin: 8px 0;"><strong>Valeur :</strong> ${problem.value}</div>
                            <div style="margin: 8px 0;"><strong>Contexte :</strong> ${problem.context}</div>
                            <div style="margin: 8px 0; color: #28a745;"><strong>💡 Suggestion :</strong> ${problem.suggestion}</div>
                        </div>
                    `;
                });
                
                html += `</div>`;
            }
            
            // Graphiques Existants
            if (Object.keys(analysis.graphics_paths).length > 0) {
                html += `
                    <div class="analysis-section">
                        <h3>📈 Graphiques Générés</h3>
                        <div class="graphics-section">
                `;
                
                for (const [graphicName, graphicPath] of Object.entries(analysis.graphics_paths)) {
                    html += `
                        <div style="margin: 15px 0;">
                            <h4>${graphicName}</h4>
                            <img src="/graphic/${encodeURIComponent(graphicPath)}" 
                                 class="graphic-thumbnail" 
                                 alt="${graphicName}"
                                 onclick="window.open('/graphic/${encodeURIComponent(graphicPath)}', '_blank')">
                        </div>
                    `;
                }
                
                html += `</div></div>`;
            }
            
            // Automations Contextuelles
            if (analysis.automation_analysis.total > 0) {
                html += `
                    <div class="analysis-section">
                        <h3>🤖 Automations Analysées (${analysis.automation_analysis.total})</h3>
                `;
                
                analysis.automation_analysis.automations.forEach(auto => {
                    html += `
                        <div class="automation-item">
                            <div><strong>Track :</strong> ${auto.track.split('_').pop()}</div>
                            <div><strong>Description :</strong> ${auto.description}</div>
                            <div><strong>Confiance technique :</strong> ${(auto.technical_confidence * 100).toFixed(1)}% | 
                                 <strong>Confiance artistique :</strong> ${(auto.artistic_confidence * 100).toFixed(1)}%</div>
                            ${auto.reasoning.length > 0 ? `<div style="color: #6c757d; font-size: 0.9em;">Raisonnement : ${auto.reasoning.join(', ')}</div>` : ''}
                        </div>
                    `;
                });
                
                html += `</div>`;
            }
            
            resultsDiv.innerHTML = html;
            resultsDiv.style.display = 'block';
        }
    </script>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def serve_json(self, data):
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2, ensure_ascii=False).encode('utf-8'))

if __name__ == "__main__":
    print("🎵 Dashboard Analyse Complète")
    print("==============================")
    print("Exploitation de TOUTES les analyses existantes :")
    print("• Analyses genre-aware (techno, electronic_dance)")
    print("• Graphiques générés existants")
    print("• Automations avec contexte")
    print("• Seuils spécifiques par genre")
    print("• Effets intentionnels reconnus")
    print()
    print("Démarrage sur http://localhost:8891")
    print("Ctrl+C pour arrêter")
    
    try:
        server = HTTPServer(('localhost', 8891), ComprehensiveDashboardHandler)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Arrêt du serveur")