#!/usr/bin/env python3
"""
Dashboard Intelligent - Utilise les analyses existantes
Évite la re-analyse et présente les données de façon lisible
"""

import json
import os
from pathlib import Path
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse
import mimetypes

class SmartDashboard:
    def __init__(self, base_dir="/home/timo/audio_analysis"):
        self.base_dir = Path(base_dir)
        self.projects = {}
        self.scan_existing_analyses()
    
    def scan_existing_analyses(self):
        """Scanner tous les JSON d'analyses existantes"""
        
        for json_file in self.base_dir.glob("**/*.json"):
            if json_file.name.startswith('.'):
                continue
                
            project_dir = json_file.parent
            project_name = project_dir.name if project_dir != self.base_dir else "root"
            
            if project_name not in self.projects:
                self.projects[project_name] = {
                    "path": str(project_dir),
                    "analyses": {},
                    "audio_files": {},
                    "last_updated": None
                }
            
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                analysis_type = json_file.stem
                self.projects[project_name]["analyses"][analysis_type] = {
                    "file": str(json_file),
                    "data": data,
                    "timestamp": datetime.fromtimestamp(json_file.stat().st_mtime)
                }
                
                # Mise à jour du timestamp du projet
                file_time = datetime.fromtimestamp(json_file.stat().st_mtime)
                if (self.projects[project_name]["last_updated"] is None or 
                    file_time > self.projects[project_name]["last_updated"]):
                    self.projects[project_name]["last_updated"] = file_time
                    
            except Exception as e:
                print(f"Erreur lecture {json_file}: {e}")
        
        # Scanner les fichiers audio
        self.scan_audio_files()
    
    def scan_audio_files(self):
        """Scanner les fichiers audio associés"""
        
        for project_name, project in self.projects.items():
            project_path = Path(project["path"])
            
            # Fichiers audio par type
            audio_types = {
                "masters": ["master.wav", "*master*.wav"],
                "references": ["reference*.mp3", "reference*.wav", "ref*.mp3"],
                "stems": ["*Track*.wav", "*_0*.wav", "*stem*.wav"]
            }
            
            for audio_type, patterns in audio_types.items():
                project["audio_files"][audio_type] = []
                
                for pattern in patterns:
                    for audio_file in project_path.glob(pattern):
                        if audio_file.is_file():
                            file_info = {
                                "name": audio_file.name,
                                "path": str(audio_file),
                                "size_mb": round(audio_file.stat().st_size / (1024*1024), 2),
                                "modified": datetime.fromtimestamp(audio_file.stat().st_mtime)
                            }
                            project["audio_files"][audio_type].append(file_info)
    
    def get_project_summary(self, project_name):
        """Résumé d'un projet avec ses analyses"""
        
        if project_name not in self.projects:
            return None
            
        project = self.projects[project_name]
        
        summary = {
            "name": project_name,
            "path": project["path"],
            "last_updated": project["last_updated"].isoformat() if project["last_updated"] else None,
            "analyses_count": len(project["analyses"]),
            "analyses_types": list(project["analyses"].keys()),
            "audio_files": {
                k: len(v) for k, v in project["audio_files"].items()
            },
            "total_audio_files": sum(len(v) for v in project["audio_files"].values())
        }
        
        # Extraire quelques metrics clés si disponibles
        if "basic_audio_analysis" in project["analyses"]:
            basic = project["analyses"]["basic_audio_analysis"]["data"]
            if "meta" in basic:
                summary["total_analyzed_files"] = basic["meta"].get("total_files", 0)
        
        return summary
    
    def get_all_projects_summary(self):
        """Résumé de tous les projets"""
        
        return {
            "projects": [self.get_project_summary(name) for name in self.projects.keys()],
            "total_projects": len(self.projects),
            "total_analyses": sum(len(p["analyses"]) for p in self.projects.values()),
            "scan_timestamp": datetime.now().isoformat()
        }
    
    def get_project_details(self, project_name):
        """Détails complets d'un projet"""
        
        if project_name not in self.projects:
            return None
            
        project = self.projects[project_name]
        
        details = {
            "summary": self.get_project_summary(project_name),
            "analyses": {},
            "audio_files": project["audio_files"]
        }
        
        # Détails de chaque analyse
        for analysis_name, analysis in project["analyses"].items():
            details["analyses"][analysis_name] = {
                "type": analysis_name,
                "file": analysis["file"],
                "timestamp": analysis["timestamp"].isoformat(),
                "data_preview": self.get_analysis_preview(analysis["data"])
            }
        
        return details
    
    def get_analysis_preview(self, data):
        """Aperçu des données d'analyse"""
        
        preview = {}
        
        if isinstance(data, dict):
            # Meta-informations
            if "meta" in data:
                preview["meta"] = data["meta"]
            
            # Compter les éléments principaux
            for key, value in data.items():
                if isinstance(value, dict):
                    preview[f"{key}_count"] = len(value)
                elif isinstance(value, list):
                    preview[f"{key}_length"] = len(value)
                else:
                    preview[key] = value
        
        return preview

class DashboardHandler(BaseHTTPRequestHandler):
    dashboard = SmartDashboard()
    
    def do_GET(self):
        """Gérer les requêtes GET"""
        
        path = urllib.parse.urlparse(self.path).path
        query = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        
        if path == "/":
            self.serve_html()
        elif path == "/api/projects":
            self.serve_json(self.dashboard.get_all_projects_summary())
        elif path.startswith("/api/project/"):
            project_name = path.split("/")[-1]
            self.serve_json(self.dashboard.get_project_details(project_name))
        elif path == "/api/rescan":
            self.dashboard.scan_existing_analyses()
            self.serve_json({"status": "rescanned", "timestamp": datetime.now().isoformat()})
        else:
            self.send_error(404)
    
    def serve_html(self):
        """Servir l'interface HTML"""
        
        html = """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Smart Audio Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', sans-serif; background: #f5f7fa; }
        .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
        .header { background: #2c3e50; color: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
        .projects-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
        .project-card { background: white; border-radius: 10px; padding: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .project-title { font-size: 1.2em; font-weight: bold; color: #2c3e50; margin-bottom: 10px; }
        .analysis-badge { display: inline-block; background: #3498db; color: white; padding: 4px 8px; border-radius: 4px; font-size: 0.8em; margin: 2px; }
        .audio-count { color: #27ae60; font-weight: bold; }
        .timestamp { color: #7f8c8d; font-size: 0.9em; }
        .btn { background: #3498db; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; margin: 5px; }
        .btn:hover { background: #2980b9; }
        .stats { display: flex; gap: 20px; margin: 20px 0; }
        .stat-box { background: white; padding: 15px; border-radius: 8px; text-align: center; flex: 1; }
        .stat-number { font-size: 2em; font-weight: bold; color: #2c3e50; }
        .stat-label { color: #7f8c8d; margin-top: 5px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎵 Smart Audio Dashboard</h1>
            <p>Analyses existantes et gestion intelligente des projets audio</p>
        </div>
        
        <div class="stats" id="stats">
            <!-- Stats chargées dynamiquement -->
        </div>
        
        <button class="btn" onclick="loadProjects()">🔄 Recharger</button>
        <button class="btn" onclick="rescanFiles()">🔍 Re-scanner</button>
        
        <div class="projects-grid" id="projects">
            <!-- Projets chargés dynamiquement -->
        </div>
    </div>

    <script>
        async function loadProjects() {
            try {
                const response = await fetch('/api/projects');
                const data = await response.json();
                
                // Afficher les stats
                document.getElementById('stats').innerHTML = `
                    <div class="stat-box">
                        <div class="stat-number">${data.total_projects}</div>
                        <div class="stat-label">Projets</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-number">${data.total_analyses}</div>
                        <div class="stat-label">Analyses</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-number">${new Date(data.scan_timestamp).toLocaleString()}</div>
                        <div class="stat-label">Dernier scan</div>
                    </div>
                `;
                
                // Afficher les projets
                const projectsHtml = data.projects.map(project => `
                    <div class="project-card">
                        <div class="project-title">${project.name}</div>
                        <div class="timestamp">Modifié: ${project.last_updated ? new Date(project.last_updated).toLocaleString() : 'Inconnu'}</div>
                        
                        <div style="margin: 10px 0;">
                            <span class="audio-count">${project.total_audio_files} fichiers audio</span>
                            <br>
                            Masters: ${project.audio_files.masters} | 
                            Références: ${project.audio_files.references} | 
                            Stems: ${project.audio_files.stems}
                        </div>
                        
                        <div>
                            ${project.analyses_types.map(type => `<span class="analysis-badge">${type}</span>`).join('')}
                        </div>
                        
                        <button class="btn" onclick="viewProject('${project.name}')">📊 Voir détails</button>
                    </div>
                `).join('');
                
                document.getElementById('projects').innerHTML = projectsHtml;
                
            } catch (error) {
                console.error('Erreur:', error);
                alert('Erreur lors du chargement des projets');
            }
        }
        
        async function rescanFiles() {
            try {
                await fetch('/api/rescan');
                loadProjects();
                alert('Re-scan terminé !');
            } catch (error) {
                console.error('Erreur:', error);
                alert('Erreur lors du re-scan');
            }
        }
        
        async function viewProject(projectName) {
            try {
                const response = await fetch(`/api/project/${projectName}`);
                const project = await response.json();
                
                alert(`Projet: ${project.summary.name}\\n` +
                      `Analyses: ${project.summary.analyses_count}\\n` +
                      `Fichiers: ${project.summary.total_audio_files}\\n` +
                      `Types d'analyses: ${project.summary.analyses_types.join(', ')}`);
                      
                // TODO: Afficher une vue détaillée
                
            } catch (error) {
                console.error('Erreur:', error);
                alert('Erreur lors du chargement du projet');
            }
        }
        
        // Charger au démarrage
        loadProjects();
    </script>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def serve_json(self, data):
        """Servir des données JSON"""
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2, ensure_ascii=False).encode('utf-8'))

if __name__ == "__main__":
    print("🎵 Smart Audio Dashboard")
    print("=======================")
    print("Scanner les analyses existantes...")
    
    dashboard = SmartDashboard()
    print(f"Trouvé {len(dashboard.projects)} projets avec analyses")
    
    for project_name, project in dashboard.projects.items():
        print(f"  📁 {project_name}: {len(project['analyses'])} analyses")
    
    print("\\nDémarrage du serveur sur http://localhost:8888")
    print("Ctrl+C pour arrêter")
    
    try:
        server = HTTPServer(('localhost', 8888), DashboardHandler)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\\n👋 Arrêt du serveur")