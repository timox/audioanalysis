#!/usr/bin/env python3
"""
🎵 SERVEUR AUDIO PRINCIPAL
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

# Ajouter le dossier parent au path pour importer les modules
sys.path.append(str(Path(__file__).parent.parent))

# Import des modules essentiels
try:
    from CORE_MODULES.smart_file_classifier import SmartFileClassifier
    from CORE_MODULES.simple_comparison_analyzer import SimpleComparisonAnalyzer
    from CORE_MODULES.analysis_manager import AnalysisManager
    print("✅ Modules essentiels chargés")
except ImportError as e:
    print(f"⚠️ Certains modules non disponibles: {e}")
    SmartFileClassifier = None
    SimpleComparisonAnalyzer = None
    AnalysisManager = None

class AudioServerHandler(BaseHTTPRequestHandler):
    """Handler principal du serveur audio unifié"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
    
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
    
    def do_POST(self):
        """Gérer les requêtes POST"""
        try:
            url_parts = urlparse(self.path)
            path = url_parts.path
            
            # Lire les données POST
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length).decode('utf-8')
            data = json.loads(post_data) if post_data else {}
            
            if path.startswith("/api/"):
                self.handle_api_post(path, data)
            else:
                self.send_error(404, "Endpoint non trouvé")
                
        except Exception as e:
            print(f"❌ Erreur POST {self.path}: {e}")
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
            analysis_type = query.get('type', ['simple'])[0]
            self.api_run_analysis(project, analysis_type)
        elif path == "/api/archives":
            self.api_list_archives()
        else:
            self.send_error(404, "API endpoint non trouvé")
    
    def handle_api_post(self, path, data):
        """Gérer les requêtes API POST"""
        if path == "/api/archive":
            self.api_create_archive(data)
        elif path == "/api/restore":
            self.api_restore_archive(data)
        else:
            self.send_error(404, "API endpoint POST non trouvé")
    
    def serve_main_interface(self):
        """Servir l'interface principale"""
        html_content = self.get_main_interface_html()
        self.send_html_response(html_content)
    
    def serve_css(self):
        """Servir les styles CSS"""
        css_content = self.get_css_content()
        self.send_response(200)
        self.send_header('Content-Type', 'text/css; charset=utf-8')
        self.send_header('Cache-Control', 'public, max-age=3600')
        self.end_headers()
        self.wfile.write(css_content.encode('utf-8'))
    
    def serve_javascript(self):
        """Servir le JavaScript"""
        js_content = self.get_javascript_content()
        self.send_response(200)
        self.send_header('Content-Type', 'application/javascript; charset=utf-8')
        self.send_header('Cache-Control', 'public, max-age=3600')
        self.end_headers()
        self.wfile.write(js_content.encode('utf-8'))
    
    # ==================== API ENDPOINTS ====================
    
    def api_system_status(self):
        """Statut du système"""
        try:
            status = {
                "server_name": "🎵 Audio Analysis Server",
                "version": "1.0.0",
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
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    def api_list_projects(self):
        """Lister les projets disponibles"""
        try:
            projects = []
            base_path = Path(__file__).parent.parent
            
            for project_name in ["stems_renoise", "stems_au_soir_sortent_les_chats"]:
                project_path = base_path / project_name
                if project_path.exists():
                    audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
                    projects.append({
                        "name": project_name,
                        "path": str(project_path),
                        "file_count": len(audio_files),
                        "last_modified": datetime.fromtimestamp(project_path.stat().st_mtime).isoformat()
                    })
            
            self.send_json_response({
                "projects": projects,
                "total_count": len(projects)
            })
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    def api_classify_files(self, project):
        """Classifier les fichiers d'un projet"""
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
            
            # Simplifier pour l'API
            result = {
                "project": project,
                "masters": len(classification['masters']),
                "references": len(classification['references']),
                "stems": len(classification['stems']),
                "unclassified": len(classification['unclassified']),
                "projects_detected": list(classification['projects_detected']),
                "classification_time": datetime.now().isoformat()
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
                # Analyse basique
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
            
            elif analysis_type == "comparison" and SimpleComparisonAnalyzer:
                # Analyse comparative
                analyzer = SimpleComparisonAnalyzer()
                analysis_result = analyzer.compare_project_files(project_path)
                result = {
                    "analysis_type": "comparison",
                    "project": project,
                    "has_results": analysis_result is not None,
                    "timestamp": datetime.now().isoformat()
                }
            
            else:
                result = {"error": f"Type d'analyse '{analysis_type}' non supporté"}
            
            self.send_json_response(result)
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    def api_list_archives(self):
        """Lister les archives disponibles"""
        try:
            if not AnalysisManager:
                self.send_json_response({"error": "AnalysisManager non disponible"})
                return
            
            manager = AnalysisManager()
            archives = manager.list_archived_analyses(20)
            
            # Convertir les Path en strings
            for archive in archives:
                archive['path'] = str(archive['path'])
            
            self.send_json_response({
                "archives": archives,
                "total_count": len(archives)
            })
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    # ==================== HELPERS ====================
    
    def count_projects(self):
        """Compter les projets disponibles"""
        try:
            base_path = Path(__file__).parent.parent
            count = 0
            for project_name in ["stems_renoise", "stems_au_soir_sortent_les_chats"]:
                if (base_path / project_name).exists():
                    count += 1
            return count
        except:
            return 0
    
    def send_html_response(self, html_content):
        """Envoyer une réponse HTML"""
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.end_headers()
        self.wfile.write(html_content.encode('utf-8'))
    
    def send_json_response(self, data):
        """Envoyer une réponse JSON"""
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.end_headers()
        json_data = json.dumps(data, indent=2, ensure_ascii=False, default=str)
        self.wfile.write(json_data.encode('utf-8'))
    
    def get_main_interface_html(self):
        """HTML de l'interface principale"""
        return '''<!DOCTYPE html>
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
            <button class="tab-btn" data-tab="archives">📚 Archives</button>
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
                        <option value="comparison">Comparaison</option>
                        <option value="classification">Classification</option>
                    </select>
                    <button class="btn btn-primary" onclick="runAnalysis()">🚀 Analyser</button>
                </div>
                <div id="analysis-results" class="results-container">
                    <p class="placeholder">Sélectionnez un projet et un type d'analyse</p>
                </div>
            </div>
            
            <!-- Archives Tab -->
            <div id="archives" class="tab-content">
                <div class="section-header">
                    <h2>📚 Archives</h2>
                    <button class="btn btn-secondary" onclick="loadArchives()">🔄 Actualiser</button>
                </div>
                <div id="archives-list" class="items-list">Chargement...</div>
            </div>
        </main>
        
        <footer class="footer">
            <p>🎵 Audio Analysis Server v1.0 | Port 8080 | <span id="current-time"></span></p>
        </footer>
    </div>
    
    <script src="/app.js"></script>
</body>
</html>'''
    
    def get_css_content(self):
        """CSS de l'interface"""
        return '''/* 🎵 Audio Analysis Server - Styles */
:root {
    --primary-color: #2563eb;
    --primary-dark: #1d4ed8;
    --secondary-color: #64748b;
    --success-color: #10b981;
    --warning-color: #f59e0b;
    --error-color: #ef4444;
    --background: #f8fafc;
    --surface: #ffffff;
    --text-primary: #1e293b;
    --text-secondary: #64748b;
    --border: #e2e8f0;
    --shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
}

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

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
    background: linear-gradient(135deg, var(--primary-color), var(--primary-dark));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.status-badge {
    display: inline-block;
    padding: 0.5rem 1rem;
    border-radius: 50px;
    font-size: 0.875rem;
    font-weight: 500;
    background: var(--warning-color);
    color: white;
    animation: pulse 2s infinite;
}

.status-badge.operational {
    background: var(--success-color);
    animation: none;
}

.tabs {
    display: flex;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    overflow-x: auto;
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
    min-width: 120px;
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
    margin-bottom: 2rem;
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
    color: var(--text-primary);
}

.section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 2rem;
}

.section-header h2 {
    font-size: 1.5rem;
    font-weight: 600;
}

.btn {
    padding: 0.75rem 1.5rem;
    border: none;
    border-radius: 8px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s ease;
    text-decoration: none;
    display: inline-block;
}

.btn-primary {
    background: var(--primary-color);
    color: white;
}

.btn-primary:hover {
    background: var(--primary-dark);
    transform: translateY(-1px);
}

.btn-secondary {
    background: var(--secondary-color);
    color: white;
}

.btn-secondary:hover {
    background: #475569;
    transform: translateY(-1px);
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

.items-list {
    background: var(--surface);
    border-radius: 12px;
    box-shadow: var(--shadow);
    border: 1px solid var(--border);
    min-height: 200px;
    padding: 1rem;
}

.results-container {
    background: var(--surface);
    border-radius: 12px;
    box-shadow: var(--shadow);
    border: 1px solid var(--border);
    padding: 2rem;
    min-height: 300px;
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

.loading::after {
    content: "";
    display: inline-block;
    width: 20px;
    height: 20px;
    border: 2px solid var(--border);
    border-top: 2px solid var(--primary-color);
    border-radius: 50%;
    animation: spin 1s linear infinite;
    margin-left: 10px;
}

.item {
    padding: 1rem;
    border-bottom: 1px solid var(--border);
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.item:last-child {
    border-bottom: none;
}

.item-info h4 {
    font-weight: 600;
    margin-bottom: 0.25rem;
}

.item-info p {
    color: var(--text-secondary);
    font-size: 0.875rem;
}

.footer {
    background: var(--surface);
    padding: 1rem 2rem;
    text-align: center;
    border-top: 1px solid var(--border);
    color: var(--text-secondary);
    font-size: 0.875rem;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.7; }
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

@media (max-width: 768px) {
    .header {
        padding: 1rem;
    }
    
    .header h1 {
        font-size: 2rem;
    }
    
    .content {
        padding: 1rem;
    }
    
    .cards-grid {
        grid-template-columns: 1fr;
        gap: 1rem;
    }
    
    .section-header {
        flex-direction: column;
        gap: 1rem;
        align-items: stretch;
    }
    
    .analysis-controls {
        flex-direction: column;
    }
    
    .analysis-controls select {
        min-width: 100%;
    }
}'''
    
    def get_javascript_content(self):
        """JavaScript de l'interface"""
        return '''// 🎵 Audio Analysis Server - JavaScript
class AudioAnalysisApp {
    constructor() {
        this.currentTab = 'dashboard';
        this.init();
    }
    
    init() {
        this.setupTabs();
        this.updateTime();
        this.loadSystemStatus();
        
        // Update time every second
        setInterval(() => this.updateTime(), 1000);
    }
    
    setupTabs() {
        const tabBtns = document.querySelectorAll('.tab-btn');
        tabBtns.forEach(btn => {
            btn.addEventListener('click', (e) => {
                const tabName = e.target.dataset.tab;
                this.switchTab(tabName);
            });
        });
    }
    
    switchTab(tabName) {
        // Update tab buttons
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
        
        // Update tab content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(tabName).classList.add('active');
        
        this.currentTab = tabName;
        
        // Load data for the tab
        this.loadTabData(tabName);
    }
    
    loadTabData(tabName) {
        switch(tabName) {
            case 'dashboard':
                this.loadSystemStatus();
                break;
            case 'projects':
                this.loadProjects();
                break;
            case 'archives':
                this.loadArchives();
                break;
        }
    }
    
    async apiCall(endpoint, options = {}) {
        try {
            const response = await fetch(endpoint, {
                headers: {
                    'Content-Type': 'application/json',
                },
                ...options
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error(`API Error ${endpoint}:`, error);
            throw error;
        }
    }
    
    async loadSystemStatus() {
        try {
            const status = await this.apiCall('/api/status');
            
            // Update status badge
            const badge = document.getElementById('status-badge');
            badge.textContent = '✅ Opérationnel';
            badge.classList.add('operational');
            
            // Update system info
            const systemInfo = document.getElementById('system-info');
            systemInfo.innerHTML = `
                <div><strong>Version:</strong> ${status.version}</div>
                <div><strong>Port:</strong> ${status.port}</div>
                <div><strong>Statut:</strong> ${status.status}</div>
                <div><strong>Modules:</strong></div>
                <ul style="margin-left: 20px; margin-top: 10px;">
                    ${Object.entries(status.modules).map(([name, available]) => 
                        `<li>${available ? '✅' : '❌'} ${name}</li>`
                    ).join('')}
                </ul>
            `;
            
            // Update stats
            const statsInfo = document.getElementById('stats-info');
            statsInfo.innerHTML = `
                <div><strong>Projets:</strong> ${status.projects}</div>
                <div><strong>Démarrage:</strong> ${new Date(status.startup_time).toLocaleTimeString()}</div>
            `;
            
        } catch (error) {
            const badge = document.getElementById('status-badge');
            badge.textContent = '❌ Erreur de connexion';
            badge.style.background = 'var(--error-color)';
            
            document.getElementById('system-info').innerHTML = 
                `<div style="color: var(--error-color);">❌ Impossible de charger le statut système</div>`;
        }
    }
    
    async loadProjects() {
        const container = document.getElementById('projects-list');
        container.innerHTML = '<div class="loading">Chargement des projets...</div>';
        
        try {
            const data = await this.apiCall('/api/projects');
            
            if (data.projects.length === 0) {
                container.innerHTML = '<div class="placeholder">Aucun projet trouvé</div>';
                return;
            }
            
            container.innerHTML = data.projects.map(project => `
                <div class="item">
                    <div class="item-info">
                        <h4>📁 ${project.name}</h4>
                        <p>${project.file_count} fichiers audio</p>
                        <p>Modifié: ${new Date(project.last_modified).toLocaleString()}</p>
                    </div>
                    <div>
                        <button class="btn btn-primary" onclick="app.analyzeProject('${project.name}')">
                            🔍 Analyser
                        </button>
                    </div>
                </div>
            `).join('');
            
        } catch (error) {
            container.innerHTML = `<div style="color: var(--error-color);">❌ Erreur: ${error.message}</div>`;
        }
    }
    
    analyzeProject(projectName) {
        // Switch to analysis tab and pre-select project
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
                <h3>📊 Résultats de l'analyse</h3>
                <div style="margin-top: 1rem;">
                    <strong>Projet:</strong> ${result.project}<br>
                    <strong>Type:</strong> ${result.analysis_type}<br>
                    <strong>Timestamp:</strong> ${new Date(result.timestamp).toLocaleString()}
                </div>
                <pre style="background: var(--background); padding: 1rem; border-radius: 8px; margin-top: 1rem; overflow: auto;">${JSON.stringify(result, null, 2)}</pre>
            `;
            
        } catch (error) {
            container.innerHTML = `<div style="color: var(--error-color);">❌ Erreur d'analyse: ${error.message}</div>`;
        }
    }
    
    async loadArchives() {
        const container = document.getElementById('archives-list');
        container.innerHTML = '<div class="loading">Chargement des archives...</div>';
        
        try {
            const data = await this.apiCall('/api/archives');
            
            if (data.archives.length === 0) {
                container.innerHTML = '<div class="placeholder">Aucune archive trouvée</div>';
                return;
            }
            
            container.innerHTML = data.archives.map(archive => `
                <div class="item">
                    <div class="item-info">
                        <h4>📦 ${archive.name}</h4>
                        <p>${archive.file_count} fichiers - ${archive.month}</p>
                        <p>Archivé: ${new Date(archive.archived_at).toLocaleString()}</p>
                    </div>
                </div>
            `).join('');
            
        } catch (error) {
            container.innerHTML = `<div style="color: var(--error-color);">❌ Erreur: ${error.message}</div>`;
        }
    }
    
    updateTime() {
        const timeElement = document.getElementById('current-time');
        if (timeElement) {
            timeElement.textContent = new Date().toLocaleTimeString();
        }
    }
}

// Global functions for onclick handlers
function loadProjects() {
    app.loadProjects();
}

function runAnalysis() {
    app.runAnalysis();
}

function loadArchives() {
    app.loadArchives();
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new AudioAnalysisApp();
});'''

def start_server():
    """Démarrer le serveur principal"""
    port = 8080
    server_address = ('localhost', port)
    
    try:
        print("🎵 SERVEUR AUDIO PRINCIPAL")
        print("=" * 50)
        print(f"🚀 Démarrage sur port {port}...")
        
        # Créer et démarrer le serveur
        httpd = HTTPServer(server_address, AudioServerHandler)
        
        print(f"✅ Serveur démarré avec succès")
        print(f"🌐 Interface web : http://localhost:{port}")
        print(f"📋 API disponible : http://localhost:{port}/api/status")
        print()
        print("📊 Fonctionnalités disponibles :")
        print("  • Dashboard système complet")
        print("  • Gestion des projets audio")
        print("  • Analyses audio intégrées")
        print("  • Système d'archives")
        print()
        print("🛑 Appuyez sur Ctrl+C pour arrêter")
        
        # Ouvrir le navigateur automatiquement
        try:
            threading.Timer(2.0, lambda: webbrowser.open(f'http://localhost:{port}')).start()
            print("🌐 Navigateur ouvert automatiquement")
        except:
            print("💡 Ouvrez manuellement : http://localhost:8080")
        
        print()
        
        # Démarrer le serveur
        httpd.serve_forever()
        
    except KeyboardInterrupt:
        print("\n🛑 Arrêt du serveur...")
        httpd.shutdown()
        httpd.server_close()
        print("✅ Serveur arrêté proprement")
    except Exception as e:
        print(f"❌ Erreur serveur : {e}")
        traceback.print_exc()

if __name__ == "__main__":
    start_server()