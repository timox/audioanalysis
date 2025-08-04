#!/usr/bin/env python3
"""
Utilitaire de Renommage Intelligent
Renomme les fichiers audio selon la nouvelle norme PROJECT_TYPE_ID_DESCRIPTOR.wav
"""

import json
import shutil
from pathlib import Path
from datetime import datetime
from smart_file_classifier import SmartFileClassifier

class FileRenamer:
    """Utilitaire pour renommer les fichiers selon la nouvelle norme"""
    
    def __init__(self, project_path: Path, dry_run: bool = True):
        self.project_path = Path(project_path)
        self.dry_run = dry_run
        self.classifier = SmartFileClassifier()
        self.backup_dir = None
        
    def rename_project_files(self, project_name: str = None, create_backup: bool = True):
        """Renomme tous les fichiers d'un projet selon la nouvelle norme"""
        
        print("🔄 RENOMMAGE INTELLIGENT DES FICHIERS AUDIO")
        print("=" * 50)
        print(f"📁 Projet : {self.project_path}")
        print(f"🧪 Mode : {'SIMULATION (dry-run)' if self.dry_run else 'RÉEL'}")
        print()
        
        # Classifier les fichiers existants
        classification = self.classifier.classify_files(self.project_path)
        suggestions = self.classifier.suggest_new_names(classification)
        
        if not suggestions:
            print("✅ Tous les fichiers respectent déjà la nouvelle norme !")
            return True
        
        # Créer backup si demandé et mode réel
        if create_backup and not self.dry_run:
            self.create_backup()
        
        # Afficher le plan de renommage
        self.display_rename_plan(suggestions)
        
        if self.dry_run:
            print("\n🧪 SIMULATION TERMINÉE")
            print("Pour exécuter réellement: FileRenamer(project_path, dry_run=False)")
            return True
        
        # Confirmer avec l'utilisateur
        if not self.confirm_rename():
            print("❌ Renommage annulé par l'utilisateur")
            return False
        
        # Exécuter le renommage
        return self.execute_rename(suggestions)
    
    def create_backup(self):
        """Crée un backup du dossier avant renommage"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.backup_dir = self.project_path.parent / f"{self.project_path.name}_backup_{timestamp}"
        
        print(f"📦 Création backup : {self.backup_dir}")
        shutil.copytree(self.project_path, self.backup_dir)
        print("✅ Backup créé avec succès")
    
    def display_rename_plan(self, suggestions: dict):
        """Affiche le plan de renommage détaillé"""
        
        print(f"📋 PLAN DE RENOMMAGE ({len(suggestions)} fichiers) :")
        print("-" * 60)
        
        for old_path, new_name in suggestions.items():
            old_file = Path(old_path)
            old_size = old_file.stat().st_size / (1024 * 1024)  # MB
            
            print(f"📝 {old_file.name}")
            print(f"   → {new_name}")
            print(f"   📊 Taille : {old_size:.1f} MB")
            print()
    
    def confirm_rename(self) -> bool:
        """Demande confirmation à l'utilisateur"""
        
        print("⚠️  ATTENTION : Cette opération va renommer définitivement les fichiers.")
        print("   Un backup a été créé automatiquement.")
        print()
        
        response = input("Continuer le renommage ? (oui/non) : ").lower().strip()
        return response in ['oui', 'o', 'yes', 'y']
    
    def execute_rename(self, suggestions: dict) -> bool:
        """Exécute le renommage effectif"""
        
        print("\n🚀 EXÉCUTION DU RENOMMAGE...")
        print("-" * 30)
        
        success_count = 0
        error_count = 0
        rename_log = []
        
        for old_path_str, new_name in suggestions.items():
            old_path = Path(old_path_str)
            new_path = old_path.parent / new_name
            
            try:
                # Vérifier que le nouveau nom n'existe pas déjà
                if new_path.exists():
                    print(f"⚠️  Fichier existe déjà : {new_name}")
                    new_path = self.generate_unique_name(new_path)
                    print(f"   Utilisation de : {new_path.name}")
                
                # Renommer le fichier
                old_path.rename(new_path)
                
                print(f"✅ {old_path.name} → {new_path.name}")
                success_count += 1
                
                rename_log.append({
                    'old_name': old_path.name,
                    'new_name': new_path.name,
                    'timestamp': datetime.now().isoformat(),
                    'status': 'success'
                })
                
            except Exception as e:
                print(f"❌ Erreur renommage {old_path.name} : {e}")
                error_count += 1
                
                rename_log.append({
                    'old_name': old_path.name,
                    'new_name': new_name,
                    'timestamp': datetime.now().isoformat(),
                    'status': 'error',
                    'error': str(e)
                })
        
        # Sauvegarder le log
        self.save_rename_log(rename_log)
        
        # Résumé
        print(f"\n📊 RÉSUMÉ DU RENOMMAGE :")
        print(f"✅ Succès : {success_count}")
        print(f"❌ Erreurs : {error_count}")
        
        if self.backup_dir:
            print(f"📦 Backup disponible : {self.backup_dir}")
        
        return error_count == 0
    
    def generate_unique_name(self, file_path: Path) -> Path:
        """Génère un nom unique si le fichier existe déjà"""
        
        counter = 1
        while True:
            stem = file_path.stem
            suffix = file_path.suffix
            new_name = f"{stem}_{counter}{suffix}"
            new_path = file_path.parent / new_name
            
            if not new_path.exists():
                return new_path
            
            counter += 1
            if counter > 99:  # Éviter boucle infinie
                raise Exception(f"Impossible de générer nom unique pour {file_path}")
    
    def save_rename_log(self, rename_log: list):
        """Sauvegarde le log du renommage"""
        
        log_file = self.project_path / "rename_log.json"
        
        log_data = {
            'project_path': str(self.project_path),
            'rename_timestamp': datetime.now().isoformat(),
            'backup_dir': str(self.backup_dir) if self.backup_dir else None,
            'operations': rename_log
        }
        
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, indent=2, ensure_ascii=False)
        
        print(f"📋 Log sauvegardé : {log_file}")
    
    def validate_rename_result(self):
        """Valide le résultat du renommage"""
        
        print("\n🔍 VALIDATION POST-RENOMMAGE...")
        
        classification = self.classifier.classify_files(self.project_path)
        
        # Compter fichiers conformes
        new_format_count = 0
        legacy_count = 0
        
        for category in ['masters', 'references', 'stems']:
            for item in classification[category]:
                if item['details'].get('is_new_format'):
                    new_format_count += 1
                else:
                    legacy_count += 1
        
        unclassified_count = len(classification['unclassified'])
        
        print(f"✅ Nouvelle norme : {new_format_count} fichiers")
        print(f"⚠️  Format legacy : {legacy_count} fichiers")
        print(f"❓ Non classifiés : {unclassified_count} fichiers")
        
        if legacy_count == 0 and unclassified_count == 0:
            print("\n🎉 SUCCÈS TOTAL ! Tous les fichiers respectent la nouvelle norme.")
        else:
            print("\n⚠️  Renommage partiel. Vérifiez les fichiers restants.")
        
        return new_format_count, legacy_count, unclassified_count


def main():
    """Interface en ligne de commande"""
    
    import argparse
    
    parser = argparse.ArgumentParser(description="Renommage intelligent des fichiers audio")
    parser.add_argument("project_path", help="Chemin vers le dossier projet")
    parser.add_argument("--execute", action="store_true", help="Exécuter réellement (sinon simulation)")
    parser.add_argument("--no-backup", action="store_true", help="Ne pas créer de backup")
    parser.add_argument("--project-name", help="Nom du projet (auto-détecté si omis)")
    
    args = parser.parse_args()
    
    # Validation du chemin
    project_path = Path(args.project_path)
    if not project_path.exists():
        print(f"❌ Dossier introuvable : {project_path}")
        return
    
    # Créer le renamer
    dry_run = not args.execute
    renamer = FileRenamer(project_path, dry_run=dry_run)
    
    # Exécuter le renommage
    success = renamer.rename_project_files(
        project_name=args.project_name,
        create_backup=not args.no_backup
    )
    
    # Validation si renommage réel
    if not dry_run and success:
        renamer.validate_rename_result()


if __name__ == "__main__":
    main()