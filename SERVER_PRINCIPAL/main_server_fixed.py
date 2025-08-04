#!/usr/bin/env python3
"""
🎵 SERVEUR AUDIO PRINCIPAL - VERSION CORRIGÉE
Point d'entrée unique pour toutes les fonctionnalités d'analyse audio
Port : 8080 | Interface : http://localhost:8080
"""

import sys
import json
import threading
import webbrowser
from pathlib import Path
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import traceback

# Ajouter les chemins pour les imports
current_dir = Path(__file__).parent
parent_dir = current_dir.parent
sys.path.insert(0, str(parent_dir))
sys.path.insert(0, str(parent_dir / "CORE_MODULES"))

# Import des modules essentiels avec gestion d'erreurs
SmartFileClassifier = None
SimpleComparisonAnalyzer = None
AnalysisManager = None

try:
    from smart_file_classifier import SmartFileClassifier
    print("✅ SmartFileClassifier chargé")
except ImportError:
    print("⚠️ SmartFileClassifier non disponible")

try:
    from simple_comparison_analyzer import SimpleComparisonAnalyzer
    print("✅ SimpleComparisonAnalyzer chargé")
except ImportError:
    print("⚠️ SimpleComparisonAnalyzer non disponible")

try:
    from analysis_manager import AnalysisManager
    print("✅ AnalysisManager chargé")
except ImportError:
    print("⚠️ AnalysisManager non disponible")

class AudioServerHandler(BaseHTTPRequestHandler):
    """Handler principal du serveur audio unifié"""
    
    def log_message(self, format, *args):
        """Logging personnalisé avec timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {format % args}")
    
    def do_GET(self):
        """Gérer les requêtes GET"""
        try:
            url_parts = urlparse(self.path)
            path = url_parts.path
            query = parse_qs(url_parts.query)
            
            # Routes principales
            if path == "/" or path == "/index.html":
                self.serve_main_interface()
            elif path == "/styles.css":
                self.serve_css()
            elif path == "/app.js":
                self.serve_javascript()
            elif path.startswith("/api/"):
                self.handle_api(path, query)
            else:
                self.send_error(404, "Page non trouvée")
                
        except Exception as e:
            print(f"❌ Erreur GET {self.path}: {e}")
            traceback.print_exc()
            self.send_error(500, f"Erreur serveur: {str(e)}")
    
    def handle_api(self, path, query):
        """Gérer les requêtes API GET"""
        if path == "/api/status":
            self.api_system_status()
        elif path == "/api/projects":
            self.api_list_projects()
        elif path == "/api/classification":
            project = query.get('project', ['stems_renoise'])[0]
            self.api_classify_files(project)
        elif path == "/api/analysis":
            project = query.get('project', ['stems_renoise'])[0]
            analysis_type = query.get('type', ['basic'])[0]
            self.api_run_analysis(project, analysis_type)
        else:
            self.send_error(404, "API endpoint non trouvé")
    
    def serve_main_interface(self):
        """Servir l'interface principale"""
        html_content = '''<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🎵 Audio Analysis Server</title>
    <link rel="stylesheet" href="/styles.css">
</head>
<body>
    <div class="container">
        <header class="header">
            <h1>🎵 Audio Analysis Server</h1>
            <div class="status-badge" id="status-badge">🔄 Initialisation...</div>
        </header>
        
        <nav class="tabs">
            <button class="tab-btn active" data-tab="dashboard">📊 Dashboard</button>
            <button class="tab-btn" data-tab="projects">📁 Projets</button>
            <button class="tab-btn" data-tab="analysis">🔍 Analyses</button>
        </nav>
        
        <main class="content">
            <!-- Dashboard Tab -->
            <div id="dashboard" class="tab-content active">
                <div class="cards-grid">
                    <div class="card">
                        <h3>🖥️ Statut Système</h3>
                        <div id="system-info">Chargement...</div>
                    </div>
                    <div class="card">
                        <h3>📊 Statistiques</h3>
                        <div id="stats-info">Chargement...</div>
                    </div>
                </div>
            </div>
            
            <!-- Projects Tab -->
            <div id="projects" class="tab-content">
                <div class="section-header">
                    <h2>📁 Projets Audio</h2>
                    <button class="btn btn-primary" onclick="loadProjects()">🔄 Actualiser</button>
                </div>
                <div id="projects-list" class="items-list">Chargement...</div>
            </div>
            
            <!-- Analysis Tab -->
            <div id="analysis" class="tab-content">
                <div class="section-header">
                    <h2>🔍 Analyses Audio</h2>
                </div>
                <div class="analysis-controls">
                    <select id="analysis-project">
                        <option value="stems_renoise">stems_renoise</option>
                        <option value="stems_au_soir_sortent_les_chats">stems_au_soir_sortent_les_chats</option>
                    </select>
                    <select id="analysis-type">
                        <option value="basic">Analyse Basique</option>
                        <option value="classification">Classification</option>
                        <option value="comparison">Comparaison</option>
                    </select>
                    <button class="btn btn-primary" onclick="runAnalysis()">🚀 Analyser</button>
                </div>
                <div id="analysis-results" class="results-container">
                    <p class="placeholder">Sélectionnez un projet et un type d'analyse</p>
                </div>
            </div>
        </main>
        
        <footer class="footer">
            <p>🎵 Audio Analysis Server v1.0 | Port 8080 | <span id="current-time"></span></p>
        </footer>
    </div>
    
    <script src="/app.js"></script>
</body>
</html>'''
        self.send_html_response(html_content)
    
    def serve_css(self):
        """Servir les styles CSS"""
        css_content = '''
:root {
    --primary-color: #2563eb;
    --primary-dark: #1d4ed8;
    --success-color: #10b981;
    --warning-color: #f59e0b;
    --background: #f8fafc;
    --surface: #ffffff;
    --text-primary: #1e293b;
    --text-secondary: #64748b;
    --border: #e2e8f0;
    --shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
}

* { margin: 0; padding: 0; box-sizing: border-box; }

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif;
    background: var(--background);
    color: var(--text-primary);
    line-height: 1.6;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
}

.header {
    background: var(--surface);
    padding: 2rem;
    text-align: center;
    border-bottom: 1px solid var(--border);
    box-shadow: var(--shadow);
}

.header h1 {
    font-size: 2.5rem;
    font-weight: 700;
    margin-bottom: 1rem;
    color: var(--primary-color);
}

.status-badge {
    display: inline-block;
    padding: 0.5rem 1rem;
    border-radius: 50px;
    font-size: 0.875rem;
    font-weight: 500;
    background: var(--warning-color);
    color: white;
}

.status-badge.operational {
    background: var(--success-color);
}

.tabs {
    display: flex;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
}

.tab-btn {
    flex: 1;
    padding: 1rem 2rem;
    border: none;
    background: transparent;
    color: var(--text-secondary);
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s ease;
    border-bottom: 3px solid transparent;
}

.tab-btn:hover {
    background: var(--background);
    color: var(--text-primary);
}

.tab-btn.active {
    color: var(--primary-color);
    border-bottom-color: var(--primary-color);
    background: var(--background);
}

.content {
    flex: 1;
    padding: 2rem;
}

.tab-content {
    display: none;
}

.tab-content.active {
    display: block;
}

.cards-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 2rem;
}

.card {
    background: var(--surface);
    padding: 2rem;
    border-radius: 12px;
    box-shadow: var(--shadow);
    border: 1px solid var(--border);
}

.card h3 {
    font-size: 1.25rem;
    font-weight: 600;
    margin-bottom: 1rem;
}

.section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 2rem;
}

.btn {
    padding: 0.75rem 1.5rem;
    border: none;
    border-radius: 8px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s ease;
}

.btn-primary {
    background: var(--primary-color);
    color: white;
}

.btn-primary:hover {
    background: var(--primary-dark);
}

.analysis-controls {
    display: flex;
    gap: 1rem;
    margin-bottom: 2rem;
    flex-wrap: wrap;
}

.analysis-controls select {
    padding: 0.75rem;
    border: 1px solid var(--border);
    border-radius: 8px;
    background: var(--surface);
    min-width: 200px;
}

.items-list, .results-container {
    background: var(--surface);
    border-radius: 12px;
    box-shadow: var(--shadow);
    border: 1px solid var(--border);
    padding: 1rem;
    min-height: 200px;
}

.placeholder {
    text-align: center;
    color: var(--text-secondary);
    font-style: italic;
    padding: 3rem;
}

.loading {
    text-align: center;
    color: var(--text-secondary);
    padding: 2rem;
}

.item {
    padding: 1rem;
    border-bottom: 1px solid var(--border);
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.item:last-child { border-bottom: none; }

.footer {
    background: var(--surface);
    padding: 1rem 2rem;
    text-align: center;
    border-top: 1px solid var(--border);
    color: var(--text-secondary);
    font-size: 0.875rem;
}

@media (max-width: 768px) {
    .header { padding: 1rem; }
    .content { padding: 1rem; }
    .cards-grid { grid-template-columns: 1fr; }
    .analysis-controls { flex-direction: column; }
}
'''
        self.send_response(200)
        self.send_header('Content-Type', 'text/css; charset=utf-8')
        self.end_headers()
        self.wfile.write(css_content.encode('utf-8'))
    
    def serve_javascript(self):
        """Servir le JavaScript"""
        js_content = '''
class AudioAnalysisApp {
    constructor() {
        this.init();
    }
    
    init() {
        this.setupTabs();
        this.updateTime();
        this.loadSystemStatus();
        setInterval(() => this.updateTime(), 1000);
    }
    
    setupTabs() {
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const tabName = e.target.dataset.tab;
                this.switchTab(tabName);
            });
        });
    }
    
    switchTab(tabName) {
        document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
        
        document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
        document.getElementById(tabName).classList.add('active');
        
        this.loadTabData(tabName);
    }
    
    loadTabData(tabName) {
        if (tabName === 'dashboard') this.loadSystemStatus();
        if (tabName === 'projects') this.loadProjects();
    }
    
    async apiCall(endpoint) {
        try {
            const response = await fetch(endpoint);
            return await response.json();
        } catch (error) {
            console.error(`API Error:`, error);
            throw error;
        }
    }
    
    async loadSystemStatus() {
        try {
            const status = await this.apiCall('/api/status');
            
            document.getElementById('status-badge').textContent = '✅ Opérationnel';
            document.getElementById('status-badge').classList.add('operational');
            
            document.getElementById('system-info').innerHTML = `
                <div><strong>Version:</strong> ${status.version}</div>
                <div><strong>Port:</strong> ${status.port}</div>
                <div><strong>Modules:</strong></div>
                <ul style="margin-left: 20px;">
                    ${Object.entries(status.modules).map(([name, available]) => 
                        `<li>${available ? '✅' : '❌'} ${name}</li>`
                    ).join('')}
                </ul>
            `;
            
            document.getElementById('stats-info').innerHTML = `
                <div><strong>Projets:</strong> ${status.projects}</div>
                <div><strong>Démarrage:</strong> ${new Date(status.startup_time).toLocaleTimeString()}</div>
            `;
            
        } catch (error) {
            document.getElementById('status-badge').textContent = '❌ Erreur';
        }
    }
    
    async loadProjects() {
        const container = document.getElementById('projects-list');
        container.innerHTML = '<div class="loading">Chargement...</div>';
        
        try {
            const data = await this.apiCall('/api/projects');
            
            container.innerHTML = data.projects.map(project => `
                <div class="item">
                    <div>
                        <h4>📁 ${project.name}</h4>
                        <p>${project.file_count} fichiers audio</p>
                    </div>
                    <button class="btn btn-primary" onclick="app.analyzeProject('${project.name}')">
                        🔍 Analyser
                    </button>
                </div>
            `).join('');
            
        } catch (error) {
            container.innerHTML = `<div style="color: red;">❌ Erreur: ${error.message}</div>`;
        }
    }
    
    analyzeProject(projectName) {
        this.switchTab('analysis');
        document.getElementById('analysis-project').value = projectName;
    }
    
    async runAnalysis() {
        const project = document.getElementById('analysis-project').value;
        const type = document.getElementById('analysis-type').value;
        const container = document.getElementById('analysis-results');
        
        container.innerHTML = '<div class="loading">Analyse en cours...</div>';
        
        try {
            const result = await this.apiCall(`/api/analysis?project=${project}&type=${type}`);
            
            container.innerHTML = `
                <h3>📊 Résultats</h3>
                <div style="margin-top: 1rem;">
                    <strong>Projet:</strong> ${result.project || 'N/A'}<br>
                    <strong>Type:</strong> ${result.analysis_type || type}<br>
                    <strong>Timestamp:</strong> ${result.timestamp ? new Date(result.timestamp).toLocaleString() : 'N/A'}
                </div>
                <pre style="background: #f8f9fa; padding: 1rem; border-radius: 8px; margin-top: 1rem; overflow: auto;">${JSON.stringify(result, null, 2)}</pre>
            `;
            
        } catch (error) {
            container.innerHTML = `<div style="color: red;">❌ Erreur: ${error.message}</div>`;
        }
    }
    
    updateTime() {
        const timeElement = document.getElementById('current-time');
        if (timeElement) {
            timeElement.textContent = new Date().toLocaleTimeString();
        }
    }
}

function loadProjects() { app.loadProjects(); }
function runAnalysis() { app.runAnalysis(); }

document.addEventListener('DOMContentLoaded', () => {
    window.app = new AudioAnalysisApp();
});
'''
        self.send_response(200)
        self.send_header('Content-Type', 'application/javascript; charset=utf-8')
        self.end_headers()
        self.wfile.write(js_content.encode('utf-8'))
    
    # API Endpoints
    def api_system_status(self):
        """Statut du système"""
        status = {
            "server_name": "🎵 Audio Analysis Server",
            "version": "1.0.1",
            "port": 8080,
            "startup_time": datetime.now().isoformat(),
            "modules": {
                "SmartFileClassifier": SmartFileClassifier is not None,
                "SimpleComparisonAnalyzer": SimpleComparisonAnalyzer is not None,
                "AnalysisManager": AnalysisManager is not None
            },
            "projects": self.count_projects(),
            "status": "operational"
        }
        self.send_json_response(status)
    
    def api_list_projects(self):
        """Lister les projets"""
        projects = []
        base_path = Path(__file__).parent.parent
        
        for project_name in ["stems_renoise", "stems_au_soir_sortent_les_chats"]:
            project_path = base_path / project_name
            if project_path.exists():
                audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
                projects.append({
                    "name": project_name,
                    "path": str(project_path),
                    "file_count": len(audio_files)
                })
        
        self.send_json_response({"projects": projects})
    
    def api_classify_files(self, project):
        """Classifier les fichiers"""
        try:
            if not SmartFileClassifier:
                self.send_json_response({"error": "SmartFileClassifier non disponible"})
                return
            
            base_path = Path(__file__).parent.parent
            project_path = base_path / project
            
            if not project_path.exists():
                self.send_json_response({"error": f"Projet {project} introuvable"})
                return
            
            classifier = SmartFileClassifier()
            classification = classifier.classify_files(project_path)
            
            result = {
                "project": project,
                "masters": len(classification['masters']),
                "references": len(classification['references']),
                "stems": len(classification['stems']),
                "unclassified": len(classification['unclassified']),
                "timestamp": datetime.now().isoformat()
            }
            
            self.send_json_response(result)
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    def api_run_analysis(self, project, analysis_type):
        """Lancer une analyse"""
        try:
            base_path = Path(__file__).parent.parent
            project_path = base_path / project
            
            if not project_path.exists():
                self.send_json_response({"error": f"Projet {project} introuvable"})
                return
            
            if analysis_type == "basic":
                audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
                result = {
                    "analysis_type": "basic",
                    "project": project,
                    "total_files": len(audio_files),
                    "file_types": {
                        "wav": len(list(project_path.glob("*.wav"))),
                        "mp3": len(list(project_path.glob("*.mp3")))
                    },
                    "timestamp": datetime.now().isoformat()
                }
            elif analysis_type == "classification":
                if SmartFileClassifier:
                    classifier = SmartFileClassifier()
                    classification = classifier.classify_files(project_path)
                    result = {
                        "analysis_type": "classification",
                        "project": project,
                        "masters": len(classification['masters']),
                        "references": len(classification['references']),
                        "stems": len(classification['stems']),
                        "timestamp": datetime.now().isoformat()
                    }
                else:
                    result = {"error": "SmartFileClassifier non disponible"}
            else:
                result = {"error": f"Type d'analyse '{analysis_type}' non supporté"}
            
            self.send_json_response(result)
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    # Helpers
    def count_projects(self):
        base_path = Path(__file__).parent.parent
        count = 0
        for project_name in ["stems_renoise", "stems_au_soir_sortent_les_chats"]:
            if (base_path / project_name).exists():
                count += 1
        return count
    
    def send_html_response(self, html_content):
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html_content.encode('utf-8'))
    
    def send_json_response(self, data):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        json_data = json.dumps(data, indent=2, ensure_ascii=False, default=str)
        self.wfile.write(json_data.encode('utf-8'))

def start_server():
    """Démarrer le serveur principal"""
    port = 8080
    
    try:
        print("🎵 SERVEUR AUDIO PRINCIPAL v1.0.1")
        print("=" * 50)
        print(f"🚀 Démarrage sur port {port}...")
        
        httpd = HTTPServer(('localhost', port), AudioServerHandler)
        
        print(f"✅ Serveur démarré avec succès")
        print(f"🌐 Interface web : http://localhost:{port}")
        print(f"🛑 Appuyez sur Ctrl+C pour arrêter")
        print()
        
        # Test d'ouverture du navigateur
        try:
            threading.Timer(2.0, lambda: webbrowser.open(f'http://localhost:{port}')).start()
            print("🌐 Navigateur ouvert automatiquement")
        except:
            print("💡 Ouvrez manuellement : http://localhost:8080")
        
        httpd.serve_forever()
        
    except KeyboardInterrupt:
        print("\n🛑 Arrêt du serveur...")
        httpd.shutdown()
        print("✅ Serveur arrêté")
    except Exception as e:
        print(f"❌ Erreur : {e}")

if __name__ == "__main__":
    start_server()