#!/usr/bin/env python3
"""
Interface de Saisie Contextuelle - Avec valeurs par défaut intelligentes
Permet de spécifier le contexte musical pour améliorer l'analyse
"""

import json
from pathlib import Path

class ContextualInterface:
    """Interface simple pour recueillir le contexte musical avec defaults intelligents"""
    
    def __init__(self):
        self.context_presets = {
            'experimental': {
                'genre': 'experimental',
                'sub_genre': 'ambient_experimental',
                'mix_philosophy': 'experimental_raw',
                'dynamics': 'high_dynamic_range',
                'stereo_field': 'wide_textural',
                'frequency_balance': 'contextual',
                'accepts_unusual': True,
                'accepts_noise': True,
                'accepts_silence': True,
                'accepts_extreme_automation': True
            },
            'ambient': {
                'genre': 'ambient',
                'sub_genre': 'drone_ambient',
                'mix_philosophy': 'atmospheric',
                'dynamics': 'gentle_compression',
                'stereo_field': 'immersive_wide',
                'frequency_balance': 'warm_low_mid',
                'accepts_unusual': True,
                'accepts_noise': False,
                'accepts_silence': True,
                'accepts_extreme_automation': False
            },
            'electronic': {
                'genre': 'electronic',
                'sub_genre': 'electronic_general',
                'mix_philosophy': 'clean_digital',
                'dynamics': 'controlled_compression',
                'stereo_field': 'balanced',
                'frequency_balance': 'bright_balanced',
                'accepts_unusual': False,
                'accepts_noise': False,
                'accepts_silence': False,
                'accepts_extreme_automation': False
            },
            'minimal': {
                'genre': 'minimal',
                'sub_genre': 'minimal_composition',
                'mix_philosophy': 'selective_precise',
                'dynamics': 'natural_dynamic',
                'stereo_field': 'focused',
                'frequency_balance': 'neutral_clear',
                'accepts_unusual': True,
                'accepts_noise': False,
                'accepts_silence': True,
                'accepts_extreme_automation': False
            }
        }
        
        self.intelligent_defaults = {
            'genre': 'experimental',  # Par défaut le plus permissif
            'sub_genre': 'ambient_experimental',
            'mix_philosophy': 'experimental_raw',
            'dynamics': 'high_dynamic_range',
            'stereo_field': 'wide_textural',
            'frequency_balance': 'contextual',
            'source_material': 'hybrid_digital_analog',
            'recording_environment': 'studio_controlled',
            'target_system': 'headphones_monitoring',
            'artistic_intent': 'experimental_exploration'
        }

    def get_context_interactive(self):
        """Interface interactive simple avec suggestions intelligentes"""
        
        print("🎵 CONFIGURATION CONTEXTUELLE")
        print("=" * 40)
        print("(Appuyez sur Entrée pour accepter les valeurs par défaut)")
        print("💡 TIP: Pour commencer rapidement, tapez juste 1 puis Entrée plusieurs fois")
        print()
        
        context = {}
        
        # 1. Genre principal avec presets
        print("📋 PRESETS DISPONIBLES:")
        for i, (preset_name, preset_data) in enumerate(self.context_presets.items(), 1):
            print(f"  {i}. {preset_name} - {preset_data['sub_genre']}")
        
        print(f"  5. custom - Configuration manuelle")
        print()
        
        preset_choice = input(f"Choisir un preset (1-5) [1=experimental]: ").strip()
        
        if preset_choice == "2":
            context = self.context_presets['ambient'].copy()
            print("✅ Preset AMBIENT sélectionné")
        elif preset_choice == "3":
            context = self.context_presets['electronic'].copy()
            print("✅ Preset ELECTRONIC sélectionné")
        elif preset_choice == "4":
            context = self.context_presets['minimal'].copy()
            print("✅ Preset MINIMAL sélectionné")
        elif preset_choice == "5":
            context = self._get_custom_context()
        else:  # Default ou 1
            context = self.context_presets['experimental'].copy()
            print("✅ Preset EXPERIMENTAL sélectionné (par défaut)")
        
        # 2. Ajustements rapides avec exemples
        print("\n🎛️ AJUSTEMENTS RAPIDES:")
        
        # Mix philosophy override avec exemples
        print("Exemples philosophie: experimental_raw, clean_digital, atmospheric, organic_warm")
        mix_input = input(f"Philosophie de mix [{context['mix_philosophy']}]: ").strip()
        if mix_input:
            context['mix_philosophy'] = mix_input
        
        # Dynamics override avec exemples
        print("Exemples dynamique: high_dynamic_range, gentle_compression, controlled_compression")
        dynamics_input = input(f"Approche dynamique [{context['dynamics']}]: ").strip()
        if dynamics_input:
            context['dynamics'] = dynamics_input
        
        # Intentional effects avec exemples
        print("Exemples effets: reverb, delay, distortion, granular, stutter, drone")
        effects_input = input("Effets intentionnels (séparés par virgules) []: ").strip()
        if effects_input:
            context['intentional_effects'] = [e.strip() for e in effects_input.split(',')]
        else:
            context['intentional_effects'] = []
        
        return context

    def _get_custom_context(self):
        """Configuration manuelle complète"""
        
        context = self.intelligent_defaults.copy()
        
        print("\n🔧 CONFIGURATION MANUELLE:")
        
        # Genre avec exemples
        print("Exemples genre: experimental, ambient, electronic, minimal, rock, classical")
        genre = input(f"Genre principal [{context['genre']}]: ").strip()
        if genre:
            context['genre'] = genre
        
        # Sub-genre avec exemples
        print("Exemples sous-genre: ambient_experimental, drone_ambient, minimal_techno, glitch")
        sub_genre = input(f"Sous-genre [{context['sub_genre']}]: ").strip()
        if sub_genre:
            context['sub_genre'] = sub_genre
        
        # Mix philosophy avec exemples
        print("Exemples philosophie: experimental_raw, clean_digital, atmospheric, organic_warm")
        mix_phil = input(f"Philosophie de mix [{context['mix_philosophy']}]: ").strip()
        if mix_phil:
            context['mix_philosophy'] = mix_phil
        
        return context

    def get_context_from_file(self, context_file="context.json"):
        """Charge le contexte depuis un fichier JSON"""
        
        context_path = Path(context_file)
        
        if context_path.exists():
            try:
                with open(context_path, 'r', encoding='utf-8') as f:
                    context = json.load(f)
                print(f"✅ Contexte chargé depuis {context_file}")
                return context
            except Exception as e:
                print(f"❌ Erreur lecture {context_file}: {e}")
                return None
        else:
            print(f"📁 Fichier {context_file} non trouvé")
            return None

    def save_context_to_file(self, context, context_file="context.json"):
        """Sauvegarde le contexte dans un fichier JSON"""
        
        try:
            with open(context_file, 'w', encoding='utf-8') as f:
                json.dump(context, f, indent=2, ensure_ascii=False)
            print(f"💾 Contexte sauvegardé dans {context_file}")
            return True
        except Exception as e:
            print(f"❌ Erreur sauvegarde: {e}")
            return False

    def get_context_auto_or_interactive(self, reports_folder="./stems_renoise"):
        """Méthode principale - Auto depuis fichier ou interactive"""
        
        context_file = Path(reports_folder) / "context.json"
        
        # 1. Tentative de chargement automatique
        context = self.get_context_from_file(context_file)
        
        if context:
            print("🔄 Utiliser le contexte existant ? (o/n) [o]: ", end="")
            use_existing = input().strip().lower()
            
            if use_existing != 'n':
                return context
        
        # 2. Saisie interactive
        print("\n📝 Configuration du contexte...")
        context = self.get_context_interactive()
        
        # 3. Sauvegarde pour la prochaine fois
        print("\n💾 Sauvegarder ce contexte ? (o/n) [o]: ", end="")
        save_choice = input().strip().lower()
        
        if save_choice != 'n':
            self.save_context_to_file(context, context_file)
        
        return context

    def display_context_summary(self, context):
        """Affiche un résumé du contexte configuré"""
        
        print("\n🎯 CONTEXTE CONFIGURÉ:")
        print("-" * 25)
        print(f"Genre: {context.get('genre', 'N/A')}")
        print(f"Sous-genre: {context.get('sub_genre', 'N/A')}")
        print(f"Mix: {context.get('mix_philosophy', 'N/A')}")
        print(f"Dynamique: {context.get('dynamics', 'N/A')}")
        print(f"Stéréo: {context.get('stereo_field', 'N/A')}")
        
        if context.get('intentional_effects'):
            print(f"Effets intentionnels: {', '.join(context['intentional_effects'])}")
        
        print(f"Accepte inusuel: {context.get('accepts_unusual', False)}")
        print(f"Accepte bruit: {context.get('accepts_noise', False)}")
        print(f"Accepte silence: {context.get('accepts_silence', False)}")

def run_context_interface(reports_folder="./stems_renoise"):
    """Point d'entrée principal pour l'interface contextuelle"""
    
    interface = ContextualInterface()
    
    print("🚀 INTERFACE CONTEXTUELLE AUDIO")
    print("=" * 35)
    
    # Récupération du contexte
    context = interface.get_context_auto_or_interactive(reports_folder)
    
    # Affichage du résumé
    interface.display_context_summary(context)
    
    return context

if __name__ == "__main__":
    context = run_context_interface()
    print(f"\n✅ Contexte prêt pour l'analyse !")