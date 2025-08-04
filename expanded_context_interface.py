#!/usr/bin/env python3
"""
Interface Contextuelle Élargie - Classification complète incluant musique électronique
Basée sur Wikipedia FR + taxonomies expérimentales
"""

import json
from pathlib import Path

class ExpandedContextualInterface:
    """Interface avec classification exhaustive incluant musique électronique"""
    
    def __init__(self):
        # Classification complète basée sur Wikipedia FR + sources académiques
        self.expanded_genre_database = {
            
            # ===== MUSIQUE ÉLECTRONIQUE EXPÉRIMENTALE/ACADÉMIQUE =====
            'electroacoustic': {
                'name': 'Électroacoustique',
                'description': 'Fusion instruments acoustiques et électronique',
                'family': 'electronic_experimental',
                'characteristics': ['hybride', 'spatialization', 'live electronics'],
                'accepts_acoustic_electronic_blend': True,
                'accepts_live_processing': True
            },
            'acousmatic': {
                'name': 'Acousmatique',
                'description': 'Musique pour haut-parleurs, sans source visible',
                'family': 'electronic_experimental',
                'characteristics': ['diffusion multicanal', 'écoute réduite', 'morphologie'],
                'accepts_abstract_sounds': True,
                'rejects_visual_sources': True
            },
            'musique_concrete': {
                'name': 'Musique Concrète',
                'description': 'Pierre Schaeffer, manipulation de sons concrets',
                'family': 'electronic_experimental',
                'characteristics': ['collage sonore', 'montage', 'transformation'],
                'accepts_cuts': True,
                'accepts_non_musical_sources': True,
                'accepts_tape_effects': True
            },
            'improvised_electronic': {
                'name': 'Électronique Improvisée',
                'description': 'Improvisation avec électronique en temps réel',
                'family': 'electronic_experimental',
                'characteristics': ['improvisation', 'temps réel', 'interaction'],
                'accepts_improvisation': True,
                'accepts_real_time_processing': True
            },
            
            # ===== MUSIQUE ÉLECTRONIQUE POPULAIRE/DANSE =====
            'house': {
                'name': 'House',
                'description': 'Musique de danse électronique née à Chicago',
                'family': 'electronic_dance',
                'characteristics': ['4/4', 'kick régulier', 'samples vocaux', 'groovy'],
                'accepts_rhythmic_patterns': True,
                'accepts_vocal_samples': True,
                'rejects_irregular_rhythms': True
            },
            'techno': {
                'name': 'Techno',
                'description': 'Musique électronique répétitive de Detroit',
                'family': 'electronic_dance',
                'characteristics': ['répétitif', 'industriel', 'futuriste', 'mechanistic'],
                'accepts_repetition': True,
                'accepts_mechanical_sounds': True,
                'accepts_industrial_aesthetics': True
            },
            'trance': {
                'name': 'Trance',
                'description': 'Musique hypnotique avec montées progressives',
                'family': 'electronic_dance',
                'characteristics': ['buildup', 'breakdown', 'hypnotique', 'mélodique'],
                'accepts_long_buildups': True,
                'accepts_hypnotic_patterns': True,
                'accepts_melodic_elements': True
            },
            'drum_and_bass': {
                'name': 'Drum and Bass',
                'description': 'Rythmes rapides et basses lourdes',
                'family': 'electronic_dance',
                'characteristics': ['breaks rapides', 'sub-bass', 'jungle heritage'],
                'accepts_fast_breaks': True,
                'accepts_heavy_bass': True,
                'accepts_complex_rhythms': True
            },
            'breakbeat': {
                'name': 'Breakbeat',
                'description': 'Rythmes brisés et syncopés',
                'family': 'electronic_dance',
                'characteristics': ['breaks', 'syncopation', 'groovy'],
                'accepts_broken_rhythms': True,
                'accepts_syncopation': True
            },
            'jungle': {
                'name': 'Jungle',
                'description': 'Précurseur du drum and bass, influences ragga',
                'family': 'electronic_dance',
                'characteristics': ['breaks ragga', 'bass lourde', 'samples jamaïcains'],
                'accepts_ragga_elements': True,
                'accepts_jamaican_samples': True,
                'accepts_fast_breaks': True
            },
            'hardcore': {
                'name': 'Hardcore',
                'description': 'Électronique extrêmement rapide et agressive',
                'family': 'electronic_dance',
                'characteristics': ['BPM élevé', 'agressif', 'distordu'],
                'accepts_extreme_tempo': True,
                'accepts_aggression': True,
                'accepts_distortion': True
            },
            'hardstyle': {
                'name': 'Hardstyle',
                'description': 'Style dur avec kick distinctif',
                'family': 'electronic_dance',
                'characteristics': ['kick reverse bass', 'mélodies épiques', 'euphorique'],
                'accepts_reverse_bass': True,
                'accepts_epic_melodies': True
            },
            'acid_house': {
                'name': 'Acid House',
                'description': 'House avec TB-303 et sons acides',
                'family': 'electronic_dance',
                'characteristics': ['TB-303', 'sons acides', 'psychédélique'],
                'accepts_acid_sounds': True,
                'accepts_tb303': True,
                'accepts_psychedelic_elements': True
            },
            'garage': {
                'name': 'UK Garage',
                'description': 'Garage britannique avec rythmes shufflés',
                'family': 'electronic_dance',
                'characteristics': ['shuffle rhythm', 'vocal chopé', 'R&B influence'],
                'accepts_shuffled_rhythms': True,
                'accepts_chopped_vocals': True,
                'accepts_rnb_elements': True
            },
            'nu_disco': {
                'name': 'Nu-Disco',
                'description': 'Disco moderne avec production électronique',
                'family': 'electronic_dance',
                'characteristics': ['disco revival', 'production moderne', 'groovy'],
                'accepts_disco_elements': True,
                'accepts_modern_production': True
            },
            
            # ===== MUSIQUE ÉLECTRONIQUE CHILL/DOWNTEMPO =====
            'ambient': {
                'name': 'Ambient',
                'description': 'Musique d\'environnement, non-intrusive',
                'family': 'electronic_chill',
                'characteristics': ['nappes', 'évolution lente', 'atmosphérique'],
                'accepts_silence': True,
                'accepts_long_forms': True,
                'accepts_repetition': True,
                'rejects_sudden_changes': True
            },
            'downtempo': {
                'name': 'Downtempo',
                'description': 'Électronique lente et relaxante',
                'family': 'electronic_chill',
                'characteristics': ['tempo lent', 'relaxant', 'chillout'],
                'accepts_slow_tempo': True,
                'accepts_relaxing_elements': True
            },
            'trip_hop': {
                'name': 'Trip Hop',
                'description': 'Hip-hop downtempo avec influences électroniques',
                'family': 'electronic_chill',
                'characteristics': ['hip-hop lent', 'cinématique', 'atmospheric'],
                'accepts_hip_hop_elements': True,
                'accepts_cinematic_elements': True,
                'accepts_atmospheric_production': True
            },
            'dub_electronic': {
                'name': 'Dub Électronique',
                'description': 'Dub avec production électronique moderne',
                'family': 'electronic_chill',
                'characteristics': ['delay', 'reverb', 'bass dub', 'spatial'],
                'accepts_dub_effects': True,
                'accepts_spatial_effects': True,
                'accepts_reggae_elements': True
            },
            'illbient': {
                'name': 'Illbient',
                'description': 'Ambient sombre et urbain',
                'family': 'electronic_chill',
                'characteristics': ['ambient urbain', 'hip-hop abstrait', 'sombre'],
                'accepts_urban_sounds': True,
                'accepts_abstract_hip_hop': True,
                'accepts_dark_atmospheres': True
            },
            'chillstep': {
                'name': 'Chillstep',
                'description': 'Dubstep mélodique et relaxant',
                'family': 'electronic_chill',
                'characteristics': ['dubstep mélodique', 'relaxant', 'emotional'],
                'accepts_dubstep_elements': True,
                'accepts_melodic_elements': True,
                'accepts_emotional_content': True
            },
            
            # ===== MUSIQUE ÉLECTRONIQUE EXPÉRIMENTALE/AVANT-GARDE =====
            'krautrock': {
                'name': 'Krautrock',
                'description': 'Rock expérimental allemand avec électronique',
                'family': 'electronic_experimental',
                'characteristics': ['répétitif', 'hypnotique', 'allemand', 'motorik'],
                'accepts_repetitive_patterns': True,
                'accepts_hypnotic_rhythms': True,
                'accepts_motorik_beats': True
            },
            'industrial': {
                'name': 'Industrial',
                'description': 'Musique industrielle et mécanique',
                'family': 'electronic_experimental',
                'characteristics': ['bruits industriels', 'mécanique', 'harsh'],
                'accepts_industrial_sounds': True,
                'accepts_mechanical_rhythms': True,
                'accepts_harsh_sounds': True
            },
            'electro': {
                'name': 'Electro',
                'description': 'Électro-funk avec vocodeurs et boîtes à rythmes',
                'family': 'electronic_dance',
                'characteristics': ['funk électronique', 'vocoder', 'boîte à rythmes'],
                'accepts_funk_elements': True,
                'accepts_vocoder': True,
                'accepts_drum_machines': True
            },
            'electronica': {
                'name': 'Electronica',
                'description': 'Électronique éclectique et expérimentale',
                'family': 'electronic_experimental',
                'characteristics': ['éclectique', 'expérimental', 'fusion'],
                'accepts_eclectic_elements': True,
                'accepts_genre_fusion': True,
                'accepts_experimentation': True
            },
            'idm': {
                'name': 'IDM (Intelligent Dance Music)',
                'description': 'Électronique complexe, non-dansante',
                'family': 'electronic_experimental',
                'characteristics': ['rythmiques complexes', 'programmation avancée'],
                'accepts_irregular_rhythms': True,
                'accepts_complex_programming': True
            },
            'turntablism': {
                'name': 'Turntablism',
                'description': 'Art du DJ avec techniques de scratch',
                'family': 'electronic_experimental',
                'characteristics': ['scratch', 'manipulation vinyle', 'virtuosité DJ'],
                'accepts_scratching': True,
                'accepts_vinyl_manipulation': True,
                'accepts_dj_techniques': True
            },
            'witch_house': {
                'name': 'Witch House',
                'description': 'Électronique sombre et occulte',
                'family': 'electronic_experimental',
                'characteristics': ['occultisme', 'tempo lent', 'visuel gothique'],
                'accepts_occult_themes': True,
                'accepts_gothic_aesthetics': True,
                'accepts_dark_atmospheres': True
            },
            
            # ===== FUSION ET HYBRIDES =====
            'nu_jazz': {
                'name': 'Nu Jazz',
                'description': 'Jazz moderne avec électronique',
                'family': 'electronic_fusion',
                'characteristics': ['jazz moderne', 'électronique', 'fusion'],
                'accepts_jazz_elements': True,
                'accepts_electronic_production': True,
                'accepts_improvisation': True
            },
            'progressive_rock_electronic': {
                'name': 'Rock Progressif Électronique',
                'description': 'Rock progressif avec synthétiseurs',
                'family': 'electronic_fusion',
                'characteristics': ['rock progressif', 'synthétiseurs', 'compositions longues'],
                'accepts_progressive_structures': True,
                'accepts_synthesizers': True,
                'accepts_long_compositions': True
            },
            'new_wave': {
                'name': 'New Wave',
                'description': 'Rock avec synthétiseurs et esthétique moderne',
                'family': 'electronic_fusion',
                'characteristics': ['synthpop', 'esthétique 80s', 'mélodique'],
                'accepts_synthpop_elements': True,
                'accepts_80s_aesthetics': True,
                'accepts_melodic_content': True
            },
            'cold_wave': {
                'name': 'Cold Wave',
                'description': 'New wave minimaliste et froid',
                'family': 'electronic_fusion',
                'characteristics': ['minimaliste', 'froid', 'post-punk'],
                'accepts_minimalist_approach': True,
                'accepts_cold_aesthetics': True,
                'accepts_post_punk_elements': True
            },
            'post_rock_electronic': {
                'name': 'Post-Rock Électronique',
                'description': 'Post-rock avec éléments électroniques',
                'family': 'electronic_fusion',
                'characteristics': ['post-rock', 'cinématique', 'build-ups'],
                'accepts_post_rock_structures': True,
                'accepts_cinematic_builds': True,
                'accepts_electronic_textures': True
            },
            
            # ===== GENRES ÉMERGENTS ET SPÉCIALISÉS =====
            'glitch': {
                'name': 'Glitch',
                'description': 'Erreurs numériques comme matériau musical',
                'family': 'electronic_experimental',
                'characteristics': ['clics', 'bugs', 'compression artifacts'],
                'accepts_digital_errors': True,
                'accepts_stuttering': True,
                'accepts_corruption': True
            },
            'microsound': {
                'name': 'Microsound',
                'description': 'Manipulation de particules sonores infimes',
                'family': 'electronic_experimental',
                'characteristics': ['granulaire', 'clics', 'micro-rythmique'],
                'accepts_digital_artifacts': True,
                'accepts_fragmentation': True
            },
            'drone_electronic': {
                'name': 'Drone Électronique',
                'description': 'Drones électroniques soutenus',
                'family': 'electronic_experimental',
                'characteristics': ['bourdon électronique', 'évolution minimale'],
                'accepts_monotony': True,
                'accepts_extreme_duration': True,
                'rejects_rhythm': True
            },
            'lowercase': {
                'name': 'Lowercase',
                'description': 'Volumes extrêmement faibles, micro-sons',
                'family': 'electronic_experimental',
                'characteristics': ['silence apparent', 'écoute concentrée', 'micro-détails'],
                'accepts_inaudible_levels': True,
                'accepts_silence_as_material': True,
                'rejects_loud_dynamics': True
            }
        }
        
        # Regroupement par familles pour navigation
        self.genre_families = {
            'electronic_experimental': ['electroacoustic', 'acousmatic', 'musique_concrete', 'improvised_electronic', 
                                       'krautrock', 'industrial', 'electronica', 'idm', 'turntablism', 'witch_house',
                                       'glitch', 'microsound', 'drone_electronic', 'lowercase'],
            'electronic_dance': ['house', 'techno', 'trance', 'drum_and_bass', 'breakbeat', 'jungle', 
                                 'hardcore', 'hardstyle', 'acid_house', 'garage', 'nu_disco', 'electro'],
            'electronic_chill': ['ambient', 'downtempo', 'trip_hop', 'dub_electronic', 'illbient', 'chillstep'],
            'electronic_fusion': ['nu_jazz', 'progressive_rock_electronic', 'new_wave', 'cold_wave', 'post_rock_electronic']
        }

    def get_expanded_context_interactive(self):
        """Interface interactive avec classification élargie"""
        
        print("🎵 INTERFACE CONTEXTUELLE ÉLARGIE")
        print("=" * 50)
        print("Classification complète: Expérimental + Électronique")
        print("Basée sur Wikipedia FR et taxonomies académiques")
        print()
        
        # Navigation par familles
        print("📋 FAMILLES DE GENRES DISPONIBLES:")
        family_list = list(self.genre_families.keys())
        family_display = {
            'electronic_experimental': 'ÉLECTRONIQUE EXPÉRIMENTAL',
            'electronic_dance': 'ÉLECTRONIQUE DANSE', 
            'electronic_chill': 'ÉLECTRONIQUE CHILL/DOWNTEMPO',
            'electronic_fusion': 'ÉLECTRONIQUE FUSION'
        }
        
        for i, family in enumerate(family_list, 1):
            count = len(self.genre_families[family])
            display_name = family_display.get(family, family.upper())
            print(f"  {i:2d}. {display_name} ({count} genres)")
        
        print(f"  {len(family_list)+1:2d}. HYBRIDE - Combinaison de genres")
        print(f"  {len(family_list)+2:2d}. LIBRE - Configuration personnalisée")
        print()
        
        family_choice = input(f"Choisir une famille (1-{len(family_list)+2}) [1]: ").strip()
        
        # Gestion des choix spéciaux
        if family_choice == str(len(family_list)+1):
            return self._get_hybrid_context()
        elif family_choice == str(len(family_list)+2):
            return self._get_free_form_context()
        
        # Sélection de famille standard
        try:
            family_index = int(family_choice) - 1 if family_choice else 0
            if 0 <= family_index < len(family_list):
                selected_family = family_list[family_index]
            else:
                selected_family = family_list[0]
        except ValueError:
            selected_family = family_list[0]
        
        return self._get_family_context(selected_family)

    def _get_family_context(self, family_name):
        """Sélection dans une famille de genres"""
        
        genres_in_family = self.genre_families[family_name]
        family_display = {
            'electronic_experimental': 'ÉLECTRONIQUE EXPÉRIMENTAL',
            'electronic_dance': 'ÉLECTRONIQUE DANSE', 
            'electronic_chill': 'ÉLECTRONIQUE CHILL/DOWNTEMPO',
            'electronic_fusion': 'ÉLECTRONIQUE FUSION'
        }
        
        print(f"\n🎼 GENRES {family_display.get(family_name, family_name.upper())} DISPONIBLES:")
        for i, genre_key in enumerate(genres_in_family, 1):
            genre = self.expanded_genre_database[genre_key]
            print(f"  {i:2d}. {genre['name']}")
            print(f"      → {genre['description']}")
            print(f"      → {', '.join(genre['characteristics'])}")
            print()
        
        genre_choice = input(f"Choisir un genre (1-{len(genres_in_family)}) [1]: ").strip()
        
        try:
            genre_index = int(genre_choice) - 1 if genre_choice else 0
            if 0 <= genre_index < len(genres_in_family):
                selected_genre_key = genres_in_family[genre_index]
            else:
                selected_genre_key = genres_in_family[0]
        except ValueError:
            selected_genre_key = genres_in_family[0]
        
        return self._build_context_from_genre(selected_genre_key)

    def _get_hybrid_context(self):
        """Configuration hybride combinant plusieurs genres"""
        
        print("\n🔀 CONFIGURATION HYBRIDE:")
        print("Combinez jusqu'à 3 genres électroniques/expérimentaux")
        print()
        
        selected_genres = []
        
        for i in range(3):
            if i == 0:
                prompt = "Genre principal: "
            else:
                prompt = f"Genre {i+1} (optionnel): "
                if input(f"Ajouter un genre {i+1} ? (o/n) [n]: ").strip().lower() not in ['o', 'oui', 'y', 'yes']:
                    break
            
            # Recherche simplifiée par nom partiel
            genre_input = input(f"{prompt}(tapez partie du nom): ").strip().lower()
            
            # Recherche par nom partiel
            matches = []
            for key, genre_data in self.expanded_genre_database.items():
                if genre_input in genre_data['name'].lower() or genre_input in key.lower():
                    matches.append((key, genre_data['name']))
            
            if matches:
                if len(matches) == 1:
                    selected_genres.append(matches[0][0])
                    print(f"✅ {matches[0][1]} sélectionné")
                else:
                    print(f"Correspondances trouvées:")
                    for j, (key, name) in enumerate(matches[:5], 1):
                        print(f"  {j}. {name}")
                    choice = input(f"Choisir (1-{min(5, len(matches))}) [1]: ").strip()
                    try:
                        match_index = int(choice) - 1 if choice else 0
                        selected_genres.append(matches[match_index][0])
                        print(f"✅ {matches[match_index][1]} sélectionné")
                    except (ValueError, IndexError):
                        selected_genres.append(matches[0][0])
                        print(f"✅ {matches[0][1]} sélectionné (par défaut)")
            else:
                print("❌ Aucune correspondance trouvée")
                if i == 0:  # Genre principal obligatoire
                    selected_genres.append('ambient')  # Fallback
                    print("✅ Ambient sélectionné par défaut")
        
        if not selected_genres:
            selected_genres = ['ambient']  # Fallback
        
        return self._build_hybrid_context(selected_genres)

    def _get_free_form_context(self):
        """Configuration libre complète"""
        
        print("\n🔧 CONFIGURATION LIBRE:")
        
        genre_name = input("Nom du genre/style: ").strip()
        description = input("Description courte: ").strip()
        
        context = {
            'genre_family': 'free_form',
            'genre_name': genre_name or 'Style personnel',
            'genre_description': description or 'Style non-catalogué',
            'characteristics': []
        }
        
        # Questions étendues spécifiques à l'électronique
        print("\n🎛️ CARACTÉRISTIQUES ÉLECTRONIQUES:")
        
        electronic_questions = [
            ('accepts_synthesizers', "Utilise des synthétiseurs ?"),
            ('accepts_drum_machines', "Utilise des boîtes à rythmes ?"),
            ('accepts_sampling', "Inclut du sampling ?"),
            ('accepts_sequencing', "Utilise la séquence/loop ?"),
            ('accepts_effects_processing', "Utilise des effets électroniques ?"),
            ('accepts_digital_manipulation', "Manipulation numérique des sons ?"),
            ('accepts_rhythmic_patterns', "Patterns rythmiques répétitifs ?"),
            ('accepts_dance_elements', "Éléments dansants ?"),
            ('accepts_ambient_textures', "Textures ambient ?"),
            ('accepts_experimental_techniques', "Techniques expérimentales ?")
        ]
        
        for key, question in electronic_questions:
            answer = input(f"{question} (o/n) [n]: ").strip().lower()
            context[key] = answer in ['o', 'oui', 'y', 'yes']
        
        return context

    def _build_context_from_genre(self, genre_key):
        """Construit le contexte basé sur un genre spécifique"""
        
        genre = self.expanded_genre_database[genre_key]
        
        context = {
            'genre_family': genre['family'],
            'genre_key': genre_key,
            'genre_name': genre['name'],
            'genre_description': genre['description'],
            'characteristics': genre['characteristics'],
            'intentional_effects': []
        }
        
        # Copie des acceptations/rejets du genre
        for key, value in genre.items():
            if key.startswith('accepts_') or key.startswith('rejects_'):
                context[key] = value
        
        # Ajustements optionnels
        print(f"\n🎯 CONTEXTE: {genre['name']}")
        print("\n🔧 Ajustements optionnels:")
        
        effects = input("Effets/traitements intentionnels (séparés par virgules) []: ").strip()
        if effects:
            context['intentional_effects'] = [e.strip() for e in effects.split(',')]
        
        tempo = input("Tempo approximatif (BPM) [auto]: ").strip()
        if tempo:
            try:
                context['target_bpm'] = int(tempo)
            except ValueError:
                pass
        
        comments = input("Précisions stylistiques libres []: ").strip()
        if comments:
            context['style_comments'] = comments
        
        return context

    def _build_hybrid_context(self, genre_keys):
        """Construit un contexte hybride à partir de plusieurs genres"""
        
        primary_genre = self.expanded_genre_database[genre_keys[0]]
        
        context = {
            'genre_family': 'hybrid_electronic',
            'primary_genre': genre_keys[0],
            'secondary_genres': genre_keys[1:] if len(genre_keys) > 1 else [],
            'genre_name': f"Hybride: {primary_genre['name']}",
            'genre_description': f"Style hybride basé sur {primary_genre['name']}",
            'characteristics': primary_genre['characteristics'].copy(),
            'intentional_effects': []
        }
        
        # Fusion des caractéristiques de tous les genres
        all_acceptances = {}
        all_rejections = {}
        
        for genre_key in genre_keys:
            genre = self.expanded_genre_database[genre_key]
            
            # Accumulation des caractéristiques
            context['characteristics'].extend([c for c in genre['characteristics'] if c not in context['characteristics']])
            
            # Fusion des acceptances/rejections
            for key, value in genre.items():
                if key.startswith('accepts_'):
                    all_acceptances[key] = all_acceptances.get(key, 0) + (1 if value else 0)
                elif key.startswith('rejects_'):
                    all_rejections[key] = all_rejections.get(key, 0) + (1 if value else 0)
        
        # Application des règles de fusion (majorité)
        genre_count = len(genre_keys)
        for key, count in all_acceptances.items():
            context[key] = count > genre_count / 2
        
        for key, count in all_rejections.items():
            context[key] = count > genre_count / 2
        
        # Mise à jour du nom si plusieurs genres
        if len(genre_keys) > 1:
            genre_names = [self.expanded_genre_database[k]['name'] for k in genre_keys]
            context['genre_name'] = " + ".join(genre_names)
            context['genre_description'] = f"Fusion: {' / '.join(genre_names)}"
        
        return context

    def display_expanded_summary(self, context):
        """Affiche un résumé complet du contexte"""
        
        print("\n🎯 CONTEXTE MUSICAL CONFIGURÉ:")
        print("=" * 40)
        print(f"Nom: {context.get('genre_name', 'N/A')}")
        print(f"Description: {context.get('genre_description', 'N/A')}")
        print(f"Famille: {context.get('genre_family', 'N/A')}")
        
        if context.get('characteristics'):
            print(f"Caractéristiques: {', '.join(context['characteristics'])}")
        
        if context.get('secondary_genres'):
            secondary_names = [self.expanded_genre_database[k]['name'] for k in context['secondary_genres']]
            print(f"Genres secondaires: {', '.join(secondary_names)}")
        
        if context.get('target_bpm'):
            print(f"🎵 Tempo cible: {context['target_bpm']} BPM")
        
        # Affichage des acceptations/rejets avec catégorisation
        accepts = {}
        rejects = {}
        
        for key, value in context.items():
            if key.startswith('accepts_') and value:
                category = key.replace('accepts_', '').replace('_', ' ')
                accepts[category] = True
            elif key.startswith('rejects_') and value:
                category = key.replace('rejects_', '').replace('_', ' ')
                rejects[category] = True
        
        if accepts:
            print(f"✅ Accepte: {', '.join(sorted(accepts.keys()))}")
        if rejects:
            print(f"❌ Rejette: {', '.join(sorted(rejects.keys()))}")
        
        if context.get('intentional_effects'):
            print(f"🎛️ Effets intentionnels: {', '.join(context['intentional_effects'])}")
        
        if context.get('style_comments'):
            print(f"💬 Commentaires: {context['style_comments']}")

def run_expanded_context_interface(reports_folder="./stems_renoise"):
    """Point d'entrée pour l'interface contextuelle élargie"""
    
    interface = ExpandedContextualInterface()
    
    print("🚀 INTERFACE CONTEXTUELLE ÉLARGIE")
    print("=" * 50)
    print("Classification complète: Expérimental + Électronique")
    print("Genres disponibles: 50+ genres documentés")
    print("Familles: Expérimental, Danse, Chill, Fusion")
    print()
    
    context = interface.get_expanded_context_interactive()
    interface.display_expanded_summary(context)
    
    # Sauvegarde
    context_file = Path(reports_folder) / "expanded_context.json"
    try:
        with open(context_file, 'w', encoding='utf-8') as f:
            json.dump(context, f, indent=2, ensure_ascii=False)
        print(f"\n💾 Contexte sauvegardé: {context_file}")
    except Exception as e:
        print(f"❌ Erreur sauvegarde: {e}")
    
    return context

if __name__ == "__main__":
    context = run_expanded_context_interface()
    print(f"\n✅ Interface contextuelle élargie configurée !")