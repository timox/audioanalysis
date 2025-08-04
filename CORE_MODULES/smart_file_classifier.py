#!/usr/bin/env python3
"""
Classificateur de Fichiers Audio Intelligent
Implémente la nouvelle norme de nommage PROJECT_TYPE_ID_DESCRIPTOR.wav
"""

import re
from pathlib import Path
from typing import Dict, List, Tuple, Optional

class SmartFileClassifier:
    """Classificateur intelligent basé sur la nouvelle norme de nommage"""
    
    def __init__(self):
        # Patterns de la nouvelle norme
        self.master_pattern = re.compile(r'^([^_]+)_master\.wav$', re.IGNORECASE)
        self.stem_pattern = re.compile(r'^([^_]+)_stem_(\d+)(?:_([^.]+))?\.wav$', re.IGNORECASE)
        self.reference_pattern = re.compile(r'^([^_]+)_reference(?:_([^.]+))?\.(?:wav|mp3)$', re.IGNORECASE)
        
        # Patterns legacy pour compatibilité
        self.legacy_patterns = {
            'master_legacy': re.compile(r'^master\.wav$', re.IGNORECASE),
            'reference_legacy': re.compile(r'^reference.*\.(?:wav|mp3)$', re.IGNORECASE)
        }
    
    def classify_files(self, project_path: Path) -> Dict[str, List[Path]]:
        """Classifie tous les fichiers audio d'un projet"""
        
        audio_files = list(project_path.glob("*.wav")) + list(project_path.glob("*.mp3"))
        
        classification = {
            'masters': [],
            'references': [],
            'stems': [],
            'unclassified': [],
            'projects_detected': set()
        }
        
        for file_path in audio_files:
            file_type, project_name, details = self.classify_single_file(file_path)
            
            if file_type == 'master':
                classification['masters'].append({
                    'path': file_path,
                    'project': project_name,
                    'details': details
                })
                if project_name:
                    classification['projects_detected'].add(project_name)
                    
            elif file_type == 'reference':
                classification['references'].append({
                    'path': file_path,
                    'project': project_name,
                    'details': details
                })
                if project_name:
                    classification['projects_detected'].add(project_name)
                    
            elif file_type == 'stem':
                classification['stems'].append({
                    'path': file_path,
                    'project': project_name,
                    'details': details
                })
                if project_name:
                    classification['projects_detected'].add(project_name)
                    
            else:
                classification['unclassified'].append({
                    'path': file_path,
                    'reason': 'Nom de fichier ne respecte pas la norme'
                })
        
        return classification
    
    def classify_single_file(self, file_path: Path) -> Tuple[str, Optional[str], Dict]:
        """Classifie un seul fichier"""
        
        filename = file_path.name
        
        # 1. Vérifier nouvelle norme - Master
        match = self.master_pattern.match(filename)
        if match:
            project_name = match.group(1)
            return 'master', project_name, {'is_new_format': True}
        
        # 2. Vérifier nouvelle norme - Stem
        match = self.stem_pattern.match(filename)
        if match:
            project_name = match.group(1)
            stem_id = int(match.group(2))
            descriptor = match.group(3) or f"track_{stem_id:02d}"
            return 'stem', project_name, {
                'is_new_format': True,
                'stem_id': stem_id,
                'descriptor': descriptor
            }
        
        # 3. Vérifier nouvelle norme - Reference
        match = self.reference_pattern.match(filename)
        if match:
            project_name = match.group(1)
            descriptor = match.group(2) or "main"
            return 'reference', project_name, {
                'is_new_format': True,
                'descriptor': descriptor
            }
        
        # 4. Fallback legacy patterns
        if self.legacy_patterns['master_legacy'].match(filename):
            return 'master', None, {'is_legacy': True}
        
        if self.legacy_patterns['reference_legacy'].match(filename):
            return 'reference', None, {'is_legacy': True}
        
        # 5. Détection heuristique pour anciens fichiers
        return self.classify_legacy_heuristic(filename)
    
    def classify_legacy_heuristic(self, filename: str) -> Tuple[str, Optional[str], Dict]:
        """Classification heuristique pour anciens fichiers"""
        
        filename_lower = filename.lower()
        
        # Patterns anciens avec priorité
        if any(pattern in filename_lower for pattern in ['master', 'final', 'bounce']) and 'track' not in filename_lower:
            return 'master', None, {'is_legacy': True, 'confidence': 'medium'}
        
        if any(pattern in filename_lower for pattern in ['reference', 'ref', 'demo']):
            return 'reference', None, {'is_legacy': True, 'confidence': 'medium'}
        
        if any(pattern in filename_lower for pattern in ['track', 'stem']) or re.search(r'_\d+[-_]', filename):
            return 'stem', None, {'is_legacy': True, 'confidence': 'low'}
        
        return 'unknown', None, {'reason': 'Aucun pattern reconnu'}
    
    def suggest_new_names(self, classification: Dict) -> Dict[str, str]:
        """Suggère des nouveaux noms selon la norme pour fichiers legacy"""
        
        suggestions = {}
        
        # Détecter le nom de projet principal (heuristique)
        project_name = self.guess_project_name(classification)
        
        # Masters
        for i, master in enumerate(classification['masters']):
            if master['details'].get('is_legacy'):
                if i == 0:
                    suggestions[str(master['path'])] = f"{project_name}_master.wav"
                else:
                    suggestions[str(master['path'])] = f"{project_name}_master_{i+1}.wav"
        
        # References
        for i, ref in enumerate(classification['references']):
            if ref['details'].get('is_legacy'):
                ref_name = self.extract_reference_descriptor(ref['path'].name)
                if i == 0 and not ref_name:
                    suggestions[str(ref['path'])] = f"{project_name}_reference.{ref['path'].suffix[1:]}"
                else:
                    suffix = ref_name or f"ref_{i+1}"
                    suggestions[str(ref['path'])] = f"{project_name}_reference_{suffix}.{ref['path'].suffix[1:]}"
        
        # Stems
        for i, stem in enumerate(classification['stems']):
            if stem['details'].get('is_legacy'):
                stem_id = i + 1
                descriptor = self.extract_stem_descriptor(stem['path'].name)
                if descriptor:
                    suggestions[str(stem['path'])] = f"{project_name}_stem_{stem_id:02d}_{descriptor}.wav"
                else:
                    suggestions[str(stem['path'])] = f"{project_name}_stem_{stem_id:02d}.wav"
        
        return suggestions
    
    def guess_project_name(self, classification: Dict) -> str:
        """Devine le nom de projet à partir des fichiers existants"""
        
        # Vérifier si on a déjà des fichiers avec la nouvelle norme
        if classification['projects_detected']:
            return list(classification['projects_detected'])[0]
        
        # Extraire de l'ancien nom le plus commun
        all_files = (classification['masters'] + 
                    classification['references'] + 
                    classification['stems'])
        
        if not all_files:
            return "project"
        
        # Heuristique simple : prendre le début du nom le plus court
        shortest_name = min(all_files, key=lambda x: len(x['path'].stem))['path'].stem
        
        # Nettoyer et extraire partie significative
        clean_name = re.sub(r'[^a-zA-Z0-9]', '_', shortest_name.lower())
        clean_name = re.sub(r'_+', '_', clean_name)
        
        # Prendre les 3 premiers mots/segments
        parts = clean_name.split('_')[:3]
        project_name = '_'.join(parts).strip('_')
        
        return project_name or "project"
    
    def extract_reference_descriptor(self, filename: str) -> Optional[str]:
        """Extrait un descripteur pour une référence"""
        
        filename_lower = filename.lower()
        
        # Patterns courants
        if 'tunox' in filename_lower:
            return 'tunox'
        if 'demo' in filename_lower:
            return 'demo'
        if 'inspiration' in filename_lower:
            return 'inspiration'
        
        # Extraire numéro si présent
        number_match = re.search(r'(\d+)', filename)
        if number_match:
            return f"ref_{number_match.group(1)}"
        
        return None
    
    def extract_stem_descriptor(self, filename: str) -> Optional[str]:
        """Extrait un descripteur pour un stem"""
        
        filename_lower = filename.lower()
        
        # Instruments courants
        instruments = {
            'kick': ['kick', 'bd', 'bassdrum'],
            'snare': ['snare', 'sd'],
            'hihat': ['hihat', 'hh', 'hat'],
            'bass': ['bass', 'low'],
            'lead': ['lead', 'melody'],
            'pad': ['pad', 'string'],
            'fx': ['fx', 'effect', 'reverb'],
            'vocal': ['vocal', 'voice', 'vox'],
            'drum': ['drum', 'perc'],
            'synth': ['synth', 'syn']
        }
        
        for instrument, patterns in instruments.items():
            if any(pattern in filename_lower for pattern in patterns):
                return instrument
        
        return None
    
    def print_classification_report(self, classification: Dict, suggestions: Dict = None):
        """Affiche un rapport de classification"""
        
        print("🎵 RAPPORT DE CLASSIFICATION FICHIERS AUDIO")
        print("=" * 50)
        
        # Projets détectés
        if classification['projects_detected']:
            print(f"📁 Projets détectés : {', '.join(classification['projects_detected'])}")
        else:
            print("📁 Aucun projet avec nouvelle norme détecté")
        
        print()
        
        # Masters
        print(f"🎯 MASTERS ({len(classification['masters'])}) :")
        for master in classification['masters']:
            status = "✅ Nouvelle norme" if master['details'].get('is_new_format') else "⚠️ Legacy"
            print(f"  {status} : {master['path'].name}")
        
        # References
        print(f"\n📚 RÉFÉRENCES ({len(classification['references'])}) :")
        for ref in classification['references']:
            status = "✅ Nouvelle norme" if ref['details'].get('is_new_format') else "⚠️ Legacy"
            print(f"  {status} : {ref['path'].name}")
        
        # Stems
        print(f"\n🎼 STEMS ({len(classification['stems'])}) :")
        for stem in classification['stems']:
            status = "✅ Nouvelle norme" if stem['details'].get('is_new_format') else "⚠️ Legacy"
            if 'stem_id' in stem['details']:
                print(f"  {status} : #{stem['details']['stem_id']:02d} {stem['path'].name}")
            else:
                print(f"  {status} : {stem['path'].name}")
        
        # Non classifiés
        if classification['unclassified']:
            print(f"\n❓ NON CLASSIFIÉS ({len(classification['unclassified'])}) :")
            for unclass in classification['unclassified']:
                print(f"  ❌ {unclass['path'].name}")
        
        # Suggestions
        if suggestions:
            print(f"\n💡 SUGGESTIONS DE RENOMMAGE :")
            for old_name, new_name in suggestions.items():
                old_path = Path(old_name)
                print(f"  📝 {old_path.name} → {new_name}")


def main():
    """Test du classificateur"""
    
    classifier = SmartFileClassifier()
    
    # Test sur stems_renoise
    project_path = Path("stems_renoise")
    if project_path.exists():
        print(f"🔍 Analyse du projet : {project_path}")
        classification = classifier.classify_files(project_path)
        suggestions = classifier.suggest_new_names(classification)
        classifier.print_classification_report(classification, suggestions)
    else:
        print(f"❌ Dossier {project_path} introuvable")


if __name__ == "__main__":
    main()