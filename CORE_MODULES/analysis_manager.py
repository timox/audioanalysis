#!/usr/bin/env python3
"""
Gestionnaire d'Analyses avec Archivage
Sépare analyses en cours vs historique
"""

import json
import shutil
from pathlib import Path
from datetime import datetime

class AnalysisManager:
    """Gestionnaire pour organiser et archiver les analyses"""
    
    def __init__(self, project_path="stems_renoise"):
        self.project_path = Path(project_path)
        self.current_dir = self.project_path / "analyses_current"
        self.archive_dir = self.project_path / "analyses_archive"
        self.setup_directories()
    
    def setup_directories(self):
        """Créer la structure de dossiers"""
        self.current_dir.mkdir(exist_ok=True)
        self.archive_dir.mkdir(exist_ok=True)
        
        # Créer les sous-dossiers d'archive par date
        today = datetime.now().strftime("%Y-%m")
        monthly_archive = self.archive_dir / today
        monthly_archive.mkdir(exist_ok=True)
        
        print(f"📁 Structure créée :")
        print(f"  📊 Analyses en cours: {self.current_dir}")
        print(f"  📚 Archives: {self.archive_dir}")
        print(f"  📅 Archive mensuelle: {monthly_archive}")
    
    def migrate_existing_analyses(self):
        """Migrer les analyses existantes vers la nouvelle structure"""
        print("\n🔄 Migration des analyses existantes...")
        
        # Patterns d'analyses à migrer
        analysis_patterns = [
            "*.json",
            "*_analysis.txt",
            "*_comparison.json",
            "*_synthesis.json",
            "*_report.txt"
        ]
        
        migrated_count = 0
        
        for pattern in analysis_patterns:
            for file in self.project_path.glob(pattern):
                if file.parent == self.project_path:  # Seulement les fichiers racine
                    # Déterminer si c'est une analyse en cours ou à archiver
                    file_age_days = (datetime.now() - datetime.fromtimestamp(file.stat().st_mtime)).days
                    
                    if file_age_days < 7:  # Moins d'une semaine = en cours
                        destination = self.current_dir / file.name
                        action = "→ En cours"
                    else:  # Plus ancien = archive
                        month = datetime.fromtimestamp(file.stat().st_mtime).strftime("%Y-%m")
                        archive_month = self.archive_dir / month
                        archive_month.mkdir(exist_ok=True)
                        destination = archive_month / file.name
                        action = f"→ Archive {month}"
                    
                    if not destination.exists():
                        shutil.move(str(file), str(destination))
                        migrated_count += 1
                        print(f"  📄 {file.name} {action}")
        
        print(f"\n✅ {migrated_count} fichier(s) migré(s)")
    
    def create_new_analysis_session(self, session_name=None):
        """Créer une nouvelle session d'analyse"""
        if not session_name:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            session_name = f"session_{timestamp}"
        
        session_dir = self.current_dir / session_name
        session_dir.mkdir(exist_ok=True)
        
        # Créer un fichier de métadonnées pour la session
        session_meta = {
            "session_name": session_name,
            "created_at": datetime.now().isoformat(),
            "project_path": str(self.project_path),
            "status": "active",
            "analyses_completed": []
        }
        
        meta_file = session_dir / "session_metadata.json"
        with open(meta_file, 'w', encoding='utf-8') as f:
            json.dump(session_meta, f, indent=2, ensure_ascii=False)
        
        print(f"🆕 Nouvelle session créée : {session_name}")
        print(f"📁 Dossier : {session_dir}")
        
        return session_dir
    
    def archive_current_analyses(self, archive_name=None):
        """Archiver les analyses en cours"""
        if not archive_name:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            archive_name = f"archive_{timestamp}"
        
        # Créer le dossier d'archive avec timestamp
        today = datetime.now().strftime("%Y-%m")
        monthly_archive = self.archive_dir / today
        monthly_archive.mkdir(exist_ok=True)
        
        archive_session = monthly_archive / archive_name
        archive_session.mkdir(exist_ok=True)
        
        # Déplacer tous les fichiers du dossier current
        archived_count = 0
        for file in self.current_dir.iterdir():
            if file.is_file():
                destination = archive_session / file.name
                shutil.move(str(file), str(destination))
                archived_count += 1
                print(f"  📄 {file.name} → Archive")
            elif file.is_dir():
                destination = archive_session / file.name
                shutil.move(str(file), str(destination))
                archived_count += 1
                print(f"  📁 {file.name}/ → Archive")
        
        # Créer un fichier de métadonnées pour l'archive
        archive_meta = {
            "archive_name": archive_name,
            "archived_at": datetime.now().isoformat(),
            "original_project": str(self.project_path),
            "files_count": archived_count,
            "archive_reason": "Manual archiving"
        }
        
        meta_file = archive_session / "archive_metadata.json"
        with open(meta_file, 'w', encoding='utf-8') as f:
            json.dump(archive_meta, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ {archived_count} élément(s) archivé(s) dans {archive_name}")
        return archive_session
    
    def list_current_analyses(self):
        """Lister les analyses en cours"""
        print("\n📊 ANALYSES EN COURS :")
        print("=" * 30)
        
        if not list(self.current_dir.iterdir()):
            print("  (Aucune analyse en cours)")
            return []
        
        current_analyses = []
        for item in self.current_dir.iterdir():
            if item.is_file():
                size_kb = item.stat().st_size / 1024
                mtime = datetime.fromtimestamp(item.stat().st_mtime)
                current_analyses.append({
                    "name": item.name,
                    "type": "file",
                    "size_kb": size_kb,
                    "modified": mtime,
                    "path": item
                })
                print(f"  📄 {item.name} ({size_kb:.1f} KB) - {mtime.strftime('%Y-%m-%d %H:%M')}")
            elif item.is_dir():
                file_count = len(list(item.iterdir()))
                current_analyses.append({
                    "name": item.name,
                    "type": "directory", 
                    "file_count": file_count,
                    "path": item
                })
                print(f"  📁 {item.name}/ ({file_count} fichiers)")
        
        return current_analyses
    
    def list_archived_analyses(self, limit=10):
        """Lister les analyses archivées"""
        print(f"\n📚 ANALYSES ARCHIVÉES (dernières {limit}) :")
        print("=" * 40)
        
        archived_sessions = []
        
        # Parcourir les dossiers mensuels
        for month_dir in sorted(self.archive_dir.iterdir(), reverse=True):
            if month_dir.is_dir():
                print(f"\n📅 {month_dir.name} :")
                
                # Parcourir les sessions dans le mois
                month_sessions = sorted(month_dir.iterdir(), 
                                      key=lambda x: x.stat().st_mtime, 
                                      reverse=True)
                
                for session in month_sessions[:limit]:
                    if session.is_dir():
                        file_count = len(list(session.iterdir()))
                        mtime = datetime.fromtimestamp(session.stat().st_mtime)
                        
                        archived_sessions.append({
                            "name": session.name,
                            "month": month_dir.name,
                            "file_count": file_count,
                            "archived_at": mtime,
                            "path": session
                        })
                        
                        # Chercher les métadonnées
                        meta_file = session / "archive_metadata.json"
                        if meta_file.exists():
                            try:
                                with open(meta_file, 'r', encoding='utf-8') as f:
                                    meta = json.load(f)
                                archive_reason = meta.get("archive_reason", "Unknown")
                                print(f"    📦 {session.name} ({file_count} fichiers) - {archive_reason}")
                            except:
                                print(f"    📦 {session.name} ({file_count} fichiers)")
                        else:
                            print(f"    📦 {session.name} ({file_count} fichiers)")
                
                if len(archived_sessions) >= limit:
                    break
        
        return archived_sessions
    
    def restore_archived_analysis(self, archive_path):
        """Restaurer une analyse archivée vers les analyses en cours"""
        archive_path = Path(archive_path)
        
        if not archive_path.exists():
            print(f"❌ Archive introuvable : {archive_path}")
            return False
        
        # Créer un nom unique pour éviter les conflits
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        restored_name = f"restored_{archive_path.name}_{timestamp}"
        destination = self.current_dir / restored_name
        
        shutil.copytree(str(archive_path), str(destination))
        
        print(f"✅ Archive restaurée : {archive_path.name}")
        print(f"📁 Disponible dans : {destination}")
        
        return destination
    
    def get_current_analysis_path(self, analysis_type="intelligent_synthesis"):
        """Obtenir le chemin vers un type d'analyse en cours"""
        # Chercher d'abord dans les analyses en cours
        for pattern in [f"{analysis_type}.json", f"*{analysis_type}*.json"]:
            matches = list(self.current_dir.glob(pattern))
            if matches:
                return matches[0]
        
        # Si pas trouvé, chercher dans le dossier racine (ancien système)
        for pattern in [f"{analysis_type}.json", f"*{analysis_type}*.json"]:
            matches = list(self.project_path.glob(pattern))
            if matches:
                return matches[0]
        
        return None

def main():
    """Interface en ligne de commande"""
    print("🗃️ GESTIONNAIRE D'ANALYSES AUDIO")
    print("=" * 40)
    
    manager = AnalysisManager()
    
    while True:
        print("\n📋 OPTIONS :")
        print("  1. 📊 Voir analyses en cours")
        print("  2. 📚 Voir analyses archivées")
        print("  3. 🔄 Migrer analyses existantes")
        print("  4. 🆕 Créer nouvelle session")
        print("  5. 📦 Archiver analyses actuelles")
        print("  6. ♻️ Restaurer une archive")
        print("  0. ❌ Quitter")
        
        choice = input("\nVotre choix [1]: ").strip()
        
        if not choice:
            choice = "1"
        
        if choice == "0":
            print("👋 Au revoir !")
            break
        elif choice == "1":
            manager.list_current_analyses()
        elif choice == "2":
            manager.list_archived_analyses()
        elif choice == "3":
            manager.migrate_existing_analyses()
        elif choice == "4":
            session_name = input("Nom de session (optionnel): ").strip()
            manager.create_new_analysis_session(session_name if session_name else None)
        elif choice == "5":
            archive_name = input("Nom d'archive (optionnel): ").strip()
            manager.archive_current_analyses(archive_name if archive_name else None)
        elif choice == "6":
            archived = manager.list_archived_analyses(5)
            if archived:
                try:
                    idx = int(input("Numéro d'archive à restaurer: ")) - 1
                    if 0 <= idx < len(archived):
                        manager.restore_archived_analysis(archived[idx]["path"])
                    else:
                        print("❌ Sélection invalide")
                except ValueError:
                    print("❌ Veuillez entrer un numéro")
        else:
            print("❌ Choix invalide")
        
        input("\nAppuyez sur Entrée pour continuer...")

if __name__ == "__main__":
    main()