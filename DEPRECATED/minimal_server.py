#!/usr/bin/env python3
"""
Serveur minimal avec analyses réelles
"""
import http.server
import socketserver
import os
import json
import subprocess
import threading
import time
import uuid
from urllib.parse import urlparse, parse_qs
from datetime import datetime

# Gestionnaire global des analyses
class AnalysisManager:
    def __init__(self):
        self.analyses = {}
    
    def start_analysis(self, analysis_type, project_path, files):
        analysis_id = str(uuid.uuid4())[:8]
        
        analysis = {
            'id': analysis_id,
            'type': analysis_type,
            'project_path': project_path,
            'files': files,
            'status': 'starting',
            'progress': 0,
            'logs': [],
            'start_time': datetime.now(),
            'result_file': None
        }
        
        self.analyses[analysis_id] = analysis
        
        # Démarrer en thread
        thread = threading.Thread(target=self._run_analysis, args=(analysis_id,))
        thread.daemon = True
        thread.start()
        
        return analysis_id
    
    def _run_analysis(self, analysis_id):
        analysis = self.analyses[analysis_id]
        
        try:
            # Construire la commande
            cmd = self._build_command(analysis)
            if not cmd:
                self._update_analysis(analysis_id, 'error', 100, "Type d'analyse non supporté")
                return
            
            self._update_analysis(analysis_id, 'running', 10, f"Lancement: {' '.join(cmd[:3])}...")
            
            # Changer vers le répertoire du projet
            original_dir = os.getcwd()
            os.chdir(analysis['project_path'])
            
            # Lancer le processus
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Simuler progression (en attendant que les scripts aient des logs)
            progress_steps = [30, 50, 70, 90]
            for i, progress in enumerate(progress_steps):
                if process.poll() is None:  # Si le processus tourne encore
                    time.sleep(1)
                    self._update_analysis(analysis_id, 'running', progress, f"Traitement en cours... {progress}%")
            
            # Attendre la fin
            stdout, stderr = process.communicate()
            
            # Retourner au répertoire original
            os.chdir(original_dir)
            
            if process.returncode == 0:
                # Chercher le fichier de résultat
                result_file = self._find_result_file(analysis['project_path'])
                analysis['result_file'] = result_file
                self._update_analysis(analysis_id, 'completed', 100, "Analyse terminée avec succès")
            else:
                self._update_analysis(analysis_id, 'error', 100, f"Erreur: {stderr[:200]}")
                
        except Exception as e:
            self._update_analysis(analysis_id, 'error', 100, f"Exception: {str(e)}")
    
    def _build_command(self, analysis):
        analysis_type = analysis['type']
        files = analysis['files']
        project_path = analysis['project_path']
        
        if analysis_type == 'comparison':
            master = files.get('master')
            references = files.get('references', [])
            if master and references:
                master_path = os.path.join(project_path, master)
                ref_path = os.path.join(project_path, references[0])
                return ['python3', '../advanced_comparison_analyzer.py', master_path, ref_path]
        
        elif analysis_type == 'stems':
            stems = files.get('stems', [])
            if stems:
                stem_paths = [os.path.join(project_path, stem) for stem in stems]
                return ['python3', '../stems_analyzer.py'] + stem_paths
        
        elif analysis_type == 'full':
            return ['python3', '../ultimate_audio_launcher.py']
        
        return None
    
    def _find_result_file(self, project_path):
        """Trouve le fichier JSON le plus récent"""
        try:
            json_files = []
            for f in os.listdir(project_path):
                if f.endswith('.json'):
                    full_path = os.path.join(project_path, f)
                    json_files.append((full_path, os.path.getmtime(full_path)))
            
            if json_files:
                # Retourner le plus récent
                return max(json_files, key=lambda x: x[1])[0]
        except:
            pass
        return None
    
    def _update_analysis(self, analysis_id, status, progress, message):
        if analysis_id in self.analyses:
            self.analyses[analysis_id]['status'] = status
            self.analyses[analysis_id]['progress'] = progress
            self.analyses[analysis_id]['logs'].append({
                'timestamp': datetime.now().isoformat(),
                'message': message
            })
    
    def get_analysis(self, analysis_id):
        return self.analyses.get(analysis_id)

# Instance globale
analysis_manager = AnalysisManager()

class AudioHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            html = """
            <h1>🎵 Audio Analysis - Serveur Complet</h1>
            <p>Serveur avec analyses réelles et suivi temps réel</p>
            <h3>🚀 Interfaces Disponibles:</h3>
            <ul>
                <li><a href="/real_time_dashboard.html">📊 Dashboard Temps Réel</a> (Recommandé)</li>
                <li><a href="/simple_dashboard.html">📱 Dashboard Simple</a></li>
                <li><a href="/audio_report_viewer.html">📋 Visualiseur de Rapports</a></li>
            </ul>
            <h3>🔧 API de Test:</h3>
            <ul>
                <li><a href="/api/projects">📁 Liste des Projets</a></li>
            </ul>
            """
            self.wfile.write(html.encode())
            
        elif self.path == '/api/projects':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            # Chercher les projets
            projects = []
            for item in os.listdir('.'):
                if os.path.isdir(item) and item.startswith('stems_'):
                    audio_files = []
                    try:
                        for f in os.listdir(item):
                            if f.endswith(('.wav', '.mp3', '.flac')):
                                audio_files.append(f)
                    except:
                        pass
                    
                    projects.append({
                        'id': item,
                        'name': item,
                        'path': os.path.abspath(item),
                        'file_count': len(audio_files)
                    })
            
            response = json.dumps({'projects': projects})
            self.wfile.write(response.encode())
            
        elif self.path.startswith('/api/project/') and self.path.endswith('/files'):
            # API pour récupérer les fichiers d'un projet
            project_id = self.path.split('/')[3]
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            files = []
            project_path = os.path.join('.', project_id)
            
            if os.path.exists(project_path):
                for f in os.listdir(project_path):
                    if f.endswith(('.wav', '.mp3', '.flac')):
                        file_path = os.path.join(project_path, f)
                        try:
                            size = os.path.getsize(file_path)
                            # Déterminer le type suggéré
                            name_lower = f.lower()
                            if 'master' in name_lower:
                                suggested_type = 'master'
                            elif 'reference' in name_lower or 'ref' in name_lower:
                                suggested_type = 'reference'
                            else:
                                suggested_type = 'stem'
                            
                            files.append({
                                'name': f,
                                'path': file_path,
                                'size': size,
                                'suggested_type': suggested_type
                            })
                        except:
                            pass
            
            response = json.dumps({'files': files})
            self.wfile.write(response.encode())
            
        elif self.path.startswith('/api/analysis/') and '/status' in self.path:
            # API pour récupérer le statut d'une analyse
            analysis_id = self.path.split('/')[3]
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            analysis = analysis_manager.get_analysis(analysis_id)
            if analysis:
                response = json.dumps({
                    'status': analysis['status'],
                    'progress': analysis['progress'],
                    'logs': analysis['logs'][-5:],  # Derniers 5 logs
                    'result_file': analysis['result_file']
                })
            else:
                response = json.dumps({'error': 'Analyse non trouvée'})
            
            self.wfile.write(response.encode())
            
        else:
            super().do_GET()
    
    def do_POST(self):
        if self.path == '/api/analysis/start':
            # API pour démarrer une analyse
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                
                analysis_type = data.get('type')
                project = data.get('project', {})
                files = data.get('files', {})
                
                # Validation
                if not analysis_type or not project.get('id'):
                    self.send_response(400)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    response = json.dumps({'error': 'Type d\'analyse et projet requis'})
                    self.wfile.write(response.encode())
                    return
                
                # Construire le chemin du projet
                project_path = os.path.join('.', project['id'])
                if not os.path.exists(project_path):
                    self.send_response(404)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    response = json.dumps({'error': 'Projet non trouvé'})
                    self.wfile.write(response.encode())
                    return
                
                # Démarrer l'analyse
                analysis_id = analysis_manager.start_analysis(analysis_type, project_path, files)
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                
                response = json.dumps({
                    'analysis_id': analysis_id,
                    'status': 'started',
                    'message': f'Analyse {analysis_type} démarrée'
                })
                self.wfile.write(response.encode())
                
            except json.JSONDecodeError:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                response = json.dumps({'error': 'JSON invalide'})
                self.wfile.write(response.encode())
            
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                response = json.dumps({'error': f'Erreur serveur: {str(e)}'})
                self.wfile.write(response.encode())
        
        elif self.path == '/api/analysis/options':
            # Gestion des requêtes OPTIONS pour CORS
            self.send_response(200)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            self.end_headers()
        
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_OPTIONS(self):
        # Gestion CORS pour les requêtes préflight
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

if __name__ == "__main__":
    PORT = 5002
    print(f"🔧 Serveur HTTP Minimal")
    print(f"Port: {PORT}")
    print(f"URL: http://localhost:{PORT}")
    print("-" * 40)
    
    os.chdir('/home/timo/audio_analysis')
    
    with socketserver.TCPServer(("", PORT), AudioHandler) as httpd:
        print(f"✅ Serveur démarré sur port {PORT}")
        httpd.serve_forever()