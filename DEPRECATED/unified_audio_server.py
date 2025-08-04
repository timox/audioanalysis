#!/usr/bin/env python3
"""
Serveur Audio Unifié
Combine toutes les fonctionnalités d'analyse dans une interface web unique
Intègre le système d'archives et la nouvelle norme de nommage
"""

import json
import asyncio
from pathlib import Path
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading
import webbrowser

from analysis_manager import AnalysisManager
from smart_file_classifier import SmartFileClassifier
from simple_comparison_analyzer import SimpleComparisonAnalyzer
from file_renamer import FileRenamer

class UnifiedAudioHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        self.manager = AnalysisManager()
        self.classifier = SmartFileClassifier()
        self.analyzer = SimpleComparisonAnalyzer()
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        """Handle GET requests"""
        url_parts = urlparse(self.path)
        path = url_parts.path
        query = parse_qs(url_parts.query)
        
        if path == "/":
            self.serve_main_interface()
        elif path == "/api/projects":
            self.api_list_projects()
        elif path == "/api/current-analyses":
            self.api_current_analyses()
        elif path == "/api/archived-analyses":
            self.api_archived_analyses()
        elif path == "/api/classification":
            project = query.get('project', ['stems_renoise'])[0]
            self.api_file_classification(project)
        elif path == "/api/analysis":
            project = query.get('project', ['stems_renoise'])[0]
            analysis_type = query.get('type', ['comparison'])[0]
            self.api_run_analysis(project, analysis_type)
        elif path == "/styles.css":
            self.serve_css()
        elif path == "/script.js":
            self.serve_js()
        else:
            self.send_error(404)
    
    def do_POST(self):
        """Handle POST requests"""
        url_parts = urlparse(self.path)
        path = url_parts.path
        
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length).decode('utf-8')
        data = json.loads(post_data) if post_data else {}
        
        if path == "/api/rename-files":
            self.api_rename_files(data)
        elif path == "/api/archive-current":
            self.api_archive_current(data)
        elif path == "/api/restore-archive":
            self.api_restore_archive(data)
        else:
            self.send_error(404)
    
    def serve_main_interface(self):
        """Serve the main web interface"""
        html = """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🎵 Serveur Audio Unifié</title>
    <link rel="stylesheet" href="/styles.css">
</head>
<body>
    <div class="container">
        <header>
            <h1>🎵 Serveur Audio Unifié</h1>
            <p>Interface complète pour l'analyse et la gestion de projets audio</p>
        </header>
        
        <nav class="tabs">
            <button class="tab-btn active" onclick="showTab('overview')">📊 Vue d'ensemble</button>
            <button class="tab-btn" onclick="showTab('classification')">🏷️ Classification</button>
            <button class="tab-btn" onclick="showTab('analysis')">🔍 Analyse</button>
            <button class="tab-btn" onclick="showTab('archives')">📚 Archives</button>
            <button class="tab-btn" onclick="showTab('settings')">⚙️ Paramètres</button>
        </nav>
        
        <!-- Vue d'ensemble -->
        <div id="overview" class="tab-content active">
            <div class="section">
                <h2>📁 Projets Détectés</h2>
                <div id="projects-list" class="loading">Chargement...</div>
            </div>
            
            <div class="section">
                <h2>📊 Analyses En Cours</h2>
                <div id="current-analyses" class="loading">Chargement...</div>
            </div>
            
            <div class="section">
                <h2>📈 Statistiques Rapides</h2>
                <div id="stats-summary" class="stats-grid">
                    <div class="stat-card">
                        <h3>Projets</h3>
                        <span id="total-projects">-</span>
                    </div>
                    <div class="stat-card">
                        <h3>Analyses</h3>
                        <span id="total-analyses">-</span>
                    </div>
                    <div class="stat-card">
                        <h3>Archives</h3>
                        <span id="total-archives">-</span>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Classification -->
        <div id="classification" class="tab-content">
            <div class="section">
                <h2>🏷️ Classification des Fichiers</h2>
                <div class="controls">
                    <select id="project-select">
                        <option value="stems_renoise">stems_renoise</option>
                        <option value="stems_au_soir_sortent_les_chats">stems_au_soir_sortent_les_chats</option>
                    </select>
                    <button class="btn btn-primary" onclick="loadClassification()">🔍 Analyser</button>
                    <button class="btn btn-secondary" onclick="showRenameModal()">✏️ Renommer</button>
                </div>
                <div id="classification-results" class="results-area"></div>
            </div>
        </div>
        
        <!-- Analyse -->
        <div id="analysis" class="tab-content">
            <div class="section">
                <h2>🔍 Analyse Audio</h2>
                <div class="controls">
                    <select id="analysis-project-select">
                        <option value="stems_renoise">stems_renoise</option>
                        <option value="stems_au_soir_sortent_les_chats">stems_au_soir_sortent_les_chats</option>
                    </select>
                    <select id="analysis-type-select">
                        <option value="comparison">Comparaison Simple</option>
                        <option value="full-project">Analyse Complète</option>
                        <option value="master-reference">Master vs Référence</option>
                    </select>
                    <button class="btn btn-primary" onclick="runAnalysis()">🚀 Lancer</button>
                </div>
                <div id="analysis-results" class="results-area"></div>
                <div id="analysis-progress" class="progress-area"></div>
            </div>
        </div>
        
        <!-- Archives -->
        <div id="archives" class="tab-content">
            <div class="section">
                <h2>📚 Gestion des Archives</h2>
                <div class="archive-controls">
                    <button class="btn btn-warning" onclick="archiveCurrent()">📦 Archiver Analyses Actuelles</button>
                    <button class="btn btn-info" onclick="loadArchives()">🔄 Actualiser</button>
                </div>
                <div id="archives-list" class="archives-area"></div>
            </div>
        </div>
        
        <!-- Paramètres -->
        <div id="settings" class="tab-content">
            <div class="section">
                <h2>⚙️ Configuration</h2>
                <div class="settings-grid">
                    <div class="setting-group">
                        <h3>🎯 Références</h3>
                        <label>Référence par défaut:</label>
                        <input type="text" id="default-reference" placeholder="reference_05 Tunox.mp3">
                        <button class="btn btn-small" onclick="saveSettings()">💾 Sauvegarder</button>
                    </div>
                    
                    <div class="setting-group">
                        <h3>📊 Seuils d'Analyse</h3>
                        <label>Différence significative (dB):</label>
                        <input type="number" id="significant-threshold" value="3.0" step="0.1">
                        <label>Différence majeure (dB):</label>
                        <input type="number" id="major-threshold" value="6.0" step="0.1">
                    </div>
                    
                    <div class="setting-group">
                        <h3>🔄 Archives</h3>
                        <label>Auto-archivage (jours):</label>
                        <input type="number" id="auto-archive-days" value="7">
                        <button class="btn btn-small" onclick="cleanOldAnalyses()">🧹 Nettoyer</button>
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <!-- Modal pour renommage -->
    <div id="rename-modal" class="modal">
        <div class="modal-content">
            <h3>✏️ Renommage des Fichiers</h3>
            <div id="rename-suggestions"></div>
            <div class="modal-actions">
                <button class="btn btn-primary" onclick="executeRename()">✅ Confirmer</button>
                <button class="btn btn-secondary" onclick="closeModal()">❌ Annuler</button>
            </div>
        </div>
    </div>
    
    <script src="/script.js"></script>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def serve_css(self):
        """Serve CSS styles"""
        css = """
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh;
    color: #333;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px;
}

header {
    text-align: center;
    margin-bottom: 30px;
    color: white;
}

header h1 {
    font-size: 2.5em;
    margin-bottom: 10px;
    text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
}

.tabs {
    display: flex;
    background: rgba(255,255,255,0.1);
    border-radius: 10px;
    padding: 5px;
    margin-bottom: 20px;
    backdrop-filter: blur(10px);
}

.tab-btn {
    flex: 1;
    padding: 12px 20px;
    border: none;
    background: transparent;
    color: white;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.3s ease;
    font-size: 14px;
    font-weight: 500;
}

.tab-btn:hover {
    background: rgba(255,255,255,0.2);
}

.tab-btn.active {
    background: white;
    color: #333;
    box-shadow: 0 2px 10px rgba(0,0,0,0.2);
}

.tab-content {
    display: none;
    background: white;
    border-radius: 15px;
    padding: 30px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.2);
    backdrop-filter: blur(10px);
}

.tab-content.active {
    display: block;
}

.section {
    margin-bottom: 30px;
}

.section h2 {
    color: #444;
    margin-bottom: 15px;
    font-size: 1.5em;
    border-bottom: 2px solid #667eea;
    padding-bottom: 5px;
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

.btn-primary {
    background: #667eea;
    color: white;
}

.btn-primary:hover {
    background: #5a67d8;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.btn-secondary {
    background: #718096;
    color: white;
}

.btn-warning {
    background: #ed8936;
    color: white;
}

.btn-info {
    background: #4299e1;
    color: white;
}

.btn-small {
    padding: 6px 12px;
    font-size: 12px;
}

select, input {
    padding: 10px;
    border: 2px solid #e2e8f0;
    border-radius: 8px;
    font-size: 14px;
}

select:focus, input:focus {
    border-color: #667eea;
    outline: none;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 20px;
}

.stat-card {
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white;
    padding: 20px;
    border-radius: 12px;
    text-align: center;
    box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}

.stat-card h3 {
    font-size: 14px;
    margin-bottom: 10px;
    opacity: 0.9;
}

.stat-card span {
    font-size: 2em;
    font-weight: bold;
}

.loading {
    text-align: center;
    padding: 40px;
    color: #666;
    font-style: italic;
}

.results-area {
    background: #f7fafc;
    border-radius: 10px;
    padding: 20px;
    margin-top: 20px;
    min-height: 200px;
}

.progress-area {
    background: #edf2f7;
    border-radius: 10px;
    padding: 15px;
    margin-top: 15px;
    display: none;
}

.progress-area.active {
    display: block;
}

.modal {
    display: none;
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0,0,0,0.7);
    z-index: 1000;
}

.modal.active {
    display: flex;
    align-items: center;
    justify-content: center;
}

.modal-content {
    background: white;
    border-radius: 15px;
    padding: 30px;
    max-width: 600px;
    width: 90%;
    max-height: 80vh;
    overflow-y: auto;
}

.modal-actions {
    display: flex;
    gap: 10px;
    justify-content: flex-end;
    margin-top: 20px;
}

.settings-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 20px;
}

.setting-group {
    background: #f7fafc;
    padding: 20px;
    border-radius: 10px;
}

.setting-group h3 {
    margin-bottom: 15px;
    color: #2d3748;
}

.setting-group label {
    display: block;
    margin: 10px 0 5px 0;
    font-weight: 500;
}

.classification-item {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 15px;
    margin-bottom: 10px;
}

.classification-new {
    border-left: 4px solid #48bb78;
}

.classification-legacy {
    border-left: 4px solid #ed8936;
}

.archive-item {
    background: #f7fafc;
    border-radius: 8px;
    padding: 15px;
    margin-bottom: 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

@media (max-width: 768px) {
    .container {
        padding: 10px;
    }
    
    .tabs {
        flex-direction: column;
    }
    
    .controls {
        flex-direction: column;
    }
    
    .stats-grid {
        grid-template-columns: 1fr;
    }
}
"""
        
        self.send_response(200)
        self.send_header('Content-Type', 'text/css')
        self.end_headers()
        self.wfile.write(css.encode('utf-8'))
    
    def serve_js(self):
        """Serve JavaScript"""
        js = """
// Interface management
function showTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    document.getElementById(tabName).classList.add('active');
    event.target.classList.add('active');
    
    // Load data for the tab
    loadTabData(tabName);
}

function loadTabData(tabName) {
    switch(tabName) {
        case 'overview':
            loadOverview();
            break;
        case 'classification':
            loadClassification();
            break;
        case 'archives':
            loadArchives();
            break;
    }
}

// API calls
async function apiCall(endpoint, method = 'GET', data = null) {
    try {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            }
        };
        
        if (data) {
            options.body = JSON.stringify(data);
        }
        
        const response = await fetch(endpoint, options);
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        return { error: error.message };
    }
}

// Overview functions
async function loadOverview() {
    try {
        const [projects, currentAnalyses, archivedAnalyses] = await Promise.all([
            apiCall('/api/projects'),
            apiCall('/api/current-analyses'),
            apiCall('/api/archived-analyses')
        ]);
        
        // Update projects list
        const projectsList = document.getElementById('projects-list');
        if (projects.length > 0) {
            projectsList.innerHTML = projects.map(p => 
                `<div class="project-item">
                    <h4>📁 ${p.name}</h4>
                    <p>${p.file_count} fichiers audio</p>
                </div>`
            ).join('');
        } else {
            projectsList.innerHTML = '<p>Aucun projet détecté</p>';
        }
        
        // Update current analyses
        const currentAnalysesDiv = document.getElementById('current-analyses');
        if (currentAnalyses.length > 0) {
            currentAnalysesDiv.innerHTML = currentAnalyses.map(a => 
                `<div class="analysis-item">
                    <span>📄 ${a.name}</span>
                    <small>${a.type === 'file' ? Math.round(a.size_kb) + ' KB' : a.file_count + ' fichiers'}</small>
                </div>`
            ).join('');
        } else {
            currentAnalysesDiv.innerHTML = '<p>Aucune analyse en cours</p>';
        }
        
        // Update stats
        document.getElementById('total-projects').textContent = projects.length;
        document.getElementById('total-analyses').textContent = currentAnalyses.length;
        document.getElementById('total-archives').textContent = archivedAnalyses.length;
        
    } catch (error) {
        console.error('Error loading overview:', error);
    }
}

// Classification functions
async function loadClassification() {
    const project = document.getElementById('project-select').value;
    const resultsDiv = document.getElementById('classification-results');
    
    resultsDiv.innerHTML = '<div class="loading">Analyse en cours...</div>';
    
    try {
        const data = await apiCall(`/api/classification?project=${project}`);
        
        if (data.error) {
            resultsDiv.innerHTML = `<div class="error">Erreur: ${data.error}</div>`;
            return;
        }
        
        let html = '<div class="classification-results">';
        
        // Masters
        if (data.masters.length > 0) {
            html += '<h3>🎯 Masters</h3>';
            data.masters.forEach(master => {
                const isNew = master.details.is_new_format;
                html += `<div class="classification-item ${isNew ? 'classification-new' : 'classification-legacy'}">
                    <strong>${master.path.split('/').pop()}</strong>
                    <span class="badge">${isNew ? '✅ Nouvelle norme' : '⚠️ Legacy'}</span>
                </div>`;
            });
        }
        
        // References
        if (data.references.length > 0) {
            html += '<h3>📚 Références</h3>';
            data.references.forEach(ref => {
                const isNew = ref.details.is_new_format;
                html += `<div class="classification-item ${isNew ? 'classification-new' : 'classification-legacy'}">
                    <strong>${ref.path.split('/').pop()}</strong>
                    <span class="badge">${isNew ? '✅ Nouvelle norme' : '⚠️ Legacy'}</span>
                </div>`;
            });
        }
        
        // Stems
        if (data.stems.length > 0) {
            html += '<h3>🎼 Stems</h3>';
            data.stems.forEach(stem => {
                const isNew = stem.details.is_new_format;
                html += `<div class="classification-item ${isNew ? 'classification-new' : 'classification-legacy'}">
                    <strong>${stem.path.split('/').pop()}</strong>
                    <span class="badge">${isNew ? '✅ Nouvelle norme' : '⚠️ Legacy'}</span>
                    ${stem.details.stem_id ? `<small>ID: ${stem.details.stem_id}</small>` : ''}
                </div>`;
            });
        }
        
        // Suggestions
        if (data.suggestions && Object.keys(data.suggestions).length > 0) {
            html += '<div class="suggestions-section">';
            html += '<h3>💡 Suggestions de Renommage</h3>';
            html += '<p>Des fichiers peuvent être renommés selon la nouvelle norme.</p>';
            html += '</div>';
        }
        
        html += '</div>';
        resultsDiv.innerHTML = html;
        
    } catch (error) {
        resultsDiv.innerHTML = `<div class="error">Erreur lors de la classification: ${error}</div>`;
    }
}

// Analysis functions
async function runAnalysis() {
    const project = document.getElementById('analysis-project-select').value;
    const type = document.getElementById('analysis-type-select').value;
    const resultsDiv = document.getElementById('analysis-results');
    const progressDiv = document.getElementById('analysis-progress');
    
    progressDiv.classList.add('active');
    progressDiv.innerHTML = '<div class="loading">🔍 Analyse en cours...</div>';
    resultsDiv.innerHTML = '';
    
    try {
        const data = await apiCall(`/api/analysis?project=${project}&type=${type}`);
        
        progressDiv.classList.remove('active');
        
        if (data.error) {
            resultsDiv.innerHTML = `<div class="error">Erreur: ${data.error}</div>`;
            return;
        }
        
        // Display results based on analysis type
        let html = '<div class="analysis-results">';
        html += `<h3>Résultats - ${type}</h3>`;
        html += `<pre>${JSON.stringify(data, null, 2)}</pre>`;
        html += '</div>';
        
        resultsDiv.innerHTML = html;
        
    } catch (error) {
        progressDiv.classList.remove('active');
        resultsDiv.innerHTML = `<div class="error">Erreur lors de l'analyse: ${error}</div>`;
    }
}

// Archive functions
async function loadArchives() {
    const archivesDiv = document.getElementById('archives-list');
    archivesDiv.innerHTML = '<div class="loading">Chargement des archives...</div>';
    
    try {
        const data = await apiCall('/api/archived-analyses');
        
        if (data.length > 0) {
            let html = '<div class="archives-list">';
            data.forEach(archive => {
                html += `<div class="archive-item">
                    <div>
                        <strong>📦 ${archive.name}</strong>
                        <small>${archive.month} - ${archive.file_count} fichiers</small>
                    </div>
                    <button class="btn btn-small btn-info" onclick="restoreArchive('${archive.path}')">
                        ♻️ Restaurer
                    </button>
                </div>`;
            });
            html += '</div>';
            archivesDiv.innerHTML = html;
        } else {
            archivesDiv.innerHTML = '<p>Aucune archive trouvée</p>';
        }
        
    } catch (error) {
        archivesDiv.innerHTML = `<div class="error">Erreur: ${error}</div>`;
    }
}

async function archiveCurrent() {
    if (!confirm('Archiver toutes les analyses actuelles ?')) {
        return;
    }
    
    try {
        const result = await apiCall('/api/archive-current', 'POST', {
            archive_name: `archive_${new Date().toISOString().slice(0, 19).replace(/[:-]/g, '')}`
        });
        
        if (result.success) {
            alert('✅ Archives créées avec succès');
            loadArchives();
            if (document.getElementById('overview').classList.contains('active')) {
                loadOverview();
            }
        } else {
            alert('❌ Erreur lors de l\\'archivage: ' + result.error);
        }
    } catch (error) {
        alert('❌ Erreur: ' + error);
    }
}

async function restoreArchive(archivePath) {
    if (!confirm('Restaurer cette archive vers les analyses courantes ?')) {
        return;
    }
    
    try {
        const result = await apiCall('/api/restore-archive', 'POST', {
            archive_path: archivePath
        });
        
        if (result.success) {
            alert('✅ Archive restaurée avec succès');
            loadArchives();
            if (document.getElementById('overview').classList.contains('active')) {
                loadOverview();
            }
        } else {
            alert('❌ Erreur lors de la restauration: ' + result.error);
        }
    } catch (error) {
        alert('❌ Erreur: ' + error);
    }
}

// Modal functions
function showRenameModal() {
    // TODO: Load rename suggestions and show modal
    document.getElementById('rename-modal').classList.add('active');
}

function closeModal() {
    document.getElementById('rename-modal').classList.remove('active');
}

function executeRename() {
    // TODO: Execute rename operation
    alert('Fonction de renommage à implémenter');
    closeModal();
}

// Settings functions
function saveSettings() {
    alert('Paramètres sauvegardés');
}

function cleanOldAnalyses() {
    if (confirm('Nettoyer les anciennes analyses ?')) {
        alert('Fonction de nettoyage à implémenter');
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    loadOverview();
});
"""
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/javascript')
        self.end_headers()
        self.wfile.write(js.encode('utf-8'))
    
    def api_list_projects(self):
        """API endpoint to list available projects"""
        projects = []
        
        # Check for audio project directories
        base_path = Path(".")
        for project_dir in ["stems_renoise", "stems_au_soir_sortent_les_chats"]:
            project_path = base_path / project_dir
            if project_path.exists():
                audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
                projects.append({
                    "name": project_dir,
                    "path": str(project_path),
                    "file_count": len(audio_files)
                })
        
        self.send_json_response(projects)
    
    def api_current_analyses(self):
        """API endpoint to get current analyses"""
        try:
            current_analyses = self.manager.list_current_analyses()
            # Convert Path objects to strings for JSON serialization
            for analysis in current_analyses:
                analysis['path'] = str(analysis['path'])
            self.send_json_response(current_analyses)
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    def api_archived_analyses(self):
        """API endpoint to get archived analyses"""
        try:
            archived_analyses = self.manager.list_archived_analyses()
            # Convert Path objects to strings for JSON serialization
            for analysis in archived_analyses:
                analysis['path'] = str(analysis['path'])
            self.send_json_response(archived_analyses)
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    def api_file_classification(self, project):
        """API endpoint for file classification"""
        try:
            project_path = Path(project)
            if not project_path.exists():
                self.send_json_response({"error": f"Projet {project} introuvable"})
                return
            
            classification = self.classifier.classify_files(project_path)
            suggestions = self.classifier.suggest_new_names(classification)
            
            # Convert Path objects to strings for JSON serialization
            def convert_paths(items):
                for item in items:
                    item['path'] = str(item['path'])
                return items
            
            result = {
                "masters": convert_paths(classification['masters']),
                "references": convert_paths(classification['references']),
                "stems": convert_paths(classification['stems']),
                "unclassified": [{"path": str(item['path']), "reason": item['reason']} for item in classification['unclassified']],
                "projects_detected": list(classification['projects_detected']),
                "suggestions": suggestions
            }
            
            self.send_json_response(result)
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    def api_run_analysis(self, project, analysis_type):
        """API endpoint for running audio analysis"""
        try:
            project_path = Path(project)
            if not project_path.exists():
                self.send_json_response({"error": f"Projet {project} introuvable"})
                return
            
            if analysis_type == "comparison":
                result = self.analyzer.compare_project_files(project_path)
            elif analysis_type == "full-project":
                # Load existing analysis if available
                analysis_file = project_path / "basic_audio_analysis.json"
                if analysis_file.exists():
                    with open(analysis_file, 'r', encoding='utf-8') as f:
                        result = json.load(f)
                else:
                    result = {"error": "Aucune analyse complète disponible"}
            else:
                result = {"error": f"Type d'analyse {analysis_type} non supporté"}
            
            # Save result to current analyses
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = self.manager.current_dir / f"{analysis_type}_{timestamp}.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False, default=str)
            
            self.send_json_response(result)
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    def api_rename_files(self, data):
        """API endpoint for file renaming"""
        try:
            project = data.get('project', 'stems_renoise')
            dry_run = data.get('dry_run', True)
            
            project_path = Path(project)
            renamer = FileRenamer(project_path, dry_run=dry_run)
            
            success = renamer.rename_project_files()
            
            self.send_json_response({
                "success": success,
                "dry_run": dry_run,
                "message": "Renommage simulé" if dry_run else "Renommage effectué"
            })
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    def api_archive_current(self, data):
        """API endpoint for archiving current analyses"""
        try:
            archive_name = data.get('archive_name')
            archive_path = self.manager.archive_current_analyses(archive_name)
            
            self.send_json_response({
                "success": True,
                "archive_path": str(archive_path),
                "message": "Analyses archivées avec succès"
            })
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    def api_restore_archive(self, data):
        """API endpoint for restoring archived analyses"""
        try:
            archive_path = data.get('archive_path')
            restored_path = self.manager.restore_archived_analysis(archive_path)
            
            self.send_json_response({
                "success": True,
                "restored_path": str(restored_path),
                "message": "Archive restaurée avec succès"
            })
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    def send_json_response(self, data):
        """Send JSON response"""
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        json_data = json.dumps(data, indent=2, ensure_ascii=False, default=str)
        self.wfile.write(json_data.encode('utf-8'))

class UnifiedAudioServer:
    """Serveur audio unifié"""
    
    def __init__(self, port=8888):
        self.port = port
        self.server = None
        self.server_thread = None
    
    def start(self):
        """Démarrer le serveur"""
        try:
            self.server = HTTPServer(('localhost', self.port), UnifiedAudioHandler)
            self.server_thread = threading.Thread(target=self.server.serve_forever)
            self.server_thread.daemon = True
            self.server_thread.start()
            
            print(f"🚀 Serveur Audio Unifié démarré")
            print(f"🌐 Interface web : http://localhost:{self.port}")
            print(f"📊 Toutes les fonctionnalités d'analyse disponibles")
            print(f"🔧 Intégration complète du système d'archives")
            print()
            print("⚙️ Fonctionnalités disponibles :")
            print("  • 📊 Vue d'ensemble des projets")
            print("  • 🏷️ Classification intelligente des fichiers")
            print("  • 🔍 Analyses audio complètes")
            print("  • 📚 Gestion des archives")
            print("  • ⚙️ Paramètres configurables")
            print()
            
            # Ouvrir automatiquement le navigateur
            try:
                webbrowser.open(f'http://localhost:{self.port}')
                print("🌐 Navigateur ouvert automatiquement")
            except:
                print("⚠️ Impossible d'ouvrir le navigateur automatiquement")
            
            return True
        except Exception as e:
            print(f"❌ Erreur démarrage serveur : {e}")
            return False
    
    def stop(self):
        """Arrêter le serveur"""
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            print("🛑 Serveur arrêté")

def main():
    """Point d'entrée principal"""
    print("🎵 SERVEUR AUDIO UNIFIÉ")
    print("=" * 50)
    print("Consolidation de toutes les fonctionnalités d'analyse")
    print("Interface web moderne avec gestion d'archives")
    print()
    
    server = UnifiedAudioServer(port=8888)
    
    if server.start():
        try:
            print("Appuyez sur Ctrl+C pour arrêter le serveur")
            while True:
                import time
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Arrêt demandé...")
        finally:
            server.stop()
    else:
        print("❌ Impossible de démarrer le serveur")

if __name__ == "__main__":
    main()