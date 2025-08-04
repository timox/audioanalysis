#!/usr/bin/env python3
"""
Base Analyzer - Classe de base pour tous les analyseurs
Assure la cohérence du format JSON et des méthodes communes
"""
import json
from pathlib import Path
from datetime import datetime
from abc import ABC, abstractmethod
import numpy as np

class BaseAnalyzer(ABC):
    """Classe abstraite de base pour tous les analyseurs audio"""
    
    def __init__(self, analyzer_name="base", version="1.0"):
        self.analyzer_name = analyzer_name
        self.version = version
        self.last_analysis = None
        
    @abstractmethod
    def analyze(self, audio_file_path):
        """
        Méthode abstraite à implémenter par chaque analyseur
        Args:
            audio_file_path: Chemin vers le fichier audio
        Returns:
            dict: Résultats de l'analyse
        """
        pass
    
    def create_metadata(self, audio_file_path, parameters=None):
        """Crée les métadonnées standard pour l'analyse"""
        return {
            "analyzer": self.analyzer_name,
            "version": self.version,
            "timestamp": datetime.now().isoformat(),
            "file_analyzed": str(audio_file_path),
            "parameters": parameters or {}
        }
    
    def format_results(self, raw_results, metadata, summary, visualization_hints):
        """Formate les résultats selon le standard JSON"""
        return {
            "metadata": metadata,
            "results": raw_results,
            "summary": summary,
            "visualization_hints": visualization_hints
        }
    
    def save_json(self, results, output_path):
        """Sauvegarde les résultats en JSON avec validation"""
        output_path = Path(output_path)
        
        # Validation de la structure
        if not self.validate_json_structure(results):
            raise ValueError("Structure JSON invalide")
        
        # Conversion des types numpy en types Python natifs
        results = self._convert_numpy_types(results)
        
        # Sauvegarde
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Résultats sauvegardés: {output_path}")
        return output_path
    
    def validate_json_structure(self, data):
        """Valide que la structure JSON suit le standard"""
        required_keys = ["metadata", "results", "summary", "visualization_hints"]
        
        # Vérification des clés principales
        for key in required_keys:
            if key not in data:
                print(f"❌ Clé manquante: {key}")
                return False
        
        # Vérification des métadonnées
        metadata_keys = ["analyzer", "version", "timestamp", "file_analyzed"]
        for key in metadata_keys:
            if key not in data["metadata"]:
                print(f"❌ Métadonnée manquante: {key}")
                return False
        
        return True
    
    def _convert_numpy_types(self, obj):
        """Convertit récursivement les types numpy en types Python natifs"""
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, dict):
            return {key: self._convert_numpy_types(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_numpy_types(item) for item in obj]
        else:
            return obj
    
    def load_json(self, json_path):
        """Charge un fichier JSON d'analyse"""
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if not self.validate_json_structure(data):
            raise ValueError(f"Structure JSON invalide dans {json_path}")
        
        return data
    
    def get_output_path(self, audio_file_path, output_dir=None):
        """Génère le chemin de sortie pour les résultats"""
        audio_path = Path(audio_file_path)
        
        if output_dir:
            output_dir = Path(output_dir)
        else:
            output_dir = audio_path.parent / 'analysis_results' / self.analyzer_name
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_filename = f"{audio_path.stem}_{self.analyzer_name}.json"
        return output_dir / output_filename
    
    def run_analysis(self, audio_file_path, output_dir=None, save_results=True):
        """
        Méthode principale pour lancer une analyse complète
        Args:
            audio_file_path: Chemin du fichier audio
            output_dir: Dossier de sortie (optionnel)
            save_results: Sauvegarder les résultats en JSON
        Returns:
            dict: Résultats formatés
        """
        print(f"\n🎵 Analyse {self.analyzer_name} de: {Path(audio_file_path).name}")
        
        # Lancer l'analyse
        results = self.analyze(audio_file_path)
        
        # Sauvegarder si demandé
        if save_results:
            output_path = self.get_output_path(audio_file_path, output_dir)
            self.save_json(results, output_path)
        
        self.last_analysis = results
        return results
    
    @staticmethod
    def merge_analyses(analyses_list):
        """Fusionne plusieurs analyses en un seul document"""
        merged = {
            "metadata": {
                "analyzer": "merged_analysis",
                "version": "1.0",
                "timestamp": datetime.now().isoformat(),
                "source_analyses": []
            },
            "results": {},
            "summary": {},
            "visualization_hints": {
                "chart_type": "dashboard",
                "recommended_display": "Multi-panel dashboard"
            }
        }
        
        for analysis in analyses_list:
            analyzer_name = analysis["metadata"]["analyzer"]
            merged["metadata"]["source_analyses"].append(analyzer_name)
            merged["results"][analyzer_name] = analysis["results"]
            merged["summary"][analyzer_name] = analysis["summary"]
        
        return merged