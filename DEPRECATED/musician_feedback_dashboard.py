#!/usr/bin/env python3
"""
Dashboard Pédagogique pour Musiciens
Explique pourquoi le son est problématique et comment l'améliorer
"""

import json
import os
from pathlib import Path
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse

class AudioProblemsAnalyzer:
    def __init__(self, base_dir="/home/timo/audio_analysis"):
        self.base_dir = Path(base_dir)
        self.problems_database = self.load_problems_database()
        
    def load_problems_database(self):
        """Base de connaissances des problèmes audio courants"""
        return {
            # Problèmes de fréquences
            "bass_weak": {
                "symptom": "Manque de basses",
                "detection": "energy_ratio < 0.5 dans la bande 20-250Hz",
                "musician_explanation": "Ton mix manque de punch et de fondations. Les graves donnent la puissance et l'impact.",
                "solutions": [
                    "🎛️ Boost légèrement les fréquences 60-100Hz (+2-3dB)",
                    "🔊 Vérifier que tes monitors/casque reproduisent bien les basses",
                    "🎵 Ajouter une sub-bass synth ou renforcer la kick",
                    "⚠️ Attention au mud : couper vers 200-300Hz si besoin"
                ],
                "technical_details": "Les basses (20-250Hz) représentent l'énergie et l'impact physique de ton track"
            },
            
            "harsh_highs": {
                "symptom": "Aigus agressifs/fatigants",
                "detection": "energy_ratio > 1.2 dans la bande 4000-20000Hz",
                "musician_explanation": "Tes aigus sont trop présents. Ça fatigue l'oreille et rend l'écoute désagréable.",
                "solutions": [
                    "🎛️ Réduire 8-12kHz (-2-4dB) pour moins d'agressivité",
                    "🎶 Utiliser un de-esser sur les voix",
                    "🔊 Attention aux cymbales et hi-hats trop fortes",
                    "💡 Un compresseur multiband peut aider"
                ],
                "technical_details": "Les aigus (4-20kHz) donnent la brillance mais peuvent devenir fatigants"
            },
            
            "muddy_mids": {
                "symptom": "Son boueux/confus",
                "detection": "energy_ratio > 1.1 dans 250-500Hz ET crest_factor < 3",
                "musician_explanation": "Ton mix est 'boueux'. Trop d'énergie dans les médiums-graves crée de la confusion.",
                "solutions": [
                    "🎛️ Creuser vers 300-400Hz (-3-5dB)",
                    "🎵 Séparer les instruments : EQ, panoramique",
                    "🔧 High-pass filter sur les instruments non-bass",
                    "👂 Écouter chaque piste en solo pour identifier les coupables"
                ],
                "technical_details": "Les médiums-graves (250-500Hz) peuvent s'accumuler et créer du 'mud'"
            },
            
            # Problèmes de dynamique
            "over_compressed": {
                "symptom": "Son écrasé/sans vie",
                "detection": "dynamic_range_db < 6 ET crest_factor < 3",
                "musician_explanation": "Ton son est trop compressé. Il a perdu sa respiration et son impact naturel.",
                "solutions": [
                    "🎛️ Réduire la compression globale",
                    "⚡ Utiliser la compression parallèle plutôt qu'en insert",
                    "🎵 Garder des nuances dynamiques dans le jeu",
                    "📊 Viser 12-15dB de dynamique minimum"
                ],
                "technical_details": "La dynamique < 6dB indique une sur-compression"
            },
            
            "too_dynamic": {
                "symptom": "Niveaux trop variables",
                "detection": "dynamic_range_db > 25 ET rms_variation > 0.15",
                "musician_explanation": "Tes niveaux varient trop. Certaines parties sont inaudibles, d'autres trop fortes.",
                "solutions": [
                    "🎛️ Compression douce pour égaliser les niveaux",
                    "📈 Automatisation de volume sur les parties problématiques",
                    "🎵 Jouer de façon plus régulière",
                    "🔊 Limiter en fin de chaîne pour la cohérence"
                ],
                "technical_details": "Trop de dynamique peut nuire à l'équilibre du mix"
            },
            
            # Problèmes de corrélation/phase
            "phase_issues": {
                "symptom": "Son creux/manque de punch",
                "detection": "temporal_correlation < 0.3",
                "musician_explanation": "Problème de phase entre tes pistes. Ça annule certaines fréquences et affaiblit le son.",
                "solutions": [
                    "🔄 Inverser la phase sur une des pistes problématiques",
                    "⏱️ Ajuster le timing/delay entre les pistes",
                    "🎤 Vérifier le placement des micros lors de l'enregistrement",
                    "👂 Écouter en mono pour détecter les annulations"
                ],
                "technical_details": "La corrélation temporelle < 0.3 indique des problèmes de phase"
            },
            
            # Problèmes de référence
            "reference_mismatch": {
                "symptom": "Ton son ne ressemble pas à ta référence",
                "detection": "overall_similarity < 0.7",
                "musician_explanation": "Ton mix s'éloigne trop de ta référence. L'équilibre spectral est différent.",
                "solutions": [
                    "📊 Utiliser un analyseur spectral pour comparer",
                    "🎛️ Ajuster l'EQ pour se rapprocher de la référence",
                    "🔊 Vérifier que tu écoutes dans les mêmes conditions",
                    "👂 A/B test constant entre ton mix et la référence"
                ],
                "technical_details": "La similarité < 70% indique un écart significatif avec la référence"
            }
        }
    
    def analyze_project_problems(self, project_path):
        """Analyser les problèmes d'un projet spécifique"""
        
        project_path = Path(project_path)
        problems_found = []
        
        # Lire les analyses existantes
        analyses = {}
        for json_file in project_path.glob("*.json"):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    analyses[json_file.stem] = json.load(f)
            except:
                continue
        
        # Analyser les problèmes selon les données disponibles
        if "master_to_reference_comparison" in analyses:
            ref_data = analyses["master_to_reference_comparison"]
            problems_found.extend(self.detect_frequency_problems(ref_data))
            problems_found.extend(self.detect_correlation_problems(ref_data))
        
        if "basic_audio_analysis" in analyses:
            basic_data = analyses["basic_audio_analysis"]
            problems_found.extend(self.detect_dynamic_problems(basic_data))
        
        return {
            "total_problems": len(problems_found),
            "problems": problems_found,
            "severity_score": self.calculate_severity_score(problems_found),
            "priority_fixes": self.get_priority_fixes(problems_found)
        }
    
    def detect_frequency_problems(self, ref_data):
        """Détecter les problèmes de répartition fréquentielle"""
        problems = []
        
        if "traditional_band_comparison" in ref_data:
            bands = ref_data["traditional_band_comparison"]["band_comparison"]
            
            # Vérifier les basses
            if "bass" in bands:
                bass = bands["bass"]
                energy_ratio = float(bass.get("energy_ratio", 1))
                
                if energy_ratio < 0.5:
                    problems.append({
                        "type": "bass_weak",
                        "severity": "high",
                        "affected_frequency": "20-250Hz",
                        "current_value": f"Ratio d'énergie: {energy_ratio:.2f}",
                        "details": self.problems_database["bass_weak"]
                    })
            
            # Vérifier les aigus
            if "treble" in bands:
                treble = bands["treble"]
                energy_ratio = float(treble.get("energy_ratio", 1))
                
                if energy_ratio > 1.2:
                    problems.append({
                        "type": "harsh_highs",
                        "severity": "medium",
                        "affected_frequency": "4000-20000Hz",
                        "current_value": f"Ratio d'énergie: {energy_ratio:.2f}",
                        "details": self.problems_database["harsh_highs"]
                    })
            
            # Vérifier les médiums
            if "mid" in bands:
                mid = bands["mid"]
                energy_ratio = float(mid.get("energy_ratio", 1))
                crest_factor = float(mid.get("crest_factor", 5))
                
                if energy_ratio > 1.1 and crest_factor < 3:
                    problems.append({
                        "type": "muddy_mids",
                        "severity": "high",
                        "affected_frequency": "250-4000Hz",
                        "current_value": f"Énergie: {energy_ratio:.2f}, Crest: {crest_factor:.1f}",
                        "details": self.problems_database["muddy_mids"]
                    })
        
        return problems
    
    def detect_dynamic_problems(self, basic_data):
        """Détecter les problèmes de dynamique"""
        problems = []
        
        if "files" in basic_data:
            # Analyser le master (ou premier fichier trouvé)
            master_file = None
            for filename, file_data in basic_data["files"].items():
                if "master" in filename.lower():
                    master_file = file_data
                    break
            
            if not master_file and basic_data["files"]:
                master_file = list(basic_data["files"].values())[0]
            
            if master_file and "audio_analysis" in master_file:
                audio = master_file["audio_analysis"]
                
                dynamic_range = audio.get("dynamic_range", 0) * 100  # Conversion en dB approximative
                rms_variation = audio.get("rms_variation", 0)
                
                # Sur-compression
                if dynamic_range < 6:
                    problems.append({
                        "type": "over_compressed",
                        "severity": "high",
                        "affected_frequency": "Toutes",
                        "current_value": f"Dynamique: {dynamic_range:.1f}dB",
                        "details": self.problems_database["over_compressed"]
                    })
                
                # Trop de variation
                elif dynamic_range > 25 and rms_variation > 0.15:
                    problems.append({
                        "type": "too_dynamic",
                        "severity": "medium",
                        "affected_frequency": "Toutes",
                        "current_value": f"Dynamique: {dynamic_range:.1f}dB, Variation: {rms_variation:.3f}",
                        "details": self.problems_database["too_dynamic"]
                    })
        
        return problems
    
    def detect_correlation_problems(self, ref_data):
        """Détecter les problèmes de corrélation/phase"""
        problems = []
        
        if "traditional_band_comparison" in ref_data:
            bands = ref_data["traditional_band_comparison"]["band_comparison"]
            
            for band_name, band_data in bands.items():
                correlation = float(band_data.get("temporal_correlation", 1))
                similarity = float(band_data.get("overall_similarity", 1))
                
                if correlation < 0.3:
                    problems.append({
                        "type": "phase_issues",
                        "severity": "high",
                        "affected_frequency": band_data.get("band_info", {}).get("name", band_name),
                        "current_value": f"Corrélation: {correlation:.3f}",
                        "details": self.problems_database["phase_issues"]
                    })
                
                if similarity < 0.7:
                    problems.append({
                        "type": "reference_mismatch",
                        "severity": "medium",
                        "affected_frequency": band_data.get("band_info", {}).get("name", band_name),
                        "current_value": f"Similarité: {similarity:.1%}",
                        "details": self.problems_database["reference_mismatch"]
                    })
        
        return problems
    
    def calculate_severity_score(self, problems):
        """Calculer un score de gravité global"""
        if not problems:
            return 0
        
        severity_weights = {"high": 3, "medium": 2, "low": 1}
        total_score = sum(severity_weights.get(p["severity"], 1) for p in problems)
        max_possible = len(problems) * 3
        
        return min(100, (total_score / max_possible) * 100)
    
    def get_priority_fixes(self, problems):
        """Obtenir les corrections prioritaires"""
        high_priority = [p for p in problems if p["severity"] == "high"]
        return sorted(high_priority, key=lambda x: x["type"])[:3]  # Top 3

class MusicianDashboardHandler(BaseHTTPRequestHandler):
    analyzer = AudioProblemsAnalyzer()
    
    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        query = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        
        if path == "/":
            self.serve_dashboard()
        elif path.startswith("/analyze/"):
            project_name = urllib.parse.unquote(path.split("/")[-1])
            project_path = self.analyzer.base_dir / project_name
            analysis = self.analyzer.analyze_project_problems(project_path)
            self.serve_json(analysis)
        elif path.startswith("/spectrum/"):
            project_name = urllib.parse.unquote(path.split("/")[-1])
            spectrum_data = self.get_spectrum_data(project_name)
            self.serve_json(spectrum_data)
        else:
            self.send_error(404)
    
    def get_spectrum_data(self, project_name):
        """Extraire les données spectrales pour visualisation"""
        
        project_path = self.analyzer.base_dir / project_name
        comparison_file = project_path / "master_to_reference_comparison.json"
        
        if not comparison_file.exists():
            return {"error": "Données spectrales non trouvées"}
        
        try:
            with open(comparison_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except:
            return {"error": "Erreur lecture données"}
        
        if "traditional_band_comparison" not in data:
            return {"error": "Pas de comparaison par bandes"}
        
        bands = data["traditional_band_comparison"]["band_comparison"]
        
        spectrum_comparison = {
            "frequencies": [],
            "master_levels": [],
            "reference_levels": [],
            "differences": [],
            "band_labels": [],
            "colors": []
        }
        
        for band_name, band_data in bands.items():
            band_info = band_data.get("band_info", {})
            freq_range = band_info.get("frequency_range", [0, 0])
            freq_center = (freq_range[0] + freq_range[1]) / 2
            
            # Niveaux RMS
            master_level = float(band_data.get("rms_level", 0))
            energy_ratio = float(band_data.get("energy_ratio", 1))
            reference_level = master_level / energy_ratio if energy_ratio > 0 else master_level
            
            spectrum_comparison["frequencies"].append(freq_center)
            spectrum_comparison["master_levels"].append(master_level)
            spectrum_comparison["reference_levels"].append(reference_level)
            spectrum_comparison["differences"].append(master_level - reference_level)
            spectrum_comparison["band_labels"].append(band_info.get("name", band_name))
            spectrum_comparison["colors"].append(band_info.get("color", "#3498db"))
        
        return {
            "spectrum_comparison": spectrum_comparison,
            "analysis_summary": {
                "total_bands": len(bands),
                "problematic_bands": len([b for b in bands.values() if b.get("needs_attention") == "True"]),
                "overall_balance": "desequilibre" if len([b for b in bands.values() if float(b.get("energy_ratio", 1)) > 1.5 or float(b.get("energy_ratio", 1)) < 0.5]) > 0 else "equilibre"
            }
        }
    
    def serve_dashboard(self):
        """Interface principale pour musiciens"""
        
        html = """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🎵 Diagnostic Audio pour Musiciens</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; }
        .container { max-width: 1000px; margin: 0 auto; padding: 20px; }
        
        .header { background: rgba(255,255,255,0.95); padding: 30px; border-radius: 15px; margin-bottom: 30px; text-align: center; }
        .header h1 { color: #2c3e50; font-size: 2.5em; margin-bottom: 10px; }
        .header p { color: #7f8c8d; font-size: 1.1em; }
        
        .project-selector { background: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
        .btn { background: #3498db; color: white; padding: 12px 24px; border: none; border-radius: 8px; cursor: pointer; font-size: 1em; margin: 5px; }
        .btn:hover { background: #2980b9; }
        .btn.analyze { background: #e74c3c; }
        .btn.analyze:hover { background: #c0392b; }
        
        .results { background: white; border-radius: 15px; padding: 25px; margin-top: 20px; display: none; }
        .severity-score { text-align: center; margin-bottom: 30px; }
        .score-circle { width: 120px; height: 120px; border-radius: 50%; margin: 0 auto 15px; display: flex; align-items: center; justify-content: center; font-size: 2em; font-weight: bold; color: white; }
        .score-excellent { background: #27ae60; }
        .score-good { background: #f39c12; }
        .score-poor { background: #e74c3c; }
        
        .problems-section { margin-top: 30px; }
        .problem-card { background: #f8f9fa; border-left: 5px solid #e74c3c; padding: 20px; margin: 15px 0; border-radius: 8px; }
        .problem-header { display: flex; justify-content: between; align-items: center; margin-bottom: 15px; }
        .problem-title { color: #2c3e50; font-size: 1.3em; font-weight: bold; }
        .severity-badge { padding: 4px 12px; border-radius: 20px; color: white; font-size: 0.9em; }
        .severity-high { background: #e74c3c; }
        .severity-medium { background: #f39c12; }
        .severity-low { background: #27ae60; }
        
        .problem-explanation { color: #2c3e50; margin: 15px 0; font-size: 1.1em; background: #fff; padding: 15px; border-radius: 8px; }
        
        .solutions { margin-top: 15px; }
        .solution { background: #e8f5e8; padding: 12px; margin: 8px 0; border-radius: 8px; border-left: 3px solid #27ae60; }
        
        .technical-note { background: #ecf0f1; padding: 10px; border-radius: 6px; font-size: 0.9em; color: #7f8c8d; margin-top: 10px; }
        
        .no-problems { text-align: center; color: #27ae60; font-size: 1.3em; padding: 40px; }
        .priority-section { background: #fff3cd; border: 1px solid #ffeaa7; border-radius: 8px; padding: 20px; margin-bottom: 20px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎵 Diagnostic Audio</h1>
            <p>Comprends pourquoi ton son pose problème et comment l'améliorer</p>
        </div>
        
        <div class="project-selector">
            <h3>Sélectionne ton projet :</h3>
            <button class="btn analyze" onclick="analyzeProject('stems_renoise')">🎛️ Analyser stems_renoise</button>
            <button class="btn" onclick="loadProjects()">🔍 Scanner d'autres projets</button>
        </div>
        
        <div class="results" id="results">
            <!-- Résultats chargés dynamiquement -->
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script>
        async function analyzeProject(projectName) {
            document.getElementById('results').style.display = 'none';
            
            try {
                const response = await fetch(`/analyze/${projectName}`);
                const analysis = await response.json();
                
                displayResults(analysis, projectName);
                
            } catch (error) {
                console.error('Erreur:', error);
                alert('Erreur lors de l\\'analyse du projet');
            }
        }
        
        function displayResults(analysis, projectName) {
            const resultsDiv = document.getElementById('results');
            
            // Score de gravité
            let scoreClass = 'score-excellent';
            let scoreText = 'Excellent !';
            if (analysis.severity_score > 30) {
                scoreClass = 'score-good';
                scoreText = 'Correct';
            }
            if (analysis.severity_score > 60) {
                scoreClass = 'score-poor';
                scoreText = 'À améliorer';
            }
            
            let html = `
                <h2>📊 Diagnostic : ${projectName}</h2>
                
                <div class="severity-score">
                    <div class="score-circle ${scoreClass}">
                        ${Math.round(100 - analysis.severity_score)}%
                    </div>
                    <h3>${scoreText}</h3>
                    <p>${analysis.total_problems} problème(s) détecté(s)</p>
                </div>
            `;
            
            if (analysis.problems.length === 0) {
                html += '<div class="no-problems">🎉 Aucun problème majeur détecté !<br>Ton mix semble bien équilibré.</div>';
            } else {
                // Ajouter l'analyseur spectral
                html += `
                    <div style="background: white; padding: 20px; border-radius: 10px; margin: 20px 0;">
                        <h3>📊 Analyseur Spectral - Master vs Référence</h3>
                        <canvas id="spectrumChart" width="400" height="200"></canvas>
                        <p style="color: #7f8c8d; margin-top: 10px; font-size: 0.9em;">
                            🔴 Rouge = Ton master | 🔵 Bleu = Référence | Les écarts montrent où corriger
                        </p>
                    </div>
                `;
                
                // Corrections prioritaires
                if (analysis.priority_fixes.length > 0) {
                    html += `
                        <div class="priority-section">
                            <h3>🚨 Corrections PRIORITAIRES</h3>
                            <p>Commence par régler ces problèmes majeurs :</p>
                            <ul>
                                ${analysis.priority_fixes.map(p => `<li><strong>${p.details.symptom}</strong> (${p.affected_frequency})</li>`).join('')}
                            </ul>
                        </div>
                    `;
                }
                
                html += '<div class="problems-section">';
                
                analysis.problems.forEach(problem => {
                    html += `
                        <div class="problem-card">
                            <div class="problem-header">
                                <div class="problem-title">${problem.details.symptom}</div>
                                <span class="severity-badge severity-${problem.severity}">${problem.severity.toUpperCase()}</span>
                            </div>
                            
                            <div style="color: #7f8c8d; margin-bottom: 10px;">
                                📊 Fréquences affectées: ${problem.affected_frequency}<br>
                                📈 Valeur actuelle: ${problem.current_value}
                            </div>
                            
                            <div class="problem-explanation">
                                <strong>💡 Explication :</strong><br>
                                ${problem.details.musician_explanation}
                            </div>
                            
                            <div class="solutions">
                                <strong>🔧 Solutions :</strong>
                                ${problem.details.solutions.map(solution => `<div class="solution">${solution}</div>`).join('')}
                            </div>
                            
                            <div class="technical-note">
                                <strong>ℹ️ Détail technique :</strong> ${problem.details.technical_details}
                            </div>
                        </div>
                    `;
                });
                
                html += '</div>';
            }
            
            resultsDiv.innerHTML = html;
            resultsDiv.style.display = 'block';
            
            // Charger et afficher l'analyseur spectral
            if (analysis.problems.length > 0) {
                loadSpectralAnalysis(projectName);
            }
        }
        
        async function loadSpectralAnalysis(projectName) {
            try {
                const response = await fetch(`/spectrum/${projectName}`);
                const spectrumData = await response.json();
                
                if (spectrumData.error) {
                    console.log('Pas de données spectrales disponibles');
                    return;
                }
                
                const ctx = document.getElementById('spectrumChart').getContext('2d');
                
                new Chart(ctx, {
                    type: 'bar',
                    data: {
                        labels: spectrumData.spectrum_comparison.band_labels,
                        datasets: [
                            {
                                label: 'Ton Master',
                                data: spectrumData.spectrum_comparison.master_levels,
                                backgroundColor: 'rgba(231, 76, 60, 0.8)',
                                borderColor: 'rgba(231, 76, 60, 1)',
                                borderWidth: 1
                            },
                            {
                                label: 'Référence',
                                data: spectrumData.spectrum_comparison.reference_levels,
                                backgroundColor: 'rgba(52, 152, 219, 0.8)',
                                borderColor: 'rgba(52, 152, 219, 1)',
                                borderWidth: 1
                            }
                        ]
                    },
                    options: {
                        responsive: true,
                        plugins: {
                            title: {
                                display: true,
                                text: 'Comparaison des niveaux par bande de fréquences'
                            },
                            legend: {
                                display: true
                            }
                        },
                        scales: {
                            y: {
                                beginAtZero: true,
                                title: {
                                    display: true,
                                    text: 'Niveau RMS'
                                }
                            },
                            x: {
                                title: {
                                    display: true,
                                    text: 'Bandes de fréquences'
                                }
                            }
                        }
                    }
                });
                
            } catch (error) {
                console.error('Erreur chargement analyse spectrale:', error);
            }
        }
        
        function loadProjects() {
            alert('Fonctionnalité à venir : scanner automatiquement tous les projets');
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
    print("🎵 Dashboard Pédagogique Audio")
    print("===============================")
    print("Interface simplifiée pour expliquer les problèmes audio aux musiciens")
    print("\\nDémarrage sur http://localhost:8890")
    print("Ctrl+C pour arrêter")
    
    try:
        server = HTTPServer(('localhost', 8890), MusicianDashboardHandler)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\\n👋 Arrêt du serveur")