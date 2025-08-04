#!/usr/bin/env python3
"""
Dashboard avec Menu Workflows Multiples
Support des différents types d'analyses
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from pathlib import Path

class WorkflowMenuHandler(BaseHTTPRequestHandler):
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
    <title>Dashboard Workflows Audio</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
        .container { max-width: 1000px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; }
        .header { text-align: center; margin-bottom: 40px; }
        .workflow-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 30px 0; }
        .workflow-card { 
            background: #f8f9fa; 
            border: 2px solid #e9ecef; 
            border-radius: 10px; 
            padding: 25px; 
            cursor: pointer; 
            transition: all 0.3s ease;
        }
        .workflow-card:hover { 
            border-color: #3498db; 
            box-shadow: 0 4px 12px rgba(52, 152, 219, 0.2); 
            transform: translateY(-2px);
        }
        .workflow-card.active { border-color: #27ae60; background: #d4edda; }
        .workflow-title { font-size: 20px; font-weight: bold; margin-bottom: 10px; color: #2c3e50; }
        .workflow-desc { color: #6c757d; margin-bottom: 15px; line-height: 1.5; }
        .workflow-steps { font-size: 14px; color: #495057; }
        .btn { background: #3498db; color: white; padding: 12px 25px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; margin: 10px 5px; }
        .btn:hover { background: #2980b9; }
        .btn.success { background: #27ae60; }
        .btn.warning { background: #f39c12; }
        .status { margin: 30px 0; padding: 20px; background: #f8f9fa; border-radius: 5px; display: none; }
        .progress { background: #e0e0e0; height: 20px; border-radius: 10px; margin: 10px 0; }
        .progress-fill { background: #27ae60; height: 100%; border-radius: 10px; transition: width 0.5s; }
        .results { margin: 30px 0; padding: 20px; border: 2px solid #3498db; border-radius: 10px; display: none; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎵 Dashboard Workflows Audio</h1>
            <p>Choisissez le type d'analyse selon vos besoins</p>
        </div>
        
        <div class="workflow-grid">
            <div class="workflow-card" onclick="selectWorkflow('basic_analysis', this)">
                <div class="workflow-title">📊 Analyse Basique</div>
                <div class="workflow-desc">Analyse rapide des niveaux, dynamique et métadonnées</div>
                <div class="workflow-steps">• Niveaux RMS/Peak • Détection de clipping • Analyse durée</div>
            </div>
            
            <div class="workflow-card" onclick="selectWorkflow('master_reference', this)">
                <div class="workflow-title">🎯 Master vs Référence</div>
                <div class="workflow-desc">Compare votre master avec une référence professionnelle</div>
                <div class="workflow-steps">• Analyse fréquentielle • Équilibre spectral • Recommandations ciblées</div>
            </div>
            
            <div class="workflow-card" onclick="selectWorkflow('complete_analysis', this)">
                <div class="workflow-title">🔬 Analyse Complète</div>
                <div class="workflow-desc">Workflow complet avec synthèse intelligente</div>
                <div class="workflow-steps">• Basique + Comparaison + Synthèse • Score qualité • Plan d'action</div>
            </div>
            
            <div class="workflow-card" onclick="selectWorkflow('correlation_matrix', this)">
                <div class="workflow-title">🔗 Matrice de Corrélation</div>
                <div class="workflow-desc">Analyse des relations entre stems et détection de phase</div>
                <div class="workflow-steps">• Corrélations inter-stems • Problèmes de phase • Redondances</div>
            </div>
            
            <div class="workflow-card" onclick="selectWorkflow('genre_aware', this)">
                <div class="workflow-title">🎼 Analyse Genre-Aware</div>
                <div class="workflow-desc">Analyse adaptée au style musical détecté</div>
                <div class="workflow-steps">• Détection automatique du genre • Seuils adaptatifs • Contexte musical</div>
            </div>
            
            <div class="workflow-card" onclick="selectWorkflow('stems_optimization', this)">
                <div class="workflow-title">🎛️ Optimisation Stems</div>
                <div class="workflow-desc">Analyse détaillée de chaque stem pour optimisation</div>
                <div class="workflow-steps">• Analyse individuelle • Recommandations EQ • Balance mix</div>
            </div>
        </div>
        
        <div style="text-align: center; margin: 30px 0;">
            <button class="btn" onclick="runSelectedWorkflow()" id="runBtn" disabled>🚀 Lancer l'Analyse</button>
            <button class="btn success" onclick="showResults()" style="display: none;" id="resultsBtn">📊 Voir les Résultats</button>
            <button class="btn" onclick="showAnalysisHistory()" style="background: #9b59b6;">📚 Historique des Analyses</button>
        </div>
        
        <div id="status" class="status">
            <h3>Status de l'Analyse</h3>
            <div class="progress">
                <div class="progress-fill" id="progress-bar" style="width: 0%;"></div>
            </div>
            <div id="progress-text">0% complété</div>
            <div id="details"></div>
        </div>
        
        <div id="results" class="results">
            <h2>📊 Résultats de l'Analyse</h2>
            <div id="results-content"></div>
        </div>
    </div>

    <script>
        let selectedWorkflow = null;
        
        function selectWorkflow(workflowType, element) {
            // Désélectionner tous
            document.querySelectorAll('.workflow-card').forEach(card => {
                card.classList.remove('active');
            });
            
            // Sélectionner le nouveau - utiliser l'élément cliqué
            if (element) {
                element.classList.add('active');
            } else {
                // Fallback : chercher par onclick
                document.querySelectorAll('.workflow-card').forEach(card => {
                    if (card.getAttribute('onclick').includes(workflowType)) {
                        card.classList.add('active');
                    }
                });
            }
            
            selectedWorkflow = workflowType;
            
            // Activer le bouton
            document.getElementById('runBtn').disabled = false;
            document.getElementById('runBtn').textContent = '🚀 Lancer ' + getWorkflowName(workflowType);
        }
        
        function getWorkflowName(workflowType) {
            const names = {
                'basic_analysis': 'Analyse Basique',
                'master_reference': 'Master vs Référence', 
                'complete_analysis': 'Analyse Complète',
                'correlation_matrix': 'Matrice de Corrélation',
                'genre_aware': 'Analyse Genre-Aware',
                'stems_optimization': 'Optimisation Stems'
            };
            return names[workflowType] || workflowType;
        }
        
        async function runSelectedWorkflow() {
            if (!selectedWorkflow) {
                alert('Veuillez sélectionner un workflow');
                return;
            }
            
            document.getElementById('status').style.display = 'block';
            document.getElementById('results').style.display = 'none';
            document.getElementById('resultsBtn').style.display = 'none';
            
            try {
                const response = await fetch(`/run_workflow/${selectedWorkflow}`);
                const result = await response.json();
                
                if (result.success) {
                    updateProgress(100, 'Analyse terminée avec succès !');
                    document.getElementById('resultsBtn').style.display = 'inline-block';
                } else {
                    updateProgress(0, `Erreur: ${result.error}`);
                }
            } catch (error) {
                updateProgress(0, `Erreur réseau: ${error}`);
            }
        }
        
        function updateProgress(percent, message) {
            document.getElementById('progress-bar').style.width = percent + '%';
            document.getElementById('progress-text').textContent = percent + '% - ' + message;
        }
        
        async function showResults() {
            try {
                const response = await fetch('/results');
                const results = await response.json();
                
                if (results.error) {
                    document.getElementById('results-content').innerHTML = 
                        `<div style="color: #e74c3c;">❌ ${results.error}: ${results.message}</div>`;
                } else {
                    displayResults(results);
                }
                
                document.getElementById('results').style.display = 'block';
                
            } catch (error) {
                document.getElementById('results-content').innerHTML = 
                    `<div style="color: #e74c3c;">❌ Erreur lors du chargement: ${error}</div>`;
                document.getElementById('results').style.display = 'block';
            }
        }
        
        function displayResults(results) {
            let html = '<div style="text-align: center; margin: 20px 0;">';
            
            // Score de qualité
            let scoreColor = results.quality_score > 70 ? '#27ae60' : 
                           results.quality_score > 50 ? '#f39c12' : '#e74c3c';
            
            html += `<div style="width: 80px; height: 80px; border-radius: 50%; background: ${scoreColor}; color: white; display: inline-flex; align-items: center; justify-content: center; font-size: 24px; font-weight: bold;">${results.quality_score}</div>`;
            html += `<div style="margin-top: 10px; font-size: 18px;"><strong>${results.summary}</strong></div>`;
            html += '</div>';
            
            // Problèmes critiques
            if (results.critical_issues && results.critical_issues.length > 0) {
                html += '<h3 style="color: #e74c3c;">🚨 Problèmes Détectés</h3>';
                results.critical_issues.forEach(issue => {
                    let issueColor = issue.severity === 'critical' ? '#e74c3c' : 
                                   issue.severity === 'high' ? '#f39c12' : '#3498db';
                    html += `<div style="margin: 10px 0; padding: 15px; border-left: 4px solid ${issueColor}; background: #f8f9fa;">`;
                    html += `<strong>${issue.type.replace('_', ' ').toUpperCase()} - ${issue.band}</strong><br>`;
                    html += `📝 ${issue.description}<br>`;
                    html += `💥 Impact: ${issue.impact}`;
                    html += '</div>';
                });
            }
            
            // Recommandations
            if (results.recommendations_by_priority) {
                html += '<h3 style="color: #27ae60;">🔧 Plan d\\'Action</h3>';
                
                if (results.recommendations_by_priority.immediate && results.recommendations_by_priority.immediate.length > 0) {
                    html += '<h4 style="color: #e74c3c;">🚨 Actions URGENTES :</h4>';
                    results.recommendations_by_priority.immediate.forEach(rec => {
                        html += `<div style="margin: 8px 0; padding: 12px; background: #fdf2f2; border-left: 4px solid #e74c3c;">${rec}</div>`;
                    });
                }
                
                if (results.recommendations_by_priority.important && results.recommendations_by_priority.important.length > 0) {
                    html += '<h4 style="color: #f39c12;">⚠️ Actions IMPORTANTES :</h4>';
                    results.recommendations_by_priority.important.forEach(rec => {
                        html += `<div style="margin: 8px 0; padding: 12px; background: #fffbf2; border-left: 4px solid #f39c12;">${rec}</div>`;
                    });
                }
                
                if (results.recommendations_by_priority.optional && results.recommendations_by_priority.optional.length > 0) {
                    html += '<h4 style="color: #3498db;">💡 Actions OPTIONNELLES :</h4>';
                    results.recommendations_by_priority.optional.forEach(rec => {
                        html += `<div style="margin: 8px 0; padding: 12px; background: #f2f8ff; border-left: 4px solid #3498db;">${rec}</div>`;
                    });
                }
            }
            
            document.getElementById('results-content').innerHTML = html;
        }
        
        async function showAnalysisHistory() {
            try {
                const response = await fetch('/history');
                const history = await response.json();
                
                let historyHtml = '<div style="margin-top: 30px; border-top: 2px solid #9b59b6; padding-top: 20px;">';
                historyHtml += '<h2 style="color: #2c3e50;">📚 Historique des Analyses</h2>';
                
                // Analyses en cours
                if (history.current && history.current.length > 0) {
                    historyHtml += '<h3 style="color: #27ae60;">📊 Analyses en Cours</h3>';
                    history.current.forEach(analysis => {
                        historyHtml += `<div style="margin: 10px 0; padding: 15px; background: #d4edda; border-radius: 4px;">`;
                        historyHtml += `<strong>${analysis.name}</strong> `;
                        if (analysis.type === 'file') {
                            historyHtml += `(${analysis.size_kb.toFixed(1)} KB)`;
                        } else {
                            historyHtml += `(${analysis.file_count} fichiers)`;
                        }
                        historyHtml += `<br><small>Modifié: ${new Date(analysis.modified).toLocaleString()}</small>`;
                        historyHtml += `</div>`;
                    });
                    historyHtml += `<button onclick="archiveCurrentAnalyses()" style="margin: 10px 0; padding: 8px 16px; background: #f39c12; color: white; border: none; border-radius: 4px; cursor: pointer;">📦 Archiver les Analyses Actuelles</button>`;
                }
                
                // Archives
                if (history.archived && history.archived.length > 0) {
                    historyHtml += '<h3 style="color: #e74c3c;">📚 Archives</h3>';
                    history.archived.forEach((archive, index) => {
                        historyHtml += `<div style="margin: 10px 0; padding: 15px; background: #f8f9fa; border-radius: 4px; border-left: 4px solid #9b59b6;">`;
                        historyHtml += `<strong>${archive.name}</strong> (${archive.month})`;
                        historyHtml += `<br>${archive.file_count} fichiers - ${new Date(archive.archived_at).toLocaleString()}`;
                        historyHtml += `<br><button onclick="restoreAnalysis('${index}')" style="margin-top: 8px; padding: 4px 12px; background: #3498db; color: white; border: none; border-radius: 4px; cursor: pointer;">♻️ Restaurer</button>`;
                        historyHtml += `</div>`;
                    });
                }
                
                if ((!history.current || history.current.length === 0) && (!history.archived || history.archived.length === 0)) {
                    historyHtml += '<p style="text-align: center; color: #6c757d;">Aucune analyse trouvée</p>';
                }
                
                historyHtml += '</div>';
                
                // Ajouter l'historique à la page
                document.getElementById('details').innerHTML = historyHtml;
                document.getElementById('status').style.display = 'block';
                
            } catch (error) {
                alert('❌ Erreur lors du chargement de l\'historique: ' + error);
            }
        }
        
        async function archiveCurrentAnalyses() {
            const archiveName = prompt('Nom de l\'archive (optionnel):');
            
            try {
                const response = await fetch('/archive_current', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ archive_name: archiveName })
                });
                const result = await response.json();
                
                if (result.success) {
                    alert('✅ Analyses archivées avec succès !');
                    showAnalysisHistory(); // Rafraîchir l'affichage
                } else {
                    alert('❌ Erreur: ' + result.error);
                }
            } catch (error) {
                alert('❌ Erreur réseau: ' + error);
            }
        }
        
        async function restoreAnalysis(archiveIndex) {
            try {
                const response = await fetch(`/restore/${archiveIndex}`);
                const result = await response.json();
                
                if (result.success) {
                    alert('✅ Archive restaurée avec succès !');
                    showAnalysisHistory(); // Rafraîchir l'affichage
                } else {
                    alert('❌ Erreur: ' + result.error);
                }
            } catch (error) {
                alert('❌ Erreur réseau: ' + error);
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
        # Status basique pour l'instant
        status = {
            "project_path": "stems_renoise",
            "workflow_available": True,
            "message": "Prêt pour l'analyse"
        }
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(status, indent=2).encode('utf-8'))
    
    def run_workflow(self, workflow_type):
        """Exécuter le workflow sélectionné"""
        try:
            if workflow_type == "basic_analysis":
                result = self.run_basic_analysis()
            elif workflow_type == "master_reference":
                result = self.run_master_reference()
            elif workflow_type == "complete_analysis":
                result = self.run_complete_analysis()
            elif workflow_type == "correlation_matrix":
                result = self.run_correlation_matrix()
            elif workflow_type == "genre_aware":
                result = self.run_genre_aware()
            elif workflow_type == "stems_optimization":
                result = self.run_stems_optimization()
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
        """Simuler l'analyse basique"""
        # Pour l'instant, simulation simple
        # En réalité, ici on appellerait les vrais analyseurs
        return {
            "success": True, 
            "message": "Analyse basique terminée",
            "workflow": "basic_analysis"
        }
    
    def run_master_reference(self):
        """Simuler l'analyse master vs référence"""
        return {
            "success": True, 
            "message": "Comparaison master/référence terminée",
            "workflow": "master_reference"
        }
    
    def run_complete_analysis(self):
        """Simuler l'analyse complète"""
        # Ici on génèrerait la synthèse intelligente
        project_path = Path("stems_renoise")
        synthesis_file = project_path / "intelligent_synthesis.json"
        
        if not synthesis_file.exists():
            # Générer une synthèse de démo
            synthesis = {
                "meta": {
                    "synthesis_type": "complete_workflow",
                    "generated_at": "2025-07-27T17:30:00"
                },
                "quality_score": 75,
                "summary": "Bonne qualité - Quelques améliorations recommandées",
                "critical_issues": [
                    {
                        "type": "frequency_excess",
                        "band": "Aigus (2-8 kHz)",
                        "severity": "high",
                        "description": "Trop d'énergie (2.3x la référence)",
                        "impact": "Fatigue auditive, agressivité"
                    }
                ],
                "recommendations_by_priority": {
                    "immediate": [
                        "🎛️ Réduire les aigus de 3-6dB pour équilibrer"
                    ],
                    "important": [
                        "📈 Renforcer légèrement les médiums pour plus de présence"
                    ],
                    "optional": [
                        "🎧 Comparer régulièrement avec votre référence"
                    ]
                }
            }
            
            with open(synthesis_file, 'w', encoding='utf-8') as f:
                json.dump(synthesis, f, indent=2, ensure_ascii=False)
        
        return {
            "success": True, 
            "message": "Analyse complète avec synthèse terminée",
            "workflow": "complete_analysis"
        }
    
    def run_correlation_matrix(self):
        """Simuler l'analyse de corrélation"""
        return {
            "success": True, 
            "message": "Matrice de corrélation générée",
            "workflow": "correlation_matrix"
        }
    
    def run_genre_aware(self):
        """Simuler l'analyse genre-aware"""
        return {
            "success": True, 
            "message": "Analyse adaptée au genre terminée",
            "workflow": "genre_aware"
        }
    
    def run_stems_optimization(self):
        """Simuler l'optimisation stems"""
        return {
            "success": True, 
            "message": "Optimisation des stems terminée",
            "workflow": "stems_optimization"
        }
    
    def serve_results(self):
        """Serve the final analysis results"""
        try:
            project_path = Path("stems_renoise")
            synthesis_file = project_path / "intelligent_synthesis.json"
            
            if not synthesis_file.exists():
                result = {
                    "error": "Aucune synthèse disponible",
                    "message": "Veuillez d'abord lancer une analyse"
                }
            else:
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
    
    def serve_analysis_history(self):
        """Serve l'historique des analyses"""
        try:
            from analysis_manager import AnalysisManager
            manager = AnalysisManager()
            
            # Migrer automatiquement les analyses existantes si nécessaire
            if not manager.current_dir.exists():
                manager.setup_directories()
                manager.migrate_existing_analyses()
            
            current_analyses = manager.list_current_analyses()
            archived_analyses = manager.list_archived_analyses(10)
            
            # Formatter les données pour JSON
            current_formatted = []
            for analysis in current_analyses:
                if analysis['type'] == 'file':
                    current_formatted.append({
                        'name': analysis['name'],
                        'type': analysis['type'],
                        'size_kb': analysis['size_kb'],
                        'modified': analysis['modified'].isoformat()
                    })
                else:
                    current_formatted.append({
                        'name': analysis['name'],
                        'type': analysis['type'],
                        'file_count': analysis['file_count'],
                        'modified': analysis['modified'].isoformat() if hasattr(analysis, 'modified') else None
                    })
            
            archived_formatted = []
            for archive in archived_analyses:
                archived_formatted.append({
                    'name': archive['name'],
                    'month': archive['month'],
                    'file_count': archive['file_count'],
                    'archived_at': archive['archived_at'].isoformat(),
                    'path': str(archive['path'])
                })
            
            result = {
                'current': current_formatted,
                'archived': archived_formatted
            }
            
        except Exception as e:
            result = {
                'error': f'Erreur lors du chargement de l\'historique: {str(e)}',
                'current': [],
                'archived': []
            }
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
    
    def archive_current_analyses(self):
        """Archive les analyses en cours"""
        try:
            # Lire le nom d'archive depuis le POST body si c'est un POST
            archive_name = None
            if hasattr(self, 'command') and self.command == 'POST':
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                try:
                    data = json.loads(post_data.decode('utf-8'))
                    archive_name = data.get('archive_name')
                except:
                    pass
            
            from analysis_manager import AnalysisManager
            manager = AnalysisManager()
            
            archive_path = manager.archive_current_analyses(archive_name)
            
            result = {
                'success': True,
                'message': f'Analyses archivées dans {archive_path.name}',
                'archive_path': str(archive_path)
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
        self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
    
    def restore_analysis(self, archive_index):
        """Restaure une analyse archivée"""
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
                    'message': f'Archive restaurée vers {restored_path.name}',
                    'restored_path': str(restored_path)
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
        self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))

if __name__ == "__main__":
    print("🎵 Dashboard Workflows Audio")
    print("============================")
    print("Dashboard avec menus pour différents workflows")
    print("Démarrage sur http://localhost:8895")
    print("Ctrl+C pour arrêter")
    
    try:
        server = HTTPServer(('localhost', 8895), WorkflowMenuHandler)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Serveur arrêté proprement")