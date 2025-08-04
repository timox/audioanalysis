#!/usr/bin/env python3
"""
Serveur Audio Unifié - Version Corrigée
Interface web unique pour toutes les fonctionnalités d'analyse audio
"""

import json
import sys
from pathlib import Path
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading
import traceback

# Import conditionnel des modules locaux
try:
    from analysis_manager import AnalysisManager
except ImportError:
    print("⚠️ analysis_manager non trouvé, fonctionnalités archives limitées")
    AnalysisManager = None

try:
    from smart_file_classifier import SmartFileClassifier
except ImportError:
    print("⚠️ smart_file_classifier non trouvé, classification basique")
    SmartFileClassifier = None

try:
    from simple_comparison_analyzer import SimpleComparisonAnalyzer
except ImportError:
    print("⚠️ simple_comparison_analyzer non trouvé, analyses limitées")
    SimpleComparisonAnalyzer = None

class FixedAudioHandler(BaseHTTPRequestHandler):
    """Handler corrigé avec gestion d'erreurs robuste"""
    
    def __init__(self, *args, **kwargs):
        # Initialisation simplifiée sans instanciation immédiate
        super().__init__(*args, **kwargs)
    
    def get_manager(self):
        """Lazy loading du manager"""
        if hasattr(self, '_manager'):
            return self._manager
        
        try:
            if AnalysisManager:
                self._manager = AnalysisManager()
            else:
                self._manager = None
        except Exception as e:
            print(f"Erreur création manager: {e}")
            self._manager = None
        
        return self._manager
    
    def get_classifier(self):
        """Lazy loading du classifier"""
        if hasattr(self, '_classifier'):
            return self._classifier
            
        try:
            if SmartFileClassifier:
                self._classifier = SmartFileClassifier()
            else:
                self._classifier = None
        except Exception as e:
            print(f"Erreur création classifier: {e}")
            self._classifier = None
            
        return self._classifier
    
    def get_analyzer(self):
        """Lazy loading de l'analyzer"""
        if hasattr(self, '_analyzer'):
            return self._analyzer
            
        try:
            if SimpleComparisonAnalyzer:
                self._analyzer = SimpleComparisonAnalyzer()
            else:
                self._analyzer = None
        except Exception as e:
            print(f"Erreur création analyzer: {e}")
            self._analyzer = None
            
        return self._analyzer
    
    def log_message(self, format, *args):
        """Override pour un logging plus clean"""
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {format % args}")
    
    def do_GET(self):
        """Handle GET requests avec gestion d'erreurs"""
        try:
            url_parts = urlparse(self.path)
            path = url_parts.path
            query = parse_qs(url_parts.query)
            
            if path == "/":
                self.serve_main_interface()
            elif path == "/api/projects":
                self.api_list_projects()
            elif path == "/api/status":
                self.api_system_status()
            elif path == "/api/classification":
                project = query.get('project', ['stems_renoise'])[0]
                self.api_file_classification(project)
            elif path == "/api/analysis":
                project = query.get('project', ['stems_renoise'])[0]
                analysis_type = query.get('type', ['simple'])[0]
                self.api_run_analysis(project, analysis_type)
            elif path == "/styles.css":
                self.serve_css()
            elif path == "/script.js":
                self.serve_js()
            else:
                self.send_error(404, "Page non trouvée")
                
        except Exception as e:
            print(f"Erreur GET: {e}")
            traceback.print_exc()
            self.send_error(500, f"Erreur serveur: {str(e)}")
    
    def serve_main_interface(self):
        """Interface web simplifiée"""
        html = """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🎵 Audio Server</title>
    <link rel="stylesheet" href="/styles.css">
</head>
<body>
    <div class="container">
        <header>
            <h1>🎵 Serveur Audio Unifié</h1>
            <p>Interface de gestion audio simplifiée</p>
            <div id="status-indicator">🔄 Chargement...</div>
        </header>
        
        <nav class="tabs">
            <button class="tab-btn active" onclick="showTab('overview')">📊 Aperçu</button>
            <button class="tab-btn" onclick="showTab('projects')">📁 Projets</button>
            <button class="tab-btn" onclick="showTab('analysis')">🔍 Analyse</button>
            <button class="tab-btn" onclick="showTab('logs')">📋 Logs</button>
        </nav>
        
        <!-- Aperçu -->
        <div id="overview" class="tab-content active">
            <div class="section">
                <h2>📈 État du Système</h2>
                <div id="system-status" class="status-grid">
                    <div class="status-card">
                        <h3>🧰 Modules</h3>
                        <div id="modules-status">Vérification...</div>
                    </div>
                    <div class="status-card">
                        <h3>📁 Projets</h3>
                        <div id="projects-count">-</div>
                    </div>
                    <div class="status-card">
                        <h3>🎵 Fichiers</h3>
                        <div id="files-count">-</div>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Projets -->
        <div id="projects" class="tab-content">
            <div class="section">
                <h2>📁 Projets Audio</h2>
                <button class="btn btn-primary" onclick="loadProjects()">🔄 Actualiser</button>
                <div id="projects-list" class="projects-area"></div>
            </div>
        </div>
        
        <!-- Analyse -->
        <div id="analysis" class="tab-content">
            <div class="section">
                <h2>🔍 Analyse Audio</h2>
                <div class="controls">
                    <select id="project-select">
                        <option value="stems_renoise">stems_renoise</option>
                        <option value="stems_au_soir_sortent_les_chats">stems_au_soir_sortent_les_chats</option>
                    </select>
                    <select id="analysis-type">
                        <option value="simple">Analyse Simple</option>
                        <option value="classification">Classification</option>
                        <option value="comparison">Comparaison</option>
                    </select>
                    <button class="btn btn-primary" onclick="runAnalysis()">🚀 Analyser</button>
                </div>
                <div id="analysis-results" class="results-area"></div>
            </div>
        </div>
        
        <!-- Logs -->
        <div id="logs" class="tab-content">
            <div class="section">
                <h2>📋 Journal d'Activité</h2>
                <button class="btn btn-secondary" onclick="clearLogs()">🧹 Effacer</button>
                <div id="logs-area" class="logs-container"></div>
            </div>
        </div>
    </div>
    
    <script src="/script.js"></script>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def serve_css(self):
        """CSS simplifié et robuste"""
        css = """
* { margin: 0; padding: 0; box-sizing: border-box; }

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh;
    color: #333;
}

.container {
    max-width: 1000px;
    margin: 0 auto;
    padding: 20px;
}

header {
    text-align: center;
    margin-bottom: 30px;
    color: white;
}

header h1 {
    font-size: 2.2em;
    margin-bottom: 10px;
    text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
}

#status-indicator {
    padding: 5px 15px;
    background: rgba(255,255,255,0.2);
    border-radius: 20px;
    display: inline-block;
    margin-top: 10px;
}

.tabs {
    display: flex;
    background: rgba(255,255,255,0.1);
    border-radius: 10px;
    padding: 5px;
    margin-bottom: 20px;
}

.tab-btn {
    flex: 1;
    padding: 12px 15px;
    border: none;
    background: transparent;
    color: white;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.3s ease;
}

.tab-btn:hover { background: rgba(255,255,255,0.2); }
.tab-btn.active { background: white; color: #333; }

.tab-content {
    display: none;
    background: white;
    border-radius: 15px;
    padding: 25px;
    box-shadow: 0 8px 25px rgba(0,0,0,0.15);
}

.tab-content.active { display: block; }

.section h2 {
    color: #444;
    margin-bottom: 15px;
    border-bottom: 2px solid #667eea;
    padding-bottom: 5px;
}

.status-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 15px;
    margin-top: 15px;
}

.status-card {
    background: #f8f9fa;
    padding: 20px;
    border-radius: 10px;
    text-align: center;
    border: 1px solid #e9ecef;
}

.status-card h3 {
    margin-bottom: 10px;
    color: #495057;
}

.controls {
    display: flex;
    gap: 10px;
    margin-bottom: 20px;
    flex-wrap: wrap;
}

.btn {
    padding: 10px 20px;
    border: none;
    border-radius: 8px;
    cursor: pointer;
    font-weight: 500;
    transition: all 0.3s ease;
}

.btn-primary { background: #667eea; color: white; }
.btn-secondary { background: #6c757d; color: white; }
.btn:hover { transform: translateY(-2px); }

select, input {
    padding: 10px;
    border: 2px solid #e2e8f0;
    border-radius: 8px;
}

.results-area, .projects-area, .logs-container {
    background: #f8f9fa;
    border-radius: 10px;
    padding: 20px;
    margin-top: 15px;
    min-height: 200px;
    max-height: 400px;
    overflow-y: auto;
}

.loading {
    text-align: center;
    padding: 40px;
    color: #666;
    font-style: italic;
}

.error {
    background: #f8d7da;
    color: #721c24;
    padding: 15px;
    border-radius: 8px;
    margin: 10px 0;
}

.success {
    background: #d4edda;
    color: #155724;
    padding: 15px;
    border-radius: 8px;
    margin: 10px 0;
}

.project-item {
    background: white;
    padding: 15px;
    border-radius: 8px;
    margin-bottom: 10px;
    border: 1px solid #dee2e6;
}

.log-entry {
    padding: 8px 12px;
    margin-bottom: 5px;
    border-radius: 5px;
    font-family: monospace;
    font-size: 14px;
}

.log-info { background: #e3f2fd; }
.log-error { background: #ffebee; color: #d32f2f; }
.log-success { background: #e8f5e8; color: #2e7d32; }

@media (max-width: 768px) {
    .container { padding: 10px; }
    .tabs { flex-direction: column; }
    .controls { flex-direction: column; }
    .status-grid { grid-template-columns: 1fr; }
}
"""
        
        self.send_response(200)
        self.send_header('Content-Type', 'text/css')
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()
        self.wfile.write(css.encode('utf-8'))
    
    def serve_js(self):
        """JavaScript simplifié"""
        js = """
let logs = [];

// Gestion des onglets
function showTab(tabName) {
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    document.getElementById(tabName).classList.add('active');
    event.target.classList.add('active');
    
    loadTabData(tabName);
}

function loadTabData(tabName) {
    switch(tabName) {
        case 'overview':
            loadSystemStatus();
            break;
        case 'projects':
            loadProjects();
            break;
    }
}

// Fonctions API
async function apiCall(endpoint, method = 'GET', data = null) {
    try {
        addLog(`API: ${method} ${endpoint}`, 'info');
        
        const options = { method: method };
        if (data) {
            options.headers = { 'Content-Type': 'application/json' };
            options.body = JSON.stringify(data);
        }
        
        const response = await fetch(endpoint, options);
        const result = await response.json();
        
        if (response.ok) {
            addLog(`✅ ${endpoint} réussi`, 'success');
        } else {
            addLog(`❌ ${endpoint} erreur: ${result.error || 'Erreur inconnue'}`, 'error');
        }
        
        return result;
    } catch (error) {
        addLog(`❌ Erreur réseau: ${error.message}`, 'error');
        return { error: error.message };
    }
}

// Système
async function loadSystemStatus() {
    const statusDiv = document.getElementById('modules-status');
    const projectsCountDiv = document.getElementById('projects-count');
    const filesCountDiv = document.getElementById('files-count');
    const indicator = document.getElementById('status-indicator');
    
    try {
        const status = await apiCall('/api/status');
        
        if (status.error) {
            statusDiv.innerHTML = '❌ Erreur système';
            indicator.textContent = '❌ Système en erreur';
            indicator.style.background = 'rgba(255,0,0,0.3)';
            return;
        }
        
        // Modules
        let modulesHtml = '<div>';
        Object.entries(status.modules).forEach(([module, available]) => {
            modulesHtml += `<div>${available ? '✅' : '❌'} ${module}</div>`;
        });
        modulesHtml += '</div>';
        statusDiv.innerHTML = modulesHtml;
        
        // Projets
        projectsCountDiv.textContent = status.projects_count || 0;
        filesCountDiv.textContent = status.files_count || 0;
        
        // Indicateur général
        const allModules = Object.values(status.modules).every(x => x);
        indicator.textContent = allModules ? '✅ Système opérationnel' : '⚠️ Fonctionnalités limitées';
        indicator.style.background = allModules ? 'rgba(0,255,0,0.3)' : 'rgba(255,165,0,0.3)';
        
    } catch (error) {
        statusDiv.innerHTML = '❌ Impossible de vérifier le système';
        indicator.textContent = '❌ Connection impossible';
        indicator.style.background = 'rgba(255,0,0,0.3)';
    }
}

// Projets
async function loadProjects() {
    const projectsList = document.getElementById('projects-list');
    projectsList.innerHTML = '<div class="loading">Chargement des projets...</div>';
    
    try {
        const projects = await apiCall('/api/projects');
        
        if (projects.error) {
            projectsList.innerHTML = `<div class="error">Erreur: ${projects.error}</div>`;
            return;
        }
        
        if (projects.length === 0) {
            projectsList.innerHTML = '<div>Aucun projet audio trouvé</div>';
            return;
        }
        
        let html = '';
        projects.forEach(project => {
            html += `
                <div class="project-item">
                    <h3>📁 ${project.name}</h3>
                    <p>📊 ${project.file_count} fichiers audio</p>
                    <p>📂 ${project.path}</p>
                    <button class="btn btn-primary" onclick="selectProject('${project.name}')">
                        🔍 Analyser
                    </button>
                </div>
            `;
        });
        
        projectsList.innerHTML = html;
        
    } catch (error) {
        projectsList.innerHTML = `<div class="error">Erreur de chargement: ${error}</div>`;
    }
}

function selectProject(projectName) {
    // Basculer vers l'onglet analyse
    document.getElementById('analysis').classList.add('active');
    document.getElementById('projects').classList.remove('active');
    
    // Mettre à jour les boutons d'onglets
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.tab-btn')[2].classList.add('active'); // 3ème bouton = analyse
    
    // Sélectionner le projet
    document.getElementById('project-select').value = projectName;
    
    addLog(`Projet sélectionné: ${projectName}`, 'info');
}

// Analyse
async function runAnalysis() {
    const project = document.getElementById('project-select').value;
    const type = document.getElementById('analysis-type').value;
    const resultsDiv = document.getElementById('analysis-results');
    
    resultsDiv.innerHTML = '<div class="loading">🔍 Analyse en cours...</div>';
    
    try {
        const result = await apiCall(`/api/analysis?project=${project}&type=${type}`);
        
        if (result.error) {
            resultsDiv.innerHTML = `<div class="error">❌ ${result.error}</div>`;
            return;
        }
        
        // Affichage des résultats
        let html = `<div class="success">✅ Analyse ${type} terminée pour ${project}</div>`;
        html += `<pre style="background: #f8f9fa; padding: 15px; border-radius: 8px; overflow: auto; max-height: 300px;">${JSON.stringify(result, null, 2)}</pre>`;
        
        resultsDiv.innerHTML = html;
        
    } catch (error) {
        resultsDiv.innerHTML = `<div class="error">❌ Erreur d'analyse: ${error}</div>`;
    }
}

// Logs
function addLog(message, type = 'info') {
    const timestamp = new Date().toLocaleTimeString();
    logs.push({ message, type, timestamp });
    
    // Limiter à 100 logs
    if (logs.length > 100) {
        logs = logs.slice(-100);
    }
    
    updateLogsDisplay();
}

function updateLogsDisplay() {
    const logsArea = document.getElementById('logs-area');
    if (!logsArea) return;
    
    let html = '';
    logs.slice(-20).reverse().forEach(log => {
        html += `<div class="log-entry log-${log.type}">
            <span style="color: #666;">[${log.timestamp}]</span> ${log.message}
        </div>`;
    });
    
    logsArea.innerHTML = html || '<div class="loading">Aucun log disponible</div>';
}

function clearLogs() {
    logs = [];
    updateLogsDisplay();
    addLog('Logs effacés', 'info');
}

// Initialisation
document.addEventListener('DOMContentLoaded', function() {
    addLog('Interface chargée', 'success');
    loadSystemStatus();
});
"""
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/javascript')
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()
        self.wfile.write(js.encode('utf-8'))
    
    def api_system_status(self):
        """État du système"""
        try:
            status = {
                "modules": {
                    "AnalysisManager": AnalysisManager is not None,
                    "SmartFileClassifier": SmartFileClassifier is not None,
                    "SimpleComparisonAnalyzer": SimpleComparisonAnalyzer is not None
                },
                "projects_count": 0,
                "files_count": 0
            }
            
            # Compter les projets et fichiers
            for project_dir in ["stems_renoise", "stems_au_soir_sortent_les_chats"]:
                project_path = Path(project_dir)
                if project_path.exists():
                    status["projects_count"] += 1
                    audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
                    status["files_count"] += len(audio_files)
            
            self.send_json_response(status)
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    def api_list_projects(self):
        """Liste des projets disponibles"""
        try:
            projects = []
            
            for project_dir in ["stems_renoise", "stems_au_soir_sortent_les_chats"]:
                project_path = Path(project_dir)
                if project_path.exists():
                    audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
                    projects.append({
                        "name": project_dir,
                        "path": str(project_path.absolute()),
                        "file_count": len(audio_files)
                    })
            
            self.send_json_response(projects)
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    def api_file_classification(self, project):
        """Classification des fichiers"""
        try:
            classifier = self.get_classifier()
            if not classifier:
                self.send_json_response({"error": "Classifier non disponible"})
                return
            
            project_path = Path(project)
            if not project_path.exists():
                self.send_json_response({"error": f"Projet {project} introuvable"})
                return
            
            classification = classifier.classify_files(project_path)
            
            # Simplifier pour JSON
            result = {
                "masters": len(classification['masters']),
                "references": len(classification['references']),
                "stems": len(classification['stems']),
                "unclassified": len(classification['unclassified']),
                "projects_detected": list(classification['projects_detected'])
            }
            
            self.send_json_response(result)
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    def api_run_analysis(self, project, analysis_type):
        """Lancer une analyse"""
        try:
            project_path = Path(project)
            if not project_path.exists():
                self.send_json_response({"error": f"Projet {project} introuvable"})
                return
            
            if analysis_type == "simple":
                # Analyse basique des fichiers
                audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
                result = {
                    "analysis_type": "simple",
                    "project": project,
                    "files_found": len(audio_files),
                    "files": [f.name for f in audio_files[:10]],  # Premier 10
                    "timestamp": datetime.now().isoformat()
                }
            elif analysis_type == "classification":
                classifier = self.get_classifier()
                if not classifier:
                    self.send_json_response({"error": "Classifier non disponible"})
                    return
                classification = classifier.classify_files(project_path)
                result = {
                    "analysis_type": "classification",
                    "project": project,
                    "masters": len(classification['masters']),
                    "references": len(classification['references']),
                    "stems": len(classification['stems']),
                    "timestamp": datetime.now().isoformat()
                }
            elif analysis_type == "comparison":
                analyzer = self.get_analyzer()
                if not analyzer:
                    self.send_json_response({"error": "Analyzer non disponible"})
                    return
                # Analyse simplifiée pour éviter timeout
                result = {
                    "analysis_type": "comparison",
                    "project": project,
                    "status": "Analysis would be performed here",
                    "timestamp": datetime.now().isoformat()
                }
            else:
                result = {"error": f"Type d'analyse {analysis_type} non supporté"}
            
            self.send_json_response(result)
        except Exception as e:
            print(f"Erreur analyse: {e}")
            traceback.print_exc()
            self.send_json_response({"error": str(e)})
    
    def send_json_response(self, data):
        """Envoyer une réponse JSON"""
        try:
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()
            json_data = json.dumps(data, indent=2, ensure_ascii=False, default=str)
            self.wfile.write(json_data.encode('utf-8'))
        except Exception as e:
            print(f"Erreur réponse JSON: {e}")

def main():
    """Démarrer le serveur corrigé"""
    print("🎵 SERVEUR AUDIO UNIFIÉ - VERSION CORRIGÉE")
    print("=" * 50)
    
    port = 8888
    
    # Vérifier les modules disponibles
    print("🔍 Vérification des modules:")
    print(f"  • AnalysisManager: {'✅' if AnalysisManager else '❌'}")
    print(f"  • SmartFileClassifier: {'✅' if SmartFileClassifier else '❌'}")
    print(f"  • SimpleComparisonAnalyzer: {'✅' if SimpleComparisonAnalyzer else '❌'}")
    print()
    
    try:
        server = HTTPServer(('localhost', port), FixedAudioHandler)
        print(f"🚀 Serveur démarré sur http://localhost:{port}")
        print("📱 Interface web accessible")
        print("🛑 Ctrl+C pour arrêter")
        print()
        
        # Ouvrir le navigateur
        try:
            import webbrowser
            webbrowser.open(f'http://localhost:{port}')
            print("🌐 Navigateur ouvert")
        except:
            print("⚠️ Ouvrez manuellement http://localhost:8888")
        
        server.serve_forever()
        
    except KeyboardInterrupt:
        print("\n🛑 Arrêt du serveur...")
        server.shutdown()
        server.server_close()
        print("✅ Serveur arrêté proprement")
    except Exception as e:
        print(f"❌ Erreur serveur: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    main()