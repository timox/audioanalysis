#!/usr/bin/env python3
"""
Test simple du dashboard sans serveur
"""
import json
from pathlib import Path

def main():
    print("🧪 TEST DU DASHBOARD - DONNÉES DISPONIBLES")
    print("=" * 60)
    
    # Vérifier les fichiers JSON
    project_path = Path("stems_renoise")
    json_files = list(project_path.glob("*.json"))
    
    print(f"📊 Fichiers JSON trouvés: {len(json_files)}")
    print()
    
    # Analyser quelques fichiers
    for i, json_file in enumerate(json_files[:5]):
        print(f"📄 {i+1}. {json_file.name}")
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Déterminer le type de rapport
            if 'comparison_results' in data:
                print("   🔄 Type: Rapport de comparaison")
                if 'band_analysis' in data['comparison_results']:
                    bands = data['comparison_results']['band_analysis']
                    print(f"   📊 Bandes analysées: {len(bands)}")
            elif 'project_summary' in data:
                print("   📁 Type: Rapport de projet")
                if 'total_files' in data['project_summary']:
                    total = data['project_summary']['total_files']
                    print(f"   📈 Fichiers analysés: {total}")
            elif 'files_analysis' in data:
                print("   📋 Type: Analyse basique")
                files = data['files_analysis']
                print(f"   📈 Fichiers analysés: {len(files)}")
            else:
                print("   ❓ Type: Inconnu")
                print(f"   🔑 Clés principales: {list(data.keys())[:3]}")
            
        except Exception as e:
            print(f"   ❌ Erreur: {e}")
        print()
    
    print("🎯 WORKFLOW DASHBOARD:")
    print("1. Générer un rapport : python3 basic_audio_analysis.py stems_renoise/")
    print("2. Lancer le dashboard : python3 launch_dashboard_direct.py")
    print("3. Uploader le JSON dans l'interface web")
    print()
    
    print("🔗 URLs disponibles:")
    print("- Dashboard principal: http://localhost:8501")
    print("- Docs: https://docs.streamlit.io/")

if __name__ == "__main__":
    main()