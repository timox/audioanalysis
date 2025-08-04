#!/usr/bin/env python3
"""
Backend Flask pour l'interface Audio Analysis
Connecte l'interface web au système réel
"""
import os
import json
import threading
import time
import subprocess
import uuid
from datetime import datetime
from pathlib import Path
from flask import Flask, request, jsonify, render_template_string, send_from_directory
from flask_socketio import SocketIO, emit
from flask_cors import CORS

app = Flask(__name__)
app.config['SECRET_KEY'] = 'audio_analysis_secret_key'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Variables globales
current_analyses = {}  # Stockage des analyses en cours
base_directory = Path("/home/timo/audio_analysis")

class AnalysisManager:
    def __init__(self):
        self.analyses = {}
        
    def start_analysis(self, analysis_id, analysis_type, project_path, files):
        """Démarre une analyse en arrière-plan"""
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
        
        # Démarrer l'analyse dans un thread séparé
        thread = threading.Thread(target=self._run_analysis, args=(analysis_id,))
        thread.daemon = True
        thread.start()
        
        return analysis
    
    def _run_analysis(self, analysis_id):
        """Exécute l'analyse réelle"""
        analysis = self.analyses[analysis_id]
        
        try:
            # Rester dans le répertoire des scripts (/home/timo/audio_analysis)
            # Les fichiers du projet seront référencés par chemin absolu
            
            # Construire la commande selon le type d'analyse
            cmd = self._build_command(analysis)
            
            if not cmd:
                self._update_analysis(analysis_id, 'error', 100, "Type d'analyse non supporté")
                return
            
            self._update_analysis(analysis_id, 'running', 10, f"Lancement: {' '.join(cmd)}")
            
            # Exécuter la commande en temps réel
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                universal_newlines=True,
                bufsize=1
            )
            
            # Lire la sortie en temps réel
            stdout_lines = []
            stderr_lines = []
            progress = 0
            
            while True:
                # Lire ligne par ligne
                output = process.stdout.readline()
                if output == '' and process.poll() is not None:
                    break
                
                if output:
                    stdout_lines.append(output.strip())
                    
                    # Parser la sortie pour déterminer le progrès
                    progress_keywords = ['loading', 'analyzing', 'processing', 'computing', 'generating', 'saving']
                    for i, keyword in enumerate(progress_keywords):
                        if keyword.lower() in output.lower():
                            progress = min(10 + (i * 15), 95)
                            self._update_analysis(analysis_id, 'running', progress, output.strip())
                            break
                    
                    # Si pas de keyword trouvé, progression générique
                    if len(stdout_lines) % 5 == 0:  # Tous les 5 logs
                        progress = min(progress + 5, 95)
                        self._update_analysis(analysis_id, 'running', progress, output.strip())
            
            # Récupérer les erreurs
            stderr = process.stderr.read()
            stdout = '\n'.join(stdout_lines)
            
            if process.returncode == 0:
                # Succès
                result_file = self._find_result_file(analysis)
                self._update_analysis(analysis_id, 'completed', 100, "Analyse terminée avec succès")
                self.analyses[analysis_id]['result_file'] = result_file
            else:
                # Erreur
                self._update_analysis(analysis_id, 'error', 100, f"Erreur: {stderr}")
                
        except Exception as e:
            self._update_analysis(analysis_id, 'error', 100, f"Exception: {str(e)}")
    
    def _build_command(self, analysis):
        """Construit la commande à exécuter selon le type d'analyse"""
        analysis_type = analysis['type']
        files = analysis['files']
        project_path = Path(analysis['project_path'])
        
        if analysis_type == 'comparison':
            # Comparaison Master/Référence
            master = files.get('master')
            references = files.get('references', [])
            if master and references:
                master_path = str(project_path / master)
                ref_path = str(project_path / references[0])
                return ['python3', 'advanced_comparison_analyzer.py', master_path, ref_path]
        
        elif analysis_type == 'stems':
            # Analyse des stems
            stems = files.get('stems', [])
            if stems:
                stem_paths = [str(project_path / stem) for stem in stems]
                return ['python3', 'stems_analyzer.py'] + stem_paths
        
        elif analysis_type == 'mastering':
            # Stems vers Master
            master = files.get('master')
            stems = files.get('stems', [])
            if master and stems:
                master_path = str(project_path / master)
                stem_paths = [str(project_path / stem) for stem in stems]
                return ['python3', 'mastering_analyzer.py', master_path] + stem_paths
        
        elif analysis_type == 'multiref':
            # Multi-références
            master = files.get('master')
            references = files.get('references', [])
            if master and len(references) >= 2:
                master_path = str(project_path / master)
                ref_paths = [str(project_path / ref) for ref in references]
                return ['python3', 'multi_reference_analyzer.py', master_path] + ref_paths
        
        elif analysis_type == 'full':
            # Analyse complète du projet
            return ['python3', 'ultimate_audio_launcher.py']
        
        return None
    
    def _find_result_file(self, analysis):
        """Trouve le fichier de résultat généré"""
        # Chercher les fichiers JSON récents
        json_files = list(Path('.').glob('*.json'))
        if json_files:
            # Retourner le plus récent
            return max(json_files, key=lambda f: f.stat().st_mtime)
        return None
    
    def _update_analysis(self, analysis_id, status, progress, message):
        """Met à jour le statut d'une analyse"""
        if analysis_id in self.analyses:
            self.analyses[analysis_id]['status'] = status
            self.analyses[analysis_id]['progress'] = progress
            self.analyses[analysis_id]['logs'].append({
                'timestamp': datetime.now().isoformat(),
                'message': message,
                'level': 'error' if status == 'error' else 'info'
            })
            
            # Envoyer via WebSocket
            socketio.emit('analysis_update', {
                'analysis_id': analysis_id,
                'status': status,
                'progress': progress,
                'message': message
            })

# Instance du gestionnaire d'analyses
analysis_manager = AnalysisManager()

@app.route('/')
def index():
    """Page d'accueil - sert le dashboard"""
    return send_from_directory('.', 'real_project_dashboard.html')

@app.route('/<path:filename>')
def serve_static(filename):
    """Sert les fichiers statiques"""
    return send_from_directory('.', filename)

@app.route('/api/projects', methods=['GET'])
def get_projects():
    """Retourne la liste des projets disponibles"""
    projects = []
    
    # Chercher les dossiers contenant des fichiers audio
    for item in base_directory.iterdir():
        if item.is_dir() and item.name.startswith('stems_'):
            # Compter les fichiers audio
            audio_files = list(item.glob('*.wav')) + list(item.glob('*.mp3')) + list(item.glob('*.flac'))
            if audio_files:
                projects.append({
                    'id': item.name,
                    'name': item.name,
                    'path': str(item),
                    'file_count': len(audio_files)
                })
    
    return jsonify({'projects': projects})

@app.route('/api/project/<project_id>/files', methods=['GET'])
def get_project_files(project_id):
    """Retourne les fichiers d'un projet"""
    project_path = base_directory / project_id
    
    if not project_path.exists():
        return jsonify({'error': 'Projet non trouvé'}), 404
    
    files = []
    
    # Chercher les fichiers audio
    for ext in ['*.wav', '*.mp3', '*.flac', '*.aiff']:
        for file_path in project_path.glob(ext):
            file_info = {
                'name': file_path.name,
                'path': str(file_path),
                'size': file_path.stat().st_size,
                'modified': file_path.stat().st_mtime,
                'type': 'audio'
            }
            
            # Déterminer le type de fichier selon le nom
            name_lower = file_path.name.lower()
            if 'master' in name_lower:
                file_info['suggested_type'] = 'master'
            elif 'reference' in name_lower or 'ref' in name_lower:
                file_info['suggested_type'] = 'reference'
            elif any(stem in name_lower for stem in ['kick', 'bass', 'lead', 'vocal', 'drum', 'synth', 'track']):
                file_info['suggested_type'] = 'stem'
            else:
                file_info['suggested_type'] = 'audio'
            
            files.append(file_info)
    
    return jsonify({'files': files})

@app.route('/api/analysis/start', methods=['POST'])
def start_analysis():
    """Démarre une nouvelle analyse"""
    data = request.json
    
    analysis_id = str(uuid.uuid4())
    analysis_type = data.get('type')
    project_id = data.get('project', {}).get('id')
    files = data.get('files', {})
    
    # Validation
    if not analysis_type or not project_id:
        return jsonify({'error': 'Type d\'analyse et projet requis'}), 400
    
    project_path = base_directory / project_id
    if not project_path.exists():
        return jsonify({'error': 'Projet non trouvé'}), 404
    
    # Démarrer l'analyse
    analysis = analysis_manager.start_analysis(
        analysis_id, 
        analysis_type, 
        str(project_path), 
        files
    )
    
    return jsonify({
        'analysis_id': analysis_id,
        'status': 'started',
        'message': 'Analyse démarrée'
    })

@app.route('/api/analysis/<analysis_id>/status', methods=['GET'])
def get_analysis_status(analysis_id):
    """Retourne le statut d'une analyse"""
    if analysis_id not in analysis_manager.analyses:
        return jsonify({'error': 'Analyse non trouvée'}), 404
    
    analysis = analysis_manager.analyses[analysis_id]
    return jsonify({
        'id': analysis_id,
        'status': analysis['status'],
        'progress': analysis['progress'],
        'logs': analysis['logs'][-10:],  # Derniers 10 logs
        'result_file': str(analysis['result_file']) if analysis['result_file'] else None
    })

@app.route('/api/analysis/<analysis_id>/logs', methods=['GET'])
def get_analysis_logs(analysis_id):
    """Retourne tous les logs d'une analyse"""
    if analysis_id not in analysis_manager.analyses:
        return jsonify({'error': 'Analyse non trouvée'}), 404
    
    analysis = analysis_manager.analyses[analysis_id]
    return jsonify({'logs': analysis['logs']})

@app.route('/api/analysis/<analysis_id>/result', methods=['GET'])
def get_analysis_result(analysis_id):
    """Retourne le résultat d'une analyse"""
    if analysis_id not in analysis_manager.analyses:
        return jsonify({'error': 'Analyse non trouvée'}), 404
    
    analysis = analysis_manager.analyses[analysis_id]
    
    if analysis['status'] != 'completed':
        return jsonify({'error': 'Analyse non terminée'}), 400
    
    if not analysis['result_file']:
        return jsonify({'error': 'Fichier de résultat non trouvé'}), 404
    
    try:
        with open(analysis['result_file'], 'r') as f:
            result_data = json.load(f)
        return jsonify(result_data)
    except Exception as e:
        return jsonify({'error': f'Erreur lecture résultat: {str(e)}'}), 500

@socketio.on('connect')
def handle_connect():
    """Client connecté via WebSocket"""
    print(f"Client connecté: {request.sid}")
    emit('connected', {'message': 'Connecté au serveur d\'analyse'})

@socketio.on('disconnect')
def handle_disconnect():
    """Client déconnecté"""
    print(f"Client déconnecté: {request.sid}")

@socketio.on('subscribe_analysis')
def handle_subscribe_analysis(data):
    """S'abonner aux mises à jour d'une analyse"""
    analysis_id = data.get('analysis_id')
    if analysis_id:
        # Envoyer le statut actuel
        if analysis_id in analysis_manager.analyses:
            analysis = analysis_manager.analyses[analysis_id]
            emit('analysis_update', {
                'analysis_id': analysis_id,
                'status': analysis['status'],
                'progress': analysis['progress'],
                'logs': analysis['logs'][-5:]  # Derniers 5 logs
            })

if __name__ == '__main__':
    print("🎵 Audio Analysis Backend Server")
    print("=" * 40)
    print(f"Base directory: {base_directory}")
    print(f"Serveur démarré sur http://localhost:5000")
    print("Endpoints disponibles:")
    print("  GET  /api/projects")
    print("  GET  /api/project/<id>/files")
    print("  POST /api/analysis/start")
    print("  GET  /api/analysis/<id>/status")
    print("  GET  /api/analysis/<id>/logs")
    print("  GET  /api/analysis/<id>/result")
    print("=" * 40)
    
    # Démarrer le serveur avec WebSocket
    socketio.run(app, debug=True, host='0.0.0.0', port=5000, allow_unsafe_werkzeug=True)