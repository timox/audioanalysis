#!/usr/bin/env python3
"""
Analyseur de Projet Audio Complet
Lance toutes les analyses sur un dossier de stems + master
"""

import sys
import os
from pathlib import Path
import shutil

def analyze_audio_project(project_folder):
    """Lance l'analyse complète sur un dossier de projet"""
    
    project_path = Path(project_folder)
    
    if not project_path.exists():
        print(f"❌ Dossier introuvable: {project_folder}")
        return False
    
    print("🚀 ANALYSE COMPLÈTE DE PROJET AUDIO")
    print("=" * 50)
    print(f"📂 Dossier: {project_path.absolute()}")
    
    # 1. Vérification du contenu
    audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.aiff")) + list(project_path.glob("*.flac"))
    
    if not audio_files:
        print("❌ Aucun fichier audio trouvé (.wav, .aiff, .flac)")
        return False
    
    print(f"🎵 {len(audio_files)} fichiers audio trouvés")
    
    # Détection du master
    master_files = []
    for pattern in ['master*.wav', '*master*.wav', '*final*.wav', '*mix*.wav']:
        master_files.extend(project_path.glob(pattern))
    
    if master_files:
        print(f"🎯 Master détecté: {master_files[0].name}")
    else:
        print("⚠️ Aucun master détecté (recherche: master*.wav, *final*.wav, *mix*.wav)")
    
    # 2. Préparation de l'environnement d'analyse
    print(f"\n📋 FICHIERS À ANALYSER:")
    for i, audio_file in enumerate(audio_files, 1):
        size_mb = audio_file.stat().st_size / (1024 * 1024)
        print(f"  {i:2d}. {audio_file.name} ({size_mb:.1f} MB)")
    
    # 3. Lancement des analyses
    print(f"\n🔬 LANCEMENT DES ANALYSES...")
    
    # Change le répertoire de travail temporairement
    original_cwd = os.getcwd()
    
    try:
        # Se déplace dans le dossier du projet pour l'analyse
        os.chdir(project_path)
        
        # Lance l'analyse complète automatisée
        sys.path.insert(0, original_cwd)  # Ajoute le répertoire des scripts
        
        from auto_complete_analysis import run_auto_complete_analysis
        
        # Lance l'analyse dans le dossier courant (projet)
        results = run_auto_complete_analysis(".")
        
        if results:
            print(f"\n✅ ANALYSE TERMINÉE AVEC SUCCÈS")
            print(f"📊 Résultats disponibles dans: {project_path}")
            
            # Liste les rapports générés
            reports = list(project_path.glob("*_analysis.json")) + \
                     list(project_path.glob("*_report.json")) + \
                     list(project_path.glob("*_context.json"))
            
            if reports:
                print(f"\n📄 RAPPORTS GÉNÉRÉS:")
                for report in reports:
                    print(f"  • {report.name}")
            
            return True
        else:
            print(f"❌ Échec de l'analyse")
            return False
            
    except Exception as e:
        print(f"❌ Erreur durant l'analyse: {e}")
        return False
        
    finally:
        # Revient au répertoire original
        os.chdir(original_cwd)
        if original_cwd in sys.path:
            sys.path.remove(original_cwd)

def setup_analysis_environment(project_folder):
    """Prépare l'environnement d'analyse (copie les scripts si nécessaire)"""
    
    project_path = Path(project_folder)
    script_dir = Path(__file__).parent
    
    # Scripts essentiels à copier
    essential_scripts = [
        'auto_complete_analysis.py',
        'simple_master_validation.py',
        'complete_visible_context_interface.py',
        'advanced_classifier.py',
        'intelligent_synthesis.py'
    ]
    
    print("🔧 Préparation de l'environnement d'analyse...")
    
    for script in essential_scripts:
        src = script_dir / script
        dst = project_path / script
        
        if src.exists() and not dst.exists():
            try:
                shutil.copy2(src, dst)
                print(f"  ✅ {script} copié")
            except Exception as e:
                print(f"  ⚠️ Erreur copie {script}: {e}")
        elif dst.exists():
            print(f"  📋 {script} déjà présent")

def main():
    """Point d'entrée principal"""
    
    if len(sys.argv) != 2:
        print("Usage: python3 analyze_project.py <dossier_projet>")
        print("\nExemples:")
        print("  python3 analyze_project.py ./mon_projet_audio")
        print("  python3 analyze_project.py /chemin/vers/stems")
        print("  python3 analyze_project.py ../autre_projet")
        return
    
    project_folder = sys.argv[1]
    
    # Option: copier les scripts dans le projet (décommentez si nécessaire)
    # setup_analysis_environment(project_folder)
    
    # Lance l'analyse
    success = analyze_audio_project(project_folder)
    
    if success:
        print(f"\n🎉 ANALYSE COMPLÈTE RÉUSSIE!")
        print(f"📂 Consultez les rapports dans: {Path(project_folder).absolute()}")
    else:
        print(f"\n💥 ÉCHEC DE L'ANALYSE")
        sys.exit(1)

if __name__ == "__main__":
    main()