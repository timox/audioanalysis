#!/usr/bin/env python3
"""
Dashboard Debug - Version avec logs détaillés
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import traceback

class DebugHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        print(f"🔍 Requête reçue: {self.path}")
        try:
            html = """<!DOCTYPE html>
<html>
<head>
    <title>Dashboard Debug</title>
    <style>
        body { font-family: Arial; margin: 40px; }
        .card { background: #f0f0f0; padding: 20px; margin: 10px; cursor: pointer; border: 2px solid #ddd; }
        .card.active { border-color: #27ae60; background: #d4edda; }
        .btn { background: #3498db; color: white; padding: 15px; border: none; cursor: pointer; }
        .btn:disabled { background: #bdc3c7; }
    </style>
</head>
<body>
    <h1>🔍 Dashboard Debug</h1>
    <p>Test de l'interface cliquable</p>
    
    <div class="card" onclick="testClick('card1')">
        <h3>Carte 1</h3>
        <p>Cliquez ici - doit se surligner</p>
    </div>
    
    <div class="card" onclick="testClick('card2')">
        <h3>Carte 2</h3>
        <p>Cliquez ici - doit se surligner</p>
    </div>
    
    <button class="btn" onclick="testButton()">Test Bouton</button>
    
    <div id="log" style="margin-top: 20px; background: #f8f8f8; padding: 10px;">
        <h4>Log JavaScript:</h4>
        <div id="logContent">Prêt...</div>
    </div>

    <script>
        function log(message) {
            const logDiv = document.getElementById('logContent');
            logDiv.innerHTML += '<div>' + new Date().toLocaleTimeString() + ': ' + message + '</div>';
            console.log(message);
        }
        
        function testClick(cardName) {
            log('Clic détecté sur: ' + cardName);
            
            // Désélectionner toutes les cartes
            document.querySelectorAll('.card').forEach(card => {
                card.classList.remove('active');
                log('Carte désélectionnée');
            });
            
            // Sélectionner la carte cliquée
            event.target.closest('.card').classList.add('active');
            log('Carte ' + cardName + ' sélectionnée');
        }
        
        function testButton() {
            log('Bouton cliqué !');
            alert('✅ Bouton fonctionne !');
        }
        
        // Log au chargement
        window.onload = function() {
            log('Page chargée - JavaScript actif');
        };
        
        // Log des erreurs
        window.onerror = function(msg, url, line) {
            log('❌ ERREUR JS: ' + msg + ' ligne ' + line);
        };
    </script>
</body>
</html>"""
            
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()  
            self.wfile.write(html.encode('utf-8'))
            print("✅ Page servie avec succès")
            
        except Exception as e:
            print(f"❌ Erreur handler: {e}")
            traceback.print_exc()

if __name__ == "__main__":
    print("🔍 Dashboard Debug")
    print("==================")
    print("🚀 Démarrage sur http://localhost:8898")
    print("📝 Logs détaillés activés")
    
    try:
        server = HTTPServer(('localhost', 8898), DebugHandler)
        print("✅ Serveur créé, en attente de connexions...")
        server.serve_forever()
    except Exception as e:
        print(f"❌ Erreur serveur: {e}")
        traceback.print_exc()