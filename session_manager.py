#!/usr/bin/env python3
"""
Session Manager - Gestion intelligente des sessions d'analyse
Principe: Sélection archives + nouvelles pistes → Constitution ensemble cohérent → Analyses intelligentes
"""
import json
from pathlib import Path
from datetime import datetime
import hashlib
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional, Set
from analysis_manager import AnalysisManager

@dataclass
class AudioFile:
    """Représente un fichier audio dans le système"""
    path: str
    name: str
    type: str  # 'stem', 'master', 'reference'
    size_mb: float
    duration_seconds: Optional[float] = None
    last_modified: str = ""
    file_hash: str = ""

@dataclass 
class AnalysisRecord:
    """Enregistrement d'une analyse existante"""
    file_path: str
    analyzer_type: str
    analysis_date: str
    results_path: str
    file_hash: str
    is_current: bool = True  # False si fichier modifié depuis

@dataclass
class AnalysisSession:
    """Session d'analyse cohérente"""
    session_id: str
    name: str
    created_at: str
    stems: List[AudioFile]
    masters: List[AudioFile] 
    references: List[AudioFile]
    existing_analyses: Dict[str, List[AnalysisRecord]]
    proposed_analyses: List[str]
    status: str = "draft"  # draft, ready, running, completed

class SessionManager:
    """Gestionnaire intelligent des sessions d'analyse"""
    
    def __init__(self):
        self.analysis_manager = AnalysisManager()
        self.sessions_db_path = Path("sessions_database.json")
        self.archives_path = Path("analysis_results")
        self.sessions_db = self._load_sessions_db()
        
    def _load_sessions_db(self) -> Dict:
        """Charge la base de données des sessions"""
        if self.sessions_db_path.exists():
            with open(self.sessions_db_path, 'r') as f:
                return json.load(f)
        return {"sessions": {}, "file_registry": {}, "analysis_registry": {}}
    
    def _save_sessions_db(self):
        """Sauvegarde la base de données"""
        with open(self.sessions_db_path, 'w') as f:
            json.dump(self.sessions_db, f, indent=2)
    
    def _calculate_file_hash(self, file_path: Path) -> str:
        """Calcule le hash d'un fichier pour détecter les modifications"""
        hash_md5 = hashlib.md5()
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except:
            return ""
    
    def scan_audio_files(self, directory: Path) -> Dict[str, List[AudioFile]]:
        """Scanne un répertoire pour détecter les fichiers audio"""
        audio_extensions = {'.wav', '.mp3', '.flac', '.aiff'}
        
        found_files = {
            'stems': [],
            'masters': [],
            'references': []
        }
        
        for file_path in directory.rglob('*'):
            if file_path.suffix.lower() in audio_extensions:
                # Classification automatique par nom
                name_lower = file_path.name.lower()
                
                if any(ref_word in name_lower for ref_word in ['reference', 'ref_', 'tunox']):
                    file_type = 'references'
                elif any(master_word in name_lower for master_word in ['master', 'mix', 'final']):
                    file_type = 'masters'
                else:
                    file_type = 'stems'
                
                # Informations fichier
                stat = file_path.stat()
                audio_file = AudioFile(
                    path=str(file_path),
                    name=file_path.name,
                    type=file_type[:-1],  # stem, master, reference (singulier)
                    size_mb=stat.st_size / (1024 * 1024),
                    last_modified=datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    file_hash=self._calculate_file_hash(file_path)
                )
                
                found_files[file_type].append(audio_file)
        
        return found_files
    
    def scan_existing_analyses(self) -> Dict[str, List[AnalysisRecord]]:
        """Scanne les analyses existantes dans les archives"""
        existing_analyses = {}
        
        if not self.archives_path.exists():
            return existing_analyses
        
        # Parcours des archives
        for result_file in self.archives_path.rglob("*.json"):
            try:
                with open(result_file, 'r') as f:
                    data = json.load(f)
                
                # Extraction des informations d'analyse
                if "metadata" in data:
                    metadata = data["metadata"]
                    
                    if "analyses" in data:
                        # Rapport consolidé
                        for analyzer_type, analysis_data in data["analyses"].items():
                            file_path = analysis_data["metadata"]["file_analyzed"]
                            
                            record = AnalysisRecord(
                                file_path=file_path,
                                analyzer_type=analyzer_type,
                                analysis_date=analysis_data["metadata"]["timestamp"],
                                results_path=str(result_file),
                                file_hash=""  # À calculer si fichier existe encore
                            )
                            
                            if file_path not in existing_analyses:
                                existing_analyses[file_path] = []
                            existing_analyses[file_path].append(record)
                    
                    elif "analyzer" in metadata:
                        # Analyse individuelle
                        file_path = metadata["file_analyzed"]
                        analyzer_type = metadata["analyzer"]
                        
                        record = AnalysisRecord(
                            file_path=file_path,
                            analyzer_type=analyzer_type,
                            analysis_date=metadata["timestamp"],
                            results_path=str(result_file),
                            file_hash=""
                        )
                        
                        if file_path not in existing_analyses:
                            existing_analyses[file_path] = []
                        existing_analyses[file_path].append(record)
                        
            except Exception as e:
                continue  # Ignorer les fichiers corrompus
        
        return existing_analyses
    
    def create_session_from_directory(self, directory: Path, session_name: str = None) -> AnalysisSession:
        """Crée une session à partir d'un répertoire"""
        if not session_name:
            session_name = f"Session {directory.name} - {datetime.now().strftime('%Y%m%d_%H%M')}"
        
        # Scan des fichiers
        print(f"📂 Scan des fichiers dans {directory}...")
        audio_files = self.scan_audio_files(directory)
        
        print(f"   Trouvé: {len(audio_files['stems'])} stems, "
              f"{len(audio_files['masters'])} masters, "
              f"{len(audio_files['references'])} références")
        
        # Scan des analyses existantes
        print(f"🔍 Scan des analyses existantes...")
        existing_analyses = self.scan_existing_analyses()
        
        # Vérification état des analyses existantes
        current_analyses = {}
        for file_path, analyses in existing_analyses.items():
            if Path(file_path).exists():
                current_file_hash = self._calculate_file_hash(Path(file_path))
                current_analyses[file_path] = []
                
                for analysis in analyses:
                    analysis.file_hash = current_file_hash
                    # Marquer comme obsolète si pas de hash stocké (ancienne analyse)
                    analysis.is_current = True  # Suppose current par défaut
                    current_analyses[file_path].append(analysis)
        
        # Génération session
        session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        session = AnalysisSession(
            session_id=session_id,
            name=session_name,
            created_at=datetime.now().isoformat(),
            stems=audio_files['stems'],
            masters=audio_files['masters'], 
            references=audio_files['references'],
            existing_analyses=current_analyses,
            proposed_analyses=[]
        )
        
        # Proposition d'analyses intelligente
        session.proposed_analyses = self._propose_analyses(session)
        
        return session
    
    def _propose_analyses(self, session: AnalysisSession) -> List[str]:
        """Propose intelligemment les analyses à effectuer"""
        available_analyzers = list(self.analysis_manager.analyzers.keys())
        proposals = []
        
        # Toujours proposer analyse complète pour nouveaux fichiers
        all_files = session.stems + session.masters + session.references
        
        for audio_file in all_files:
            existing_for_file = session.existing_analyses.get(audio_file.path, [])
            existing_analyzers = {a.analyzer_type for a in existing_for_file if a.is_current}
            
            missing_analyzers = set(available_analyzers) - existing_analyzers
            
            if missing_analyzers:
                for analyzer in missing_analyzers:
                    proposals.append(f"{analyzer}:{audio_file.path}")
        
        # Analyses spéciales si références + masters
        if session.references and session.masters:
            proposals.append("comparison:master_vs_reference")
        
        return proposals
    
    def analyze_session_status(self, session: AnalysisSession) -> Dict:
        """Analyse le statut d'une session"""
        all_files = session.stems + session.masters + session.references
        
        status = {
            "total_files": len(all_files),
            "files_with_analyses": 0,
            "total_existing_analyses": 0,
            "obsolete_analyses": 0,
            "proposed_new_analyses": len(session.proposed_analyses),
            "coverage_by_analyzer": {},
            "recommendations": []
        }
        
        # Analyse par analyseur
        available_analyzers = list(self.analysis_manager.analyzers.keys())
        for analyzer in available_analyzers:
            covered_files = 0
            for audio_file in all_files:
                existing = session.existing_analyses.get(audio_file.path, [])
                if any(a.analyzer_type == analyzer and a.is_current for a in existing):
                    covered_files += 1
            
            status["coverage_by_analyzer"][analyzer] = {
                "covered_files": covered_files,
                "total_files": len(all_files),
                "coverage_percent": (covered_files / len(all_files)) * 100 if all_files else 0
            }
        
        # Statistiques générales
        for audio_file in all_files:
            existing = session.existing_analyses.get(audio_file.path, [])
            if existing:
                status["files_with_analyses"] += 1
                status["total_existing_analyses"] += len(existing)
                status["obsolete_analyses"] += sum(1 for a in existing if not a.is_current)
        
        # Recommandations
        if not session.references:
            status["recommendations"].append("💡 Ajouter une référence améliorerait les analyses comparatives")
        
        if len(session.masters) > 1:
            status["recommendations"].append("🔍 Plusieurs masters détectés - Comparaison A/B recommandée")
        
        if status["obsolete_analyses"] > 0:
            status["recommendations"].append(f"♻️ {status['obsolete_analyses']} analyses obsolètes à mettre à jour")
        
        return status
    
    def prepare_analysis_plan(self, session: AnalysisSession, user_selections: List[str] = None) -> Dict:
        """Prépare le plan d'analyse final"""
        if not user_selections:
            user_selections = session.proposed_analyses
        
        plan = {
            "session_id": session.session_id,
            "analyses_to_run": [],
            "estimated_duration_minutes": 0,
            "dependencies": [],
            "outputs_expected": []
        }
        
        # Parsing des sélections utilisateur
        for selection in user_selections:
            if ":" in selection:
                analyzer_type, target = selection.split(":", 1)
                
                if analyzer_type in self.analysis_manager.analyzers:
                    analysis_task = {
                        "analyzer": analyzer_type,
                        "target": target,
                        "output_path": None,
                        "estimated_duration": self._estimate_analysis_duration(analyzer_type, target)
                    }
                    
                    plan["analyses_to_run"].append(analysis_task)
                    plan["estimated_duration_minutes"] += analysis_task["estimated_duration"]
        
        return plan
    
    def _estimate_analysis_duration(self, analyzer_type: str, target: str) -> float:
        """Estime la durée d'une analyse (en minutes)"""
        # Estimations basées sur complexité des analyseurs
        durations = {
            "temporal": 0.5,
            "dynamics": 1.0, 
            "frequency": 2.0,
            "mixing": 1.5
        }
        
        base_duration = durations.get(analyzer_type, 1.0)
        
        # Ajustement selon taille de fichier
        if Path(target).exists():
            size_mb = Path(target).stat().st_size / (1024 * 1024)
            if size_mb > 50:  # Gros fichiers
                base_duration *= 1.5
        
        return base_duration
    
    def execute_analysis_plan(self, plan: Dict) -> Dict:
        """Exécute le plan d'analyse"""
        results = {
            "session_id": plan["session_id"],
            "started_at": datetime.now().isoformat(),
            "analyses_completed": [],
            "analyses_failed": [],
            "total_duration_seconds": 0
        }
        
        start_time = datetime.now()
        
        for task in plan["analyses_to_run"]:
            print(f"\n🔬 Exécution: {task['analyzer']} sur {Path(task['target']).name}")
            
            try:
                # Lancement analyse
                task_start = datetime.now()
                
                if task["analyzer"] == "comparison" and task["target"] == "master_vs_reference":
                    # Analyse comparative spéciale
                    result = self._run_comparison_analysis(plan["session_id"])
                else:
                    # Analyse standard
                    result = self.analysis_manager.run_analysis(
                        task["target"],
                        analysis_types=[task["analyzer"]],
                        parallel=False
                    )
                
                task_duration = (datetime.now() - task_start).total_seconds()
                
                results["analyses_completed"].append({
                    "analyzer": task["analyzer"],
                    "target": task["target"], 
                    "duration_seconds": task_duration,
                    "output_path": result.get("output_path", "")
                })
                
                print(f"   ✅ Terminé en {task_duration:.1f}s")
                
            except Exception as e:
                print(f"   ❌ Erreur: {e}")
                results["analyses_failed"].append({
                    "analyzer": task["analyzer"],
                    "target": task["target"],
                    "error": str(e)
                })
        
        results["total_duration_seconds"] = (datetime.now() - start_time).total_seconds()
        results["completed_at"] = datetime.now().isoformat()
        
        return results
    
    def _run_comparison_analysis(self, session_id: str) -> Dict:
        """Lance une analyse comparative master vs référence"""
        # Implémentation simplifiée - à développer
        return {
            "type": "comparison",
            "status": "completed",
            "output_path": f"analysis_results/{session_id}/comparison_report.json"
        }
    
    def save_session(self, session: AnalysisSession):
        """Sauvegarde une session"""
        self.sessions_db["sessions"][session.session_id] = asdict(session)
        self._save_sessions_db()
        
        print(f"💾 Session {session.session_id} sauvegardée")
    
    def load_session(self, session_id: str) -> Optional[AnalysisSession]:
        """Charge une session"""
        session_data = self.sessions_db["sessions"].get(session_id)
        if session_data:
            return AnalysisSession(**session_data)
        return None
    
    def list_sessions(self) -> List[Dict]:
        """Liste toutes les sessions"""
        sessions_list = []
        
        for session_id, session_data in self.sessions_db["sessions"].items():
            summary = {
                "session_id": session_id,
                "name": session_data["name"],
                "created_at": session_data["created_at"],
                "status": session_data["status"],
                "files_count": len(session_data["stems"]) + len(session_data["masters"]) + len(session_data["references"]),
                "analyses_count": len(session_data["proposed_analyses"])
            }
            sessions_list.append(summary)
        
        # Tri par date de création (plus récent en premier)
        sessions_list.sort(key=lambda x: x["created_at"], reverse=True)
        
        return sessions_list


def main():
    """Test du gestionnaire de sessions"""
    manager = SessionManager()
    
    print("🎛️ Gestionnaire de Sessions d'Analyse")
    print("=" * 60)
    
    # Test création session depuis répertoire
    test_dir = Path("stems_renoise")
    if test_dir.exists():
        print(f"\n📂 Création session depuis {test_dir}")
        session = manager.create_session_from_directory(test_dir, "Test Session Renoise")
        
        # Analyse du statut
        print(f"\n📊 Analyse du statut de session:")
        status = manager.analyze_session_status(session)
        
        print(f"   Fichiers totaux: {status['total_files']}")
        print(f"   Fichiers avec analyses: {status['files_with_analyses']}")
        print(f"   Analyses existantes: {status['total_existing_analyses']}")
        print(f"   Nouvelles analyses proposées: {status['proposed_new_analyses']}")
        
        print(f"\n🎯 Couverture par analyseur:")
        for analyzer, coverage in status["coverage_by_analyzer"].items():
            print(f"   {analyzer}: {coverage['covered_files']}/{coverage['total_files']} "
                  f"({coverage['coverage_percent']:.1f}%)")
        
        if status["recommendations"]:
            print(f"\n💡 Recommandations:")
            for rec in status["recommendations"]:
                print(f"   {rec}")
        
        # Préparation plan d'analyse
        print(f"\n🚀 Préparation plan d'analyse:")
        plan = manager.prepare_analysis_plan(session)
        print(f"   Analyses prévues: {len(plan['analyses_to_run'])}")
        print(f"   Durée estimée: {plan['estimated_duration_minutes']:.1f} minutes")
        
        # Sauvegarder session
        manager.save_session(session)
        
        print(f"\n✅ Session complète créée et sauvegardée!")
        
    # Liste des sessions
    print(f"\n📚 Sessions existantes:")
    sessions = manager.list_sessions()
    for session in sessions[:3]:  # Top 3
        print(f"   • {session['name']} ({session['files_count']} fichiers)")


if __name__ == "__main__":
    main()