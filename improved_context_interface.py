#!/usr/bin/env python3
"""
Interface de Saisie Contextuelle - Classification musicale informée
Basée sur les taxonomies réelles des musiques expérimentales et underground
"""

import json
from pathlib import Path

class InformedContextualInterface:
    """Interface avec classification réelle des genres expérimentaux et underground"""
    
    def __init__(self):
        # Classification basée sur Wikipedia et sources académiques
        self.genre_database = {
            # AMBIENT ET DÉRIVÉS
            'ambient_classic': {
                'name': 'Ambient (Brian Eno)',
                'description': 'Musique d\'environnement, non-intrusive',
                'characteristics': ['nappes', 'évolution lente', 'pas de rythme', 'atmosphérique'],
                'accepts_silence': True,
                'accepts_long_forms': True,
                'accepts_repetition': True,
                'rejects_sudden_changes': True
            },
            'dark_ambient': {
                'name': 'Dark Ambient',
                'description': 'Ambient sombre, drones inquiétants',
                'characteristics': ['drones', 'atmosphères sombres', 'textures industrielles'],
                'accepts_noise': True,
                'accepts_dissonance': True,
                'accepts_extreme_processing': True
            },
            'drone': {
                'name': 'Drone',
                'description': 'Sons soutenus, évolution minimale',
                'characteristics': ['bourdon continu', 'harmoniques', 'micro-variations'],
                'accepts_monotony': True,
                'accepts_extreme_duration': True,
                'rejects_rhythm': True
            },
            'field_recording': {
                'name': 'Field Recording / Phonographie',
                'description': 'Enregistrements d\'environnements réels',
                'characteristics': ['sons concrets', 'espaces acoustiques', 'non-musical'],
                'accepts_non_musical_sounds': True,
                'accepts_imperfections': True,
                'accepts_background_noise': True
            },
            
            # ÉLECTROACOUSTIQUE
            'musique_concrete': {
                'name': 'Musique Concrète',
                'description': 'Pierre Schaeffer, manipulation de sons concrets',
                'characteristics': ['collage sonore', 'montage', 'transformation'],
                'accepts_cuts': True,
                'accepts_non_musical_sources': True,
                'accepts_tape_effects': True
            },
            'electroacoustic': {
                'name': 'Électroacoustique',
                'description': 'Fusion instruments acoustiques et électronique',
                'characteristics': ['hybride', 'spatialization', 'live electronics'],
                'accepts_acoustic_electronic_blend': True,
                'accepts_live_processing': True
            },
            'acousmatic': {
                'name': 'Acousmatique',
                'description': 'Musique pour haut-parleurs, sans source visible',
                'characteristics': ['diffusion multicanal', 'écoute réduite', 'morphologie'],
                'accepts_abstract_sounds': True,
                'rejects_visual_sources': True
            },
            
            # MINIMALISME ET RÉDUCTIONNISME
            'lowercase': {
                'name': 'Lowercase',
                'description': 'Volumes extrêmement faibles, micro-sons',
                'characteristics': ['silence apparent', 'écoute concentrée', 'micro-détails'],
                'accepts_inaudible_levels': True,
                'accepts_silence_as_material': True,
                'rejects_loud_dynamics': True
            },
            'microsound': {
                'name': 'Microsound',
                'description': 'Manipulation de particules sonores infimes',
                'characteristics': ['granulaire', 'clics', 'micro-rythmique'],
                'accepts_digital_artifacts': True,
                'accepts_fragmentation': True
            },
            'onkyo': {
                'name': 'Onkyô',
                'description': 'École japonaise, réduction extrême',
                'characteristics': ['silence', 'sons isolés', 'concentration'],
                'accepts_extreme_reduction': True,
                'accepts_long_silences': True,
                'rejects_density': True
            },
            
            # GLITCH ET DIGITAL
            'glitch': {
                'name': 'Glitch',
                'description': 'Erreurs numériques comme matériau musical',
                'characteristics': ['clics', 'bugs', 'compression artifacts'],
                'accepts_digital_errors': True,
                'accepts_stuttering': True,
                'accepts_corruption': True
            },
            'idm': {
                'name': 'IDM (Intelligent Dance Music)',
                'description': 'Électronique complexe, non-dansante',
                'characteristics': ['rythmiques complexes', 'programmation avancée'],
                'accepts_irregular_rhythms': True,
                'accepts_complex_programming': True
            },
            
            # NOISE ET INDUSTRIEL
            'harsh_noise': {
                'name': 'Harsh Noise',
                'description': 'Mur de bruit, saturation extrême',
                'characteristics': ['saturation', 'feedback', 'volume extrême'],
                'accepts_distortion': True,
                'accepts_painful_volumes': True,
                'rejects_musicality': True
            },
            'power_electronics': {
                'name': 'Power Electronics',
                'description': 'Noise industriel, souvent avec voix',
                'characteristics': ['agression', 'electronics primitives', 'provocant'],
                'accepts_aggression': True,
                'accepts_primitive_electronics': True
            },
            'japanoise': {
                'name': 'Japanoise',
                'description': 'École japonaise du noise (Merzbow, etc.)',
                'characteristics': ['maximalisme', 'improvisation', 'hardware'],
                'accepts_maximalism': True,
                'accepts_improvisation': True
            }
        }
        
        # Valeurs par défaut intelligentes par genre
        self.context_defaults = {
            'experimental_general': {
                'accepts_unusual_patterns': True,
                'accepts_non_musical_sounds': True,
                'accepts_extreme_processing': True,
                'accepts_long_forms': True,
                'rejects_commercial_standards': True
            }
        }

    def get_context_interactive(self):
        """Interface interactive avec classification réelle"""
        
        print("🎵 CONFIGURATION CONTEXTUELLE MUSICALE")
        print("=" * 45)
        print("Classification basée sur les genres expérimentaux réels")
        print()
        
        # 1. Affichage des familles de genres
        genre_families = {
            'ambient': ['ambient_classic', 'dark_ambient', 'drone', 'field_recording'],
            'electroacoustic': ['musique_concrete', 'electroacoustic', 'acousmatic'],
            'reductionist': ['lowercase', 'microsound', 'onkyo'],
            'digital': ['glitch', 'idm'],
            'noise': ['harsh_noise', 'power_electronics', 'japanoise']
        }
        
        print("📋 FAMILLES DE GENRES DISPONIBLES:")
        for i, (family, genres) in enumerate(genre_families.items(), 1):
            genre_names = [self.genre_database[g]['name'] for g in genres]
            print(f"  {i}. {family.upper()}: {', '.join(genre_names)}")
        
        print("  6. AUTRE / LIBRE")
        print()
        
        family_choice = input("Choisir une famille (1-6) [1=ambient]: ").strip()
        
        # 2. Sélection du genre spécifique
        if family_choice == "2":
            selected_genres = genre_families['electroacoustic']
        elif family_choice == "3":
            selected_genres = genre_families['reductionist']
        elif family_choice == "4":
            selected_genres = genre_families['digital']
        elif family_choice == "5":
            selected_genres = genre_families['noise']
        elif family_choice == "6":
            return self._get_free_form_context()
        else:  # Default ou 1
            selected_genres = genre_families['ambient']
        
        # 3. Affichage des genres de la famille
        print(f"\nGenres disponibles dans cette famille:")
        for i, genre_key in enumerate(selected_genres, 1):
            genre = self.genre_database[genre_key]
            print(f"  {i}. {genre['name']}")
            print(f"     → {genre['description']}")
            print(f"     → Caractéristiques: {', '.join(genre['characteristics'])}")
            print()
        
        genre_choice = input(f"Choisir un genre (1-{len(selected_genres)}) [1]: ").strip()
        
        try:
            genre_index = int(genre_choice) - 1 if genre_choice else 0
            if 0 <= genre_index < len(selected_genres):
                selected_genre_key = selected_genres[genre_index]
            else:
                selected_genre_key = selected_genres[0]
        except ValueError:
            selected_genre_key = selected_genres[0]
        
        # 4. Configuration basée sur le genre sélectionné
        context = self._build_context_from_genre(selected_genre_key)
        
        # 5. Ajustements optionnels
        print(f"\n🎯 CONTEXTE CONFIGURÉ: {self.genre_database[selected_genre_key]['name']}")
        print("\n🔧 Ajustements optionnels:")
        
        # Effets intentionnels
        effects = input("Effets/traitements intentionnels (séparés par virgules) []: ").strip()
        if effects:
            context['intentional_effects'] = [e.strip() for e in effects.split(',')]
        
        # Commentaires libres
        comments = input("Précisions stylistiques libres []: ").strip()
        if comments:
            context['style_comments'] = comments
        
        return context

    def _build_context_from_genre(self, genre_key):
        """Construit le contexte basé sur un genre spécifique"""
        
        genre = self.genre_database[genre_key]
        
        context = {
            'genre_family': genre_key,
            'genre_name': genre['name'],
            'genre_description': genre['description'],
            'characteristics': genre['characteristics'],
            'intentional_effects': []
        }
        
        # Copie des acceptations/rejets du genre
        for key, value in genre.items():
            if key.startswith('accepts_') or key.startswith('rejects_'):
                context[key] = value
        
        return context

    def _get_free_form_context(self):
        """Configuration libre pour genres non-listés"""
        
        print("\n🔧 CONFIGURATION LIBRE:")
        
        genre_name = input("Nom du genre/style: ").strip()
        description = input("Description courte: ").strip()
        
        context = {
            'genre_family': 'free_form',
            'genre_name': genre_name or 'Style personnel',
            'genre_description': description or 'Style non-catalogué',
            'characteristics': []
        }
        
        # Questions spécifiques
        print("\n🎛️ CARACTÉRISTIQUES DE VOTRE STYLE:")
        
        questions = [
            ('accepts_non_musical_sounds', "Accepte les sons non-musicaux ? (o/n)"),
            ('accepts_silence', "Le silence fait-il partie du style ? (o/n)"),
            ('accepts_extreme_processing', "Accepte les traitements extrêmes ? (o/n)"),
            ('accepts_digital_artifacts', "Accepte les artefacts numériques ? (o/n)"),
            ('accepts_long_forms', "Accepte les formes longues ? (o/n)")
        ]
        
        for key, question in questions:
            answer = input(f"{question} [n]: ").strip().lower()
            context[key] = answer in ['o', 'oui', 'y', 'yes']
        
        return context

    def display_context_summary(self, context):
        """Affiche un résumé intelligent du contexte"""
        
        print("\n🎯 CONTEXTE MUSICAL CONFIGURÉ:")
        print("-" * 35)
        print(f"Genre: {context.get('genre_name', 'N/A')}")
        print(f"Description: {context.get('genre_description', 'N/A')}")
        
        if context.get('characteristics'):
            print(f"Caractéristiques: {', '.join(context['characteristics'])}")
        
        # Affichage des acceptations importantes
        acceptances = []
        rejections = []
        
        for key, value in context.items():
            if key.startswith('accepts_') and value:
                acceptances.append(key.replace('accepts_', '').replace('_', ' '))
            elif key.startswith('rejects_') and value:
                rejections.append(key.replace('rejects_', '').replace('_', ' '))
        
        if acceptances:
            print(f"✅ Accepte: {', '.join(acceptances)}")
        if rejections:
            print(f"❌ Rejette: {', '.join(rejections)}")
        
        if context.get('intentional_effects'):
            print(f"🎛️ Effets intentionnels: {', '.join(context['intentional_effects'])}")

def run_improved_context_interface(reports_folder="./stems_renoise"):
    """Point d'entrée avec classification informée"""
    
    interface = InformedContextualInterface()
    
    print("🚀 INTERFACE CONTEXTUELLE MUSICALE INFORMÉE")
    print("=" * 45)
    print("Basée sur les classifications réelles des musiques expérimentales")
    print()
    
    context = interface.get_context_interactive()
    interface.display_context_summary(context)
    
    # Sauvegarde
    context_file = Path(reports_folder) / "informed_context.json"
    try:
        with open(context_file, 'w', encoding='utf-8') as f:
            json.dump(context, f, indent=2, ensure_ascii=False)
        print(f"\n💾 Contexte sauvegardé: {context_file}")
    except Exception as e:
        print(f"❌ Erreur sauvegarde: {e}")
    
    return context

if __name__ == "__main__":
    context = run_improved_context_interface()
    print(f"\n✅ Contexte musical configuré!")