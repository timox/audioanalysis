#!/usr/bin/env python3
"""
Interface Contextuelle Complète Visible - Tous les choix affichés
Classification exhaustive avec tous les genres visibles immédiatement
"""

import json
from pathlib import Path

class CompleteVisibleContextualInterface:
    """Interface avec TOUS les genres visibles d'un coup"""
    
    def __init__(self):
        # Classification COMPLÈTE avec TOUS les genres visibles
        self.complete_genre_database = {
            
            # ===== AMBIENT ET ATMOSPHÉRIQUE =====
            'ambient_classic': {
                'name': 'Ambient (Brian Eno)',
                'description': 'Musique d\'environnement, non-intrusive',
                'family': 'ambient',
                'characteristics': ['nappes', 'évolution lente', 'pas de rythme', 'atmosphérique']
            },
            'dark_ambient': {
                'name': 'Dark Ambient',
                'description': 'Ambient sombre, drones inquiétants',
                'family': 'ambient',
                'characteristics': ['drones', 'atmosphères sombres', 'textures industrielles']
            },
            'isolationist_ambient': {
                'name': 'Isolationist Ambient',
                'description': 'Ambient désolé et mélancolique (Kevin Martin)',
                'family': 'ambient',
                'characteristics': ['isolation', 'mélancolie', 'espaces vides']
            },
            'warm_drone': {
                'name': 'Warm Drone',
                'description': 'Drones chauds et enveloppants',
                'family': 'ambient',
                'characteristics': ['bourdon chaleureux', 'enveloppant', 'méditatif']
            },
            'field_recording': {
                'name': 'Field Recording / Phonographie',
                'description': 'Enregistrements d\'environnements réels',
                'family': 'ambient',
                'characteristics': ['sons concrets', 'espaces acoustiques', 'non-musical']
            },
            'soundscape': {
                'name': 'Soundscape',
                'description': 'Paysages sonores immersifs',
                'family': 'ambient',
                'characteristics': ['immersion', 'environnement sonore', 'spatial']
            },
            
            # ===== DRONE ET MINIMALISME =====
            'drone': {
                'name': 'Drone',
                'description': 'Sons soutenus, évolution minimale',
                'family': 'drone',
                'characteristics': ['bourdon continu', 'harmoniques', 'micro-variations']
            },
            'lowercase': {
                'name': 'Lowercase',
                'description': 'Volumes extrêmement faibles, micro-sons',
                'family': 'reductionist',
                'characteristics': ['silence apparent', 'écoute concentrée', 'micro-détails']
            },
            'microsound': {
                'name': 'Microsound',
                'description': 'Manipulation de particules sonores infimes',
                'family': 'reductionist',
                'characteristics': ['granulaire', 'clics', 'micro-rythmique']
            },
            'onkyo': {
                'name': 'Onkyô',
                'description': 'École japonaise, réduction extrême',
                'family': 'reductionist',
                'characteristics': ['silence', 'sons isolés', 'concentration']
            },
            'reductionism': {
                'name': 'Reductionism',
                'description': 'Réduction extrême des éléments musicaux',
                'family': 'reductionist',
                'characteristics': ['minimalisme absolu', 'économie de moyens']
            },
            
            # ===== ÉLECTROACOUSTIQUE ET ACOUSMATIQUE =====
            'musique_concrete': {
                'name': 'Musique Concrète',
                'description': 'Pierre Schaeffer, manipulation de sons concrets',
                'family': 'electroacoustic',
                'characteristics': ['collage sonore', 'montage', 'transformation']
            },
            'electroacoustic': {
                'name': 'Électroacoustique',
                'description': 'Fusion instruments acoustiques et électronique',
                'family': 'electroacoustic',
                'characteristics': ['hybride', 'spatialization', 'live electronics']
            },
            'acousmatic': {
                'name': 'Acousmatique',
                'description': 'Musique pour haut-parleurs, sans source visible',
                'family': 'electroacoustic',
                'characteristics': ['diffusion multicanal', 'écoute réduite', 'morphologie']
            },
            'electroacoustic_improvisation': {
                'name': 'Électroacoustique Improvisée',
                'description': 'Improvisation avec électronique en temps réel',
                'family': 'electroacoustic',
                'characteristics': ['improvisation', 'temps réel', 'interaction']
            },
            
            # ===== GLITCH ET DIGITAL =====
            'glitch': {
                'name': 'Glitch',
                'description': 'Erreurs numériques comme matériau musical',
                'family': 'digital',
                'characteristics': ['clics', 'bugs', 'compression artifacts']
            },
            'idm': {
                'name': 'IDM (Intelligent Dance Music)',
                'description': 'Électronique complexe, non-dansante',
                'family': 'digital',
                'characteristics': ['rythmiques complexes', 'programmation avancée']
            },
            'black_midi': {
                'name': 'Black MIDI',
                'description': 'MIDI extrêmement dense, millions de notes',
                'family': 'digital',
                'characteristics': ['densité extrême', 'chaos contrôlé', 'virtuosité machine']
            },
            'deconstructed_club': {
                'name': 'Deconstructed Club',
                'description': 'Déconstruction des codes de la club music',
                'family': 'digital',
                'characteristics': ['rythmes brisés', 'samples tordus', 'anti-danse']
            },
            'postdigital': {
                'name': 'Postdigital',
                'description': 'Post-numérique, questionnement du digital',
                'family': 'digital',
                'characteristics': ['critique du numérique', 'hybridation', 'matérialité']
            },
            
            # ===== NOISE ET INDUSTRIEL =====
            'harsh_noise': {
                'name': 'Harsh Noise',
                'description': 'Mur de bruit, saturation extrême',
                'family': 'noise',
                'characteristics': ['saturation', 'feedback', 'volume extrême']
            },
            'harsh_noise_wall': {
                'name': 'Harsh Noise Wall (HNW)',
                'description': 'Mur de bruit statique et invariant',
                'family': 'noise',
                'characteristics': ['statisme', 'mur sonore', 'absence d\'évolution']
            },
            'power_electronics': {
                'name': 'Power Electronics',
                'description': 'Noise industriel, souvent avec voix',
                'family': 'noise',
                'characteristics': ['agression', 'electronics primitives', 'provocant']
            },
            'death_industrial': {
                'name': 'Death Industrial',
                'description': 'Industrial sombre et apocalyptique',
                'family': 'noise',
                'characteristics': ['apocalyptique', 'death ambient', 'industriel']
            },
            'power_noise': {
                'name': 'Power Noise',
                'description': 'Noise rythmé et dansant',
                'family': 'noise',
                'characteristics': ['rythmique distordue', 'dancefloor noise']
            },
            'japanoise': {
                'name': 'Japanoise',
                'description': 'École japonaise du noise (Merzbow, etc.)',
                'family': 'noise',
                'characteristics': ['maximalisme', 'improvisation', 'hardware']
            },
            'danger_music': {
                'name': 'Danger Music',
                'description': 'Musique potentiellement dangereuse pour l\'interprète/audience',
                'family': 'noise',
                'characteristics': ['danger physique', 'limites extrêmes', 'conceptuel']
            },
            
            # ===== ÉLECTRONIQUE DANSE =====
            'house': {
                'name': 'House',
                'description': 'Musique de danse électronique née à Chicago',
                'family': 'electronic_dance',
                'characteristics': ['4/4', 'kick régulier', 'samples vocaux', 'groovy']
            },
            'techno': {
                'name': 'Techno',
                'description': 'Musique électronique répétitive de Detroit',
                'family': 'electronic_dance',
                'characteristics': ['répétitif', 'industriel', 'futuriste', 'mechanistic']
            },
            'trance': {
                'name': 'Trance',
                'description': 'Musique hypnotique avec montées progressives',
                'family': 'electronic_dance',
                'characteristics': ['buildup', 'breakdown', 'hypnotique', 'mélodique']
            },
            'drum_and_bass': {
                'name': 'Drum and Bass',
                'description': 'Rythmes rapides et basses lourdes',
                'family': 'electronic_dance',
                'characteristics': ['breaks rapides', 'sub-bass', 'jungle heritage']
            },
            'breakbeat': {
                'name': 'Breakbeat',
                'description': 'Rythmes brisés et syncopés',
                'family': 'electronic_dance',
                'characteristics': ['breaks', 'syncopation', 'groovy']
            },
            'jungle': {
                'name': 'Jungle',
                'description': 'Précurseur du drum and bass, influences ragga',
                'family': 'electronic_dance',
                'characteristics': ['breaks ragga', 'bass lourde', 'samples jamaïcains']
            },
            'hardcore': {
                'name': 'Hardcore',
                'description': 'Électronique extrêmement rapide et agressive',
                'family': 'electronic_dance',
                'characteristics': ['BPM élevé', 'agressif', 'distordu']
            },
            'hardstyle': {
                'name': 'Hardstyle',
                'description': 'Style dur avec kick distinctif',
                'family': 'electronic_dance',
                'characteristics': ['kick reverse bass', 'mélodies épiques', 'euphorique']
            },
            'acid_house': {
                'name': 'Acid House',
                'description': 'House avec TB-303 et sons acides',
                'family': 'electronic_dance',
                'characteristics': ['TB-303', 'sons acides', 'psychédélique']
            },
            'garage': {
                'name': 'UK Garage',
                'description': 'Garage britannique avec rythmes shufflés',
                'family': 'electronic_dance',
                'characteristics': ['shuffle rhythm', 'vocal chopé', 'R&B influence']
            },
            'nu_disco': {
                'name': 'Nu-Disco',
                'description': 'Disco moderne avec production électronique',
                'family': 'electronic_dance',
                'characteristics': ['disco revival', 'production moderne', 'groovy']
            },
            'electro': {
                'name': 'Electro',
                'description': 'Électro-funk avec vocodeurs et boîtes à rythmes',
                'family': 'electronic_dance',
                'characteristics': ['funk électronique', 'vocoder', 'boîte à rythmes']
            },
            
            # ===== ÉLECTRONIQUE CHILL/DOWNTEMPO =====
            'downtempo': {
                'name': 'Downtempo',
                'description': 'Électronique lente et relaxante',
                'family': 'electronic_chill',
                'characteristics': ['tempo lent', 'relaxant', 'chillout']
            },
            'trip_hop': {
                'name': 'Trip Hop',
                'description': 'Hip-hop downtempo avec influences électroniques',
                'family': 'electronic_chill',
                'characteristics': ['hip-hop lent', 'cinématique', 'atmospheric']
            },
            'dub_electronic': {
                'name': 'Dub Électronique',
                'description': 'Dub avec production électronique moderne',
                'family': 'electronic_chill',
                'characteristics': ['delay', 'reverb', 'bass dub', 'spatial']
            },
            'illbient': {
                'name': 'Illbient',
                'description': 'Ambient sombre et urbain',
                'family': 'electronic_chill',
                'characteristics': ['ambient urbain', 'hip-hop abstrait', 'sombre']
            },
            'chillstep': {
                'name': 'Chillstep',
                'description': 'Dubstep mélodique et relaxant',
                'family': 'electronic_chill',
                'characteristics': ['dubstep mélodique', 'relaxant', 'emotional']
            },
            
            # ===== FUSION ET HYBRIDES =====
            'nu_jazz': {
                'name': 'Nu Jazz',
                'description': 'Jazz moderne avec électronique',
                'family': 'fusion',
                'characteristics': ['jazz moderne', 'électronique', 'fusion']
            },
            'progressive_rock_electronic': {
                'name': 'Rock Progressif Électronique',
                'description': 'Rock progressif avec synthétiseurs',
                'family': 'fusion',
                'characteristics': ['rock progressif', 'synthétiseurs', 'compositions longues']
            },
            'new_wave': {
                'name': 'New Wave',
                'description': 'Rock avec synthétiseurs et esthétique moderne',
                'family': 'fusion',
                'characteristics': ['synthpop', 'esthétique 80s', 'mélodique']
            },
            'cold_wave': {
                'name': 'Cold Wave',
                'description': 'New wave minimaliste et froid',
                'family': 'fusion',
                'characteristics': ['minimaliste', 'froid', 'post-punk']
            },
            'post_rock_electronic': {
                'name': 'Post-Rock Électronique',
                'description': 'Post-rock avec éléments électroniques',
                'family': 'fusion',
                'characteristics': ['post-rock', 'cinématique', 'build-ups']
            },
            'krautrock': {
                'name': 'Krautrock',
                'description': 'Rock expérimental allemand avec électronique',
                'family': 'fusion',
                'characteristics': ['répétitif', 'hypnotique', 'allemand', 'motorik']
            },
            'industrial': {
                'name': 'Industrial',
                'description': 'Musique industrielle et mécanique',
                'family': 'fusion',
                'characteristics': ['bruits industriels', 'mécanique', 'harsh']
            },
            
            # ===== AVANT-GARDE ET EXPÉRIMENTAL =====
            'avant_garde_metal': {
                'name': 'Avant-garde Metal',
                'description': 'Metal expérimental et avant-gardiste',
                'family': 'avant_garde',
                'characteristics': ['metal non-conventionnel', 'expérimentation']
            },
            'experimental_rock': {
                'name': 'Experimental Rock',
                'description': 'Rock expérimental et avant-gardiste',
                'family': 'avant_garde',
                'characteristics': ['rock déconstruit', 'innovation instrumentale']
            },
            'no_wave': {
                'name': 'No Wave',
                'description': 'Anti-rock, New York late 70s',
                'family': 'avant_garde',
                'characteristics': ['anti-rock', 'atonalité', 'NYC underground']
            },
            'rock_in_opposition': {
                'name': 'Rock in Opposition (RIO)',
                'description': 'Rock progressif politiquement engagé',
                'family': 'avant_garde',
                'characteristics': ['politique', 'complexité', 'anti-commercial']
            },
            'downtown_music': {
                'name': 'Downtown Music',
                'description': 'Scène expérimentale de Manhattan',
                'family': 'avant_garde',
                'characteristics': ['NYC experimental', 'cross-genre', 'underground']
            },
            'electronica': {
                'name': 'Electronica',
                'description': 'Électronique éclectique et expérimentale',
                'family': 'avant_garde',
                'characteristics': ['éclectique', 'expérimental', 'fusion']
            },
            'turntablism': {
                'name': 'Turntablism',
                'description': 'Art du DJ avec techniques de scratch',
                'family': 'avant_garde',
                'characteristics': ['scratch', 'manipulation vinyle', 'virtuosité DJ']
            },
            'witch_house': {
                'name': 'Witch House',
                'description': 'Électronique sombre et occulte',
                'family': 'avant_garde',
                'characteristics': ['occultisme', 'tempo lent', 'visuel gothique']
            },
            
            # ===== PLUNDERPHONICS ET SAMPLING =====
            'plunderphonics': {
                'name': 'Plunderphonics',
                'description': 'Manipulation radicale d\'enregistrements existants',
                'family': 'plunderphonic',
                'characteristics': ['sampling radical', 'détournement', 'collage']
            },
            'sampledelia': {
                'name': 'Sampledelia',
                'description': 'Psychédélisme par le sampling',
                'family': 'plunderphonic',
                'characteristics': ['psychédélique', 'sampling créatif', 'altération']
            },
            
            # ===== GENRES SPÉCIALISÉS =====
            'protein_music': {
                'name': 'Protein Music',
                'description': 'Musique générée à partir de séquences protéiques',
                'family': 'generative',
                'characteristics': ['bio-informatique', 'génératif', 'scientifique']
            },
            'outsider_music': {
                'name': 'Outsider Music',
                'description': 'Musique créée en dehors des normes établies',
                'family': 'outsider',
                'characteristics': ['non-conventionnel', 'autodidacte', 'personnel']
            },
            'neofolk': {
                'name': 'Neofolk',
                'description': 'Folk expérimental et apocalyptique',
                'family': 'experimental_acoustic',
                'characteristics': ['folk déconstruit', 'apocalyptique', 'rituel']
            }
        }

    def get_complete_visible_context_interactive(self):
        """Interface avec TOUS les genres visibles immédiatement"""
        
        print("🎵 INTERFACE CONTEXTUELLE COMPLÈTE")
        print("=" * 60)
        print("TOUS LES GENRES DISPONIBLES (70+ genres)")
        print("=" * 60)
        
        # Affichage de TOUS les genres numérotés
        all_genres = list(self.complete_genre_database.items())
        
        print("📋 GENRES DISPONIBLES:")
        print()
        
        for i, (genre_key, genre_data) in enumerate(all_genres, 1):
            family_emoji = {
                'ambient': '🌊',
                'drone': '〰️',
                'reductionist': '🔸',
                'electroacoustic': '🎛️',
                'digital': '💻',
                'noise': '⚡',
                'electronic_dance': '💃',
                'electronic_chill': '😌',
                'fusion': '🔀',
                'avant_garde': '🎭',
                'plunderphonic': '🎬',
                'generative': '🧬',
                'outsider': '🏚️',
                'experimental_acoustic': '🪕'
            }.get(genre_data['family'], '🎵')
            
            print(f"  {i:2d}. {family_emoji} {genre_data['name']}")
            print(f"      {genre_data['description']}")
            print(f"      Caractéristiques: {', '.join(genre_data['characteristics'])}")
            print()
        
        print(f"  {len(all_genres)+1:2d}. 🔀 HYBRIDE - Combinaison de plusieurs genres")
        print(f"  {len(all_genres)+2:2d}. 🛠️ LIBRE - Style personnel non-listé")
        print()
        
        # Sélection
        choice = input(f"Choisir un genre (1-{len(all_genres)+2}) [1]: ").strip()
        
        # Gestion des choix spéciaux
        if choice == str(len(all_genres)+1):
            return self._get_hybrid_context(all_genres)
        elif choice == str(len(all_genres)+2):
            return self._get_free_form_context()
        
        # Sélection standard
        try:
            genre_index = int(choice) - 1 if choice else 0
            if 0 <= genre_index < len(all_genres):
                selected_genre_key = all_genres[genre_index][0]
            else:
                selected_genre_key = all_genres[0][0]
        except ValueError:
            selected_genre_key = all_genres[0][0]
        
        return self._build_context_from_genre(selected_genre_key)

    def _get_hybrid_context(self, all_genres):
        """Configuration hybride avec tous les genres visibles"""
        
        print("\n🔀 CONFIGURATION HYBRIDE:")
        print("Sélectionnez jusqu'à 3 genres par leur numéro")
        print()
        
        selected_genres = []
        
        for i in range(3):
            if i == 0:
                prompt = "Genre principal (numéro): "
            else:
                if input(f"Ajouter un genre {i+1} ? (o/n) [n]: ").strip().lower() not in ['o', 'oui', 'y', 'yes']:
                    break
                prompt = f"Genre {i+1} (numéro): "
            
            genre_num = input(prompt).strip()
            
            try:
                genre_index = int(genre_num) - 1
                if 0 <= genre_index < len(all_genres):
                    genre_key = all_genres[genre_index][0]
                    selected_genres.append(genre_key)
                    print(f"✅ {all_genres[genre_index][1]['name']} sélectionné")
                else:
                    print("❌ Numéro invalide")
                    if i == 0:  # Genre principal obligatoire
                        selected_genres.append(all_genres[0][0])
                        print(f"✅ {all_genres[0][1]['name']} sélectionné par défaut")
            except ValueError:
                print("❌ Veuillez entrer un numéro")
                if i == 0:  # Genre principal obligatoire
                    selected_genres.append(all_genres[0][0])
                    print(f"✅ {all_genres[0][1]['name']} sélectionné par défaut")
        
        if not selected_genres:
            selected_genres = [all_genres[0][0]]  # Fallback
        
        return self._build_hybrid_context(selected_genres)

    def _get_free_form_context(self):
        """Configuration libre complète"""
        
        print("\n🛠️ CONFIGURATION LIBRE:")
        print("Créez votre propre style musical")
        print()
        
        genre_name = input("Nom du genre/style: ").strip()
        description = input("Description courte: ").strip()
        
        print("\nCaractéristiques principales (3-5 mots-clés séparés par virgules):")
        characteristics_input = input("Caractéristiques: ").strip()
        characteristics = [c.strip() for c in characteristics_input.split(',')] if characteristics_input else []
        
        context = {
            'genre_family': 'free_form',
            'genre_key': 'custom',
            'genre_name': genre_name or 'Style personnel',
            'genre_description': description or 'Style non-catalogué',
            'characteristics': characteristics,
            'intentional_effects': []
        }
        
        print("\n🎛️ SPÉCIFICATIONS TECHNIQUES:")
        
        # Questions techniques complètes
        technical_questions = [
            ('accepts_silence', "Accepte le silence comme matériau musical ?"),
            ('accepts_noise', "Accepte le bruit et les sons non-musicaux ?"),
            ('accepts_extreme_processing', "Utilise des traitements extrêmes ?"),
            ('accepts_long_forms', "Inclut des compositions longues (>10min) ?"),
            ('accepts_improvisation', "Inclut l'improvisation ?"),
            ('accepts_rhythmic_patterns', "Utilise des patterns rythmiques ?"),
            ('accepts_melodic_elements', "Inclut des éléments mélodiques ?"),
            ('accepts_electronic_elements', "Utilise l'électronique/synthétiseurs ?"),
            ('accepts_acoustic_instruments', "Utilise des instruments acoustiques ?"),
            ('accepts_vocal_elements', "Inclut des éléments vocaux ?"),
            ('accepts_sampling', "Utilise le sampling/échantillonnage ?"),
            ('accepts_unconventional_techniques', "Utilise des techniques non-conventionnelles ?")
        ]
        
        for key, question in technical_questions:
            answer = input(f"{question} (o/n) [n]: ").strip().lower()
            context[key] = answer in ['o', 'oui', 'y', 'yes']
        
        return context

    def _build_context_from_genre(self, genre_key):
        """Construit le contexte basé sur un genre spécifique"""
        
        genre = self.complete_genre_database[genre_key]
        
        context = {
            'genre_family': genre['family'],
            'genre_key': genre_key,
            'genre_name': genre['name'],
            'genre_description': genre['description'],
            'characteristics': genre['characteristics'],
            'intentional_effects': []
        }
        
        print(f"\n🎯 GENRE SÉLECTIONNÉ: {genre['name']}")
        print(f"📝 Description: {genre['description']}")
        print(f"🏷️ Famille: {genre['family']}")
        print(f"🔖 Caractéristiques: {', '.join(genre['characteristics'])}")
        
        # Configuration automatique des acceptations basée sur le genre
        auto_config = self._get_auto_config_for_genre(genre['family'], genre_key)
        context.update(auto_config)
        
        print("\n🔧 Configuration optionnelle:")
        
        # Effets intentionnels
        effects = input("Effets/traitements spécifiques (séparés par virgules) []: ").strip()
        if effects:
            context['intentional_effects'] = [e.strip() for e in effects.split(',')]
        
        # Tempo si applicable
        if genre['family'] in ['electronic_dance', 'fusion']:
            tempo = input("Tempo approximatif (BPM) [auto]: ").strip()
            if tempo:
                try:
                    context['target_bpm'] = int(tempo)
                except ValueError:
                    pass
        
        # Commentaires libres
        comments = input("Précisions stylistiques []: ").strip()
        if comments:
            context['style_comments'] = comments
        
        return context

    def _get_auto_config_for_genre(self, family, genre_key):
        """Configuration automatique basée sur la famille de genre"""
        
        # Configurations par famille
        family_configs = {
            'ambient': {
                'accepts_silence': True,
                'accepts_long_forms': True,
                'accepts_atmospheric_sounds': True,
                'rejects_sudden_changes': True,
                'rejects_aggressive_dynamics': True
            },
            'noise': {
                'accepts_noise': True,
                'accepts_extreme_processing': True,
                'accepts_distortion': True,
                'accepts_loud_dynamics': True,
                'rejects_traditional_harmony': True
            },
            'electronic_dance': {
                'accepts_rhythmic_patterns': True,
                'accepts_electronic_elements': True,
                'accepts_repetition': True,
                'rejects_irregular_rhythms': True
            },
            'electroacoustic': {
                'accepts_acoustic_instruments': True,
                'accepts_electronic_elements': True,
                'accepts_experimental_techniques': True,
                'accepts_spatial_effects': True
            },
            'reductionist': {
                'accepts_silence': True,
                'accepts_minimal_elements': True,
                'accepts_extreme_reduction': True,
                'rejects_complexity': True,
                'rejects_loud_dynamics': True
            }
        }
        
        base_config = family_configs.get(family, {})
        
        # Configurations spécifiques par genre
        genre_specific = {
            'glitch': {'accepts_digital_errors': True, 'accepts_stuttering': True},
            'idm': {'accepts_complex_programming': True, 'accepts_irregular_rhythms': True},
            'trip_hop': {'accepts_hip_hop_elements': True, 'accepts_cinematic_elements': True},
            'dub_electronic': {'accepts_dub_effects': True, 'accepts_reggae_elements': True}
        }
        
        if genre_key in genre_specific:
            base_config.update(genre_specific[genre_key])
        
        return base_config

    def _build_hybrid_context(self, genre_keys):
        """Construit un contexte hybride à partir de plusieurs genres"""
        
        primary_genre = self.complete_genre_database[genre_keys[0]]
        
        context = {
            'genre_family': 'hybrid',
            'primary_genre': genre_keys[0],
            'secondary_genres': genre_keys[1:] if len(genre_keys) > 1 else [],
            'genre_key': 'hybrid_' + '_'.join(genre_keys),
            'characteristics': primary_genre['characteristics'].copy(),
            'intentional_effects': []
        }
        
        # Construction du nom hybride
        if len(genre_keys) == 1:
            context['genre_name'] = primary_genre['name']
            context['genre_description'] = primary_genre['description']
        else:
            genre_names = [self.complete_genre_database[k]['name'] for k in genre_keys]
            context['genre_name'] = " + ".join(genre_names)
            context['genre_description'] = f"Fusion: {' / '.join(genre_names)}"
        
        # Fusion des caractéristiques
        for genre_key in genre_keys[1:]:
            genre = self.complete_genre_database[genre_key]
            for char in genre['characteristics']:
                if char not in context['characteristics']:
                    context['characteristics'].append(char)
        
        # Fusion des configurations automatiques
        all_configs = {}
        for genre_key in genre_keys:
            genre = self.complete_genre_database[genre_key]
            config = self._get_auto_config_for_genre(genre['family'], genre_key)
            for key, value in config.items():
                all_configs[key] = all_configs.get(key, 0) + (1 if value else 0)
        
        # Application par majorité
        for key, count in all_configs.items():
            context[key] = count > len(genre_keys) / 2
        
        return context

    def display_complete_summary(self, context):
        """Affichage complet du contexte configuré"""
        
        print("\n🎯 CONTEXTE MUSICAL CONFIGURÉ")
        print("=" * 50)
        print(f"🎵 Genre: {context.get('genre_name', 'N/A')}")
        print(f"📝 Description: {context.get('genre_description', 'N/A')}")
        print(f"🏷️ Famille: {context.get('genre_family', 'N/A')}")
        
        if context.get('characteristics'):
            print(f"🔖 Caractéristiques: {', '.join(context['characteristics'])}")
        
        if context.get('secondary_genres'):
            secondary_names = [self.complete_genre_database[k]['name'] for k in context['secondary_genres']]
            print(f"🔀 Genres secondaires: {', '.join(secondary_names)}")
        
        if context.get('target_bpm'):
            print(f"🎵 Tempo: {context['target_bpm']} BPM")
        
        # Acceptations et rejets
        accepts = []
        rejects = []
        
        for key, value in context.items():
            if key.startswith('accepts_') and value:
                accepts.append(key.replace('accepts_', '').replace('_', ' '))
            elif key.startswith('rejects_') and value:
                rejects.append(key.replace('rejects_', '').replace('_', ' '))
        
        if accepts:
            print(f"✅ Accepte: {', '.join(accepts)}")
        if rejects:
            print(f"❌ Rejette: {', '.join(rejects)}")
        
        if context.get('intentional_effects'):
            print(f"🎛️ Effets: {', '.join(context['intentional_effects'])}")
        
        if context.get('style_comments'):
            print(f"💬 Notes: {context['style_comments']}")

def run_complete_visible_context_interface(reports_folder="./stems_renoise"):
    """Point d'entrée pour l'interface complète visible"""
    
    interface = CompleteVisibleContextualInterface()
    
    print("🚀 INTERFACE CONTEXTUELLE COMPLÈTE VISIBLE")
    print("=" * 60)
    print("TOUS les genres disponibles affichés immédiatement")
    print("70+ genres expérimentaux et électroniques documentés")
    print()
    
    context = interface.get_complete_visible_context_interactive()
    interface.display_complete_summary(context)
    
    # Sauvegarde
    context_file = Path(reports_folder) / "complete_visible_context.json"
    try:
        with open(context_file, 'w', encoding='utf-8') as f:
            json.dump(context, f, indent=2, ensure_ascii=False)
        print(f"\n💾 Contexte sauvegardé: {context_file}")
    except Exception as e:
        print(f"❌ Erreur sauvegarde: {e}")
    
    return context

if __name__ == "__main__":
    context = run_complete_visible_context_interface()
    print(f"\n✅ Interface complète configurée avec {len(CompleteVisibleContextualInterface().complete_genre_database)} genres disponibles !")