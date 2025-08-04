#!/usr/bin/env python3
"""
LANCEUR AUDIO SIMPLIFIÉ - Interface par Workflows
Réduit les 43 options à 6 workflows ciblés
"""

import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime
from error_logger import log_error, log_warning, log_info

class StreamlinedAudioLauncher:
    """Lanceur simplifié avec workflows ciblés"""
    
    def __init__(self):
        self.script_dir = Path(__file__).parent
        self.current_project = None
        self.project_profile = None
        
    def detect_project_type(self, project_path):
        """Détection de projet simplifiée"""
        project_path = Path(project_path)
        if not project_path.exists():
            return None
            
        # Recherche fichiers audio (niveau racine uniquement)
        audio_files = []
        for ext in ['.wav', '.mp3', '.aiff', '.flac']:
            found_files = [f for f in project_path.iterdir() if f.is_file() and f.suffix.lower() == ext]
            audio_files.extend(found_files[:3])  # Limité à 3 par type
            
        if not audio_files:
            return None
            
        # Classification simple
        stems = [f for f in audio_files if any(keyword in f.name.lower() for keyword in ['stem', 'kick', 'snare', 'bass', 'lead', 'pad'])]
        masters = [f for f in audio_files if any(keyword in f.name.lower() for keyword in ['master', 'final', 'mix'])]
        references = [f for f in audio_files if any(keyword in f.name.lower() for keyword in ['ref', 'reference'])]
        
        return {
            'files_count': len(audio_files),
            'stems_count': len(stems),
            'masters_count': len(masters),
            'references_count': len(references),
            'type': 'stems_project' if stems else 'mixed_project' if masters else 'unknown'
        }
    
    def main_menu(self):
        """Menu principal simplifié - 6 workflows"""
        
        print(f"\n🎵 AUDIO ANALYSIS - WORKFLOWS SIMPLIFIÉS")
        print("=" * 60)
        
        # Affichage du projet actuel
        if not self.current_project:
            print("📂 PROJET: [Aucun] - Sélectionnez un workflow pour commencer")
        else:
            project_name = Path(self.current_project).name
            profile = self.detect_project_type(self.current_project)
            files_info = f"({profile['files_count']} fichiers)" if profile else ""
            print(f"📂 PROJET: {project_name} {files_info}")
        
        print("\n🎯 CHOISISSEZ VOTRE WORKFLOW:")
        print("=" * 40)
        print("1. 🚀 EXPRESS    - Analyse rapide et rapport basique")
        print("2. 🎧 MASTERING  - Comparaison stems → master → référence")
        print("3. 🔍 DIAGNOSTIC - Détection problèmes et parasites")
        print("4. 📊 COMPLET    - Analyse exhaustive + dashboard")
        print("5. 🛠️  UTILITAIRE - Nettoyage et maintenance")
        print("6. 📚 RÉFÉRENCES - Gestion et comparaison références")
        print()
        print("p. 📂 Changer de projet")
        print("0. ❌ Quitter")
        print()
        
        choice = input("Votre choix [1]: ").strip()
        return choice if choice else "1"
    
    def workflow_express(self):
        """Workflow 1: Analyse rapide (< 2 min)"""
        
        print(f"\n🚀 WORKFLOW EXPRESS")
        print("=" * 30)
        print("⏱️  Durée: < 2 minutes")
        print("📊 Sortie: Rapport basique JSON + résumé")
        print()
        
        if not self.current_project:
            self.select_project()
        
        if not self.current_project:
            return
            
        os.chdir(self.current_project)
        
        # Étape 1: Analyse basique
        print("🔍 1/2 Analyse des fichiers...")
        try:
            result = subprocess.run(['python3', '../basic_audio_analysis.py'], 
                                  capture_output=True, text=True, timeout=60)
            if result.returncode != 0:
                print(f"❌ Erreur analyse: {result.stderr}")
                return
        except subprocess.TimeoutExpired:
            print("⏰ Timeout - analyse trop longue")
            return
        
        # Étape 2: Résumé rapide
        print("📋 2/2 Génération du résumé...")
        try:
            result = subprocess.run(['python3', '../quick_audio_summary.py'], 
                                  capture_output=True, text=True, timeout=30)
        except subprocess.TimeoutExpired:
            print("⏰ Timeout résumé")
        
        print("\n✅ WORKFLOW EXPRESS TERMINÉ !")
        print("📂 Consultez les fichiers .json générés")
    
    def workflow_mastering(self):
        """Workflow 2: Comparaison mastering"""
        
        print(f"\n🎧 WORKFLOW MASTERING")
        print("=" * 30)
        print("🎯 Spécialisé: Stems → Master → Référence")
        print("⏱️  Durée: 3-5 minutes")
        print()
        
        if not self.current_project:
            self.select_project()
        
        if not self.current_project:
            return
            
        profile = self.detect_project_type(self.current_project)
        if not profile or profile['stems_count'] == 0:
            print("❌ Ce workflow nécessite des stems")
            print("💡 Utilisez le workflow COMPLET pour d'autres types de projets")
            return
        
        os.chdir(self.current_project)
        
        # Étape 1: Analyse stems
        print("🎵 1/3 Analyse des stems...")
        try:
            subprocess.run(['python3', '../analyze_project.py'], timeout=180)
        except subprocess.TimeoutExpired:
            print("⏰ Timeout - analyse interrompue")
        
        # Étape 2: Comparaison mastering
        print("🎯 2/3 Comparaison mastering...")
        try:
            subprocess.run(['python3', '../demo_frequency_comparison.py'], timeout=120)
        except subprocess.TimeoutExpired:
            print("⏰ Timeout comparaison")
        
        # Étape 3: Génération rapport
        print("📊 3/3 Rapport mastering...")
        try:
            subprocess.run(['python3', '../demo_enhanced_report.py'], timeout=60)
        except subprocess.TimeoutExpired:
            print("⏰ Timeout rapport")
        
        print("\n✅ WORKFLOW MASTERING TERMINÉ !")
        print("🎧 Rapport de mastering disponible")
    
    def workflow_diagnostic(self):
        """Workflow 3: Diagnostic problèmes"""
        
        print(f"\n🔍 WORKFLOW DIAGNOSTIC")
        print("=" * 30)
        print("🎯 Détection: Parasites, automations, problèmes")
        print("⏱️  Durée: 2-3 minutes")
        print()
        
        if not self.current_project:
            self.select_project()
        
        if not self.current_project:
            return
            
        os.chdir(self.current_project)
        
        # Étape 1: Détection parasites
        print("🔍 1/2 Détection des parasites...")
        try:
            subprocess.run(['python3', '../parasite_detector.py'], timeout=120)
        except subprocess.TimeoutExpired:
            print("⏰ Timeout détection parasites")
        
        # Étape 2: Détection automations
        print("🤖 2/2 Détection des automations...")
        try:
            subprocess.run(['python3', '../automation_detective.py'], timeout=90)
        except subprocess.TimeoutExpired:
            print("⏰ Timeout détection automations")
        
        print("\n✅ WORKFLOW DIAGNOSTIC TERMINÉ !")
        print("🔍 Rapport de diagnostic disponible")
    
    def workflow_complete(self):
        """Workflow 4: Analyse complète + dashboard"""
        
        print(f"\n📊 WORKFLOW COMPLET")
        print("=" * 30)
        print("🎯 Analyse exhaustive + Dashboard web")
        print("⏱️  Durée: 5-10 minutes")
        print()
        
        if not self.current_project:
            self.select_project()
        
        if not self.current_project:
            return
            
        os.chdir(self.current_project)
        
        # Étape 1: Analyse complète
        print("🔬 1/3 Analyse complète...")
        try:
            subprocess.run(['python3', '../launch_complete_analysis.py'], timeout=300)
        except subprocess.TimeoutExpired:
            print("⏰ Timeout - analyse partielle")
        
        # Étape 2: Génération contexte
        print("🎨 2/3 Génération du contexte...")
        try:
            subprocess.run(['python3', '../comprehensive_musical_context_interface.py'], timeout=180)
        except subprocess.TimeoutExpired:
            print("⏰ Timeout contexte")
        
        # Étape 3: Lancement dashboard
        print("🌐 3/3 Lancement du dashboard...")
        try:
            print("🚀 Ouverture du dashboard web...")
            subprocess.run(['python3', '../launch_real_dashboard.py'], timeout=10)
        except subprocess.TimeoutExpired:
            print("📊 Dashboard lancé en arrière-plan")
        
        print("\n✅ WORKFLOW COMPLET TERMINÉ !")
        print("🌐 Dashboard disponible: http://localhost:5000")
    
    def workflow_utilities(self):
        """Workflow 5: Utilitaires et maintenance"""
        
        print(f"\n🛠️ WORKFLOW UTILITAIRES")
        print("=" * 30)
        print("🎯 Nettoyage, historique, maintenance")
        print()
        
        print("Choisissez une action:")
        print("1. 🧹 Nettoyer les rapports temporaires")
        print("2. 📝 Afficher l'historique des analyses")
        print("3. 📊 Statistiques globales")
        print("4. 🔄 Retour menu principal")
        
        choice = input("Action [1]: ").strip()
        if not choice:
            choice = "1"
        
        if choice == "1":
            self.cleanup_reports()
        elif choice == "2":
            self.show_analysis_history()
        elif choice == "3":
            self.show_global_stats()
        
        print("\n✅ UTILITAIRES TERMINÉ !")
    
    def workflow_references(self):
        """Workflow 6: Gestion des références"""
        
        print(f"\n📚 WORKFLOW RÉFÉRENCES")
        print("=" * 30)
        print("🎯 Comparaison avec références")
        print()
        
        if not self.current_project:
            self.select_project()
        
        if not self.current_project:
            return
            
        profile = self.detect_project_type(self.current_project)
        if not profile or profile['references_count'] == 0:
            print("❌ Aucune référence détectée dans le projet")
            print("💡 Ajoutez un fichier avec 'ref' ou 'reference' dans le nom")
            return
        
        os.chdir(self.current_project)
        
        print("🔍 Comparaison avec références...")
        try:
            subprocess.run(['python3', '../demo_genre_comparison.py'], timeout=180)
        except subprocess.TimeoutExpired:
            print("⏰ Timeout comparaison")
        
        print("\n✅ WORKFLOW RÉFÉRENCES TERMINÉ !")
        print("📚 Rapport de comparaison disponible")
    
    def select_project(self):
        """Sélection de projet simplifiée"""
        
        print(f"\n📂 SÉLECTION DE PROJET")
        print("=" * 30)
        
        # Projets suggérés
        current_dir = Path(".")
        projects = []
        
        for item in current_dir.iterdir():
            if item.is_dir() and item.name.startswith('stems_'):
                profile = self.detect_project_type(item)
                if profile and profile['files_count'] > 0:
                    projects.append((item, profile))
        
        if projects:
            print("📁 PROJETS DISPONIBLES:")
            for i, (proj_path, profile) in enumerate(projects, 1):
                print(f"  {i}. {proj_path.name} ({profile['files_count']} fichiers)")
            print()
        
        # Choix par défaut
        default_project = "stems_renoise"
        choice = input(f"Projet [{default_project}]: ").strip()
        
        if not choice:
            choice = default_project
        
        if choice.isdigit() and 1 <= int(choice) <= len(projects):
            self.current_project = str(projects[int(choice) - 1][0])
        else:
            project_path = Path(choice)
            if project_path.exists():
                self.current_project = str(project_path)
            else:
                print(f"❌ Projet non trouvé: {choice}")
                return None
        
        print(f"✅ Projet sélectionné: {Path(self.current_project).name}")
        return self.current_project
    
    def cleanup_reports(self):
        """Nettoyage des rapports temporaires"""
        
        print("🧹 Nettoyage des rapports temporaires...")
        
        patterns = ['*.tmp', 'temp_*', '*_temp.json', '*_debug.json']
        cleaned = 0
        
        for pattern in patterns:
            for file in Path('.').glob(pattern):
                if file.is_file():
                    file.unlink()
                    cleaned += 1
        
        print(f"✅ {cleaned} fichiers temporaires supprimés")
    
    def show_analysis_history(self):
        """Affichage historique simplifié"""
        
        print("📝 HISTORIQUE DES ANALYSES")
        print("-" * 30)
        
        json_files = list(Path('.').glob('*.json'))
        if not json_files:
            print("❌ Aucun rapport trouvé")
            return
        
        # Trier par date de modification
        json_files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
        
        for i, file in enumerate(json_files[:5], 1):
            mtime = datetime.fromtimestamp(file.stat().st_mtime)
            print(f"{i}. {file.name} - {mtime.strftime('%Y-%m-%d %H:%M')}")
        
        if len(json_files) > 5:
            print(f"... et {len(json_files) - 5} autres rapports")
    
    def show_global_stats(self):
        """Statistiques globales simplifiées"""
        
        print("📊 STATISTIQUES GLOBALES")
        print("-" * 30)
        
        # Compter les projets
        projects = [d for d in Path('.').iterdir() if d.is_dir() and d.name.startswith('stems_')]
        
        # Compter les rapports
        reports = list(Path('.').glob('*.json'))
        
        print(f"📂 Projets détectés: {len(projects)}")
        print(f"📊 Rapports générés: {len(reports)}")
        
        if reports:
            latest = max(reports, key=lambda f: f.stat().st_mtime)
            mtime = datetime.fromtimestamp(latest.stat().st_mtime)
            print(f"🕐 Dernière analyse: {mtime.strftime('%Y-%m-%d %H:%M')}")
    
    def handle_choice(self, choice):
        """Gestion des choix simplifiée"""
        
        if choice == "0":
            print("👋 Au revoir !")
            return False
        elif choice == "p":
            self.select_project()
        elif choice == "1":
            self.workflow_express()
        elif choice == "2":
            self.workflow_mastering()
        elif choice == "3":
            self.workflow_diagnostic()
        elif choice == "4":
            self.workflow_complete()
        elif choice == "5":
            self.workflow_utilities()
        elif choice == "6":
            self.workflow_references()
        else:
            print(f"❌ Choix invalide: {choice}")
        
        return True
    
    def run(self):
        """Boucle principale"""
        
        print("🎵 AUDIO ANALYSIS - LANCEUR SIMPLIFIÉ")
        print("=" * 50)
        print("✨ 6 workflows optimisés pour tous les cas d'usage")
        print()
        
        while True:
            try:
                choice = self.main_menu()
                if not self.handle_choice(choice):
                    break
                    
                print(f"\n" + "=" * 50)
                continue_choice = input("Autre workflow ? (o/n) [o]: ").strip().lower()
                if continue_choice in ['n', 'non', 'no']:
                    break
                    
            except KeyboardInterrupt:
                print("\n\n👋 Arrêt demandé par l'utilisateur")
                break
            except Exception as e:
                log_error("Erreur dans le lanceur simplifié", e)
                print(f"\n❌ Erreur: {e}")
                continue

if __name__ == "__main__":
    launcher = StreamlinedAudioLauncher()
    launcher.run()