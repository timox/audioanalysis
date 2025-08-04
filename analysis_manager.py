#!/usr/bin/env python3
"""
Gestionnaire d'Analyses Audio Unifié
Coordonne tous les analyseurs et produit des rapports JSON standardisés
"""
from pathlib import Path
import json
from datetime import datetime
import concurrent.futures
from error_logger import log_info, log_error, log_analysis_start, log_analysis_end

# Import des analyseurs
from analyzers.temporal_analyzer import TemporalAnalyzer
from analyzers.dynamics_detector import DynamicsDetector
from analyzers.frequency_analyzer import FrequencyAnalyzer
from analyzers.mixing_workflow_analyzer import MixingWorkflowAnalyzer
# from analyzers.comparison_analyzer import SimpleComparisonAnalyzer

class AnalysisManager:
    """Gestionnaire central pour toutes les analyses audio"""
    
    def __init__(self):
        # Initialisation des analyseurs disponibles
        self.analyzers = {
            'temporal': TemporalAnalyzer(),
            'dynamics': DynamicsDetector(),
            'frequency': FrequencyAnalyzer(),
            'mixing': MixingWorkflowAnalyzer()
            # 'comparison': SimpleComparisonAnalyzer()  # À adapter plus tard
        }
        
        # Dossier de sortie par défaut
        self.default_output_dir = Path('analysis_results')
        
    def list_analyzers(self):
        """Liste tous les analyseurs disponibles"""
        return {
            name: {
                'version': analyzer.version,
                'description': analyzer.__class__.__doc__.strip() if analyzer.__class__.__doc__ else "No description"
            }
            for name, analyzer in self.analyzers.items()
        }
    
    def run_analysis(self, audio_file, analysis_types=None, output_dir=None, parallel=True):
        """
        Lance une ou plusieurs analyses sur un fichier audio
        
        Args:
            audio_file: Chemin du fichier audio
            analysis_types: Liste des types d'analyse à effectuer (None = toutes)
            output_dir: Dossier de sortie personnalisé
            parallel: Exécuter les analyses en parallèle
            
        Returns:
            dict: Résultats de toutes les analyses
        """
        audio_file = Path(audio_file)
        if not audio_file.exists():
            raise FileNotFoundError(f"Fichier audio non trouvé: {audio_file}")
        
        # Types d'analyse à effectuer
        if analysis_types is None:
            analysis_types = list(self.analyzers.keys())
        else:
            # Vérifier que les types demandés existent
            invalid_types = [t for t in analysis_types if t not in self.analyzers]
            if invalid_types:
                raise ValueError(f"Types d'analyse invalides: {invalid_types}")
        
        # Dossier de sortie
        if output_dir is None:
            output_dir = self.default_output_dir / audio_file.stem
        else:
            output_dir = Path(output_dir)
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Log début d'analyse
        log_analysis_start(f"multi_analysis_{audio_file.stem}", [str(audio_file)])
        
        results = {}
        errors = {}
        
        if parallel and len(analysis_types) > 1:
            # Exécution parallèle
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
                future_to_type = {
                    executor.submit(
                        self._run_single_analysis,
                        analysis_type,
                        audio_file,
                        output_dir
                    ): analysis_type
                    for analysis_type in analysis_types
                }
                
                for future in concurrent.futures.as_completed(future_to_type):
                    analysis_type = future_to_type[future]
                    try:
                        result = future.result()
                        results[analysis_type] = result
                        log_info(f"✅ Analyse {analysis_type} terminée")
                    except Exception as e:
                        errors[analysis_type] = str(e)
                        log_error(f"Échec analyse {analysis_type}", e)
        else:
            # Exécution séquentielle
            for analysis_type in analysis_types:
                try:
                    result = self._run_single_analysis(analysis_type, audio_file, output_dir)
                    results[analysis_type] = result
                    log_info(f"✅ Analyse {analysis_type} terminée")
                except Exception as e:
                    errors[analysis_type] = str(e)
                    log_error(f"Échec analyse {analysis_type}", e)
        
        # Créer un rapport consolidé
        consolidated_report = self._create_consolidated_report(
            audio_file, results, errors, output_dir
        )
        
        # Log fin d'analyse
        success = len(errors) == 0
        log_analysis_end(
            f"multi_analysis_{audio_file.stem}",
            success=success,
            results=f"{len(results)} analyses réussies, {len(errors)} erreurs"
        )
        
        return consolidated_report
    
    def _run_single_analysis(self, analysis_type, audio_file, output_dir):
        """Lance une analyse unique"""
        analyzer = self.analyzers[analysis_type]
        
        # Créer le sous-dossier pour ce type d'analyse
        analysis_output_dir = output_dir / analysis_type
        analysis_output_dir.mkdir(exist_ok=True)
        
        # Lancer l'analyse
        result = analyzer.run_analysis(
            audio_file,
            output_dir=analysis_output_dir,
            save_results=True
        )
        
        return result
    
    def _create_consolidated_report(self, audio_file, results, errors, output_dir):
        """Crée un rapport consolidé de toutes les analyses"""
        report = {
            "metadata": {
                "type": "consolidated_analysis",
                "timestamp": datetime.now().isoformat(),
                "audio_file": str(audio_file),
                "file_size_mb": audio_file.stat().st_size / (1024 * 1024),
                "analyses_performed": list(results.keys()),
                "analyses_failed": list(errors.keys())
            },
            "analyses": results,
            "errors": errors,
            "summary": self._generate_global_summary(results),
            "recommendations": self._generate_recommendations(results),
            "visualization_hints": {
                "dashboard_layout": "multi_panel",
                "priority_order": ["dynamics", "temporal", "frequency", "stereo", "comparison"]
            }
        }
        
        # Sauvegarder le rapport consolidé
        report_path = output_dir / "consolidated_report.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"\n📊 Rapport consolidé sauvegardé: {report_path}")
        
        return report
    
    def _generate_global_summary(self, results):
        """Génère un résumé global basé sur toutes les analyses"""
        summary = {
            "overall_quality": "unknown",
            "main_issues": [],
            "strengths": []
        }
        
        # Analyse de la dynamique
        if "dynamics" in results:
            dynamics = results["dynamics"]["summary"]
            if dynamics.get("transparency_score", 100) < 70:
                summary["main_issues"].append("Traitement dynamique trop audible")
            else:
                summary["strengths"].append("Traitement dynamique transparent")
        
        # Analyse temporelle
        if "temporal" in results:
            temporal = results["temporal"]["summary"]
            quality = temporal.get("quality_assessment", {})
            if quality.get("issues"):
                summary["main_issues"].extend(quality["issues"])
            if temporal.get("dynamic_range_mean", 0) > 3:
                summary["strengths"].append("Bonne dynamique naturelle")
        
        # Score global
        issue_count = len(summary["main_issues"])
        if issue_count == 0:
            summary["overall_quality"] = "excellent"
        elif issue_count <= 2:
            summary["overall_quality"] = "good"
        elif issue_count <= 4:
            summary["overall_quality"] = "acceptable"
        else:
            summary["overall_quality"] = "needs_improvement"
        
        return summary
    
    def _generate_recommendations(self, results):
        """Génère des recommandations basées sur les analyses"""
        recommendations = []
        
        # Recommandations de la dynamique
        if "dynamics" in results:
            recs = results["dynamics"]["results"].get("recommendations", [])
            recommendations.extend(recs)
        
        # Recommandations temporelles
        if "temporal" in results:
            temporal = results["temporal"]["summary"]
            if temporal.get("peak_max", 0) < 0.5:
                recommendations.append("Augmenter le niveau général d'au moins 6dB")
            elif temporal.get("peak_max", 0) > 0.95:
                recommendations.append("Réduire légèrement le niveau pour éviter le clipping")
        
        return recommendations
    
    def compare_files(self, file1, file2, output_dir=None):
        """Compare deux fichiers audio"""
        if 'comparison' not in self.analyzers:
            raise ValueError("Analyseur de comparaison non disponible")
        
        analyzer = self.analyzers['comparison']
        return analyzer.compare_files(file1, file2, output_dir)
    
    def batch_analyze(self, audio_files, analysis_types=None, output_base_dir=None):
        """Analyse plusieurs fichiers en batch"""
        results = {}
        
        for audio_file in audio_files:
            try:
                audio_path = Path(audio_file)
                output_dir = None
                if output_base_dir:
                    output_dir = Path(output_base_dir) / audio_path.stem
                
                result = self.run_analysis(
                    audio_file,
                    analysis_types=analysis_types,
                    output_dir=output_dir
                )
                results[str(audio_file)] = result
                
            except Exception as e:
                log_error(f"Erreur batch analyse {audio_file}", e)
                results[str(audio_file)] = {"error": str(e)}
        
        return results


def main():
    """Test du gestionnaire d'analyses"""
    manager = AnalysisManager()
    
    # Afficher les analyseurs disponibles
    print("🔍 Analyseurs disponibles:")
    for name, info in manager.list_analyzers().items():
        print(f"  - {name}: v{info['version']} - {info['description']}")
    
    # Tester avec un fichier
    test_file = Path("stems_renoise/SB_01_kick.wav")
    if test_file.exists():
        print(f"\n🎵 Analyse de: {test_file}")
        
        # Lancer toutes les analyses
        report = manager.run_analysis(
            test_file,
            analysis_types=['temporal', 'dynamics'],
            parallel=True
        )
        
        print("\n📊 Résumé global:")
        print(f"  Qualité: {report['summary']['overall_quality']}")
        print(f"  Problèmes: {report['summary']['main_issues']}")
        print(f"  Points forts: {report['summary']['strengths']}")
        
        if report['recommendations']:
            print("\n💡 Recommandations:")
            for rec in report['recommendations']:
                print(f"  - {rec}")


if __name__ == "__main__":
    main()