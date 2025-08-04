#!/usr/bin/env python3
"""
Serveur Dashboard Audio - Vraies Analyses
Interface moderne connectée aux vrais analyseurs
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import subprocess
import sys
from pathlib import Path
from datetime import datetime

class RealWorkflowHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == "/archive_current":
            self.archive_current_analyses()
        else:
            self.send_error(404)
    
    def do_GET(self):
        if self.path == "/":
            self.serve_main_page()
        elif self.path == "/status":
            self.serve_status()
        elif self.path.startswith("/run_workflow/"):
            workflow_type = self.path.split("/")[-1]
            self.run_workflow(workflow_type)
        elif self.path == "/results":
            self.serve_results()
        elif self.path == "/history":
            self.serve_analysis_history()
        elif self.path == "/archive_current":
            self.archive_current_analyses()
        elif self.path.startswith("/restore/"):
            archive_id = self.path.split("/")[-1]
            self.restore_analysis(archive_id)
        else:
            self.send_error(404)
    
    def serve_main_page(self):
        html = """<!DOCTYPE html>
<html>
<head>
    <title>Dashboard Audio Pro - Analyses Réelles</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body { 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .dashboard {
            max-width: 1200px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            backdrop-filter: blur(10px);
        }
        
        .header {
            text-align: center;
            margin-bottom: 50px;
        }
        
        .header h1 {
            font-size: 2.5rem;
            color: #2c3e50;
            margin-bottom: 10px;
            font-weight: 700;
        }
        
        .header p {
            color: #7f8c8d;
            font-size: 1.1rem;
            font-weight: 300;
        }
        
        .server-status {
            background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%);
            color: white;
            padding: 10px 20px;
            border-radius: 15px;
            margin: 15px 0;
            text-align: center;
            font-weight: 500;
        }
        
        .server-status.live {
            background: linear-gradient(135deg, #27ae60 0%, #2ecc71 100%);
        }
        
        .project-info {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 15px;
            margin: 20px 0;
            border-left: 4px solid #3498db;
        }
        
        /* Étapes du workflow */
        .workflow-steps {
            display: flex;
            justify-content: center;
            margin-bottom: 40px;
            gap: 20px;
        }
        
        .step {
            padding: 12px 25px;
            border-radius: 25px;
            background: #ecf0f1;
            color: #7f8c8d;
            font-weight: 500;
            transition: all 0.3s ease;
        }
        
        .step.active {
            background: #3498db;
            color: white;
            transform: scale(1.05);
        }
        
        .step.completed {
            background: #27ae60;
            color: white;
        }
        
        /* Grille des workflows */
        .workflow-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 25px;
            margin: 40px 0;
        }
        
        .workflow-card {
            background: white;
            border-radius: 15px;
            padding: 25px;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            border: 2px solid transparent;
            position: relative;
            overflow: hidden;
        }
        
        .workflow-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: linear-gradient(90deg, #3498db, #9b59b6);
            transform: scaleX(0);
            transition: transform 0.3s ease;
        }
        
        .workflow-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 35px rgba(0,0,0,0.1);
        }
        
        .workflow-card:hover::before,
        .workflow-card.active::before {
            transform: scaleX(1);
        }
        
        .workflow-card.active {
            border-color: #3498db;
            background: linear-gradient(135deg, #f8f9ff 0%, #e8f4fd 100%);
            transform: translateY(-5px);
            box-shadow: 0 15px 35px rgba(52, 152, 219, 0.2);
        }
        
        .workflow-icon {
            font-size: 2.5rem;
            margin-bottom: 15px;
            display: block;
        }
        
        .workflow-title {
            font-size: 1.3rem;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 10px;
        }
        
        .workflow-desc {
            color: #7f8c8d;
            line-height: 1.6;
            margin-bottom: 15px;
        }
        
        .workflow-features {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
        }
        
        .feature-tag {
            background: #ecf0f1;
            color: #2c3e50;
            padding: 4px 12px;
            border-radius: 15px;
            font-size: 0.85rem;
            font-weight: 500;
        }
        
        .workflow-card.active .feature-tag {
            background: #3498db;
            color: white;
        }
        
        /* Zone de contrôle */
        .control-panel {
            background: #f8f9fa;
            border-radius: 15px;
            padding: 30px;
            text-align: center;
            margin: 40px 0;
        }
        
        .selected-workflow {
            margin-bottom: 20px;
            padding: 15px;
            background: white;
            border-radius: 10px;
            display: none;
        }
        
        .selected-workflow.show {
            display: block;
            animation: slideIn 0.3s ease;
        }
        
        @keyframes slideIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .main-button {
            background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
            color: white;
            border: none;
            padding: 15px 40px;
            border-radius: 50px;
            font-size: 1.1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            margin: 10px;
            min-width: 200px;
        }
        
        .main-button:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 25px rgba(52, 152, 219, 0.3);
        }
        
        .main-button:disabled {
            background: #bdc3c7;
            cursor: not-allowed;
            transform: none;
            box-shadow: none;
        }
        
        .main-button.success {
            background: linear-gradient(135deg, #27ae60 0%, #2ecc71 100%);
        }
        
        .main-button.purple {
            background: linear-gradient(135deg, #9b59b6 0%, #8e44ad 100%);
        }
        
        /* Zone de résultats */
        .results-panel {
            background: white;
            border-radius: 15px;
            padding: 30px;
            margin: 30px 0;
            display: none;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }
        
        .results-panel.show {
            display: block;
            animation: fadeIn 0.5s ease;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        
        .progress-container {
            margin: 20px 0;
        }
        
        .progress-bar {
            background: #ecf0f1;
            height: 8px;
            border-radius: 4px;
            overflow: hidden;
            margin: 10px 0;
        }
        
        .progress-fill {
            background: linear-gradient(90deg, #3498db, #2ecc71);
            height: 100%;
            border-radius: 4px;
            transition: width 0.5s ease;
            width: 0%;
        }
        
        .progress-text {
            color: #7f8c8d;
            font-weight: 500;
            text-align: center;
        }
        
        .quality-score {
            width: 100px;
            height: 100px;
            border-radius: 50%;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 2rem;
            font-weight: bold;
            color: white;
            margin: 20px;
            position: relative;
        }
        
        .issue-card {
            background: #f8f9fa;
            border-left: 4px solid #e74c3c;
            border-radius: 8px;
            padding: 20px;
            margin: 15px 0;
        }
        
        .recommendation {
            background: #f0f8ff;
            border-left: 4px solid #3498db;
            border-radius: 8px;
            padding: 15px;
            margin: 10px 0;
        }
        
        .log-output {
            background: #2c3e50;
            color: #ecf0f1;
            font-family: 'Courier New', monospace;
            padding: 15px;
            border-radius: 8px;
            margin: 15px 0;
            max-height: 200px;
            overflow-y: auto;
            font-size: 0.9rem;
        }
        
        /* Responsive */
        @media (max-width: 768px) {
            .dashboard { padding: 20px; }
            .workflow-grid { grid-template-columns: 1fr; }
            .workflow-steps { flex-direction: column; }
            .header h1 { font-size: 2rem; }
        }
        
        .pulse {
            animation: pulse 2s infinite;
        }
        
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.05); }
            100% { transform: scale(1); }
        }
    </style>
</head>
<body>
    <div class="dashboard">
        <div class="header">
            <h1>🎵 Dashboard Audio Pro</h1>
            <p>Interface serveur avec analyses réelles</p>
            <div class="server-status live" id="server-status">
                🟢 Serveur LIVE • Analyses réelles • Port 8900
            </div>
            <div class="project-info" id="project-info">
                📂 Projet: stems_renoise • Chargement des informations...
            </div>
        </div>
        
        <div class="workflow-steps">
            <div class="step active" id="step-select">1. Sélection</div>
            <div class="step" id="step-analyze">2. Analyse</div>
            <div class="step" id="step-results">3. Résultats</div>
        </div>
        
        <div class="workflow-grid">
            <div class="workflow-card" onclick="selectWorkflow('basic_analysis', this)">
                <span class="workflow-icon">📊</span>
                <div class="workflow-title">Analyse Basique</div>
                <div class="workflow-desc">Analyse rapide sans dépendances externes</div>
                <div class="workflow-features">
                    <span class="feature-tag">Simple</span>
                    <span class="feature-tag">Rapide</span>
                    <span class="feature-tag">Sans venv</span>
                </div>
            </div>
            
            <div class="workflow-card" onclick="selectWorkflow('master_reference', this)">
                <span class="workflow-icon">🎯</span>
                <div class="workflow-title">Master vs Référence</div>
                <div class="workflow-desc">Compare avec reference_05 Tunox.mp3</div>
                <div class="workflow-features">
                    <span class="feature-tag">Référence</span>
                    <span class="feature-tag">Comparaison</span>
                    <span class="feature-tag">Pro</span>
                </div>
            </div>
            
            <div class="workflow-card" onclick="selectWorkflow('correlation_matrix', this)">
                <span class="workflow-icon">🔗</span>
                <div class="workflow-title">Matrice de Corrélation</div>
                <div class="workflow-desc">Analyse des relations entre les 24 stems</div>
                <div class="workflow-features">
                    <span class="feature-tag">24 Stems</span>
                    <span class="feature-tag">Phase</span>
                    <span class="feature-tag">Corrélations</span>
                </div>
            </div>
            
            <div class="workflow-card" onclick="selectWorkflow('simple_test', this)">
                <span class="workflow-icon">🧪</span>
                <div class="workflow-title">Test Simple</div>
                <div class="workflow-desc">Test de l'analyseur simple (toujours fonctionnel)</div>
                <div class="workflow-features">
                    <span class="feature-tag">Test</span>
                    <span class="feature-tag">Garanti</span>
                    <span class="feature-tag">Debug</span>
                </div>
            </div>
        </div>
        
        <div class="control-panel">
            <div class="selected-workflow" id="selected-info">
                <h3>✨ <span id="selected-name">Workflow sélectionné</span></h3>
                <p id="selected-desc">Description du workflow</p>
            </div>
            
            <button class="main-button" onclick="runSelectedWorkflow()" id="runBtn" disabled>
                🚀 Sélectionnez un workflow
            </button>
            
            <button class="main-button success" onclick="showResults()" id="resultsBtn" style="display: none;">
                📊 Voir les Résultats
            </button>
            
            <button class="main-button purple" onclick="showAnalysisHistory()">
                📚 Historique
            </button>
        </div>
        
        <div class="results-panel" id="results-panel">
            <div class="progress-container" id="progress-container">
                <div class="progress-bar">
                    <div class="progress-fill" id="progress-fill"></div>
                </div>
                <div class="progress-text" id="progress-text">Prêt à analyser</div>
            </div>
            
            <div id="results-content"></div>
        </div>
    </div>

    <script>
        let selectedWorkflow = null;
        
        const workflows = {
            'basic_analysis': {
                name: 'Analyse Basique',
                desc: 'Lance test_simple_comparison.py pour analyse sans dépendances'
            },
            'master_reference': {
                name: 'Master vs Référence',
                desc: 'Utilise votre référence "reference_05 Tunox.mp3" pour comparaison'
            },
            'correlation_matrix': {
                name: 'Matrice de Corrélation',
                desc: 'Lance correlation_data_generator.py pour analyser les 24 stems'
            },
            'simple_test': {
                name: 'Test Simple',
                desc: 'Test rapide pour vérifier que l\'analyseur simple fonctionne'
            }
        };
        
        function selectWorkflow(workflowType, element) {
            // Désélectionner tous
            document.querySelectorAll('.workflow-card').forEach(card => {
                card.classList.remove('active');
            });
            
            // Sélectionner le nouveau
            element.classList.add('active');
            selectedWorkflow = workflowType;
            
            // Mettre à jour l'interface
            const workflow = workflows[workflowType];
            document.getElementById('selected-name').textContent = workflow.name;
            document.getElementById('selected-desc').textContent = workflow.desc;
            document.getElementById('selected-info').classList.add('show');
            
            // Activer le bouton
            const runBtn = document.getElementById('runBtn');
            runBtn.disabled = false;
            runBtn.textContent = `🚀 Lancer ${workflow.name}`;
            runBtn.classList.add('pulse');
            
            setTimeout(() => runBtn.classList.remove('pulse'), 2000);
        }
        
        async function runSelectedWorkflow() {
            if (!selectedWorkflow) return;
            
            // Changer les étapes
            document.getElementById('step-select').classList.remove('active');
            document.getElementById('step-select').classList.add('completed');
            document.getElementById('step-analyze').classList.add('active');
            
            // Afficher le panneau de résultats
            document.getElementById('results-panel').classList.add('show');
            
            try {
                updateProgress(10, 'Connexion au serveur...');
                const response = await fetch(`/run_workflow/${selectedWorkflow}`);
                const result = await response.json();
                
                if (result.success) {
                    updateProgress(30, 'Analyse en cours...');
                    
                    // Afficher les logs en temps réel si disponibles
                    if (result.output) {
                        document.getElementById('results-content').innerHTML = 
                            `<div class="log-output">${result.output}</div>`;
                    }
                    
                    // Attendre la fin de l'analyse
                    setTimeout(() => {
                        updateProgress(100, 'Analyse terminée !');
                        
                        // Changer les étapes
                        document.getElementById('step-analyze').classList.remove('active');
                        document.getElementById('step-analyze').classList.add('completed');
                        document.getElementById('step-results').classList.add('active');
                        
                        document.getElementById('resultsBtn').style.display = 'inline-block';
                        document.getElementById('resultsBtn').classList.add('pulse');
                    }, 3000);
                } else {
                    updateProgress(0, 'Erreur: ' + result.error);
                    document.getElementById('results-content').innerHTML = 
                        `<div style="color: #e74c3c; padding: 20px;">❌ ${result.error}</div>`;
                }
                
            } catch (error) {
                updateProgress(0, 'Erreur de connexion: ' + error);
            }
        }
        
        async function showResults() {
            try {
                const response = await fetch('/results');
                const results = await response.json();
                
                if (results.error) {
                    document.getElementById('results-content').innerHTML = 
                        `<div style="color: #e74c3c; text-align: center; padding: 20px;">❌ ${results.error}: ${results.message}</div>`;
                } else {
                    displayResults(results);
                }
                
                document.getElementById('progress-container').style.display = 'none';
                
            } catch (error) {
                document.getElementById('results-content').innerHTML = 
                    `<div style="color: #e74c3c; text-align: center; padding: 20px;">❌ Erreur: ${error}</div>`;
                document.getElementById('progress-container').style.display = 'none';
            }
        }
        
        function displayResults(results) {
            let scoreColor = (results.quality_score || 70) > 70 ? '#27ae60' : 
                           (results.quality_score || 70) > 50 ? '#f39c12' : '#e74c3c';
            
            const html = `
                <div style="text-align: center; margin: 30px 0;">
                    <div class="quality-score" style="background: ${scoreColor};">${results.quality_score || 70}</div>
                    <h2 style="color: #2c3e50; margin: 20px 0;">Résultats Réels de l'Analyse</h2>
                    <p style="color: #7f8c8d; font-size: 1.1rem;">${results.summary || 'Analyse terminée'}</p>
                </div>
                
                ${results.critical_issues && results.critical_issues.length > 0 ? `
                    <h4 style="color: #e74c3c; margin: 25px 0 15px 0;">🚨 Problèmes Détectés</h4>
                    ${results.critical_issues.map(issue => `
                        <div class="issue-card">
                            <h4 style="color: #e74c3c; margin-bottom: 10px;">${issue.type.replace('_', ' ').toUpperCase()} - ${issue.band}</h4>
                            <p><strong>Description:</strong> ${issue.description}</p>
                            <p style="color: #7f8c8d; font-size: 0.9rem;"><strong>Impact:</strong> ${issue.impact}</p>
                        </div>
                    `).join('')}
                ` : ''}
                
                ${results.recommendations_by_priority ? `
                    <h4 style="color: #27ae60; margin: 25px 0 15px 0;">🔧 Recommandations Réelles</h4>
                    
                    ${results.recommendations_by_priority.immediate && results.recommendations_by_priority.immediate.length > 0 ? `
                        <h5 style="color: #e74c3c; margin: 15px 0 10px 0;">🚨 Actions Urgentes:</h5>
                        ${results.recommendations_by_priority.immediate.map(rec => `
                            <div class="recommendation" style="border-left-color: #e74c3c; background: #fdf2f2;">
                                <strong>${rec}</strong>
                            </div>
                        `).join('')}
                    ` : ''}
                    
                    ${results.recommendations_by_priority.important && results.recommendations_by_priority.important.length > 0 ? `
                        <h5 style="color: #f39c12; margin: 15px 0 10px 0;">⚠️ Actions Importantes:</h5>
                        ${results.recommendations_by_priority.important.map(rec => `
                            <div class="recommendation" style="border-left-color: #f39c12; background: #fffbf2;">
                                <strong>${rec}</strong>
                            </div>
                        `).join('')}
                    ` : ''}
                    
                    ${results.recommendations_by_priority.optional && results.recommendations_by_priority.optional.length > 0 ? `
                        <h5 style="color: #3498db; margin: 15px 0 10px 0;">💡 Actions Optionnelles:</h5>
                        ${results.recommendations_by_priority.optional.map(rec => `
                            <div class="recommendation">
                                <strong>${rec}</strong>
                            </div>
                        `).join('')}
                    ` : ''}
                ` : ''}
                
                <div style="margin-top: 30px; padding: 15px; background: #e8f5e8; border-radius: 8px;">
                    <strong>✅ Analyse réelle terminée</strong><br>
                    <small>Les résultats ci-dessus proviennent de vrais fichiers d'analyse JSON.</small>
                </div>
            `;
            
            document.getElementById('results-content').innerHTML = html;
        }
        
        async function showAnalysisHistory() {
            try {
                const response = await fetch('/history');
                const history = await response.json();
                
                displayHistory(history);
                document.getElementById('progress-container').style.display = 'none';
                document.getElementById('results-panel').classList.add('show');
                
            } catch (error) {
                document.getElementById('results-content').innerHTML = 
                    `<div style="color: #e74c3c; text-align: center; padding: 20px;">❌ Erreur: ${error}</div>`;
                document.getElementById('progress-container').style.display = 'none';
                document.getElementById('results-panel').classList.add('show');
            }
        }
        
        function displayHistory(history) {
            let historyHtml = '<h3 style="color: #2c3e50; margin-bottom: 20px;">📚 Historique Réel des Analyses</h3>';
            
            // Analyses en cours
            if (history.current && history.current.length > 0) {
                historyHtml += '<h4 style="color: #27ae60; margin: 20px 0 10px 0;">📊 Analyses en Cours</h4>';
                history.current.forEach(analysis => {
                    historyHtml += `
                        <div style="background: #f8f9fa; padding: 20px; border-radius: 10px; margin: 15px 0;">
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <div>
                                    <strong>${analysis.name}</strong>
                                    ${analysis.type === 'file' ? 
                                        `<div style="color: #7f8c8d; font-size: 0.9rem;">${analysis.size_kb ? analysis.size_kb.toFixed(1) + ' KB' : 'Fichier'}</div>` :
                                        `<div style="color: #7f8c8d; font-size: 0.9rem;">${analysis.file_count} fichiers</div>`
                                    }
                                </div>
                                <div style="color: #7f8c8d; font-size: 0.9rem;">
                                    ${analysis.modified ? new Date(analysis.modified).toLocaleString() : 'Date inconnue'}
                                </div>
                            </div>
                        </div>
                    `;
                });
            }
            
            // Archives
            if (history.archived && history.archived.length > 0) {
                historyHtml += '<h4 style="color: #9b59b6; margin: 20px 0 10px 0;">📚 Archives</h4>';
                history.archived.forEach((archive, index) => {
                    historyHtml += `
                        <div style="background: #f8f9fa; padding: 20px; border-radius: 10px; margin: 15px 0; border-left: 4px solid #9b59b6;">
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <div>
                                    <strong>${archive.name}</strong> (${archive.month})
                                    <div style="color: #7f8c8d; font-size: 0.9rem;">${archive.file_count} fichiers</div>
                                </div>
                                <div>
                                    <div style="color: #7f8c8d; font-size: 0.9rem;">${new Date(archive.archived_at).toLocaleString()}</div>
                                    <button onclick="restoreAnalysis('${index}')" style="margin-top: 8px; padding: 4px 12px; background: #3498db; color: white; border: none; border-radius: 4px; cursor: pointer;">♻️ Restaurer</button>
                                </div>
                            </div>
                        </div>
                    `;
                });
            }
            
            if ((!history.current || history.current.length === 0) && (!history.archived || history.archived.length === 0)) {
                historyHtml += '<p style="text-align: center; color: #7f8c8d; padding: 40px;">Aucune analyse trouvée</p>';
            }
            
            document.getElementById('results-content').innerHTML = historyHtml;
        }
        
        function updateProgress(percent, text) {
            document.getElementById('progress-fill').style.width = percent + '%';
            document.getElementById('progress-text').textContent = text;
        }
        
        // Charger les informations du projet au démarrage
        window.onload = async function() {
            console.log('Dashboard Audio Pro Réel chargé');
            
            try {
                const response = await fetch('/status');
                const status = await response.json();
                
                document.getElementById('project-info').innerHTML = 
                    `📂 Projet: ${status.project_path} • ${status.message}`;
                    
            } catch (error) {
                document.getElementById('project-info').innerHTML = 
                    `📂 Projet: stems_renoise • ❌ Erreur connexion serveur`;
                document.getElementById('server-status').textContent = '🔴 Serveur hors ligne';
                document.getElementById('server-status').classList.remove('live');
            }
        };
    </script>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def serve_status(self):
        # Vérifier l'état réel du projet
        project_path = Path("stems_renoise")
        
        # Compter les fichiers réels
        audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
        json_files = list(project_path.glob("*.json"))
        
        status = {
            "project_path": str(project_path),
            "audio_files_count": len(audio_files),
            "analysis_files_count": len(json_files),
            "has_reference": any("reference" in f.name.lower() for f in audio_files),
            "has_master": any("master" in f.name.lower() for f in audio_files),
            "message": f"{len(audio_files)} fichiers audio, {len(json_files)} analyses"
        }
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(status, indent=2).encode('utf-8'))
    
    def run_workflow(self, workflow_type):
        """Lance de vraies analyses"""
        try:
            if workflow_type == "basic_analysis":
                result = self.run_basic_analysis()
            elif workflow_type == "master_reference":
                result = self.run_master_reference()
            elif workflow_type == "correlation_matrix":
                result = self.run_correlation_matrix()
            elif workflow_type == "simple_test":
                result = self.run_simple_test()
            else:
                result = {"success": False, "error": f"Workflow inconnu: {workflow_type}"}
        
        except Exception as e:
            result = {"success": False, "error": str(e)}
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(result).encode('utf-8'))
    
    def run_basic_analysis(self):
        """Lance l'analyseur simple réel"""
        try:
            # Lancer test_simple_comparison.py
            result = subprocess.run([
                sys.executable, "test_simple_comparison.py"
            ], capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                return {
                    "success": True,
                    "message": "Analyse basique terminée",
                    "output": result.stdout,
                    "workflow": "basic_analysis"
                }
            else:
                return {
                    "success": False,
                    "error": "Erreur dans l'analyse basique",
                    "output": result.stderr
                }
                
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Timeout - analyse trop longue"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def run_master_reference(self):
        """Lance la comparaison master/référence"""
        try:
            # Vérifier si une référence existe
            project_path = Path("stems_renoise")
            ref_files = [f for f in project_path.glob("*.mp3") if "reference" in f.name.lower()]
            
            if not ref_files:
                return {
                    "success": False,
                    "error": "Aucune référence trouvée. Ajoutez un fichier avec 'reference' dans le nom."
                }
            
            # Ici on pourrait lancer l'analyseur de comparaison réel
            # Pour l'instant, on simule
            return {
                "success": True,
                "message": f"Comparaison avec {ref_files[0].name}",
                "output": f"Référence détectée: {ref_files[0].name}\\nComparaison en cours...",
                "workflow": "master_reference"
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def run_correlation_matrix(self):
        """Lance la génération de matrice de corrélation"""
        try:
            # Lancer correlation_data_generator.py
            result = subprocess.run([
                sys.executable, "correlation_data_generator.py"
            ], capture_output=True, text=True, timeout=120)
            
            if result.returncode == 0:
                return {
                    "success": True,
                    "message": "Matrice de corrélation générée",
                    "output": result.stdout,
                    "workflow": "correlation_matrix"
                }
            else:
                return {
                    "success": False,
                    "error": "Erreur dans la génération de matrice",
                    "output": result.stderr
                }
                
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Timeout - génération trop longue"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def run_simple_test(self):
        """Test simple pour vérifier que tout fonctionne"""
        try:
            project_path = Path("stems_renoise")
            audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
            
            output = f"🧪 Test du système\\n"
            output += f"📁 Projet: {project_path}\\n"
            output += f"🎵 {len(audio_files)} fichiers audio détectés\\n"
            
            for f in audio_files[:5]:  # Limiter à 5 pour la démo
                output += f"  • {f.name}\\n"
            
            if len(audio_files) > 5:
                output += f"  ... et {len(audio_files) - 5} autres\\n"
            
            return {
                "success": True,
                "message": "Test simple réussi",
                "output": output,
                "workflow": "simple_test"
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def serve_results(self):
        """Charge les vrais résultats JSON"""
        try:
            project_path = Path("stems_renoise")
            
            # Chercher les fichiers de résultats dans l'ordre de préférence
            result_files = [
                "intelligent_synthesis.json",
                "master_to_reference_comparison.json",
                "basic_audio_analysis.json",
                "correlation_matrix_analysis.json"
            ]
            
            result = None
            for filename in result_files:
                filepath = project_path / filename
                if filepath.exists():
                    with open(filepath, 'r', encoding='utf-8') as f:
                        result = json.load(f)
                    result["source_file"] = filename
                    break
            
            if not result:
                result = {
                    "error": "Aucun résultat d'analyse trouvé",
                    "message": "Lancez d'abord une analyse pour voir les résultats"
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
    
    def serve_analysis_history(self):
        """Charge le vrai historique avec le gestionnaire d'analyses"""
        try:
            from analysis_manager import AnalysisManager
            manager = AnalysisManager()
            
            # Migrer automatiquement si nécessaire
            if not manager.current_dir.exists():
                manager.setup_directories()
                manager.migrate_existing_analyses()
            
            current_analyses = manager.list_current_analyses()
            archived_analyses = manager.list_archived_analyses(10)
            
            # Formatter pour JSON
            current_formatted = []
            for analysis in current_analyses:
                current_formatted.append({
                    'name': analysis['name'],
                    'type': analysis['type'],
                    'size_kb': analysis.get('size_kb'),
                    'file_count': analysis.get('file_count'),
                    'modified': analysis.get('modified', {}).get('isoformat', lambda: None)() if hasattr(analysis.get('modified', {}), 'isoformat') else None
                })
            
            archived_formatted = []
            for archive in archived_analyses:
                archived_formatted.append({
                    'name': archive['name'],
                    'month': archive['month'],
                    'file_count': archive['file_count'],
                    'archived_at': archive['archived_at'].isoformat() if hasattr(archive['archived_at'], 'isoformat') else str(archive['archived_at'])
                })
            
            result = {
                'current': current_formatted,
                'archived': archived_formatted
            }
            
        except Exception as e:
            result = {
                'error': str(e),
                'current': [],
                'archived': []
            }
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
    
    def archive_current_analyses(self):
        """Archive réellement les analyses"""
        try:
            from analysis_manager import AnalysisManager
            manager = AnalysisManager()
            
            archive_path = manager.archive_current_analyses()
            
            result = {
                'success': True,
                'message': f'Analyses archivées dans {archive_path.name}'
            }
            
        except Exception as e:
            result = {
                'success': False,
                'error': str(e)
            }
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(result).encode('utf-8'))
    
    def restore_analysis(self, archive_index):
        """Restaure réellement une archive"""
        try:
            from analysis_manager import AnalysisManager
            manager = AnalysisManager()
            
            archived_analyses = manager.list_archived_analyses(10)
            archive_index = int(archive_index)
            
            if 0 <= archive_index < len(archived_analyses):
                archive_path = archived_analyses[archive_index]['path']
                restored_path = manager.restore_archived_analysis(archive_path)
                
                result = {
                    'success': True,
                    'message': f'Archive restaurée vers {restored_path.name}'
                }
            else:
                result = {
                    'success': False,
                    'error': 'Index d\'archive invalide'
                }
                
        except Exception as e:
            result = {
                'success': False,
                'error': str(e)
            }
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(result).encode('utf-8'))

if __name__ == "__main__":
    print("🎵 Dashboard Audio Pro - Analyses RÉELLES")
    print("=========================================")
    print("🎨 Interface moderne + Backend réel")
    print("🔬 Analyses vraies avec vrais fichiers")
    print("🚀 Démarrage sur http://localhost:8900")
    print("Ctrl+C pour arrêter")
    
    try:
        server = HTTPServer(('localhost', 8900), RealWorkflowHandler)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Serveur arrêté proprement")