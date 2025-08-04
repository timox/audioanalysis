#!/usr/bin/env python3
"""
Backend pour le dashboard HTML
Permet d'exécuter les analyses depuis l'interface web
"""

import os
import json
import subprocess
import sys
from pathlib import Path
from datetime import datetime
import glob
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse
import threading

class AudioAnalysisBackend:
    """Backend pour exécuter les analyses audio"""
    
    def __init__(self, base_dir="/home/timo/audio_analysis"):
        self.base_dir = Path(base_dir)
        self.projects_dir = self.base_dir
        self.results_dir = self.base_dir / "dashboard_results"
        self.results_dir.mkdir(exist_ok=True)
        
    def scan_files(self):
        """Scanner les fichiers audio disponibles"""
        
        files = {
            "masters": [],
            "references": [],
            "stems": [],
            "projects": []
        }
        
        # Scanner les masters
        master_patterns = ["**/master.wav", "**/master*.wav", "**/*master*.wav"]
        for pattern in master_patterns:
            for file in self.projects_dir.glob(pattern):
                if file.is_file():
                    files["masters"].append(str(file.relative_to(self.projects_dir)))
        
        # Scanner les références
        ref_patterns = ["**/reference*.mp3", "**/reference*.wav", "**/ref*.wav", "**/ref*.mp3"]
        for pattern in ref_patterns:
            for file in self.projects_dir.glob(pattern):
                if file.is_file():
                    files["references"].append(str(file.relative_to(self.projects_dir)))
        
        # Scanner les projets (dossiers avec des stems)
        stem_dirs = []
        for stem_dir in self.projects_dir.iterdir():
            if stem_dir.is_dir() and stem_dir.name.startswith("stems_"):
                stem_count = len(list(stem_dir.glob("*.wav")))
                if stem_count > 5:  # Dossier avec plusieurs stems
                    files["projects"].append({
                        "name": stem_dir.name,
                        "path": str(stem_dir.relative_to(self.projects_dir)),
                        "stems_count": stem_count
                    })
        
        return files
    
    def run_comparison(self, master_path, reference_path):
        """Lancer une comparaison master vs référence"""
        
        try:
            # Chemin vers l'analyseur de comparaison
            analyzer_path = self.base_dir / "advanced_comparison_analyzer.py"
            
            if not analyzer_path.exists():
                return {"error": "Analyseur de comparaison non trouvé"}
            
            # Commande à exécuter
            cmd = [
                sys.executable, str(analyzer_path),
                str(self.base_dir / master_path),
                str(self.base_dir / reference_path)
            ]
            
            # Exécuter l'analyse
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,  # 5 minutes max
                cwd=str(self.base_dir)
            )
            
            if result.returncode != 0:
                return {"error": f"Erreur d'analyse: {result.stderr}"}
            
            # Chercher le fichier de résultat généré
            result_file = self.find_latest_comparison_result()
            
            if result_file:
                with open(result_file, 'r') as f:
                    data = json.load(f)
                return {"success": True, "data": data, "file": str(result_file)}
            else:
                return {"error": "Fichier de résultat non trouvé"}
            
        except subprocess.TimeoutExpired:
            return {"error": "Timeout - Analyse trop longue"}
        except Exception as e:
            return {"error": f"Erreur inattendue: {str(e)}"}
    
    def run_project_analysis(self, project_path):
        """Lancer une analyse complète de projet"""
        
        try:
            # Chemin vers l'analyseur de projet
            analyzer_path = self.base_dir / "analyze_project.py"
            
            if not analyzer_path.exists():
                return {"error": "Analyseur de projet non trouvé"}
            
            # Commande à exécuter
            cmd = [
                sys.executable, str(analyzer_path),
                str(self.base_dir / project_path)
            ]
            
            # Exécuter l'analyse
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600,  # 10 minutes max
                cwd=str(self.base_dir)
            )
            
            if result.returncode != 0:
                return {"error": f"Erreur d'analyse: {result.stderr}"}
            
            # Chercher le fichier de résultat généré
            result_file = self.find_latest_project_result(project_path)
            
            if result_file:
                with open(result_file, 'r') as f:
                    data = json.load(f)
                return {"success": True, "data": data, "file": str(result_file)}
            else:
                return {"error": "Fichier de résultat non trouvé"}
            
        except subprocess.TimeoutExpired:
            return {"error": "Timeout - Analyse trop longue"}
        except Exception as e:
            return {"error": f"Erreur inattendue: {str(e)}"}
    
    def find_latest_comparison_result(self):
        """Trouver le fichier de comparaison le plus récent"""
        
        patterns = [
            "*_comparison.json",
            "*_master_to_reference*.json",
            "demo_*_comparison.json"
        ]
        
        latest_file = None
        latest_time = 0
        
        for pattern in patterns:
            for file in self.base_dir.glob(pattern):
                if file.is_file():
                    mtime = file.stat().st_mtime
                    if mtime > latest_time:
                        latest_time = mtime
                        latest_file = file
        
        return latest_file
    
    def find_latest_project_result(self, project_path):
        """Trouver le fichier de résultat de projet le plus récent"""
        
        project_dir = self.base_dir / project_path
        
        patterns = [
            "complete_*.json",
            "*_analysis.json",
            "basic_audio_analysis.json"
        ]
        
        latest_file = None
        latest_time = 0
        
        for pattern in patterns:
            for file in project_dir.glob(pattern):
                if file.is_file():
                    mtime = file.stat().st_mtime
                    if mtime > latest_time:
                        latest_time = mtime
                        latest_file = file
        
        return latest_file
    
    def get_quick_metrics(self, project_path=None):
        """Obtenir des métriques rapides pour le dashboard"""
        
        metrics = {
            "total_projects": 0,
            "total_files": 0,
            "last_analysis": None,
            "issues_count": 0,
            "quality_score": 0
        }
        
        # Compter les projets
        for item in self.projects_dir.iterdir():
            if item.is_dir() and item.name.startswith("stems_"):
                metrics["total_projects"] += 1
                metrics["total_files"] += len(list(item.glob("*.wav")))
        
        # Trouver la dernière analyse
        latest_file = self.find_latest_comparison_result()
        if latest_file:
            metrics["last_analysis"] = datetime.fromtimestamp(
                latest_file.stat().st_mtime
            ).strftime("%Y-%m-%d %H:%M")
            
            # Lire les métriques du fichier
            try:
                with open(latest_file, 'r') as f:
                    data = json.load(f)
                
                if "traditional_band_comparison" in data:
                    global_analysis = data["traditional_band_comparison"]["global_analysis"]
                    metrics["quality_score"] = global_analysis.get("overall_similarity_score", 0)
                    metrics["issues_count"] = global_analysis.get("significant_differences_count", 0)
                
            except Exception:
                pass
        
        return metrics

class DashboardHandler(BaseHTTPRequestHandler):
    """Handler HTTP pour le dashboard"""
    
    def __init__(self, *args, backend=None, **kwargs):
        self.backend = backend
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        """Traiter les requêtes GET"""
        
        parsed_path = urllib.parse.urlparse(self.path)
        
        if parsed_path.path == '/api/scan':
            self.handle_scan()
        elif parsed_path.path == '/api/metrics':
            self.handle_metrics()
        elif parsed_path.path == '/api/status':
            self.handle_status()
        else:
            self.send_error(404)
    
    def do_POST(self):
        """Traiter les requêtes POST"""
        
        parsed_path = urllib.parse.urlparse(self.path)
        
        if parsed_path.path == '/api/compare':
            self.handle_compare()
        elif parsed_path.path == '/api/analyze':
            self.handle_analyze()
        else:
            self.send_error(404)
    
    def handle_scan(self):
        """Gérer le scan des fichiers"""
        
        try:
            files = self.backend.scan_files()
            self.send_json_response({"success": True, "files": files})
        except Exception as e:
            self.send_json_response({"success": False, "error": str(e)})
    
    def handle_metrics(self):
        """Gérer la récupération des métriques"""
        
        try:
            metrics = self.backend.get_quick_metrics()
            self.send_json_response({"success": True, "metrics": metrics})
        except Exception as e:
            self.send_json_response({"success": False, "error": str(e)})
    
    def handle_status(self):
        """Gérer la vérification du statut"""
        
        self.send_json_response({"success": True, "status": "ready"})
    
    def handle_compare(self):
        """Gérer la comparaison"""
        
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            master = data.get('master')
            reference = data.get('reference')
            
            if not master or not reference:
                self.send_json_response({"success": False, "error": "Master et référence requis"})
                return
            
            # Lancer la comparaison en arrière-plan
            def run_comparison():
                result = self.backend.run_comparison(master, reference)
                # Stocker le résultat pour récupération ultérieure
                with open(self.backend.results_dir / "latest_comparison.json", 'w') as f:
                    json.dump(result, f)
            
            thread = threading.Thread(target=run_comparison)
            thread.start()
            
            self.send_json_response({"success": True, "message": "Comparaison lancée"})
            
        except Exception as e:
            self.send_json_response({"success": False, "error": str(e)})
    
    def handle_analyze(self):
        """Gérer l'analyse de projet"""
        
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            project = data.get('project')
            
            if not project:
                self.send_json_response({"success": False, "error": "Projet requis"})
                return
            
            # Lancer l'analyse en arrière-plan
            def run_analysis():
                result = self.backend.run_project_analysis(project)
                # Stocker le résultat pour récupération ultérieure
                with open(self.backend.results_dir / "latest_analysis.json", 'w') as f:
                    json.dump(result, f)
            
            thread = threading.Thread(target=run_analysis)
            thread.start()
            
            self.send_json_response({"success": True, "message": "Analyse lancée"})
            
        except Exception as e:
            self.send_json_response({"success": False, "error": str(e)})
    
    def send_json_response(self, data):
        """Envoyer une réponse JSON"""
        
        response = json.dumps(data)
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        
        self.wfile.write(response.encode('utf-8'))
    
    def log_message(self, format, *args):
        """Désactiver les logs HTTP par défaut"""
        pass

def create_handler(backend):
    """Créer un handler avec le backend"""
    
    def handler(*args, **kwargs):
        return DashboardHandler(*args, backend=backend, **kwargs)
    
    return handler

def main():
    """Point d'entrée principal"""
    
    print("🚀 Démarrage du backend dashboard...")
    
    # Créer le backend
    backend = AudioAnalysisBackend()
    
    # Créer le serveur HTTP
    handler = create_handler(backend)
    server = HTTPServer(('localhost', 8080), handler)
    
    print("✅ Backend disponible sur http://localhost:8080")
    print("🔧 API endpoints:")
    print("   GET  /api/scan    - Scanner les fichiers")
    print("   GET  /api/metrics - Métriques rapides")
    print("   POST /api/compare - Lancer comparaison")
    print("   POST /api/analyze - Lancer analyse")
    print()
    print("Appuyez sur Ctrl+C pour arrêter")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Arrêt du serveur...")
        server.shutdown()

if __name__ == "__main__":
    main()