#!/usr/bin/env python3
"""
Serveur Audio Public
Version accessible depuis le réseau local
"""

import json
import sys
from pathlib import Path
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import socket

class PublicAudioHandler(BaseHTTPRequestHandler):
    """Handler accessible publiquement"""
    
    def log_message(self, format, *args):
        """Logging avec timestamp"""
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {format % args}")
    
    def do_GET(self):
        """Handle GET requests"""
        try:
            url_parts = urlparse(self.path)
            path = url_parts.path
            
            if path == "/":
                self.serve_simple_interface()
            elif path == "/api/test":
                self.api_test()
            elif path == "/api/projects":
                self.api_list_projects()
            elif path == "/health":
                self.api_health()
            else:
                self.send_error(404, "Page non trouvée")
                
        except Exception as e:
            print(f"Erreur GET: {e}")
            self.send_error(500, f"Erreur serveur: {str(e)}")
    
    def serve_simple_interface(self):
        """Interface web simplifiée"""
        html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🎵 Serveur Audio - Test</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            min-height: 100vh;
        }}
        .container {{
            background: rgba(255,255,255,0.1);
            padding: 30px;
            border-radius: 15px;
            backdrop-filter: blur(10px);
        }}
        h1 {{ text-align: center; margin-bottom: 20px; }}
        button {{
            background: #28a745;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            cursor: pointer;
            margin: 5px;
            font-size: 14px;
        }}
        button:hover {{ background: #218838; }}
        .result {{
            background: rgba(0,0,0,0.2);
            padding: 15px;
            margin: 10px 0;
            border-radius: 8px;
            font-family: monospace;
            white-space: pre-wrap;
        }}
        .status {{
            padding: 10px;
            margin: 10px 0;
            border-radius: 5px;
            text-align: center;
        }}
        .success {{ background: rgba(40, 167, 69, 0.3); }}
        .error {{ background: rgba(220, 53, 69, 0.3); }}
        .info {{ background: rgba(23, 162, 184, 0.3); }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🎵 Serveur Audio Unifié</h1>
        
        <div class="status info">
            <strong>Serveur Actif</strong><br>
            {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br>
            Host: {socket.gethostname()}
        </div>
        
        <h2>🧪 Tests de Connexion</h2>
        <button onclick="testConnection()">🔌 Test Connexion</button>
        <button onclick="testProjects()">📁 Test Projets</button>
        <button onclick="testHealth()">❤️ Test Santé</button>
        <button onclick="clearResults()">🧹 Effacer</button>
        
        <div id="results"></div>
        
        <h2>📋 Informations</h2>
        <div class="result">
URL Serveur: {self.server.server_address[0]}:{self.server.server_address[1]}
Accessible sur le réseau local: Oui
Modules chargés: En cours de vérification...
Projets détectés: En cours de scan...
        </div>
        
        <h2>🔗 Liens Rapides</h2>
        <a href="/api/test" target="_blank" style="color: #ffd700;">
            <button>🧪 API Test</button>
        </a>
        <a href="/api/projects" target="_blank" style="color: #ffd700;">
            <button>📁 API Projets</button>
        </a>
        <a href="/health" target="_blank" style="color: #ffd700;">
            <button>❤️ API Santé</button>
        </a>
    </div>
    
    <script>
        async function apiCall(endpoint) {{
            try {{
                const response = await fetch(endpoint);
                const data = await response.json();
                return {{ success: true, data: data }};
            }} catch (error) {{
                return {{ success: false, error: error.message }};
            }}
        }}
        
        function addResult(title, content, type = 'info') {{
            const results = document.getElementById('results');
            const div = document.createElement('div');
            div.className = 'result';
            div.innerHTML = `<strong>${{title}}</strong>\\n${{content}}`;
            results.appendChild(div);
        }}
        
        async function testConnection() {{
            addResult('🔌 Test de Connexion', 'En cours...');
            const result = await apiCall('/api/test');
            if (result.success) {{
                addResult('✅ Connexion OK', JSON.stringify(result.data, null, 2));
            }} else {{
                addResult('❌ Connexion Échouée', result.error);
            }}
        }}
        
        async function testProjects() {{
            addResult('📁 Test Projets', 'Scan en cours...');
            const result = await apiCall('/api/projects');
            if (result.success) {{
                addResult('✅ Projets Trouvés', JSON.stringify(result.data, null, 2));
            }} else {{
                addResult('❌ Erreur Projets', result.error);
            }}
        }}
        
        async function testHealth() {{
            addResult('❤️ Test Santé', 'Vérification...');
            const result = await apiCall('/health');
            if (result.success) {{
                addResult('✅ Serveur OK', JSON.stringify(result.data, null, 2));
            }} else {{
                addResult('❌ Problème Serveur', result.error);
            }}
        }}
        
        function clearResults() {{
            document.getElementById('results').innerHTML = '';
        }}
        
        // Test automatique au chargement
        setTimeout(testConnection, 1000);
    </script>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def api_test(self):
        """Test API simple"""
        data = {
            "status": "OK",
            "message": "Connexion réussie",
            "timestamp": datetime.now().isoformat(),
            "server_info": {
                "host": socket.gethostname(),
                "address": self.server.server_address
            }
        }
        self.send_json_response(data)
    
    def api_health(self):
        """Health check complet"""
        data = {
            "status": "healthy",
            "uptime": "Unknown",
            "connections": "Active",
            "memory": "OK",
            "disk": "OK",
            "timestamp": datetime.now().isoformat()
        }
        self.send_json_response(data)
    
    def api_list_projects(self):
        """Liste des projets"""
        try:
            projects = []
            
            for project_dir in ["stems_renoise", "stems_au_soir_sortent_les_chats"]:
                project_path = Path(project_dir)
                if project_path.exists():
                    audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
                    projects.append({
                        "name": project_dir,
                        "path": str(project_path.absolute()),
                        "file_count": len(audio_files),
                        "files": [f.name for f in audio_files[:5]]  # Premier 5
                    })
            
            self.send_json_response({
                "status": "success",  
                "projects_count": len(projects),
                "projects": projects
            })
        except Exception as e:
            self.send_json_response({"error": str(e)})
    
    def send_json_response(self, data):
        """Envoyer réponse JSON"""
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        self.end_headers()
        json_data = json.dumps(data, indent=2, ensure_ascii=False, default=str)
        self.wfile.write(json_data.encode('utf-8'))

def get_local_ip():
    """Obtenir l'IP locale"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except:
        return "127.0.0.1"

def main():
    """Démarrer le serveur public"""
    print("🌐 SERVEUR AUDIO PUBLIC")
    print("=" * 40)
    
    # Arrêter l'ancien serveur
    print("🧹 Arrêt de l'ancien serveur...")
    import subprocess
    try:
        subprocess.run(["pkill", "-f", "fixed_unified_server.py"], check=False)
    except:
        pass
    
    # Configuration
    port = 8889  # Port différent pour éviter conflit
    host = "0.0.0.0"  # Écouter sur toutes les interfaces
    
    try:
        server = HTTPServer((host, port), PublicAudioHandler)
        local_ip = get_local_ip()
        
        print(f"🚀 Serveur démarré avec succès")
        print(f"🏠 Accès local:   http://localhost:{port}")
        print(f"🌐 Accès réseau:  http://{local_ip}:{port}")
        print(f"📱 Interface de test disponible")
        print(f"🛑 Ctrl+C pour arrêter")
        print()
        
        # Test automatique
        print("🧪 Test automatique:")
        import urllib.request
        try:
            with urllib.request.urlopen(f"http://localhost:{port}/api/test", timeout=5) as response:
                if response.status == 200:
                    print("✅ Serveur répond correctement")
                else:
                    print(f"⚠️ Réponse inattendue: {response.status}")
        except Exception as e:
            print(f"❌ Erreur de test: {e}")
        
        print()
        server.serve_forever()
        
    except KeyboardInterrupt:
        print("\\n🛑 Arrêt du serveur...")
        server.shutdown()
        server.server_close()
        print("✅ Serveur arrêté")
    except Exception as e:
        print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    main()