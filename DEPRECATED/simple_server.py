#!/usr/bin/env python3
"""
Serveur simple pour tester le dashboard
"""
from flask import Flask, jsonify, send_from_directory
import os
from pathlib import Path

app = Flask(__name__)

@app.route('/')
def index():
    return send_from_directory('.', 'simple_dashboard.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

@app.route('/api/projects')
def get_projects():
    """Retourne les projets disponibles"""
    base_dir = Path('.')
    projects = []
    
    for item in base_dir.iterdir():
        if item.is_dir() and item.name.startswith('stems_'):
            audio_files = list(item.glob('*.wav')) + list(item.glob('*.mp3'))
            if audio_files:
                projects.append({
                    'id': item.name,
                    'name': item.name,
                    'path': str(item.absolute()),
                    'file_count': len(audio_files)
                })
    
    return jsonify({'projects': projects})

@app.route('/api/project/<project_id>/files')
def get_project_files(project_id):
    """Retourne les fichiers d'un projet"""
    project_path = Path('.') / project_id
    
    if not project_path.exists():
        return jsonify({'error': 'Projet non trouvé'}), 404
    
    files = []
    for ext in ['*.wav', '*.mp3', '*.flac']:
        for file_path in project_path.glob(ext):
            file_info = {
                'name': file_path.name,
                'path': str(file_path),
                'size': file_path.stat().st_size,
                'type': 'audio'
            }
            
            # Déterminer le type suggéré
            name_lower = file_path.name.lower()
            if 'master' in name_lower:
                file_info['suggested_type'] = 'master'
            elif 'reference' in name_lower or 'ref' in name_lower:
                file_info['suggested_type'] = 'reference'
            else:
                file_info['suggested_type'] = 'stem'
            
            files.append(file_info)
    
    return jsonify({'files': files})

@app.route('/api/analysis/start', methods=['POST'])
def start_analysis():
    """Simulation d'analyse"""
    return jsonify({
        'analysis_id': 'test-123',
        'status': 'started',
        'message': 'Analyse simulée démarrée'
    })

if __name__ == '__main__':
    print("🎵 Serveur de test Audio Analysis")
    print("Démarrage sur http://localhost:5000")
    app.run(debug=True, port=5000)