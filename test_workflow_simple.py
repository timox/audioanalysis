#!/usr/bin/env python3
"""
Test Dashboard Simple - Nouveau port pour éviter cache
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json

class TestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        html = """<!DOCTYPE html>
<html>
<head>
    <title>Test Dashboard - Port 8896</title>
    <style>
        body { font-family: Arial; margin: 40px; background: #f0f0f0; }
        .card { 
            background: white; 
            padding: 20px; 
            margin: 10px; 
            border-radius: 8px; 
            cursor: pointer; 
            border: 2px solid #ddd;
            transition: all 0.3s;
        }
        .card:hover { border-color: #3498db; }
        .card.active { border-color: #27ae60; background: #d4edda; }
        .btn { 
            background: #3498db; 
            color: white; 
            padding: 15px 30px; 
            border: none; 
            border-radius: 5px; 
            cursor: pointer; 
            font-size: 16px;
            margin: 10px;
        }
        .btn:disabled { background: #bdc3c7; cursor: not-allowed; }
        .btn:hover:not(:disabled) { background: #2980b9; }
    </style>
</head>
<body>
    <h1>🧪 Test Dashboard - Interface Fonctionnelle</h1>
    <p>Port 8896 - Version sans cache</p>
    
    <div class="card" onclick="selectTest('test1', this)">
        <h3>🔬 Test Analyse 1</h3>
        <p>Cliquez pour sélectionner</p>
    </div>
    
    <div class="card" onclick="selectTest('test2', this)">
        <h3>🎯 Test Analyse 2</h3>
        <p>Cliquez pour sélectionner</p>
    </div>
    
    <button class="btn" id="runBtn" onclick="runTest()" disabled>🚀 Lancer Test</button>
    <button class="btn" onclick="showResult()">📊 Voir Résultat</button>
    
    <div id="result" style="margin-top: 20px; padding: 20px; background: white; border-radius: 8px; display: none;">
        <h3>✅ Test Réussi !</h3>
        <p>L'interface fonctionne correctement.</p>
    </div>

    <script>
        let selectedTest = null;
        
        function selectTest(testType, element) {
            // Désélectionner tous
            document.querySelectorAll('.card').forEach(card => {
                card.classList.remove('active');
            });
            
            // Sélectionner le nouveau
            element.classList.add('active');
            selectedTest = testType;
            
            // Activer le bouton
            document.getElementById('runBtn').disabled = false;
            document.getElementById('runBtn').textContent = '🚀 Lancer ' + testType;
            
            console.log('Sélectionné:', testType);
        }
        
        function runTest() {
            if (selectedTest) {
                alert('✅ Test lancé: ' + selectedTest);
                showResult();
            }
        }
        
        function showResult() {
            document.getElementById('result').style.display = 'block';
        }
    </script>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))

if __name__ == "__main__":
    print("🧪 Test Dashboard sur http://localhost:8896")
    try:
        server = HTTPServer(('localhost', 8896), TestHandler)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Test terminé")