#!/usr/bin/env python3
"""
Meta-Lanceur Audio Ultimate - Version Simple et Rapide
Choix entre différents modes d'analyse sans crash
"""

import sys
from pathlib import Path

def show_menu():
    """Afficher le menu principal"""
    print("🎵 ANALYSEUR AUDIO ULTIMATE")
    print("=" * 40)
    print()
    print("MODES D'ANALYSE :")
    print("  1. 🔬 Dashboard Moderne (Recommandé)")
    print("  2. 🎯 Analyseur Simple (console)")  
    print("  3. 📚 Historique & Outils")
    print("  0. ❌ Quitter")
    print()

def launch_workflow_dashboard():
    """Lancer le dashboard avec menu workflows"""
    print("🚀 Lancement Dashboard Workflows...")
    print("URL : http://localhost:8894")
    print("Ctrl+C pour arrêter")
    
    try:
        from workflow_menu_dashboard import WorkflowMenuHandler
        from http.server import HTTPServer
        
        server = HTTPServer(('localhost', 8894), WorkflowMenuHandler)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Dashboard arrêté")
    except Exception as e:
        print(f"❌ Erreur : {e}")

def launch_simple_dashboard():
    """Lancer le dashboard simple optimisé"""
    print("🚀 Lancement Dashboard Simple...")
    print("URL : http://localhost:8893")
    print("Ctrl+C pour arrêter")
    
    try:
        from simple_optimized_dashboard import SimpleHandler
        from http.server import HTTPServer
        
        server = HTTPServer(('localhost', 8893), SimpleHandler)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Dashboard arrêté")
    except Exception as e:
        print(f"❌ Erreur : {e}")

def run_simple_analyzer():
    """Lancer l'analyseur simple en mode console"""
    print("🔬 Test Analyseur Simple...")
    
    try:
        import subprocess
        result = subprocess.run([sys.executable, "test_simple_comparison.py"], 
                              capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print("✅ Test réussi !")
            print(result.stdout)
        else:
            print("❌ Erreur dans le test :")
            print(result.stderr)
    except Exception as e:
        print(f"❌ Erreur : {e}")

def generate_correlation_matrix():
    """Générer la matrice de corrélation"""
    print("🔗 Génération Matrice de Corrélation...")
    
    try:
        import subprocess
        result = subprocess.run([sys.executable, "correlation_data_generator.py"], 
                              capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0:
            print("✅ Matrice générée !")
            print(result.stdout)
        else:
            print("❌ Erreur :")
            print(result.stderr)
    except Exception as e:
        print(f"❌ Erreur : {e}")

def generate_correlation_data():
    """Générer les données de corrélation sans matplotlib"""
    print("💾 Génération Données Corrélation...")
    
    try:
        from correlation_data_generator import generate_correlation_data
        result = generate_correlation_data()
        
        if result:
            print("✅ Données générées avec succès !")
        else:
            print("❌ Échec de la génération")
    except Exception as e:
        print(f"❌ Erreur : {e}")

def show_documentation():
    """Afficher la documentation"""
    print("📖 Documentation disponible :")
    print()
    
    docs = [
        ("DOCUMENTATION_COMPLETE.md", "Documentation système complète"),
        ("README_VENV.md", "Guide environnement virtuel"),
        ("CLAUDE.md", "Instructions projet")
    ]
    
    for doc_file, description in docs:
        if Path(doc_file).exists():
            print(f"✅ {doc_file} - {description}")
        else:
            print(f"❌ {doc_file} - Manquant")
    
    print()
    print("💡 Conseil : cat DOCUMENTATION_COMPLETE.md | head -50")

def run_tests():
    """Lancer les tests de validation"""
    print("🧪 Tests de Validation...")
    
    tests = [
        ("test_simple_comparison.py", "Test analyseur simple"),
        ("demo_frequency_comparison.py", "Test analyseur avancé (avec venv)")
    ]
    
    for test_file, description in tests:
        if Path(test_file).exists():
            print(f"📁 {test_file} - {description}")
            try:
                import subprocess
                result = subprocess.run([sys.executable, test_file], 
                                      capture_output=True, text=True, timeout=30)
                
                if result.returncode == 0:
                    print(f"  ✅ Réussi")
                else:
                    print(f"  ❌ Échec")
                    print(f"  Erreur : {result.stderr[:200]}")
            except Exception as e:
                print(f"  ❌ Erreur d'exécution : {e}")
        else:
            print(f"❌ {test_file} - Manquant")
        print()

def show_error_logs():
    """Afficher les logs d'erreur récents"""
    print("📝 Logs d'Erreur...")
    
    logs_dir = Path("logs")
    if not logs_dir.exists():
        print("❌ Dossier logs/ non trouvé")
        return
    
    # Chercher le fichier de log le plus récent
    log_files = list(logs_dir.glob("errors_*.log"))
    
    if not log_files:
        print("✅ Aucun log d'erreur trouvé")
        return
    
    latest_log = max(log_files, key=lambda f: f.stat().st_mtime)
    print(f"📄 Fichier le plus récent : {latest_log}")
    
    try:
        with open(latest_log, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        if lines:
            print("🔍 Dernières erreurs :")
            for line in lines[-10:]:  # 10 dernières lignes
                print(f"  {line.strip()}")
        else:
            print("✅ Aucune erreur dans le fichier")
    except Exception as e:
        print(f"❌ Erreur lecture : {e}")

def main():
    """Fonction principale"""
    while True:
        try:
            show_menu()
            choice = input("Votre choix [1]: ").strip()
            
            if not choice:
                choice = "1"  # Défaut : Dashboard Workflows
            
            if choice == "0":
                print("👋 Au revoir !")
                break
            elif choice == "1":
                launch_workflow_dashboard()
            elif choice == "2":
                launch_simple_dashboard()
            elif choice == "3":
                run_simple_analyzer()
            elif choice == "4":
                generate_correlation_matrix()
            elif choice == "5":
                generate_correlation_data()
            elif choice == "6":
                show_documentation()
            elif choice == "7":
                run_tests()
            elif choice == "8":
                show_error_logs()
            else:
                print("❌ Choix invalide")
            
            if choice not in ["0", "1", "2"]:  # Les dashboards restent actifs
                input("\nAppuyez sur Entrée pour continuer...")
        
        except KeyboardInterrupt:
            print("\n👋 Arrêt demandé")
            break
        except Exception as e:
            print(f"\n❌ Erreur inattendue : {e}")
            input("Appuyez sur Entrée pour continuer...")

if __name__ == "__main__":
    main()
            'advanced_comparison': {
                'advanced_comparison_analyzer.py': 'Analyse comparative multi-bandes (NOUVEAU !)'
            },
            'legacy_launchers': {
                'audio_analysis_launcher.py': 'Lanceur principal (ancien)',
                'audio_analysis_scripts.py': 'Scripts d\'analyse (ancien)',
                'test_enhanced_simple.py': 'Test analyseur enrichi'
            }
        }
    
    def detect_project_type(self, project_path):
        """Détecte automatiquement le type de projet avec indicateurs"""
        
        project_path = Path(project_path)
        if not project_path.exists():
            return None
        
        # Recherche de fichiers audio (UNIQUEMENT niveau racine pour éviter le flood)
        audio_files = []
        for ext in ['*.wav', '*.aiff', '*.flac', '*.mp3']:
            # Utilise iterdir() au lieu de glob() pour éviter la récursion
            found_files = [f for f in project_path.iterdir() if f.is_file() and f.suffix.lower() == ext.replace('*', '')]
            audio_files.extend(found_files[:2])  # Maximum 2 par extension
            if len(audio_files) >= 5:  # Limite globale très réduite
                break
        
        # Limite stricte
        audio_files = audio_files[:5]
        
        if not audio_files:
            return {
                'type': 'empty',
                'confidence': 0,
                'files_count': 0,
                'indicators': ['❌ Aucun fichier audio détecté']
            }
        
        # Classification intelligente
        stems = []
        masters = []
        references = []
        unknowns = []
        
        # Patterns hiérarchisés : priorité aux vrais masters
        master_patterns_priority = ['master']  # Priorité absolue
        master_patterns_secondary = ['final', 'bounce']  # Patterns secondaires
        # Éviter les stems mal classifiés
        stem_indicators = ['track', '#mix', 'stem']
        ref_patterns = ['ref', 'reference', 'demo', 'inspiration']
        
        for audio_file in audio_files:
            name_lower = audio_file.name.lower()
            
            # Détection master avec logique améliorée
            is_priority_master = any(pattern in name_lower for pattern in master_patterns_priority)
            is_secondary_master = any(pattern in name_lower for pattern in master_patterns_secondary)
            is_stem_like = any(indicator in name_lower for indicator in stem_indicators)
            
            if is_priority_master and not is_stem_like:
                masters.append(audio_file)
            elif is_secondary_master and not is_stem_like:
                masters.append(audio_file)
            # Détection références
            elif any(pattern in name_lower for pattern in ref_patterns):
                references.append(audio_file)
            # Détection stems (fichiers numérotés ou nommés) - optimisé
            elif ('track' in name_lower or 
                  any(f'{i:02d}' in name_lower for i in range(1, 6)) or  # Réduit à 5 pour performance
                  len(name_lower.split('_')) > 2):
                stems.append(audio_file)
            else:
                unknowns.append(audio_file)
        
        # Calcul de confiance et type
        total_files = len(audio_files)
        stems_ratio = len(stems) / total_files
        
        indicators = []
        
        if stems_ratio > 0.7:
            project_type = 'stems_project'
            confidence = min(95, 70 + len(stems) * 2)
            indicators.append(f"🎵 {len(stems)} stems détectés")
        elif masters and stems_ratio > 0.3:
            project_type = 'mixed_project'
            confidence = 60 + len(stems) * 3
            indicators.append(f"🎵 Projet mixte: {len(stems)} stems")
        elif masters and not stems:
            project_type = 'master_only'
            confidence = 50
            indicators.append("🎯 Projet master uniquement")
        elif references and not stems and not masters:
            project_type = 'references_only'
            confidence = 40
            indicators.append("📚 Références uniquement")
        else:
            project_type = 'unknown'
            confidence = 20
            indicators.append("❓ Type de projet indéterminé")
        
        # Ajout d'indicateurs détaillés (limités)
        if masters:
            indicators.append(f"🎯 {len(masters)} master(s): {masters[0].name[:15]}")
        if references:
            indicators.append(f"📚 {len(references)} référence(s): {references[0].name[:15]}")
        if unknowns:
            indicators.append(f"❓ {len(unknowns)} fichier(s) non classé(s)")
        
        # Analyse de la qualité audio rapide
        try:
            sample_file = stems[0] if stems else masters[0] if masters else audio_files[0]
            with wave.open(str(sample_file), 'rb') as wf:
                sample_rate = wf.getframerate()
                channels = wf.getnchannels()
                sample_width = wf.getsampwidth()
                
                quality_score = 0
                if sample_rate >= 44100: quality_score += 20
                if sample_rate >= 48000: quality_score += 10
                if channels >= 2: quality_score += 15
                if sample_width >= 2: quality_score += 15
                
                indicators.append(f"🔊 Qualité: {sample_rate}Hz/{channels}ch/{sample_width*8}bit")
                
                if quality_score > 40:
                    indicators.append("✅ Qualité audio professionnelle")
                elif quality_score > 25:
                    indicators.append("⚠️ Qualité audio acceptable")
                else:
                    indicators.append("❌ Qualité audio faible")
        
        except Exception:
            indicators.append("❓ Impossible d'analyser la qualité audio")
        
        return {
            'type': project_type,
            'confidence': confidence,
            'files_count': total_files,
            'stems_count': len(stems),
            'masters_count': len(masters),
            'references_count': len(references),
            'unknowns_count': len(unknowns),
            'indicators': indicators,
            'stems': [s.name for s in stems[:5]],  # Limité à 5 pour éviter le flood
            'masters': [m.name for m in masters[:3]],  # Limité à 3
            'references': [r.name for r in references[:3]]  # Limité à 3
        }
    
    def display_project_profile(self, project_path):
        """Affiche le profil détaillé du projet (version limitée)"""
        
        profile = self.detect_project_type(project_path)
        if not profile:
            print("❌ Impossible d'analyser le projet")
            return None
        
        print(f"\n📊 PROFIL DU PROJET: {Path(project_path).name}")
        print("=" * 50)
        
        # Type et confiance
        type_names = {
            'stems_project': '🎵 Projet Stems (Multi-pistes)',
            'mixed_project': '🎛️ Projet Mixte (Stems + Master)',
            'master_only': '🎯 Master Uniquement',
            'references_only': '📚 Références Uniquement',
            'empty': '📂 Projet Vide',
            'unknown': '❓ Type Indéterminé'
        }
        
        print(f"Type détecté: {type_names.get(profile['type'], profile['type'])}")
        print(f"Niveau de confiance: {profile['confidence']}%")
        print(f"Total fichiers: {profile['files_count']}")
        
        # Répartition détaillée
        if profile['files_count'] > 0:
            print(f"\n📁 RÉPARTITION:")
            if profile['stems_count'] > 0:
                print(f"  🎵 Stems: {profile['stems_count']}")
            if profile['masters_count'] > 0:
                print(f"  🎯 Masters: {profile['masters_count']}")
            if profile['references_count'] > 0:
                print(f"  📚 Références: {profile['references_count']}")
            if profile['unknowns_count'] > 0:
                print(f"  ❓ Non classés: {profile['unknowns_count']}")
        
        # Indicateurs (limité à 2 pour éviter le flood)
        print(f"\n🔍 INDICATEURS:")
        for indicator in profile['indicators'][:2]:
            print(f"  {indicator}")
        if len(profile['indicators']) > 2:
            print(f"  ... et {len(profile['indicators']) - 2} autres")
        
        return profile
    
    def main_menu(self):
        """Menu principal simplifié avec analyses complètes"""
        
        print(f"\n🚀 META-LANCEUR AUDIO ULTIME")
        print("=" * 60)
        
        # Affichage du projet actuel
        if not self.current_project:
            print("📂 PROJET: p=Sélectionner, s=Scanner")
        else:
            project_name = Path(self.current_project).name
            print(f"📂 PROJET: {project_name} (p=Changer)")
        
        print("\n📖 DOCUMENTATION: Voir CLAUDE.md pour explications détaillées")
        print("=" * 60)
        
        # Menu simplifié avec analyses les plus complètes
        print("\n🔬 ANALYSES COMPLÈTES:")
        print("  1. 🎯 Analyse Complète Standard")
        print("     → Temporel + Parasites + Automations (launch_complete_analysis.py)")
        print("     → Documentation: Section 'Analyses Complètes' dans CLAUDE.md")
        print()
        print("  2. 🤖 Analyse Automatique Multi-Genre")
        print("     → Détection automatique + Analyse adaptée (auto_complete_analysis.py)")
        print("     → Documentation: Section 'Auto-Détection' dans CLAUDE.md")
        print()
        print("  3. 📊 Analyse Complète de Projet")
        print("     → Analyse exhaustive de tous les fichiers (analyze_project.py)")
        print("     → Documentation: Section 'Analyse Projet' dans CLAUDE.md")
        print()
        
        print("🧠 SYNTHÈSES IA AVANCÉES:")
        print("  4. 🎨 Synthèse IA Finale")
        print("     → Analyse + IA avancée + Rapport final (final_synthesis_launcher.py)")
        print("     → Documentation: Section 'IA Synthèse' dans CLAUDE.md")
        print()
        print("  5. 🎯 Synthèse Master-Aware")
        print("     → Analyse avec référence master (master_aware_synthesis.py)")
        print("     → Documentation: Section 'Master-Aware' dans CLAUDE.md")
        print()
        
        print("📈 COMPARAISONS AVANCÉES:")
        print("  6. 🔀 Comparaison Multi-Bandes")
        print("     → Analyse comparative spectrale (advanced_comparison_analyzer.py)")
        print("     → Documentation: Section 'Comparaisons' dans CLAUDE.md")
        print()
        
        print("🔄 WORKFLOWS COMPLETS:")
        print("  7. ⚡ Workflow Express (Profil → Auto)")
        print("  8. 🎯 Workflow Professionnel (Profil → Contexte → Spécialisé)")
        print("  9. 🧠 Workflow IA Complet (Toutes synthèses)")
        print("  10. 🔬 Workflow Scientifique (Analyse exhaustive)")
        print()
        
        print("🛠️ UTILITAIRES:")
        print("  u. 📋 Historique des analyses")
        print("  c. 🧹 Nettoyage des rapports")
        print("  h. ❓ Aide et documentation complète")
        print()
        print("  0. ❌ Quitter")
        print()
        
        choice = input("Votre choix [1]: ").strip()
        return choice if choice else "1"
    
    def select_project(self):
        """Sélection intelligente de projet"""
        
        print(f"\n📂 SÉLECTION DE PROJET")
        print("=" * 40)
        
        # Projets suggérés
        suggested_projects = []
        current_dir = Path(".")
        
        for item in current_dir.iterdir():
            if item.is_dir() and (any(f.suffix.lower() == '.wav' for f in item.iterdir() if f.is_file()) or any(f.suffix.lower() == '.mp3' for f in item.iterdir() if f.is_file())):
                profile = self.detect_project_type(item)
                if profile and profile['files_count'] > 0:
                    suggested_projects.append((item, profile))
        
        if suggested_projects:
            print("📁 PROJETS DÉTECTÉS:")
            for i, (proj_path, profile) in enumerate(suggested_projects, 1):
                conf_bar = "█" * (profile['confidence'] // 10) + "░" * (10 - profile['confidence'] // 10)
                print(f"  {i}. {proj_path.name} ({profile['files_count']} fichiers) [{conf_bar}] {profile['confidence']}%")
            print()
        
        print("📝 SAISIE MANUELLE:")
        print("  Exemples: stems_renoise, ./mon_projet, /path/to/project")
        print()
        
        choice = input("Projet [stems_renoise]: ").strip()
        
        if choice.isdigit() and 1 <= int(choice) <= len(suggested_projects):
            project_path = suggested_projects[int(choice) - 1][0]
        else:
            project_path = Path(choice if choice else "stems_renoise")
        
        if not project_path.exists():
            print(f"⚠️ Dossier {project_path} introuvable")
            create = input("Créer le dossier ? (o/n) [n]: ").strip().lower()
            if create in ['o', 'oui', 'y', 'yes']:
                project_path.mkdir(parents=True, exist_ok=True)
                print(f"✅ Dossier {project_path} créé")
            else:
                print("❌ Sélection annulée")
                return None
        
        self.current_project = str(project_path)
        self.project_profile = self.display_project_profile(project_path)
        
        return str(project_path)
    
    def run_script(self, script_name, folder=None, additional_args=None):
        """Lance un script avec gestion d'erreurs avancée"""
        
        script_path = self.script_dir / script_name
        if not script_path.exists():
            print(f"❌ Script {script_name} introuvable")
            return False
        
        folder = folder or self.current_project
        if not folder:
            print("❌ Aucun projet sélectionné")
            return False
        
        # Construction de la commande
        cmd = ['python3', str(script_path)]
        
        # Ajout des arguments selon le script
        if folder and script_name not in ['comprehensive_musical_context_interface.py', 'context_interface.py']:
            cmd.append(folder)
        
        if additional_args:
            cmd.extend(additional_args)
        
        print(f"\n🚀 Lancement: {script_name}")
        print(f"📂 Projet: {folder}")
        if additional_args:
            print(f"📋 Arguments: {' '.join(additional_args)}")
        print("-" * 50)
        
        try:
            result = subprocess.run(cmd, cwd=self.script_dir)
            success = result.returncode == 0
            
            if success:
                print(f"\n✅ {script_name} terminé avec succès")
            else:
                print(f"\n❌ {script_name} terminé avec des erreurs")
            
            return success
            
        except Exception as e:
            print(f"❌ Erreur lancement {script_name}: {e}")
            return False
    
    def workflow_express(self):
        """Workflow express: Profil → Analyse auto"""
        
        print(f"\n⚡ WORKFLOW EXPRESS")
        print("=" * 30)
        print("Étapes: Profil projet → Analyse automatique")
        
        if not self.current_project:
            project = self.select_project()
            if not project:
                return
        
        # Étape 1: Profil du projet
        print(f"\n📊 ÉTAPE 1/2 - Profil du projet")
        self.display_project_profile(self.current_project)
        input("Appuyez sur Entrée pour continuer...")
        
        # Étape 2: Analyse automatique
        print(f"\n🤖 ÉTAPE 2/2 - Analyse automatique")
        self.run_script('auto_complete_analysis.py', self.current_project)
        
        print(f"\n✅ WORKFLOW EXPRESS TERMINÉ !")
    
    def workflow_professional(self):
        """Workflow professionnel: Profil → Contexte → Spécialisé"""
        
        print(f"\n🎯 WORKFLOW PROFESSIONNEL")
        print("=" * 35)
        print("Étapes: Profil → Configuration → Analyse spécialisée")
        
        if not self.current_project:
            project = self.select_project()
            if not project:
                return
        
        # Étape 1: Profil
        print(f"\n📊 ÉTAPE 1/3 - Profil du projet")
        profile = self.display_project_profile(self.current_project)
        input("Appuyez sur Entrée pour continuer...")
        
        # Étape 2: Contexte
        print(f"\n🎨 ÉTAPE 2/3 - Configuration contextuelle")
        self.run_script('comprehensive_musical_context_interface.py')
        
        # Étape 3: Analyse spécialisée selon le profil
        print(f"\n🎯 ÉTAPE 3/3 - Analyse spécialisée")
        
        if profile and profile['type'] == 'stems_project':
            print("Projet stems détecté - Quel style musical ?")
            print("  1. 🎧 Électronique/Danse")
            print("  2. 🎸 Rock/Punk/Jazz")
            print("  3. 🤖 Automatique")
            
            style_choice = input("Choix [3]: ").strip()
            
            if style_choice == "1":
                self.run_script('electronic_dance_analysis.py', self.current_project)
            elif style_choice == "2":
                self.run_script('tech_smurf_complete_analysis.py', self.current_project)
            else:
                self.run_script('auto_complete_analysis.py', self.current_project)
        else:
            # Pour les autres types, analyse complète
            self.run_script('launch_complete_analysis.py', self.current_project)
        
        print(f"\n✅ WORKFLOW PROFESSIONNEL TERMINÉ !")
    
    def workflow_ai_complete(self):
        """Workflow IA complet: Toutes les synthèses"""
        
        print(f"\n🧠 WORKFLOW IA COMPLET")
        print("=" * 30)
        print("Toutes les synthèses intelligentes en série")
        
        if not self.current_project:
            project = self.select_project()
            if not project:
                return
        
        ai_scripts = [
            ('intelligent_synthesis.py', 'Synthèse intelligente basique'),
            ('advanced_classifier.py', 'Classificateur IA avancé'),
            ('master_aware_synthesis.py', 'Synthèse avec référence master'),
            ('final_synthesis_launcher.py', 'Synthèse finale avec IA avancée')
        ]
        
        for i, (script, description) in enumerate(ai_scripts, 1):
            print(f"\n🧠 ÉTAPE {i}/{len(ai_scripts)} - {description}")
            success = self.run_script(script, self.current_project)
            if not success:
                print(f"⚠️ Étape {i} échouée, continuation...")
            
            input("Appuyez sur Entrée pour l'étape suivante...")
        
        print(f"\n✅ WORKFLOW IA COMPLET TERMINÉ !")
    
    def handle_choice(self, choice):
        """Gère tous les choix possibles (version simplifiée)"""
        
        if choice == "0":
            print("👋 Au revoir !")
            return False
        
        # Sélection de projet
        elif choice == "p":
            self.select_project()
            return True
        
        elif choice == "s":
            self.scan_available_projects()
            return True
        
        # Analyses complètes
        elif choice == "1":
            print("\n🎯 ANALYSE COMPLÈTE STANDARD")
            print("Temporel + Parasites + Automations")
            if not self.current_project: self.select_project()
            if self.current_project: self.run_script('launch_complete_analysis.py', self.current_project)
        
        elif choice == "2":
            print("\n🤖 ANALYSE AUTOMATIQUE MULTI-GENRE")
            print("Détection automatique + Analyse adaptée")
            if not self.current_project: self.select_project()
            if self.current_project: self.run_script('auto_complete_analysis.py', self.current_project)
        
        elif choice == "3":
            print("\n📊 ANALYSE COMPLÈTE DE PROJET")
            print("Analyse exhaustive de tous les fichiers")
            if not self.current_project: self.select_project()
            if self.current_project: self.run_script('analyze_project.py', self.current_project)
        
        # Synthèses IA avancées
        elif choice == "4":
            print("\n🎨 SYNTHÈSE IA FINALE")
            print("Analyse + IA avancée + Rapport final")
            if not self.current_project: self.select_project()
            if self.current_project: self.run_script('final_synthesis_launcher.py', self.current_project)
        
        elif choice == "5":
            print("\n🎯 SYNTHÈSE MASTER-AWARE")
            print("Analyse avec référence master")
            if not self.current_project: self.select_project()
            if self.current_project: self.run_script('master_aware_synthesis.py', self.current_project)
        
        # Comparaisons avancées
        elif choice == "6":
            print("\n🔀 COMPARAISON MULTI-BANDES")
            print("Analyse comparative spectrale")
            if not self.current_project: self.select_project()
            if self.current_project: self.run_advanced_comparison_analysis()
        
        # Workflows complets
        elif choice == "7":
            print("\n⚡ WORKFLOW EXPRESS")
            self.workflow_express()
        
        elif choice == "8":
            print("\n🎯 WORKFLOW PROFESSIONNEL")
            self.workflow_professional()
        
        elif choice == "9":
            print("\n🧠 WORKFLOW IA COMPLET")
            self.workflow_ai_complete()
        
        elif choice == "10":
            print("\n🔬 WORKFLOW SCIENTIFIQUE")
            self.workflow_scientific()
        
        # Utilitaires
        elif choice == "u":
            self.show_analysis_history()
        
        elif choice == "c":
            self.cleanup_reports()
        
        elif choice == "h":
            self.show_help_documentation()
        
        else:
            print("❌ Choix invalide")
        
        return True
    
    def workflow_scientific(self):
        """Workflow scientifique: Toutes analyses + validation"""
        
        print(f"\n🔬 WORKFLOW SCIENTIFIQUE")
        print("=" * 35)
        print("Analyse exhaustive + validation croisée")
        
        if not self.current_project:
            project = self.select_project()
            if not project:
                return
        
        scientific_steps = [
            ('quick_audio_summary.py', 'Métadonnées de base'),
            ('launch_complete_analysis.py', 'Analyse complète standard'),
            ('parasite_detector.py', 'Détection de parasites'),
            ('automation_detective.py', 'Détection d\'automations'),
            ('intelligent_synthesis.py', 'Synthèse intelligente'),
            ('simple_master_validation.py', 'Validation master'),
            ('advanced_classifier.py', 'Classification IA')
        ]
        
        for i, (script, description) in enumerate(scientific_steps, 1):
            print(f"\n🔬 ÉTAPE {i}/{len(scientific_steps)} - {description}")
            success = self.run_script(script, self.current_project)
            if not success:
                print(f"⚠️ Étape {i} échouée, continuation...")
        
        print(f"\n✅ WORKFLOW SCIENTIFIQUE TERMINÉ !")
        print("📊 Consultez tous les rapports générés pour une analyse complète")
    
    def quick_scan_projects(self):
        """Scan rapide des projets (sans affichage)"""
        current_dir = Path(".")
        projects_found = []
        folder_count = 0
        
        for item in current_dir.iterdir():
            if item.is_dir():
                folder_count += 1
                if folder_count > 2:  # Limite à 2 dossiers scannés
                    break
                profile = self.detect_project_type(item)
                if profile and profile['files_count'] > 0:
                    projects_found.append((item, profile))
        
        return projects_found
    
    def scan_available_projects(self):
        """Scanne et affiche tous les projets disponibles (version limitée)"""
        
        print(f"\n🔍 SCAN DES PROJETS DISPONIBLES")
        print("=" * 45)
        
        current_dir = Path(".")
        projects_found = []
        folder_count = 0
        
        for item in current_dir.iterdir():
            if item.is_dir():
                folder_count += 1
                if folder_count > 2:  # Limite à 2 dossiers scannés
                    break
                profile = self.detect_project_type(item)
                if profile and profile['files_count'] > 0:
                    projects_found.append((item, profile))
        
        if not projects_found:
            print("❌ Aucun projet audio détecté dans ce répertoire")
            return
        
        # Tri par confiance décroissante
        projects_found.sort(key=lambda x: x[1]['confidence'], reverse=True)
        
        print(f"📁 {len(projects_found)} projet(s) détecté(s):")
        print()
        
        # Limiter l'affichage aux 3 premiers projets pour éviter le flood
        display_limit = min(3, len(projects_found))
        
        for i, (proj_path, profile) in enumerate(projects_found[:display_limit], 1):
            type_emoji = {
                'stems_project': '🎵',
                'mixed_project': '🎛️',
                'master_only': '🎯',
                'references_only': '📚',
                'unknown': '❓'
            }
            
            emoji = type_emoji.get(profile['type'], '📂')
            conf_bar = "█" * (profile['confidence'] // 10) + "░" * (10 - profile['confidence'] // 10)
            
            print(f"{i}. {emoji} {proj_path.name}")
            print(f"   [{conf_bar}] {profile['confidence']}%")
            print(f"   {profile['files_count']} fichiers")
            print()
        
        if len(projects_found) > 3:
            print(f"... et {len(projects_found) - 3} autres projets")
            print()
    
    def show_analysis_history(self):
        """Affiche l'historique des analyses"""
        
        print(f"\n📋 HISTORIQUE DES ANALYSES")
        print("=" * 40)
        
        if not self.current_project:
            print("❌ Aucun projet sélectionné")
            return
        
        project_path = Path(self.current_project)
        reports = []
        
        # Recherche de tous les rapports
        for pattern in ['*.txt', '*.json', '*.png']:
            reports.extend(list(project_path.glob(pattern)))
        
        if not reports:
            print("📂 Aucun rapport trouvé dans le projet")
            return
        
        # Tri par date de modification
        reports.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        print(f"📊 {len(reports)} rapport(s) trouvé(s):")
        print()
        
        for report in reports[:10]:  # Top 10 plus récents
            mtime = datetime.fromtimestamp(report.stat().st_mtime)
            size_mb = report.stat().st_size / (1024 * 1024)
            
            file_type = "📄" if report.suffix == '.txt' else "📊" if report.suffix == '.json' else "📈"
            
            print(f"{file_type} {report.name}")
            print(f"   Date: {mtime.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"   Taille: {size_mb:.2f} MB")
            print()
    
    def cleanup_reports(self):
        """Nettoyage intelligent des rapports"""
        
        print(f"\n🧹 NETTOYAGE DES RAPPORTS")
        print("=" * 35)
        
        if not self.current_project:
            print("❌ Aucun projet sélectionné")
            return
        
        project_path = Path(self.current_project)
        
        # Types de fichiers à nettoyer
        cleanup_patterns = {
            'reports': ['*_report.txt', '*_analysis.txt'],
            'json': ['*.json'],
            'images': ['*.png', '*.jpg'],
            'temp': ['temp_*', '*_temp*']
        }
        
        for category, patterns in cleanup_patterns.items():
            files_found = []
            for pattern in patterns:
                files_found.extend(list(project_path.glob(pattern)))
            
            if files_found:
                print(f"\n📁 {category.upper()}: {len(files_found)} fichier(s)")
                for f in files_found[:3]:  # Affiche les 3 premiers
                    print(f"  • {f.name}")
                if len(files_found) > 3:
                    print(f"  ... et {len(files_found) - 3} autre(s)")
        
        print(f"\n❓ Voulez-vous nettoyer certains types de fichiers ?")
        print("1. Tout garder")
        print("2. Supprimer les fichiers temporaires uniquement")
        print("3. Supprimer les anciens rapports (garde les 3 plus récents)")
        print("4. Nettoyage complet (garde uniquement les masters)")
        
        cleanup_choice = input("Choix [1]: ").strip()
        
        if cleanup_choice == "2":
            # Suppression des temporaires
            temp_files = []
            for pattern in cleanup_patterns['temp']:
                temp_files.extend(list(project_path.glob(pattern)))
            
            for temp_file in temp_files:
                temp_file.unlink()
                print(f"🗑️ Supprimé: {temp_file.name}")
            
            print(f"✅ {len(temp_files)} fichier(s) temporaire(s) supprimé(s)")
        
        elif cleanup_choice in ["3", "4"]:
            print("🚧 Fonction de nettoyage avancée en développement")
    
    def compare_projects(self):
        """Compare plusieurs projets"""
        
        print(f"\n📊 COMPARAISON DE PROJETS")
        print("=" * 35)
        print("🚧 Fonction en développement")
        print("📝 Permettra de comparer les rapports de plusieurs projets")
    
    def run_advanced_comparison_analysis(self):
        """Lance l'analyse comparative multi-bandes avancée"""
        
        log_analysis_start("advanced_comparison_analysis", str(self.current_project))
        
        print(f"\n🎛️ ANALYSE COMPARATIVE MULTI-BANDES")
        print("=" * 45)
        print("Comparaison détaillée avec analyse par bandes de fréquences")
        print()
        
        if not self.current_project:
            print("❌ Aucun projet sélectionné")
            return
        
        project_path = Path(self.current_project)
        
        # Vérification de l'environnement virtuel
        venv_active = hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)
        
        if not venv_active:
            print("⚠️ ATTENTION: Environnement virtuel non activé")
            print("💡 Pour activer: source audio_analysis_env/bin/activate")
            print("📝 Ou voir le fichier 'launchvenv' pour les instructions")
            print()
        
        # Tentative d'import de l'analyseur avancé
        advanced_available = False
        try:
            # Test import librosa
            import librosa
            from advanced_comparison_analyzer import AdvancedComparisonAnalyzer
            advanced_available = True
            print("✅ Analyseur avancé (librosa) disponible")
        except ImportError:
            print("⚠️ Analyseur avancé non disponible - utilisation de la version simplifiée")
            try:
                from simple_comparison_analyzer import SimpleComparisonAnalyzer
                print("✅ Analyseur simplifié chargé")
            except ImportError as e:
                print(f"❌ Impossible de charger l'analyseur: {e}")
                return
        
        if advanced_available:
            print("🔍 Types de comparaison disponibles (MODE AVANCÉ):")
            print("  1. 🎵 Stems → Master (traitements de mastering)")
            print("  2. 🎯 Master → Référence (qualité et style)")  
            print("  3. 🔀 Comparaison complète (stems/master/référence)")
            print("  4. 📊 Analyse par bandes personnalisée")
            print()
            
            try:
                comp_choice = input("Type de comparaison (1-4) [1]: ").strip()
                comp_choice = comp_choice if comp_choice else "1"
                
                analyzer = AdvancedComparisonAnalyzer()
                
                if comp_choice == "1":
                    self._run_stems_to_master_comparison(analyzer, project_path)
                elif comp_choice == "2":
                    self._run_master_to_reference_comparison(analyzer, project_path)
                elif comp_choice == "3":
                    self._run_complete_comparison(analyzer, project_path)
                elif comp_choice == "4":
                    self._run_custom_band_analysis(analyzer, project_path)
                else:
                    print("❌ Choix invalide")
            except Exception as e:
                print(f"❌ Erreur dans l'analyse avancée: {e}")
        else:
            print("🔍 Types de comparaison disponibles (MODE SIMPLIFIÉ):")
            print("  1. 📊 Comparaison de deux fichiers")
            print("  2. 📂 Analyse complète du projet")
            print()
            
            try:
                comp_choice = input("Type de comparaison (1-2) [1]: ").strip()
                comp_choice = comp_choice if comp_choice else "1"
                
                analyzer = SimpleComparisonAnalyzer()
                
                if comp_choice == "1":
                    self._run_simple_file_comparison(analyzer, project_path)
                elif comp_choice == "2":
                    self._run_simple_project_analysis(analyzer, project_path)
                else:
                    print("❌ Choix invalide")
            except Exception as e:
                print(f"❌ Erreur dans l'analyse simplifiée: {e}")
    
    def _run_stems_to_master_comparison(self, analyzer, project_path):
        """Comparaison stems → master"""
        
        print("\n🔀 ANALYSE STEMS → MASTER")
        print("-" * 30)
        
        # Recherche des fichiers
        audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
        # Détection améliorée des masters
        master_files = []
        for f in audio_files:
            name = f.name.lower()
            is_master = name.startswith('master') or ('final' in name and 'track' not in name) or ('bounce' in name and 'track' not in name)
            if is_master:
                master_files.append(f)
        stem_files = [f for f in audio_files if f not in master_files]
        
        if not master_files:
            print("❌ Aucun master trouvé")
            return
        
        if not stem_files:
            print("❌ Aucun stem trouvé")
            return
        
        master_file = master_files[0]
        print(f"🎯 Master: {master_file.name}")
        print(f"🎵 {len(stem_files)} stems détectés")
        
        try:
            import librosa
            
            # Chargement du master
            master_data, sr = librosa.load(master_file, sr=None)
            
            # Chargement des stems
            stems_data = {}
            for stem_file in stem_files:
                try:
                    stem_data, _ = librosa.load(stem_file, sr=sr)
                    # Ajustement de longueur
                    if len(stem_data) > len(master_data):
                        stem_data = stem_data[:len(master_data)]
                    elif len(stem_data) < len(master_data):
                        import numpy as np
                        stem_data = np.pad(stem_data, (0, len(master_data) - len(stem_data)))
                    stems_data[stem_file.stem] = stem_data
                except Exception as e:
                    print(f"⚠️ Erreur stem {stem_file.name}: {e}")
            
            # Analyse comparative
            results = analyzer.compare_stems_to_master(stems_data, master_data)
            
            # Sauvegarde
            analyzer.save_comparison_report(
                results, 
                project_path, 
                "stems_to_master_comparison.json"
            )
            
        except Exception as e:
            print(f"❌ Erreur dans l'analyse: {e}")
    
    def _run_master_to_reference_comparison(self, analyzer, project_path):
        """Comparaison master → référence"""
        
        print("\n🎯 ANALYSE MASTER → RÉFÉRENCE")
        print("-" * 35)
        
        # Recherche du master
        audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
        # Détection améliorée des masters
        master_files = []
        for f in audio_files:
            name = f.name.lower()
            is_master = name.startswith('master') or ('final' in name and 'track' not in name) or ('bounce' in name and 'track' not in name)
            if is_master:
                master_files.append(f)
        
        if not master_files:
            print("❌ Aucun master trouvé")
            return
        
        # Recherche des références
        ref_files = [f for f in audio_files if any(pattern in f.name.lower() 
                    for pattern in ['ref', 'reference', 'demo', 'inspiration'])]
        
        if not ref_files:
            print("❌ Aucune référence trouvée")
            print("💡 Ajoutez un fichier avec 'ref' dans le nom")
            return
        
        master_file = master_files[0]
        ref_file = ref_files[0]
        
        print(f"🎯 Master: {master_file.name}")
        print(f"📚 Référence: {ref_file.name}")
        
        try:
            import librosa
            
            # Chargement des fichiers
            master_data, sr = librosa.load(master_file, sr=None)
            ref_data, _ = librosa.load(ref_file, sr=sr)
            
            # Analyse comparative
            results = analyzer.compare_master_to_reference(master_data, ref_data)
            
            # Sauvegarde
            analyzer.save_comparison_report(
                results, 
                project_path, 
                "master_to_reference_comparison.json"
            )
            
        except Exception as e:
            print(f"❌ Erreur dans l'analyse: {e}")
    
    def _run_complete_comparison(self, analyzer, project_path):
        """Comparaison complète stems/master/référence"""
        
        print("\n🔀 ANALYSE COMPLÈTE")
        print("-" * 20)
        print("Analyse stems → master → référence")
        
        # Lance les deux analyses
        self._run_stems_to_master_comparison(analyzer, project_path)
        print()
        self._run_master_to_reference_comparison(analyzer, project_path)
        
        print("\n✅ Analyse complète terminée!")
        print("📁 Consultez les fichiers JSON générés pour les détails")
    
    def _run_custom_band_analysis(self, analyzer, project_path):
        """Analyse par bandes personnalisée"""
        
        print("\n📊 ANALYSE PAR BANDES PERSONNALISÉE")
        print("-" * 40)
        
        print("🎛️ Types de bandes disponibles:")
        print("  1. Traditionnelles 3-way (Graves/Mediums/Aigus)")
        print("  2. Étendues 7-way (analyse fine)")
        print("  3. Spécialisées par genre (kick, snare, vocal, etc.)")
        print("  4. Toutes les bandes")
        
        band_choice = input("\nType de bandes (1-4) [1]: ").strip()
        
        band_sets = {
            '1': 'traditional',
            '2': 'extended', 
            '3': 'genre_specific',
            '4': 'all'
        }
        
        band_set = band_sets.get(band_choice, 'traditional')
        
        # Sélection des fichiers à comparer
        audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
        
        if len(audio_files) < 2:
            print("❌ Au moins 2 fichiers audio nécessaires")
            return
        
        print(f"\n📁 {len(audio_files)} fichiers trouvés:")
        # Limite l'affichage à 5 fichiers maximum
        for i, file in enumerate(audio_files[:5], 1):
            print(f"  {i}. {file.name}")
        if len(audio_files) > 5:
            print(f"  ... et {len(audio_files) - 5} autres fichiers")
        
        try:
            file1_idx = int(input(f"\nFichier 1 (1-{len(audio_files)}): ")) - 1
            file2_idx = int(input(f"Fichier 2 (1-{len(audio_files)}): ")) - 1
            
            file1 = audio_files[file1_idx]
            file2 = audio_files[file2_idx]
            
            import librosa
            
            # Chargement
            audio1, sr = librosa.load(file1, sr=None)
            audio2, _ = librosa.load(file2, sr=sr)
            
            # Comparaison
            results = analyzer.compare_frequency_bands(
                audio1, audio2, 
                band_set=band_set,
                comparison_name=f"{file1.stem} vs {file2.stem}"
            )
            
            # Sauvegarde
            analyzer.save_comparison_report(
                results, 
                project_path, 
                f"custom_comparison_{file1.stem}_vs_{file2.stem}.json"
            )
            
        except (ValueError, IndexError):
            print("❌ Sélection invalide")
        except Exception as e:
            print(f"❌ Erreur dans l'analyse: {e}")
    
    def _run_simple_file_comparison(self, analyzer, project_path):
        """Comparaison simple de deux fichiers"""
        
        print("\n📊 COMPARAISON SIMPLE DE DEUX FICHIERS")
        print("-" * 40)
        
        # Recherche des fichiers
        audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
        
        if len(audio_files) < 2:
            print(f"❌ Au moins 2 fichiers WAV nécessaires (trouvé: {len(audio_files)})")
            return
        
        print(f"📁 {len(audio_files)} fichiers trouvés:")
        # Limite l'affichage à 5 fichiers maximum
        for i, file in enumerate(audio_files[:5], 1):
            size_mb = file.stat().st_size / (1024 * 1024)
            print(f"  {i}. {file.name} ({size_mb:.1f} MB)")
        if len(audio_files) > 5:
            print(f"  ... et {len(audio_files) - 5} autres fichiers")
        
        try:
            file1_idx = int(input(f"\nFichier 1 (1-{len(audio_files)}): ")) - 1
            file2_idx = int(input(f"Fichier 2 (1-{len(audio_files)}): ")) - 1
            
            if 0 <= file1_idx < len(audio_files) and 0 <= file2_idx < len(audio_files):
                file1 = audio_files[file1_idx]
                file2 = audio_files[file2_idx]
                
                # Comparaison
                results = analyzer.compare_two_files(file1, file2)
                
                if results:
                    # Sauvegarde
                    analyzer.save_comparison_report(
                        results, 
                        project_path, 
                        f"simple_comparison_{file1.stem}_vs_{file2.stem}.json"
                    )
            else:
                print("❌ Sélection invalide")
                
        except ValueError:
            print("❌ Veuillez entrer des nombres valides")
        except Exception as e:
            print(f"❌ Erreur dans la comparaison: {e}")
    
    def _run_simple_project_analysis(self, analyzer, project_path):
        """Analyse simple complète du projet"""
        
        print("\n📂 ANALYSE SIMPLE DU PROJET")
        print("-" * 30)
        
        try:
            # Analyse complète du projet
            results = analyzer.compare_project_files(project_path)
            
            if results:
                # Sauvegarde
                analyzer.save_comparison_report(
                    results, 
                    project_path, 
                    "simple_project_analysis.json"
                )
                
                print("\n✅ Analyse du projet terminée!")
                print("💡 Consultez le fichier JSON généré pour les détails")
            else:
                print("❌ Impossible d'analyser le projet")
                
        except Exception as e:
            print(f"❌ Erreur dans l'analyse: {e}")

    def show_help_documentation(self):
        """Affiche l'aide et la documentation complète"""
        
        print(f"\n❓ AIDE ET DOCUMENTATION")
        print("=" * 40)
        print()
        
        print("📖 DOCUMENTATION PRINCIPALE:")
        print("  • CLAUDE.md - Documentation complète du système")
        print("  • README_VENV.md - Guide environnement virtuel")
        print()
        
        print("🔬 ANALYSES COMPLÈTES:")
        print("  1. Analyse Complète Standard:")
        print("     - Analyse temporelle (RMS, dynamique)")
        print("     - Détection de parasites (cracks, clips)")
        print("     - Détection d'automations fantômes")
        print("     - Script: launch_complete_analysis.py")
        print()
        print("  2. Analyse Automatique Multi-Genre:")
        print("     - Détection automatique du type de projet")
        print("     - Analyse adaptée au genre musical")
        print("     - Classification intelligente")
        print("     - Script: auto_complete_analysis.py")
        print()
        print("  3. Analyse Complète de Projet:")
        print("     - Scan de tous les fichiers audio")
        print("     - Comparaisons inter-fichiers")
        print("     - Rapport consolidé")
        print("     - Script: analyze_project.py")
        print()
        
        print("🧠 SYNTHÈSES IA:")
        print("  4. Synthèse IA Finale:")
        print("     - Analyse + Intelligence artificielle")
        print("     - Rapport final enrichi")
        print("     - Script: final_synthesis_launcher.py")
        print()
        print("  5. Synthèse Master-Aware:")
        print("     - Prise en compte des masters")
        print("     - Comparaison stems/master")
        print("     - Script: master_aware_synthesis.py")
        print()
        
        print("📈 COMPARAISONS AVANCÉES:")
        print("  6. Comparaison Multi-Bandes:")
        print("     - Analyse spectrale par bandes")
        print("     - Comparaison stems/master/référence")
        print("     - Nécessite environnement virtuel")
        print("     - Script: advanced_comparison_analyzer.py")
        print()
        
        print("🔄 WORKFLOWS:")
        print("  7. Express: Profil → Analyse auto")
        print("  8. Professionnel: Profil → Contexte → Spécialisé")
        print("  9. IA Complet: Toutes les synthèses IA")
        print("  10. Scientifique: Analyse exhaustive")
        print()
        
        print("🛠️ ENVIRONNEMENT VIRTUEL:")
        print("  • Activation: source audio_analysis_env/bin/activate")
        print("  • Nécessaire pour analyses avancées avec librosa")
        print("  • Mode simplifié disponible sans venv")
        print()
        
        print("📁 STRUCTURE DES FICHIERS:")
        print("  • stems_*/ : Dossiers de projets")
        print("  • master*.wav : Fichiers master")
        print("  • reference*.mp3 : Fichiers de référence")
        print("  • Rapports générés dans les dossiers projets")
        print()
        
        input("Appuyez sur Entrée pour continuer...")
    
    def run(self):
        """Lance le meta-lanceur"""
        
        log_info("Initialisation de l'interface meta-lanceur")
        
        print("🎵 META-LANCEUR AUDIO ULTIME")
        print("Interface exhaustive pour toutes vos analyses audio")
        print()
        
        # Scan initial léger (désactivé pour éviter le spam)
        log_info("Initialisation du meta-lanceur")
        self.suggested_projects = []
        log_info("Scan rapide désactivé au démarrage")
        
        while True:
            try:
                choice = self.main_menu()
                log_info(f"Choix utilisateur: {choice}")
                
                if not self.handle_choice(choice):
                    log_info("Utilisateur a choisi de quitter")
                    break
                
                # Demande si on continue
                print(f"\n" + "=" * 60)
                continue_choice = input("Autre analyse ? (o/n) [o]: ").strip().lower()
                if continue_choice in ['n', 'non', 'no']:
                    print("👋 Analyses terminées !")
                    break
                
                print()
                
            except KeyboardInterrupt:
                print(f"\n\n👋 Meta-lanceur interrompu !")
                break
            except Exception as e:
                log_error("Erreur dans la boucle principale du meta-lanceur", e, {"choice": choice if 'choice' in locals() else "unknown"})
                print(f"\n❌ Erreur inattendue: {e}")
                continue

    def run_statistical_frequency_analysis(self):
        """Lance l'analyse statistique par bandes de fréquence (écart-type)"""
        
        log_analysis_start("statistical_frequency_analysis", str(self.current_project))
        
        print(f"\n📊 ANALYSE STATISTIQUE PAR BANDES")
        print("=" * 45)
        print("Calcul d'écart-type et métriques statistiques par bande de fréquence")
        print()
        
        if not self.current_project:
            print("❌ Aucun projet sélectionné")
            return
        
        project_path = Path(self.current_project)
        
        # Vérification environnement
        venv_active = hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)
        if not venv_active:
            print("⚠️ ATTENTION: Environnement virtuel non activé")
            print("💡 Pour activer: source audio_analysis_env/bin/activate")
            print()
        
        try:
            from statistical_frequency_analyzer import StatisticalFrequencyAnalyzer
            print("✅ Analyseur statistique chargé")
        except ImportError as e:
            print(f"❌ Impossible de charger l'analyseur statistique: {e}")
            return
        
        # Détection des fichiers disponibles
        audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
        
        if len(audio_files) < 2:
            print("❌ Au moins 2 fichiers audio requis pour la comparaison")
            return
        
        # Affichage des fichiers
        print("📁 Fichiers détectés:")
        for i, f in enumerate(audio_files, 1):
            print(f"  {i}. {f.name}")
        print()
        
        # Sélection des fichiers à comparer
        try:
            choice1 = int(input("Premier fichier (numéro): ")) - 1
            choice2 = int(input("Deuxième fichier (numéro): ")) - 1
            
            if 0 <= choice1 < len(audio_files) and 0 <= choice2 < len(audio_files) and choice1 != choice2:
                file1 = audio_files[choice1]
                file2 = audio_files[choice2]
                
                print(f"\n🔍 Comparaison: {file1.name} vs {file2.name}")
                print("⏳ Traitement en cours...")
                
                # Analyse
                analyzer = StatisticalFrequencyAnalyzer()
                
                import librosa
                audio1, sr = librosa.load(str(file1), sr=None)
                audio2, sr = librosa.load(str(file2), sr=None)
                
                # Limitation pour performance
                duration = min(len(audio1), len(audio2), sr * 60)  # 1 minute max
                audio1 = audio1[:duration]
                audio2 = audio2[:duration]
                
                results = analyzer.compare_statistical_features(
                    audio1, audio2,
                    f"{file1.stem} vs {file2.stem}",
                    file1.stem, file2.stem
                )
                
                report_file = analyzer.generate_advanced_comparison_report(results)
                print(f"\n✅ Analyse terminée ! Rapport: {report_file}")
                
            else:
                print("❌ Sélection invalide")
                
        except (ValueError, KeyboardInterrupt) as e:
            print(f"❌ Erreur: {e}")
        except Exception as e:
            print(f"❌ Erreur lors de l'analyse: {e}")

    def run_multi_features_analysis(self):
        """Lance l'analyse multi-features avancée (MFCC, Chroma, Spectral)"""
        
        log_analysis_start("multi_features_analysis", str(self.current_project))
        
        print(f"\n🚀 ANALYSE MULTI-FEATURES 2025")
        print("=" * 45)
        print("Features: MFCC, Chroma, Tonnetz, Spectral + DTW")
        print()
        
        if not self.current_project:
            print("❌ Aucun projet sélectionné")
            return
        
        project_path = Path(self.current_project)
        
        # Vérification environnement
        venv_active = hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)
        if not venv_active:
            print("⚠️ ATTENTION: Environnement virtuel requis")
            print("💡 Pour activer: source audio_analysis_env/bin/activate")
            return
        
        try:
            from advanced_multi_feature_analyzer import AdvancedMultiFeatureAnalyzer
            print("✅ Analyseur multi-features chargé")
        except ImportError as e:
            print(f"❌ Impossible de charger l'analyseur multi-features: {e}")
            return
        
        # Détection des fichiers disponibles
        audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
        
        if len(audio_files) < 2:
            print("❌ Au moins 2 fichiers audio requis pour la comparaison")
            return
        
        # Affichage des fichiers
        print("📁 Fichiers détectés:")
        for i, f in enumerate(audio_files, 1):
            print(f"  {i}. {f.name}")
        print()
        
        # Sélection des fichiers à comparer
        try:
            choice1 = int(input("Premier fichier (numéro): ")) - 1
            choice2 = int(input("Deuxième fichier (numéro): ")) - 1
            
            if 0 <= choice1 < len(audio_files) and 0 <= choice2 < len(audio_files) and choice1 != choice2:
                file1 = audio_files[choice1]
                file2 = audio_files[choice2]
                
                print(f"\n🔍 Comparaison multi-features: {file1.name} vs {file2.name}")
                print("⏳ Extraction de features en cours (cela peut prendre du temps)...")
                
                # Analyse
                analyzer = AdvancedMultiFeatureAnalyzer()
                
                import librosa
                audio1, sr = librosa.load(str(file1), sr=None)
                audio2, sr = librosa.load(str(file2), sr=None)
                
                # Limitation pour performance (30 secondes)
                duration = min(len(audio1), len(audio2), sr * 30)
                audio1 = audio1[:duration]
                audio2 = audio2[:duration]
                
                results = analyzer.comprehensive_comparison(
                    audio1, audio2,
                    f"{file1.stem} vs {file2.stem} (Multi-Features)",
                    file1.stem, file2.stem
                )
                
                # Sauvegarde
                output_file = f"multi_features_{file1.stem}_vs_{file2.stem}.json"
                with open(output_file, 'w', encoding='utf-8') as f:
                    import json
                    json.dump(results, f, indent=2, ensure_ascii=False)
                
                print(f"\n✅ Analyse multi-features terminée ! Rapport: {output_file}")
                
            else:
                print("❌ Sélection invalide")
                
        except (ValueError, KeyboardInterrupt) as e:
            print(f"❌ Erreur: {e}")
        except Exception as e:
            print(f"❌ Erreur lors de l'analyse: {e}")

def main():
    """Point d'entrée principal"""
    
    log_info("Démarrage du meta-lanceur", {"version": "ultimate", "timestamp": datetime.now().isoformat()})
    
    try:
        launcher = UltimateAudioLauncher()
        launcher.run()
        log_info("Arrêt normal du meta-lanceur")
    except Exception as e:
        log_error("Crash du meta-lanceur", e, {"context": "main"})
        raise

if __name__ == "__main__":
    main()