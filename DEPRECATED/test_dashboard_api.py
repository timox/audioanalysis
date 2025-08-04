#!/usr/bin/env python3
"""
Test du dashboard réel via API
"""
import requests
import json

def test_api():
    base_url = "http://localhost:5000"
    
    print("🧪 TEST DU DASHBOARD RÉEL")
    print("=" * 50)
    
    try:
        # Test API projets
        print("📁 Test API /api/projects...")
        response = requests.get(f"{base_url}/api/projects", timeout=5)
        if response.status_code == 200:
            projects = response.json()
            print(f"✅ {len(projects)} projets détectés")
            for project in projects:
                print(f"   📂 {project['name']} ({project['file_count']} fichiers)")
        else:
            print(f"❌ Erreur {response.status_code}")
        
        print()
        
        # Test fichiers d'un projet
        if projects:
            project_id = projects[0]['name']
            print(f"📄 Test API /api/project/{project_id}/files...")
            response = requests.get(f"{base_url}/api/project/{project_id}/files", timeout=5)
            if response.status_code == 200:
                files = response.json()
                print(f"✅ {len(files)} fichiers dans {project_id}")
                for file_type, file_list in files.items():
                    print(f"   {file_type}: {len(file_list)} fichiers")
            else:
                print(f"❌ Erreur {response.status_code}")
        
        print()
        print("🌐 ACCÈS DASHBOARD:")
        print(f"🔗 Ouvrir {base_url} dans votre navigateur")
        print("📄 Interface: real_project_dashboard.html")
        
    except requests.exceptions.ConnectionError:
        print("❌ Serveur non accessible")
        print("💡 Lancez d'abord: python3 backend_server.py")
    except Exception as e:
        print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    test_api()