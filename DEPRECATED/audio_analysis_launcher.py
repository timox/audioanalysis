#!/usr/bin/env python3
"""
Lanceur Principal - Analyse Audio Intelligente
Interface unique pour toutes les analyses avec choix guidés
"""

import os
import sys
import subprocess
from pathlib import Path

class AudioAnalysisLauncher:
    """Lanceur principal pour toutes les analyses audio"""
    
    def __init__(self):
        self.script_dir = Path(__file__).parent
        self.available_scripts = {
            'quick_summary': 'quick_audio_summary.py',
            'comprehensive_context': 'comprehensive_musical_context_interface.py',
            'electronic_dance': 'electronic_dance_analysis.py',
            'tech_smurf': 'tech_smurf_complete_analysis.py',
            'auto_complete': 'auto_complete_analysis.py',
            'master_validation': 'simple_master_validation.py',
            'analyze_project': 'analyze_project.py'
        }
    
    def main_menu(self):
        """Menu principal avec tous les choix"""
        
        print("🚀 LANCEUR ANALYSE AUDIO INTELLIGENTE")
        print("=" * 50)
        print("Choisissez votre type d'analyse :")
        print()
        
        print("📋 ANALYSES RAPIDES :")
        print("  1. 🔍 Vue d'ensemble rapide (recommandé en premier)")
        print("  2. 🎵 Configuration contextuelle (genre musical)")
        print()
        
        print("🎯 ANALYSES SPÉCIALISÉES :")
        print("  3. 🎧 Analyse Électronique Danse (Techno/House/D&B)")
        print("  4. 🎸 Analyse Rock/Punk/Jazz")
        print("  5. 🤖 Analyse complète automatique (tous genres)")
        print()
        
        print("🔧 OUTILS SPÉCIALISÉS :")
        print("  6. 🎯 Validation Master-aware")
        print("  7. 📂 Analyse projet complet (nouveau dossier)")
        print()
        
        print("⚡ WORKFLOWS RECOMMANDÉS :")
        print("  8. 🚀 Workflow complet (1→2→3/4)")
        print("  9. 🎵 Workflow express (1→5)")
        print()
        
        print("  0. ❌ Quitter")
        print()
        
        choice = input("Votre choix (0-9) [1]: ").strip()
        return choice if choice else "1"
    
    def get_project_folder(self):
        """Demande le dossier du projet"""
        
        print("\n📂 SÉLECTION DU PROJET :")
        print("Exemples :")
        print("  • stems_renoise (projet actuel)")
        print("  • ./mon_projet")
        print("  • /chemin/vers/projet")
        print()
        
        folder = input("Dossier du projet [stems_renoise]: ").strip()
        folder = folder if folder else "stems_renoise"
        
        folder_path = Path(folder)
        if not folder_path.exists():
            print(f"⚠️ Dossier {folder} introuvable")
            create = input("Créer le dossier ? (o/n) [n]: ").strip().lower()
            if create in ['o', 'oui', 'y', 'yes']:
                folder_path.mkdir(parents=True, exist_ok=True)
                print(f"✅ Dossier {folder} créé")
            else:
                print("❌ Analyse annulée")
                return None
        
        return folder
    
    def run_script(self, script_key, folder=None):
        """Lance un script spécifique"""
        
        script_name = self.available_scripts.get(script_key)
        if not script_name:
            print(f"❌ Script {script_key} introuvable")
            return False
        
        script_path = self.script_dir / script_name
        if not script_path.exists():
            print(f"❌ Fichier {script_path} introuvable")
            return False
        
        # Construction de la commande
        cmd = ['python3', str(script_path)]
        if folder and script_key != 'comprehensive_context':
            cmd.append(folder)
        
        print(f"\n🚀 Lancement: {script_name}")
        if folder:
            print(f"📂 Projet: {folder}")
        print("-" * 40)
        
        try:
            # Lance le script
            result = subprocess.run(cmd, cwd=self.script_dir)
            return result.returncode == 0
        except Exception as e:
            print(f"❌ Erreur lancement: {e}")
            return False
    
    def workflow_complete(self):
        """Workflow complet : vue d'ensemble → contexte → analyse spécialisée"""
        
        print("\n🚀 WORKFLOW COMPLET")
        print("=" * 30)
        print("Étapes : Vue d'ensemble → Contexte → Analyse spécialisée")
        print()
        
        folder = self.get_project_folder()
        if not folder:
            return
        
        # Étape 1 : Vue d'ensemble
        print("\n📊 ÉTAPE 1/3 - Vue d'ensemble")
        input("Appuyez sur Entrée pour continuer...")
        success = self.run_script('quick_summary', folder)
        
        if not success:
            print("❌ Échec étape 1")
            return
        
        # Étape 2 : Configuration contextuelle
        print("\n🎵 ÉTAPE 2/3 - Configuration contextuelle")
        print("⚠️ Cette étape nécessite votre interaction")
        input("Appuyez sur Entrée pour continuer...")
        self.run_script('comprehensive_context')
        
        # Étape 3 : Choix de l'analyse spécialisée
        print("\n🎯 ÉTAPE 3/3 - Analyse spécialisée")
        print("Quel type d'analyse voulez-vous ?")
        print("  1. 🎧 Électronique Danse")
        print("  2. 🎸 Rock/Punk/Jazz")
        print("  3. 🤖 Automatique")
        
        analysis_choice = input("Choix (1-3) [3]: ").strip()
        
        if analysis_choice == "1":
            self.run_script('electronic_dance', folder)
        elif analysis_choice == "2":
            self.run_script('tech_smurf', folder)
        else:
            self.run_script('auto_complete', folder)
        
        print("\n✅ WORKFLOW COMPLET TERMINÉ !")
    
    def workflow_express(self):
        """Workflow express : vue d'ensemble → analyse automatique"""
        
        print("\n⚡ WORKFLOW EXPRESS")
        print("=" * 25)
        print("Étapes : Vue d'ensemble → Analyse automatique")
        print()
        
        folder = self.get_project_folder()
        if not folder:
            return
        
        # Étape 1 : Vue d'ensemble
        print("\n📊 ÉTAPE 1/2 - Vue d'ensemble")
        input("Appuyez sur Entrée pour continuer...")
        success = self.run_script('quick_summary', folder)
        
        if not success:
            print("❌ Échec étape 1")
            return
        
        # Étape 2 : Analyse automatique
        print("\n🤖 ÉTAPE 2/2 - Analyse automatique")
        input("Appuyez sur Entrée pour continuer...")
        self.run_script('auto_complete', folder)
        
        print("\n✅ WORKFLOW EXPRESS TERMINÉ !")
    
    def handle_choice(self, choice):
        """Gère le choix de l'utilisateur"""
        
        if choice == "0":
            print("👋 Au revoir !")
            return False
        
        elif choice == "1":
            # Vue d'ensemble rapide
            folder = self.get_project_folder()
            if folder:
                self.run_script('quick_summary', folder)
        
        elif choice == "2":
            # Configuration contextuelle
            print("\n🎵 CONFIGURATION CONTEXTUELLE")
            print("⚠️ Cette interface nécessite votre interaction")
            input("Appuyez sur Entrée pour continuer...")
            self.run_script('comprehensive_context')
        
        elif choice == "3":
            # Analyse électronique danse
            folder = self.get_project_folder()
            if folder:
                self.run_script('electronic_dance', folder)
        
        elif choice == "4":
            # Analyse rock/punk/jazz
            folder = self.get_project_folder()
            if folder:
                self.run_script('tech_smurf', folder)
        
        elif choice == "5":
            # Analyse complète automatique
            folder = self.get_project_folder()
            if folder:
                self.run_script('auto_complete', folder)
        
        elif choice == "6":
            # Validation master
            folder = self.get_project_folder()
            if folder:
                self.run_script('master_validation', folder)
        
        elif choice == "7":
            # Analyse projet complet
            folder = self.get_project_folder()
            if folder:
                self.run_script('analyze_project', folder)
        
        elif choice == "8":
            # Workflow complet
            self.workflow_complete()
        
        elif choice == "9":
            # Workflow express
            self.workflow_express()
        
        else:
            print("❌ Choix invalide")
        
        return True
    
    def run(self):
        """Lance le lanceur principal"""
        
        while True:
            try:
                choice = self.main_menu()
                
                if not self.handle_choice(choice):
                    break
                
                # Demande si on continue
                print("\n" + "=" * 50)
                continue_choice = input("Autre analyse ? (o/n) [o]: ").strip().lower()
                if continue_choice in ['n', 'non', 'no']:
                    print("👋 Analysis terminées !")
                    break
                
                print()  # Espace avant le prochain menu
                
            except KeyboardInterrupt:
                print("\n\n👋 Analyse interrompue !")
                break
            except Exception as e:
                print(f"\n❌ Erreur : {e}")
                continue

def main():
    """Point d'entrée principal"""
    
    launcher = AudioAnalysisLauncher()
    launcher.run()

if __name__ == "__main__":
    main()