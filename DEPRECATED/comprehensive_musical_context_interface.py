#!/usr/bin/env python3
"""
Interface Contextuelle Musicale Complète
Classification exhaustive incluant punk, jazz, rock et électronique
Basée sur recherche 2024 et taxonomies réelles
"""

import json
from pathlib import Path

class ComprehensiveMusicalContextInterface:
    """Interface complète avec tous les genres musicaux majeurs"""
    
    def __init__(self):
        # Base de données complète des genres musicaux
        self.complete_musical_database = {
            
            # ===== ÉLECTRONIQUE =====
            'ambient_classic': {
                'name': 'Ambient',
                'description': 'Musique d\'environnement, non-intrusive',
                'family': 'electronic_ambient',
                'characteristics': ['nappes', 'évolution lente', 'atmosphérique'],
                'accepts_silence': True,
                'accepts_long_forms': True,
                'rejects_sudden_changes': True
            },
            'dark_ambient': {
                'name': 'Dark Ambient',
                'description': 'Ambient sombre, drones inquiétants',
                'family': 'electronic_ambient',
                'characteristics': ['drones', 'atmosphères sombres', 'industriel'],
                'accepts_noise': True,
                'accepts_dissonance': True
            },
            'techno': {
                'name': 'Techno',
                'description': 'Musique électronique répétitive de Detroit',
                'family': 'electronic_dance',
                'characteristics': ['répétitif', 'industriel', 'futuriste'],
                'accepts_repetition': True,
                'accepts_mechanical_sounds': True,
                'target_bpm': [120, 140]
            },
            'house': {
                'name': 'House',
                'description': 'Musique de danse électronique née à Chicago',
                'family': 'electronic_dance',
                'characteristics': ['4/4', 'kick régulier', 'groovy'],
                'accepts_rhythmic_patterns': True,
                'accepts_vocal_samples': True,
                'target_bpm': [115, 130]
            },
            'drum_and_bass': {
                'name': 'Drum and Bass',
                'description': 'Rythmes rapides et basses lourdes',
                'family': 'electronic_dance',
                'characteristics': ['breaks rapides', 'sub-bass'],
                'accepts_fast_breaks': True,
                'accepts_heavy_bass': True,
                'target_bpm': [160, 180]
            },
            'idm': {
                'name': 'IDM (Intelligent Dance Music)',
                'description': 'Électronique complexe, non-dansante',
                'family': 'electronic_experimental',
                'characteristics': ['rythmiques complexes', 'programmation avancée'],
                'accepts_irregular_rhythms': True,
                'accepts_complex_programming': True
            },
            'glitch': {
                'name': 'Glitch',
                'description': 'Erreurs numériques comme matériau musical',
                'family': 'electronic_experimental',
                'characteristics': ['clics', 'bugs', 'artifacts'],
                'accepts_digital_errors': True,
                'accepts_stuttering': True
            },
            
            # ===== PUNK ET DÉRIVÉS =====
            'punk_classic': {
                'name': 'Punk Rock',
                'description': 'Rock rapide et agressif, DIY esthétique',
                'family': 'punk',
                'characteristics': ['rapide', 'agressif', 'DIY', 'anti-commercial'],
                'accepts_distortion': True,
                'accepts_raw_production': True,
                'accepts_aggressive_vocals': True,
                'rejects_polish': True,
                'target_bpm': [140, 200]
            },
            'hardcore_punk': {
                'name': 'Hardcore Punk',
                'description': 'Punk plus rapide et agressif, late 70s',
                'family': 'punk',
                'characteristics': ['très rapide', 'très agressif', 'indépendant'],
                'accepts_extreme_speed': True,
                'accepts_shouting': True,
                'accepts_lo_fi': True,
                'target_bpm': [160, 250]
            },
            'post_punk': {
                'name': 'Post-Punk',
                'description': 'Évolution du punk vers complexité atmosphérique',
                'family': 'punk',
                'characteristics': ['atmosphérique', 'complexe', 'expérimental'],
                'accepts_atmospheric_sounds': True,
                'accepts_unconventional_instruments': True,
                'accepts_complex_arrangements': True
            },
            'anarcho_punk': {
                'name': 'Anarcho-Punk',
                'description': 'Punk politiquement engagé et DIY radical',
                'family': 'punk',
                'characteristics': ['politique', 'DIY radical', 'anti-système'],
                'accepts_political_content': True,
                'accepts_raw_recording': True,
                'rejects_commercialism': True
            },
            'garage_punk': {
                'name': 'Garage Punk',
                'description': 'Punk influencé par garage rock, lo-fi',
                'family': 'punk',
                'characteristics': ['lo-fi', 'garage rock', 'mélodique'],
                'accepts_lo_fi_aesthetics': True,
                'accepts_catchy_melodies': True,
                'accepts_surf_influences': True
            },
            'street_punk': {
                'name': 'Street Punk / Oi!',
                'description': 'Punk working-class, chorales unifiées',
                'family': 'punk',
                'characteristics': ['working-class', 'chorales', 'direct'],
                'accepts_gang_vocals': True,
                'accepts_simple_structures': True
            },
            
            # ===== JAZZ ET DÉRIVÉS =====
            'bebop': {
                'name': 'Bebop',
                'description': 'Jazz complexe et virtuose des années 40',
                'family': 'jazz',
                'characteristics': ['tempos rapides', 'harmonies complexes', 'virtuosité'],
                'accepts_complex_harmony': True,
                'accepts_virtuosic_solos': True,
                'accepts_dissonance': True,
                'target_bpm': [120, 200]
            },
            'free_jazz': {
                'name': 'Free Jazz',
                'description': 'Jazz libre, rejet des conventions',
                'family': 'jazz',
                'characteristics': ['libre', 'avant-garde', 'atonal'],
                'accepts_atonality': True,
                'accepts_free_improvisation': True,
                'rejects_traditional_structures': True
            },
            'jazz_fusion': {
                'name': 'Jazz Fusion',
                'description': 'Fusion jazz avec rock, funk, R&B',
                'family': 'jazz',
                'characteristics': ['fusion', 'électrique', 'rythmique'],
                'accepts_electric_instruments': True,
                'accepts_rock_rhythms': True,
                'accepts_electronic_effects': True
            },
            'avant_garde_jazz': {
                'name': 'Avant-garde Jazz',
                'description': 'Jazz expérimental et composition avant-garde',
                'family': 'jazz',
                'characteristics': ['expérimental', 'composition', 'improvisé'],
                'accepts_experimental_techniques': True,
                'accepts_extended_techniques': True,
                'accepts_non_traditional_instruments': True
            },
            'nu_jazz': {
                'name': 'Nu Jazz',
                'description': 'Jazz moderne avec électronique et hip-hop',
                'family': 'jazz',
                'characteristics': ['moderne', 'électronique', 'hip-hop'],
                'accepts_electronic_production': True,
                'accepts_hip_hop_elements': True,
                'accepts_sampling': True
            },
            'spiritual_jazz': {
                'name': 'Spiritual Jazz',
                'description': 'Jazz spirituel et méditatif',
                'family': 'jazz',
                'characteristics': ['spirituel', 'méditatif', 'transcendant'],
                'accepts_long_forms': True,
                'accepts_repetitive_patterns': True,
                'accepts_modal_harmony': True
            },
            
            # ===== ROCK ET DÉRIVÉS =====
            'alternative_rock': {
                'name': 'Alternative Rock',
                'description': 'Rock alternatif, indépendant du mainstream',
                'family': 'rock',
                'characteristics': ['alternatif', 'indépendant', 'varié'],
                'accepts_unconventional_approaches': True,
                'accepts_indie_production': True,
                'rejects_commercial_formulas': True
            },
            'progressive_rock': {
                'name': 'Progressive Rock',
                'description': 'Rock complexe avec compositions longues',
                'family': 'rock',
                'characteristics': ['complexe', 'compositions longues', 'virtuose'],
                'accepts_long_compositions': True,
                'accepts_complex_time_signatures': True,
                'accepts_instrumental_virtuosity': True
            },
            'progressive_metal': {
                'name': 'Progressive Metal',
                'description': 'Metal progressif, technique et complexe',
                'family': 'rock',
                'characteristics': ['metal progressif', 'technique', 'complexe'],
                'accepts_heavy_guitars': True,
                'accepts_complex_arrangements': True,
                'accepts_technical_proficiency': True
            },
            'post_rock': {
                'name': 'Post-Rock',
                'description': 'Rock instrumental atmosphérique',
                'family': 'rock',
                'characteristics': ['instrumental', 'atmosphérique', 'build-ups'],
                'accepts_instrumental_focus': True,
                'accepts_atmospheric_textures': True,
                'accepts_dynamic_builds': True
            },
            'post_metal': {
                'name': 'Post-Metal',
                'description': 'Metal atmosphérique et expérimental',
                'family': 'rock',
                'characteristics': ['metal atmosphérique', 'expérimental', 'émotionnel'],
                'accepts_heavy_atmospheres': True,
                'accepts_unconventional_metal': True,
                'accepts_emotional_intensity': True
            },
            'math_rock': {
                'name': 'Math Rock',
                'description': 'Rock complexe avec signatures temporelles inhabituelles',
                'family': 'rock',
                'characteristics': ['complexe', 'signatures temporelles', 'technique'],
                'accepts_complex_time_signatures': True,
                'accepts_intricate_playing': True,
                'accepts_angular_compositions': True
            },
            'experimental_rock': {
                'name': 'Experimental Rock',
                'description': 'Rock expérimental et avant-gardiste',
                'family': 'rock',
                'characteristics': ['expérimental', 'avant-garde', 'innovant'],
                'accepts_experimental_techniques': True,
                'accepts_unusual_instruments': True,
                'rejects_rock_conventions': True
            },
            'indie_rock': {
                'name': 'Indie Rock',
                'description': 'Rock indépendant, production DIY',
                'family': 'rock',
                'characteristics': ['indépendant', 'DIY', 'authentique'],
                'accepts_indie_aesthetics': True,
                'accepts_lo_fi_production': True,
                'rejects_major_label_sound': True
            },
            'noise_rock': {
                'name': 'Noise Rock',
                'description': 'Rock avec éléments noise et feedback',
                'family': 'rock',
                'characteristics': ['noise', 'feedback', 'dissonant'],
                'accepts_feedback': True,
                'accepts_noise_elements': True,
                'accepts_harsh_textures': True
            },
            
            # ===== GENRES HYBRIDES ET FUSION =====
            'electroacoustic': {
                'name': 'Électroacoustique',
                'description': 'Fusion acoustique et électronique',
                'family': 'hybrid',
                'characteristics': ['acoustique', 'électronique', 'fusion'],
                'accepts_acoustic_instruments': True,
                'accepts_electronic_processing': True
            },
            'industrial': {
                'name': 'Industrial',
                'description': 'Musique industrielle mécanique',
                'family': 'hybrid',
                'characteristics': ['industriel', 'mécanique', 'harsh'],
                'accepts_industrial_sounds': True,
                'accepts_mechanical_rhythms': True,
                'accepts_harsh_textures': True
            },
            'krautrock': {
                'name': 'Krautrock',
                'description': 'Rock expérimental allemand motorik',
                'family': 'hybrid',
                'characteristics': ['allemand', 'motorik', 'répétitif'],
                'accepts_motorik_rhythms': True,
                'accepts_repetitive_patterns': True,
                'accepts_electronic_elements': True
            },
            'no_wave': {
                'name': 'No Wave',
                'description': 'Anti-rock expérimental NYC late 70s',
                'family': 'hybrid',
                'characteristics': ['anti-rock', 'atonalité', 'expérimental'],
                'accepts_atonality': True,
                'rejects_rock_structures': True,
                'accepts_harsh_textures': True
            }
        }
        
        # Groupement par familles
        self.musical_families = {
            'electronic_ambient': ['ambient_classic', 'dark_ambient'],
            'electronic_dance': ['techno', 'house', 'drum_and_bass'],
            'electronic_experimental': ['idm', 'glitch'],
            'punk': ['punk_classic', 'hardcore_punk', 'post_punk', 'anarcho_punk', 'garage_punk', 'street_punk'],
            'jazz': ['bebop', 'free_jazz', 'jazz_fusion', 'avant_garde_jazz', 'nu_jazz', 'spiritual_jazz'],
            'rock': ['alternative_rock', 'progressive_rock', 'progressive_metal', 'post_rock', 'post_metal', 'math_rock', 'experimental_rock', 'indie_rock', 'noise_rock'],
            'hybrid': ['electroacoustic', 'industrial', 'krautrock', 'no_wave']
        }

    def get_comprehensive_musical_context(self):
        """Interface complète pour tous les genres musicaux"""
        
        print("🎵 INTERFACE CONTEXTUELLE MUSICALE COMPLÈTE")
        print("=" * 60)
        print("Classification exhaustive: Électronique + Punk + Jazz + Rock")
        print("Basée sur recherche 2024 et taxonomies musicales réelles")
        print()
        
        # Affichage des familles
        print("📋 FAMILLES MUSICALES DISPONIBLES:")
        family_list = list(self.musical_families.keys())
        family_display = {
            'electronic_ambient': 'ÉLECTRONIQUE AMBIENT',
            'electronic_dance': 'ÉLECTRONIQUE DANSE',
            'electronic_experimental': 'ÉLECTRONIQUE EXPÉRIMENTAL',
            'punk': 'PUNK ET DÉRIVÉS',
            'jazz': 'JAZZ ET DÉRIVÉS', 
            'rock': 'ROCK ET DÉRIVÉS',
            'hybrid': 'GENRES HYBRIDES'
        }
        
        for i, family in enumerate(family_list, 1):
            count = len(self.musical_families[family])
            display_name = family_display.get(family, family.upper())
            print(f"  {i:2d}. {display_name} ({count} genres)")
        
        print(f"  {len(family_list)+1:2d}. HYBRIDE - Combinaison de genres")
        print(f"  {len(family_list)+2:2d}. LIBRE - Style personnel")
        print()
        
        family_choice = input(f"Choisir une famille (1-{len(family_list)+2}) [1]: ").strip()
        
        # Gestion des choix spéciaux
        if family_choice == str(len(family_list)+1):
            return self._get_musical_hybrid_context()
        elif family_choice == str(len(family_list)+2):
            return self._get_free_musical_context()
        
        # Sélection de famille standard
        try:
            family_index = int(family_choice) - 1 if family_choice else 0
            if 0 <= family_index < len(family_list):
                selected_family = family_list[family_index]
            else:
                selected_family = family_list[0]
        except ValueError:
            selected_family = family_list[0]
        
        return self._get_musical_family_context(selected_family)

    def _get_musical_family_context(self, family_name):
        """Sélection dans une famille musicale"""
        
        genres_in_family = self.musical_families[family_name]
        family_display = {
            'electronic_ambient': 'ÉLECTRONIQUE AMBIENT',
            'electronic_dance': 'ÉLECTRONIQUE DANSE',
            'electronic_experimental': 'ÉLECTRONIQUE EXPÉRIMENTAL',
            'punk': 'PUNK ET DÉRIVÉS',
            'jazz': 'JAZZ ET DÉRIVÉS',
            'rock': 'ROCK ET DÉRIVÉS',
            'hybrid': 'GENRES HYBRIDES'
        }
        
        print(f"\n🎼 GENRES {family_display.get(family_name, family_name.upper())} DISPONIBLES:")
        
        for i, genre_key in enumerate(genres_in_family, 1):
            genre = self.complete_musical_database[genre_key]
            family_icon = {
                'electronic_ambient': '🌊',
                'electronic_dance': '💃',
                'electronic_experimental': '💻',
                'punk': '🔥',
                'jazz': '🎷',
                'rock': '🎸',
                'hybrid': '🔀'
            }.get(family_name, '🎵')
            
            print(f"  {i:2d}. {family_icon} {genre['name']}")
            print(f"      → {genre['description']}")
            print(f"      → {', '.join(genre['characteristics'])}")
            if 'target_bpm' in genre:
                if isinstance(genre['target_bpm'], list):
                    print(f"      → BPM: {genre['target_bpm'][0]}-{genre['target_bpm'][1]}")
                else:
                    print(f"      → BPM: {genre['target_bpm']}")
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
        
        return self._build_musical_context_from_genre(selected_genre_key)

    def _build_musical_context_from_genre(self, genre_key):
        """Construit le contexte musical basé sur un genre spécifique"""
        
        genre = self.complete_musical_database[genre_key]
        
        context = {
            'genre_family': genre['family'],
            'genre_key': genre_key,
            'genre_name': genre['name'],
            'genre_description': genre['description'],
            'characteristics': genre['characteristics'],
            'intentional_effects': []
        }
        
        # Copie toutes les acceptations/rejets du genre
        for key, value in genre.items():
            if key.startswith('accepts_') or key.startswith('rejects_') or key == 'target_bpm':
                context[key] = value
        
        print(f"\n🎯 GENRE SÉLECTIONNÉ: {genre['name']}")
        print(f"📝 Description: {genre['description']}")
        print(f"🏷️ Famille: {genre['family']}")
        print(f"🔖 Caractéristiques: {', '.join(genre['characteristics'])}")
        
        if 'target_bpm' in genre:
            if isinstance(genre['target_bpm'], list):
                print(f"🎵 BPM typique: {genre['target_bpm'][0]}-{genre['target_bpm'][1]}")
            else:
                print(f"🎵 BPM typique: {genre['target_bpm']}")
        
        # Configuration spécialisée par famille
        print("\n🔧 Configuration spécialisée:")
        
        if genre['family'] == 'punk':
            context = self._configure_punk_specifics(context, genre)
        elif genre['family'] == 'jazz':
            context = self._configure_jazz_specifics(context, genre)
        elif genre['family'] == 'rock':
            context = self._configure_rock_specifics(context, genre)
        elif genre['family'].startswith('electronic'):
            context = self._configure_electronic_specifics(context, genre)
        
        return context

    def _configure_punk_specifics(self, context, genre):
        """Configuration spécifique aux genres punk"""
        
        print("🔥 Configuration PUNK:")
        
        # Questions spécifiques punk
        raw_production = input("Production brute/DIY acceptée ? (o/n) [o]: ").strip().lower()
        context['accepts_raw_production'] = raw_production in ['', 'o', 'oui', 'y', 'yes']
        
        political_content = input("Contenu politique/social ? (o/n) [n]: ").strip().lower()
        context['accepts_political_content'] = political_content in ['o', 'oui', 'y', 'yes']
        
        # Spécificités punk automatiques
        context['accepts_distortion'] = True
        context['accepts_aggressive_vocals'] = True
        context['rejects_overproduction'] = True
        
        return context

    def _configure_jazz_specifics(self, context, genre):
        """Configuration spécifique aux genres jazz"""
        
        print("🎷 Configuration JAZZ:")
        
        # Questions spécifiques jazz
        improvisation = input("Improvisation extensive ? (o/n) [o]: ").strip().lower()
        context['accepts_improvisation'] = improvisation in ['', 'o', 'oui', 'y', 'yes']
        
        complex_harmony = input("Harmonies complexes/dissonantes ? (o/n) [o]: ").strip().lower()
        context['accepts_complex_harmony'] = complex_harmony in ['', 'o', 'oui', 'y', 'yes']
        
        # Spécificités jazz automatiques
        context['accepts_swing_feel'] = True
        context['accepts_solo_sections'] = True
        context['accepts_call_response'] = True
        
        return context

    def _configure_rock_specifics(self, context, genre):
        """Configuration spécifique aux genres rock"""
        
        print("🎸 Configuration ROCK:")
        
        # Questions spécifiques rock
        heavy_guitars = input("Guitares lourdes/distordues ? (o/n) [o]: ").strip().lower()
        context['accepts_heavy_guitars'] = heavy_guitars in ['', 'o', 'oui', 'y', 'yes']
        
        complex_structures = input("Structures complexes ? (o/n) [n]: ").strip().lower()
        context['accepts_complex_structures'] = complex_structures in ['o', 'oui', 'y', 'yes']
        
        # Spécificités rock automatiques
        context['accepts_guitar_solos'] = True
        context['accepts_dynamic_range'] = True
        context['accepts_verse_chorus_structure'] = True
        
        return context

    def _configure_electronic_specifics(self, context, genre):
        """Configuration spécifique aux genres électroniques"""
        
        print("🎛️ Configuration ÉLECTRONIQUE:")
        
        # Questions spécifiques électronique
        sequencing = input("Séquençage/loops ? (o/n) [o]: ").strip().lower()
        context['accepts_sequencing'] = sequencing in ['', 'o', 'oui', 'y', 'yes']
        
        effects_processing = input("Effets/processing intensifs ? (o/n) [o]: ").strip().lower()
        context['accepts_effects_processing'] = effects_processing in ['', 'o', 'oui', 'y', 'yes']
        
        # Spécificités électronique automatiques
        context['accepts_synthesizers'] = True
        context['accepts_electronic_drums'] = True
        context['accepts_sampling'] = True
        
        return context

    def _get_musical_hybrid_context(self):
        """Configuration hybride de genres musicaux"""
        
        print("\n🔀 CONFIGURATION HYBRIDE MUSICALE:")
        print("Combinez jusqu'à 3 genres de familles différentes")
        print()
        
        selected_genres = []
        
        for i in range(3):
            if i == 0:
                prompt = "Genre principal: "
            else:
                if input(f"Ajouter un genre {i+1} ? (o/n) [n]: ").strip().lower() not in ['o', 'oui', 'y', 'yes']:
                    break
                prompt = f"Genre {i+1}: "
            
            print("Familles disponibles: electronic_ambient, electronic_dance, punk, jazz, rock, hybrid")
            genre_input = input(f"{prompt}(famille/genre): ").strip().lower()
            
            # Recherche par famille ou genre
            matches = []
            for key, genre_data in self.complete_musical_database.items():
                if (genre_input in genre_data['name'].lower() or 
                    genre_input in key.lower() or 
                    genre_input in genre_data['family'].lower()):
                    matches.append((key, genre_data['name']))
            
            if matches:
                if len(matches) == 1:
                    selected_genres.append(matches[0][0])
                    print(f"✅ {matches[0][1]} sélectionné")
                else:
                    print("Correspondances trouvées:")
                    for j, (key, name) in enumerate(matches[:5], 1):
                        print(f"  {j}. {name}")
                    choice = input(f"Choisir (1-{min(5, len(matches))}) [1]: ").strip()
                    try:
                        match_index = int(choice) - 1 if choice else 0
                        selected_genres.append(matches[match_index][0])
                        print(f"✅ {matches[match_index][1]} sélectionné")
                    except (ValueError, IndexError):
                        selected_genres.append(matches[0][0])
        
        return self._build_musical_hybrid_context(selected_genres)

    def _build_musical_hybrid_context(self, genre_keys):
        """Construit un contexte hybride musical"""
        
        if not genre_keys:
            genre_keys = ['alternative_rock']  # Fallback
        
        primary_genre = self.complete_musical_database[genre_keys[0]]
        
        context = {
            'genre_family': 'musical_hybrid',
            'primary_genre': genre_keys[0],
            'secondary_genres': genre_keys[1:] if len(genre_keys) > 1 else [],
            'genre_key': 'hybrid_' + '_'.join(genre_keys),
            'characteristics': primary_genre['characteristics'].copy(),
            'intentional_effects': []
        }
        
        # Fusion des caractéristiques
        all_characteristics = set(primary_genre['characteristics'])
        for genre_key in genre_keys[1:]:
            genre = self.complete_musical_database[genre_key]
            all_characteristics.update(genre['characteristics'])
        
        context['characteristics'] = list(all_characteristics)
        
        # Construction du nom
        if len(genre_keys) == 1:
            context['genre_name'] = primary_genre['name']
            context['genre_description'] = primary_genre['description']
        else:
            genre_names = [self.complete_musical_database[k]['name'] for k in genre_keys]
            context['genre_name'] = " / ".join(genre_names)
            context['genre_description'] = f"Fusion: {' + '.join(genre_names)}"
        
        # Fusion des acceptations/rejets
        all_accepts = {}
        for genre_key in genre_keys:
            genre = self.complete_musical_database[genre_key]
            for key, value in genre.items():
                if key.startswith('accepts_') or key.startswith('rejects_'):
                    if key in all_accepts:
                        all_accepts[key] += 1 if value else 0
                    else:
                        all_accepts[key] = 1 if value else 0
        
        # Application par majorité
        for key, count in all_accepts.items():
            context[key] = count > len(genre_keys) / 2
        
        return context

    def _get_free_musical_context(self):
        """Configuration libre tous genres"""
        
        print("\n🛠️ CONFIGURATION MUSICALE LIBRE:")
        
        genre_name = input("Nom du style musical: ").strip()
        description = input("Description: ").strip()
        family = input("Famille (electronic/punk/jazz/rock/hybrid): ").strip() or "hybrid"
        
        context = {
            'genre_family': family,
            'genre_key': 'custom',
            'genre_name': genre_name or 'Style personnel',
            'genre_description': description or 'Style non-catalogué',
            'characteristics': [],
            'intentional_effects': []
        }
        
        # Questions universelles
        print("\n🎛️ CARACTÉRISTIQUES MUSICALES:")
        
        universal_questions = [
            ('accepts_improvisation', "Inclut l'improvisation ?"),
            ('accepts_electronic_elements', "Utilise l'électronique ?"),
            ('accepts_acoustic_instruments', "Utilise l'acoustique ?"),
            ('accepts_distortion', "Accepte la distorsion ?"),
            ('accepts_complex_harmony', "Harmonies complexes ?"),
            ('accepts_unconventional_structures', "Structures non-conventionnelles ?"),
            ('accepts_experimental_techniques', "Techniques expérimentales ?"),
            ('accepts_long_forms', "Formes longues ?"),
            ('accepts_repetitive_patterns', "Patterns répétitifs ?"),
            ('accepts_dynamic_range', "Large dynamique ?")
        ]
        
        for key, question in universal_questions:
            answer = input(f"{question} (o/n) [n]: ").strip().lower()
            context[key] = answer in ['o', 'oui', 'y', 'yes']
        
        return context

    def display_musical_context_summary(self, context):
        """Affiche le résumé du contexte musical"""
        
        print("\n🎯 CONTEXTE MUSICAL CONFIGURÉ")
        print("=" * 50)
        print(f"🎵 Genre: {context.get('genre_name', 'N/A')}")
        print(f"📝 Description: {context.get('genre_description', 'N/A')}")
        print(f"🏷️ Famille: {context.get('genre_family', 'N/A')}")
        
        if context.get('characteristics'):
            print(f"🔖 Caractéristiques: {', '.join(context['characteristics'])}")
        
        if context.get('target_bpm'):
            if isinstance(context['target_bpm'], list):
                print(f"🎵 BPM: {context['target_bpm'][0]}-{context['target_bpm'][1]}")
            else:
                print(f"🎵 BPM: {context['target_bpm']}")
        
        # Acceptations par catégorie
        categories = {
            'Production': ['accepts_raw_production', 'accepts_lo_fi_aesthetics', 'accepts_effects_processing'],
            'Structure': ['accepts_complex_structures', 'accepts_long_forms', 'accepts_unconventional_structures'],
            'Sonore': ['accepts_distortion', 'accepts_noise_elements', 'accepts_electronic_elements'],
            'Performance': ['accepts_improvisation', 'accepts_virtuosic_solos', 'accepts_aggressive_vocals']
        }
        
        for category, keys in categories.items():
            accepts = [key.replace('accepts_', '').replace('_', ' ') for key in keys if context.get(key)]
            if accepts:
                print(f"✅ {category}: {', '.join(accepts)}")

def run_comprehensive_musical_context_interface(reports_folder="./stems_renoise"):
    """Point d'entrée pour l'interface musicale complète"""
    
    interface = ComprehensiveMusicalContextInterface()
    
    print("🚀 INTERFACE CONTEXTUELLE MUSICALE COMPLÈTE")
    print("=" * 60)
    print("Genres disponibles: Électronique + Punk + Jazz + Rock + Hybrides")
    print("Classification basée sur recherche musicale 2024")
    print()
    
    context = interface.get_comprehensive_musical_context()
    interface.display_musical_context_summary(context)
    
    # Sauvegarde
    context_file = Path(reports_folder) / "comprehensive_musical_context.json"
    try:
        with open(context_file, 'w', encoding='utf-8') as f:
            json.dump(context, f, indent=2, ensure_ascii=False)
        print(f"\n💾 Contexte sauvegardé: {context_file}")
    except Exception as e:
        print(f"❌ Erreur sauvegarde: {e}")
    
    return context

if __name__ == "__main__":
    context = run_comprehensive_musical_context_interface()
    print(f"\n✅ Interface musicale complète configurée !")