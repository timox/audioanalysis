#!/usr/bin/env python3
"""
Serveur de debug minimaliste
"""
from flask import Flask, jsonify, send_from_directory
import sys
import traceback

app = Flask(__name__)

@app.route('/')
def index():
    return """
    <h1>🎵 Audio Analysis - Debug Server</h1>
    <p>Serveur de test minimaliste</p>
    <p>Statut: ✅ Fonctionnel</p>
    <a href="/test">Test API</a><br>
    <a href="/projects">Projets</a><br>
    <a href="/simple_dashboard.html">Dashboard Simple</a>
    """

@app.route('/test')
def test():
    return jsonify({
        'status': 'OK',
        'message': 'Serveur de debug fonctionnel',
        'python_version': sys.version
    })

@app.route('/projects') 
def projects():
    try:
        import os
        projects = []
        for item in os.listdir('.'):
            if os.path.isdir(item) and item.startswith('stems_'):
                projects.append(item)
        
        return jsonify({
            'status': 'OK',
            'projects': projects,
            'count': len(projects)
        })
    except Exception as e:
        return jsonify({
            'status': 'ERROR',
            'error': str(e),
            'traceback': traceback.format_exc()
        })

@app.route('/<path:filename>')
def serve_file(filename):
    return send_from_directory('.', filename)

if __name__ == '__main__':
    print("🔧 Serveur de Debug Audio Analysis")
    print("Port: 5001 (pour éviter les conflits)")
    print("URL: http://localhost:5001")
    print("-" * 40)
    
    try:
        app.run(debug=True, port=5001, host='127.0.0.1')
    except Exception as e:
        print(f"❌ Erreur serveur: {e}")
        traceback.print_exc()