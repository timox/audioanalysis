#!/usr/bin/env python3
"""
Dashboard Optimisé Simple - Version qui fonctionne à coup sûr
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from pathlib import Path

class SimpleHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.serve_main_page()
        elif self.path == "/status":
            self.serve_status()
        elif self.path == "/run_synthesis":
            self.run_intelligent_synthesis()
        elif self.path == "/results":
            self.serve_results()
        else:
            self.send_error(404)
    
    def serve_main_page(self):
        html = """<!DOCTYPE html>
<html>
<head>
    <title>Dashboard Optimisé Simple</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
        .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; }
        .header { text-align: center; margin-bottom: 30px; }
        .btn { background: #3498db; color: white; padding: 15px 30px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; }
        .btn:hover { background: #2980b9; }
        .status { margin: 20px 0; padding: 20px; background: #f8f9fa; border-radius: 5px; }
        .progress { background: #e0e0e0; height: 20px; border-radius: 10px; margin: 10px 0; }
        .progress-fill { background: #27ae60; height: 100%; border-radius: 10px; transition: width 0.5s; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎵 Dashboard Workflow Optimisé</h1>
            <p>3 analyses maximum - Réutilisation intelligente</p>
        </div>
        
        <button class="btn" onclick="checkStatus()">🎛️ Analyser stems_renoise</button>
        
        <div id="status" class="status" style="display: none;">
            <h3>Status du Projet</h3>
            <div id="progress-container">
                <div class="progress">
                    <div class="progress-fill" id="progress-bar" style="width: 0%;"></div>
                </div>
                <div id="progress-text">0% complété</div>
            </div>
            <div id="details"></div>
        </div>
    </div>

    <script>
        async function checkStatus() {
            try {
                const response = await fetch('/status');
                const data = await response.json();
                
                document.getElementById('status').style.display = 'block';
                document.getElementById('progress-bar').style.width = data.progress_percent + '%';
                document.getElementById('progress-text').textContent = data.progress_percent + '% complété';
                
                let html = '<h4>Analyses :</h4>';
                
                data.analyses_done.forEach(analysis => {
                    html += `<div style="color: green;">✅ Étape ${analysis.step}: ${analysis.name}</div>`;
                });
                
                data.analyses_missing.forEach(analysis => {
                    html += `<div style="color: orange;">⏳ Étape ${analysis.step}: ${analysis.name}</div>`;
                });
                
                if (data.can_reuse.length > 0) {
                    html += `<div style="margin-top: 15px; padding: 10px; background: #d4edda; border-radius: 5px;">`;
                    html += `♻️ <strong>Réutilisation :</strong> ${data.can_reuse.length} analyses existantes réutilisées`;
                    html += `</div>`;
                }
                
                if (data.next_step === 'completed') {
                    html += `<div style="margin-top: 15px; padding: 10px; background: #d1ecf1; border-radius: 5px;">`;
                    html += `🎉 <strong>Terminé !</strong> Toutes les analyses sont disponibles.`;
                    html += `<br><button onclick="showResults()" style="margin-top: 10px; padding: 8px 16px; background: #3498db; color: white; border: none; border-radius: 4px; cursor: pointer;">📊 Voir les résultats</button>`;
                    html += `</div>`;
                } else if (data.next_step === 'intelligent_synthesis') {
                    html += `<div style="margin-top: 15px; padding: 10px; background: #fff3cd; border-radius: 5px;">`;
                    html += `🔄 <strong>Prochaine étape :</strong> Synthèse intelligente`;
                    html += `<br><button onclick="runSynthesis()" style="margin-top: 10px; padding: 8px 16px; background: #27ae60; color: white; border: none; border-radius: 4px; cursor: pointer;">🚀 Générer la synthèse</button>`;
                    html += `</div>`;
                } else {
                    html += `<div style="margin-top: 15px; padding: 10px; background: #fff3cd; border-radius: 5px;">`;
                    html += `🔄 <strong>Prochaine étape :</strong> ${data.next_step}`;
                    html += `</div>`;
                }
                
                document.getElementById('details').innerHTML = html;
                
            } catch (error) {
                alert('Erreur: ' + error);
            }
        }
        
        async function runSynthesis() {
            document.getElementById('details').innerHTML += '<div style="color: blue; margin-top: 10px;">⏳ Génération de la synthèse en cours...</div>';
            
            try {
                const response = await fetch('/run_synthesis');
                const result = await response.json();
                
                if (result.success) {
                    alert('✅ Synthèse générée avec succès !');
                    checkStatus(); // Recharger le status
                } else {
                    alert('❌ Erreur: ' + result.error);
                }
            } catch (error) {
                alert('❌ Erreur réseau: ' + error);
            }
        }
        
        async function showResults() {
            try {
                const response = await fetch('/results');
                const results = await response.json();
                
                // Créer une nouvelle section pour les résultats
                let resultsHtml = '<div style="margin-top: 30px; border-top: 2px solid #3498db; padding-top: 20px;">';
                resultsHtml += '<h2 style="color: #2c3e50;">📊 Résultats de l\\'Analyse</h2>';
                
                // Score de qualité
                let scoreColor = '#27ae60';
                if (results.quality_score < 60) scoreColor = '#f39c12';
                if (results.quality_score < 40) scoreColor = '#e74c3c';
                
                resultsHtml += `<div style="text-align: center; margin: 20px 0;">`;
                resultsHtml += `<div style="width: 80px; height: 80px; border-radius: 50%; background: ${scoreColor}; color: white; display: inline-flex; align-items: center; justify-content: center; font-size: 24px; font-weight: bold;">`;
                resultsHtml += `${results.quality_score}`;
                resultsHtml += `</div>`;
                resultsHtml += `<div style="margin-top: 10px; font-size: 18px; color: #2c3e50;"><strong>${results.summary}</strong></div>`;
                resultsHtml += `</div>`;
                
                // Problèmes critiques
                if (results.critical_issues && results.critical_issues.length > 0) {
                    resultsHtml += '<h3 style="color: #e74c3c; margin-top: 25px;">🚨 Problèmes Détectés</h3>';
                    results.critical_issues.forEach(issue => {
                        let issueColor = issue.severity === 'critical' ? '#e74c3c' : issue.severity === 'high' ? '#f39c12' : '#3498db';
                        resultsHtml += `<div style="margin: 10px 0; padding: 15px; border-left: 4px solid ${issueColor}; background: #f8f9fa; border-radius: 4px;">`;
                        resultsHtml += `<strong>${issue.type.replace('_', ' ').toUpperCase()} - ${issue.band}</strong><br>`;
                        resultsHtml += `📝 ${issue.description}<br>`;
                        resultsHtml += `💥 Impact: ${issue.impact}`;
                        resultsHtml += `</div>`;
                    });
                }
                
                // Recommandations par priorité
                if (results.recommendations_by_priority) {
                    resultsHtml += '<h3 style="color: #27ae60; margin-top: 25px;">🔧 Plan d\\'Action</h3>';
                    
                    if (results.recommendations_by_priority.immediate && results.recommendations_by_priority.immediate.length > 0) {
                        resultsHtml += '<h4 style="color: #e74c3c;">🚨 Actions URGENTES :</h4>';
                        results.recommendations_by_priority.immediate.forEach(rec => {
                            resultsHtml += `<div style="margin: 8px 0; padding: 12px; background: #fdf2f2; border-left: 4px solid #e74c3c; border-radius: 4px;">${rec}</div>`;
                        });
                    }
                    
                    if (results.recommendations_by_priority.important && results.recommendations_by_priority.important.length > 0) {
                        resultsHtml += '<h4 style="color: #f39c12;">⚠️ Actions IMPORTANTES :</h4>';
                        results.recommendations_by_priority.important.forEach(rec => {
                            resultsHtml += `<div style="margin: 8px 0; padding: 12px; background: #fffbf2; border-left: 4px solid #f39c12; border-radius: 4px;">${rec}</div>`;
                        });
                    }
                    
                    if (results.recommendations_by_priority.optional && results.recommendations_by_priority.optional.length > 0) {
                        resultsHtml += '<h4 style="color: #3498db;">💡 Actions OPTIONNELLES :</h4>';
                        results.recommendations_by_priority.optional.forEach(rec => {
                            resultsHtml += `<div style="margin: 8px 0; padding: 12px; background: #f2f8ff; border-left: 4px solid #3498db; border-radius: 4px;">${rec}</div>`;
                        });
                    }
                }
                
                resultsHtml += '</div>';
                
                // Ajouter les résultats à la page
                document.getElementById('details').innerHTML += resultsHtml;
                
            } catch (error) {
                alert('❌ Erreur lors du chargement des résultats: ' + error);
            }
        }
    </script>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def serve_status(self):
        # Vérifier les analyses existantes
        project_path = Path("stems_renoise")
        
        required_analyses = [
            "basic_audio_analysis.json",
            "master_to_reference_comparison.json", 
            "intelligent_synthesis.json"
        ]
        
        analyses_done = []
        analyses_missing = []
        can_reuse = []
        
        for i, analysis_file in enumerate(required_analyses):
            analysis_path = project_path / analysis_file
            
            if analysis_path.exists():
                analyses_done.append({
                    "step": i + 1,
                    "name": analysis_file.replace(".json", ""),
                    "file": str(analysis_path)
                })
                can_reuse.append(analysis_file.replace(".json", ""))
            else:
                analyses_missing.append({
                    "step": i + 1,
                    "name": analysis_file.replace(".json", ""),
                    "file": analysis_file
                })
        
        # Déterminer la prochaine étape
        if len(analyses_done) == 0:
            next_step = "basic_analysis"
            progress_percent = 0
        elif len(analyses_done) == 1:
            next_step = "comparison_analysis"  
            progress_percent = 33
        elif len(analyses_done) == 2:
            next_step = "intelligent_synthesis"
            progress_percent = 66
        else:
            next_step = "completed"
            progress_percent = 100
        
        status = {
            "project_path": str(project_path),
            "analyses_done": analyses_done,
            "analyses_missing": analyses_missing,
            "can_reuse": can_reuse,
            "next_step": next_step,
            "progress_percent": progress_percent
        }
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(status, indent=2).encode('utf-8'))
    
    def run_intelligent_synthesis(self):
        """Générer la synthèse intelligente manquante"""
        try:
            project_path = Path("stems_renoise")
            
            # Charger les analyses existantes
            basic_file = project_path / "basic_audio_analysis.json"
            comparison_file = project_path / "master_to_reference_comparison.json"
            
            if not basic_file.exists() or not comparison_file.exists():
                result = {"success": False, "error": "Analyses de base manquantes"}
            else:
                # Charger les données
                with open(basic_file, 'r', encoding='utf-8') as f:
                    basic_data = json.load(f)
                
                with open(comparison_file, 'r', encoding='utf-8') as f:
                    comparison_data = json.load(f)
                
                # Générer la synthèse intelligente
                synthesis = self.generate_synthesis(basic_data, comparison_data)
                
                # Sauvegarder
                synthesis_file = project_path / "intelligent_synthesis.json"
                with open(synthesis_file, 'w', encoding='utf-8') as f:
                    json.dump(synthesis, f, indent=2, ensure_ascii=False)
                
                result = {"success": True, "message": "Synthèse générée avec succès"}
        
        except Exception as e:
            result = {"success": False, "error": str(e)}
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(result).encode('utf-8'))
    
    def generate_synthesis(self, basic_data, comparison_data):
        """Générer une synthèse intelligente à partir des données existantes"""
        from datetime import datetime
        
        synthesis = {
            "meta": {
                "synthesis_type": "intelligent_synthesis",
                "generated_at": datetime.now().isoformat(),
                "data_sources": ["basic_audio_analysis", "master_to_reference_comparison"]
            },
            "critical_issues": [],
            "recommendations_by_priority": {
                "immediate": [],
                "important": [],
                "optional": []
            },
            "quality_score": 70,  # Score par défaut
            "summary": "Analyse générée automatiquement"
        }
        
        # Analyser les problèmes dans comparison_data
        if "traditional_band_comparison" in comparison_data:
            bands = comparison_data["traditional_band_comparison"]["band_comparison"]
            
            for band_name, band_data in bands.items():
                try:
                    correlation = float(band_data.get("temporal_correlation", 1))
                    energy_ratio = float(band_data.get("energy_ratio", 1))
                    band_info = band_data.get("band_info", {})
                    band_display_name = band_info.get("name", band_name)
                    
                    # Problèmes de phase critiques
                    if correlation < 0.2:
                        synthesis["critical_issues"].append({
                            "type": "phase_problem",
                            "band": band_display_name,
                            "severity": "critical",
                            "description": f"Corrélation très faible ({correlation:.3f})",
                            "impact": "Annulation de fréquences, son creux"
                        })
                        synthesis["recommendations_by_priority"]["immediate"].append(
                            f"🔄 Corriger la phase sur {band_display_name} - Inverser la polarité ou ajuster le timing"
                        )
                        synthesis["quality_score"] -= 20
                    
                    # Déséquilibres fréquentiels
                    if energy_ratio > 2:
                        synthesis["critical_issues"].append({
                            "type": "frequency_excess",
                            "band": band_display_name,
                            "severity": "high", 
                            "description": f"Trop d'énergie ({energy_ratio:.1f}x la référence)",
                            "impact": "Fatigue auditive, déséquilibre"
                        })
                        synthesis["recommendations_by_priority"]["important"].append(
                            f"🎛️ Réduire {band_display_name} de 3-6dB pour équilibrer"
                        )
                        synthesis["quality_score"] -= 10
                    
                    elif energy_ratio < 0.4:
                        synthesis["critical_issues"].append({
                            "type": "frequency_deficit",
                            "band": band_display_name,
                            "severity": "medium",
                            "description": f"Manque d'énergie ({energy_ratio:.1f}x la référence)",
                            "impact": "Manque de présence"
                        })
                        synthesis["recommendations_by_priority"]["important"].append(
                            f"📈 Renforcer {band_display_name} de 2-4dB pour plus de présence"
                        )
                        synthesis["quality_score"] -= 5
                        
                except (ValueError, TypeError):
                    continue  # Ignorer les données malformées
        
        # Ajuster le résumé selon le score
        if synthesis["quality_score"] > 80:
            synthesis["summary"] = "Excellente qualité - Ajustements mineurs seulement"
        elif synthesis["quality_score"] > 60:
            synthesis["summary"] = "Bonne qualité - Quelques améliorations recommandées"
        elif synthesis["quality_score"] > 40:
            synthesis["summary"] = "Qualité correcte - Corrections importantes nécessaires"
        else:
            synthesis["summary"] = "Qualité à améliorer - Retravailler les points critiques"
        
        # Ajouter des recommandations générales si peu de problèmes
        if len(synthesis["recommendations_by_priority"]["immediate"]) == 0 and len(synthesis["recommendations_by_priority"]["important"]) == 0:
            synthesis["recommendations_by_priority"]["optional"] = [
                "🎧 Comparer régulièrement avec votre référence",
                "👂 Tester sur différents systèmes d'écoute",
                "📊 Vérifier l'équilibre général en mono"
            ]
        
        return synthesis
    
    def serve_results(self):
        """Serve the final analysis results from intelligent_synthesis.json"""
        try:
            project_path = Path("stems_renoise")
            synthesis_file = project_path / "intelligent_synthesis.json"
            
            if not synthesis_file.exists():
                result = {
                    "error": "Aucune synthèse disponible",
                    "message": "Veuillez d'abord générer la synthèse intelligente"
                }
            else:
                # Charger les résultats de la synthèse
                with open(synthesis_file, 'r', encoding='utf-8') as f:
                    synthesis_data = json.load(f)
                
                result = {
                    "quality_score": synthesis_data.get("quality_score", 70),
                    "summary": synthesis_data.get("summary", "Analyse terminée"),
                    "critical_issues": synthesis_data.get("critical_issues", []),
                    "recommendations_by_priority": synthesis_data.get("recommendations_by_priority", {
                        "immediate": [],
                        "important": [],
                        "optional": []
                    })
                }
        
        except Exception as e:
            result = {
                "error": "Erreur lors du chargement des résultats",
                "message": str(e)
            }
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))

if __name__ == "__main__":
    print("🎵 Dashboard Optimisé Simple")
    print("============================")
    print("Version simplifiée qui fonctionne à coup sûr")
    print("Démarrage sur http://localhost:8893")
    print("Ctrl+C pour arrêter")
    
    try:
        server = HTTPServer(('localhost', 8893), SimpleHandler)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Serveur arrêté proprement")