#!/usr/bin/env python3
print("Test serveur - ça marche !")
print("Si vous voyez ce message, Python fonctionne.")

# Test simple
try:
    from http.server import HTTPServer, BaseHTTPRequestHandler
    print("✅ Import HTTPServer OK")
    
    class TestHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            print("Requête reçue!")
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Hello World!")
    
    print("✅ Handler créé OK")
    
    # Test sans lancer le serveur
    print("✅ Tout semble OK pour lancer un serveur")
    
except Exception as e:
    print(f"❌ Erreur: {e}")