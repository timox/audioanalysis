#!/usr/bin/env python3
"""
Auto-Générateur de Rapports HTML
Surveille les nouveaux fichiers JSON et génère automatiquement des rapports HTML
"""

import os
import time
import json
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from html_report_generator import HTMLReportGenerator

class JSONReportHandler(FileSystemEventHandler):
    """Gestionnaire d'événements pour les nouveaux fichiers JSON"""
    
    def __init__(self, generator):
        self.generator = generator
        self.processed_files = set()
    
    def on_created(self, event):
        """Appelé lors de la création d'un nouveau fichier"""
        if not event.is_directory and event.src_path.endswith('.json'):
            self._process_json_file(event.src_path)
    
    def on_modified(self, event):
        """Appelé lors de la modification d'un fichier"""
        if not event.is_directory and event.src_path.endswith('.json'):
            self._process_json_file(event.src_path)
    
    def _process_json_file(self, file_path):
        """Traite un fichier JSON"""
        file_path = Path(file_path)
        
        # Éviter de traiter le même fichier plusieurs fois rapidement
        if file_path in self.processed_files:
            return
        
        # Attendre que le fichier soit complètement écrit
        time.sleep(0.5)
        
        try:
            # Vérifier que c'est un fichier JSON valide
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Vérifier que c'est un rapport d'analyse audio
            if self._is_audio_report(data):
                print(f"🔄 Nouveau rapport détecté: {file_path.name}")
                self.generator.generate_report(file_path, auto_open=False)
                self.processed_files.add(file_path)
        
        except (json.JSONDecodeError, Exception) as e:
            print(f"⚠️ Erreur lors du traitement de {file_path}: {e}")
    
    def _is_audio_report(self, data):
        """Vérifie si les données correspondent à un rapport d'analyse audio"""
        
        # Signatures des différents types de rapports
        signatures = [
            "traditional_band_comparison",
            "project_summary",
            "audio_analysis",
            "meta",
            "files"
        ]
        
        return any(sig in data for sig in signatures)

class AutoReportGenerator:
    """Générateur automatique de rapports HTML"""
    
    def __init__(self, watch_dirs=None):
        self.generator = HTMLReportGenerator()
        self.watch_dirs = watch_dirs or ["."]
        self.observers = []
    
    def start_monitoring(self):
        """Démarre la surveillance des dossiers"""
        
        print("🚀 Démarrage de la surveillance automatique des rapports")
        print("=" * 60)
        
        for watch_dir in self.watch_dirs:
            watch_path = Path(watch_dir)
            if not watch_path.exists():
                print(f"⚠️ Dossier inexistant ignoré: {watch_path}")
                continue
            
            print(f"👀 Surveillance: {watch_path.absolute()}")
            
            event_handler = JSONReportHandler(self.generator)
            observer = Observer()
            observer.schedule(event_handler, str(watch_path), recursive=True)
            observer.start()
            self.observers.append(observer)
        
        if not self.observers:
            print("❌ Aucun dossier valide à surveiller")
            return
        
        print(f"✅ Surveillance active sur {len(self.observers)} dossier(s)")
        print("💡 Générez vos rapports JSON, les versions HTML seront créées automatiquement")
        print("🔄 Appuyez sur Ctrl+C pour arrêter")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Arrêt de la surveillance...")
            self.stop_monitoring()
    
    def stop_monitoring(self):
        """Arrête la surveillance"""
        for observer in self.observers:
            observer.stop()
            observer.join()
        print("✅ Surveillance arrêtée")
    
    def generate_existing_reports(self):
        """Génère des rapports pour tous les fichiers JSON existants"""
        
        print("🔄 Génération de rapports pour les fichiers existants...")
        
        total_generated = 0
        for watch_dir in self.watch_dirs:
            watch_path = Path(watch_dir)
            if not watch_path.exists():
                continue
            
            json_files = list(watch_path.rglob("*.json"))
            for json_file in json_files:
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    # Vérifier que c'est un rapport d'analyse audio
                    if self._is_audio_report(data):
                        self.generator.generate_report(json_file, auto_open=False)
                        total_generated += 1
                
                except Exception as e:
                    print(f"⚠️ Erreur avec {json_file}: {e}")
        
        print(f"✅ {total_generated} rapport(s) HTML généré(s)")
    
    def _is_audio_report(self, data):
        """Vérifie si les données correspondent à un rapport d'analyse audio"""
        signatures = [
            "traditional_band_comparison",
            "project_summary",
            "audio_analysis",
            "meta",
            "files"
        ]
        return any(sig in data for sig in signatures)

def main():
    """Interface en ligne de commande"""
    
    import argparse
    
    parser = argparse.ArgumentParser(description="Générateur automatique de rapports HTML")
    parser.add_argument("--dirs", nargs="+", default=["."], help="Dossiers à surveiller")
    parser.add_argument("--existing", action="store_true", help="Générer des rapports pour les fichiers existants")
    parser.add_argument("--no-watch", action="store_true", help="Ne pas surveiller les nouveaux fichiers")
    
    args = parser.parse_args()
    
    generator = AutoReportGenerator(args.dirs)
    
    if args.existing:
        generator.generate_existing_reports()
    
    if not args.no_watch:
        generator.start_monitoring()

if __name__ == "__main__":
    main()