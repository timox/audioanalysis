#!/usr/bin/env python3
"""
API des Principes de Mixing - Accès transparent aux méthodes d'analyse
Rend tous les principes et méthodes accessibles depuis le dashboard
"""
import json
from pathlib import Path
from datetime import datetime

class MixingPrinciplesAPI:
    """API pour consulter les principes de mixing et méthodes d'analyse"""
    
    def __init__(self):
        self.principles_data = self._load_principles_data()
        
    def _load_principles_data(self):
        """Charge la base de données des principes"""
        return {
            "anchors": {
                "name": "Ancrages (Fondations du Mix)",
                "description": "Points de référence fondamentaux auxquels se raccrocher dans un mix",
                "quote": "Dans tous les mix, il faut des ancrages : des fondations auxquelles on se raccroche. Les points d'ancrage en musique électronique, c'est souvent les basses.",
                "zones": {
                    "sub_anchor": {
                        "range": [20, 80],
                        "name": "Ancrage Sub-Bass",
                        "importance": "critical",
                        "description": "Fondation principale du mix électronique, impact physique",
                        "threshold_strong": -20,
                        "threshold_weak": -35
                    },
                    "bass_anchor": {
                        "range": [80, 250],
                        "name": "Ancrage Bass", 
                        "importance": "critical",
                        "description": "Body et punch des éléments bass",
                        "threshold_strong": -20,
                        "threshold_weak": -35
                    },
                    "mid_anchor": {
                        "range": [200, 600],
                        "name": "Ancrage Mid",
                        "importance": "important", 
                        "description": "Fondamentales lead/pad, warmth",
                        "threshold_strong": -20,
                        "threshold_weak": -35
                    }
                },
                "calculation_method": {
                    "step1": "Analyse STFT par zone fréquentielle",
                    "step2": "Calcul énergie par zone: zone_energy = sum(magnitude[freq_mask, :])",
                    "step3": "Conversion dB: 20 * log10(zone_energy + 1e-12)",
                    "step4": "Évaluation force: mean_level vs seuils",
                    "step5": "Consistance: 1 - (std(energy) / abs(mean))"
                },
                "interpretation": {
                    "strong": "> -20 dB RMS - Ancrage solide",
                    "moderate": "-20 à -35 dB - Ancrage moyen", 
                    "weak": "< -35 dB - Ancrage faible, problématique"
                },
                "genre_specifics": {
                    "electronic": "Sub-bass (20-80Hz) critique, coupures nettes acceptables",
                    "acoustic": "Mid-bass (80-250Hz) plus important, décroissances naturelles"
                }
            },
            
            "hierarchy": {
                "name": "Hiérarchie Spectrale",
                "description": "Organisation des éléments du mix par ordre d'importance",
                "quote": "Hiérarchie des éléments : Ancrage fort → éléments moyens → détails subtils",
                "rule": "La fondation doit être plus forte que les détails d'au moins 6dB",
                "zones": {
                    "foundation": {"range": [20, 250], "level": 1, "role": "Base solide du mix"},
                    "body": {"range": [250, 1000], "level": 2, "role": "Structure principale"},
                    "presence": {"range": [1000, 4000], "level": 3, "role": "Éléments expressifs"},
                    "brilliance": {"range": [4000, 8000], "level": 4, "role": "Détails importants"},
                    "air": {"range": [8000, 20000], "level": 5, "role": "Détails subtils"}
                },
                "calculation_method": {
                    "step1": "Calcul RMS par zone hiérarchique",
                    "step2": "Comparaison fondation vs air",
                    "step3": "foundation_dominance = foundation_db - air_db",
                    "evaluation": "excellent: >6dB, good: >3dB, acceptable: >0dB, inverted: <0dB"
                },
                "thresholds": {
                    "excellent": 6,
                    "good": 3,
                    "acceptable": 0,
                    "problematic": "< 0 (hiérarchie inversée)"
                }
            },
            
            "compression_irregularity": {
                "name": "Compression Irrégulière",
                "description": "Détection des patterns de compression audibles",
                "quote": "Il faut éviter une compression irrégulière. Une compression irrégulière est PLUS audible qu'une compression régulière",
                "key_insight": "L'irrégularité est plus pénalisante que l'intensité de compression",
                "patterns": {
                    "constant": {"audibility": "minimal", "description": "Compression stable, prévisible", "action": "✅ Idéal"},
                    "rhythmic": {"audibility": "low", "description": "Suit le rythme musical", "action": "✅ Acceptable"},
                    "semi_regular": {"audibility": "medium", "description": "Quelques irrégularités", "action": "⚠️ Surveiller"},
                    "irregular": {"audibility": "high", "description": "Chaotique, imprévisible", "action": "🚨 Corriger immédiatement"}
                },
                "calculation_method": {
                    "coefficient_variation": "cv = std(energy_db) / abs(mean(energy_db))",
                    "abrupt_changes": "Détection transitions > 2*std(diff(energy))",
                    "periodicity": "Autocorrélation pour détecter patterns rythmiques",
                    "classification": "Combinaison cv + abrupt_ratio + periodicity"
                },
                "penalties": {
                    "irregular": -25,
                    "heavy_compression": -15,
                    "pumping": -10,
                    "note": "L'irrégularité est plus pénalisée que l'intensité"
                }
            },
            
            "tonal_compression": {
                "name": "Compression Tonale vs Dynamique",
                "description": "Différenciation entre compression dynamique et modification tonale",
                "quote": "La compression peut changer une fréquence tonale et donc ça peut servir à contrôler une valeur tonale",
                "types": {
                    "dynamic": "Réduit les pics sans changer la couleur",
                    "tonal": "Modifie le caractère spectral du signal",
                    "creative": "Utilise coloration comme effet artistique"
                },
                "bands_analyzed": {
                    "low_warmth": [100, 300],
                    "mid_body": [300, 800], 
                    "presence": [800, 3000],
                    "brilliance": [3000, 8000],
                    "air": [8000, 20000]
                },
                "calculation_method": {
                    "variation_ratio": "std(band_energy) / mean(band_energy)",
                    "thresholds": "significant: >0.3, moderate: 0.15-0.3, minimal: <0.15"
                },
                "interpretation": {
                    "significant": "Coloration audible - Vérifier si intentionnelle",
                    "moderate": "Coloration subtile - Généralement acceptable", 
                    "minimal": "Compression transparente"
                }
            },
            
            "routing_quality": {
                "name": "Qualité du Routing et Grouping",
                "description": "Détection des problèmes de routage et organisation",
                "quote": "Le routing : les pistes individuelles sont souvent groupées, on fait des traitements en parallèle. Faire du routing dès le début est plus simple que de le faire sur le master",
                "problems_detected": {
                    "harsh_transients": {
                        "description": "Transients non nettoyés",
                        "calculation": "count(envelope_diff > 5*std(envelope_diff))",
                        "threshold": "> 0.1% du signal",
                        "solution": "Gating ou EQ pour lisser"
                    },
                    "effect_tails": {
                        "description": "Effets qui traînent (intentionnels vs oublis)",
                        "types": {
                            "abrupt_cut": "Coupure nette - Souvent intentionnelle",
                            "natural_decay": "Décroissance naturelle - Musicale",
                            "reverb_tail": "Traînée réverb - Peut être oubli si incohérente",
                            "delay_feedback": "Feedback - Créatif ou chaotique",
                            "noise_tail": "Bruit résiduel - Toujours problématique"
                        },
                        "intelligence": "Analyse cohérence spectrale + contenu harmonique + régularité"
                    },
                    "phase_issues": {
                        "description": "Problèmes corrélation stéréo",
                        "calculation": "correlation < 0.5",
                        "impact": "Image stéréo problématique"
                    }
                }
            },
            
            "workflow": {
                "name": "Workflow Professionnel",
                "description": "Ordre de traitement recommandé pour un mix efficace",
                "sequence": [
                    {"step": 1, "name": "Ancrages d'abord", "description": "Établir les fondations"},
                    {"step": 2, "name": "Hiérarchie", "description": "Équilibrer les niveaux relatifs"},
                    {"step": 3, "name": "Compression", "description": "Contrôle dynamique ET tonal"},
                    {"step": 4, "name": "Routing", "description": "Nettoyer et organiser"},
                    {"step": 5, "name": "Détails", "description": "Effets créatifs et finitions"}
                ],
                "scoring": {
                    "weights": "Ancrages: 50%, Hiérarchie: 30%, Routing: 20%",
                    "rationale": "Les fondations sont plus importantes que les détails"
                },
                "quality_levels": {
                    "professional": "≥90 - Niveau pro",
                    "good": "75-89 - Bon travail",
                    "amateur_plus": "60-74 - Amateur avancé", 
                    "needs_work": "<60 - Révision majeure nécessaire"
                }
            },
            
            "psychoacoustics": {
                "name": "Psychoacoustique Appliquée",
                "description": "Prise en compte de la perception auditive humaine",
                "masking_zones": {
                    "boomy": [200, 400],
                    "boxy": [400, 800],
                    "harsh": [2000, 4000],
                    "fatiguing": [6000, 8000]
                },
                "fletcher_munson": "Compensation courbes isophoniques pour évaluation réaliste",
                "calculation_method": {
                    "a_weighting": "Application pondération A pour perception",
                    "critical_bands": "Analyse par bandes critiques Bark",
                    "masking_detection": "Détection conflits fréquentiels"
                }
            },
            
            "loudness_wars": {
                "name": "Loudness Wars et Dynamique",
                "description": "Gestion moderne du loudness et de la dynamique",
                "concepts": {
                    "lufs_vs_peak": "LUFS plus représentatif que Peak pour dynamique perçue",
                    "clipper_vs_limiter": "Soft clip léger (0.3-0.5dB) + limiter = plus transparent",
                    "streaming_targets": "Spotify: -14 LUFS, Apple: -16 LUFS, YouTube: -13 LUFS"
                },
                "calculation_method": {
                    "lufs_integrated": "Loudness moyenne sur durée complète",
                    "lufs_momentary": "Loudness sur fenêtres 400ms",
                    "dynamic_range": "lufs_momentary_max - lufs_momentary_min",
                    "true_peak": "Peak intersample pour éviter clipping DA"
                },
                "thresholds": {
                    "over_compressed": "DR < 6 LUFS",
                    "excessive_loudness": "LUFS > -6",
                    "clipping_risk": "True Peak > -0.1 dBFS"
                }
            }
        }
    
    def get_all_principles(self):
        """Retourne tous les principes disponibles"""
        return {
            "principles": list(self.principles_data.keys()),
            "total_count": len(self.principles_data),
            "last_updated": datetime.now().isoformat(),
            "documentation_version": "1.0"
        }
    
    def get_principle_detail(self, principle_name):
        """Retourne le détail d'un principe spécifique"""
        if principle_name not in self.principles_data:
            return {"error": f"Principe '{principle_name}' non trouvé"}
        
        principle = self.principles_data[principle_name].copy()
        principle["principle_id"] = principle_name
        principle["documentation_url"] = f"/docs/principles/{principle_name}"
        
        return principle
    
    def get_calculation_methods(self):
        """Retourne toutes les méthodes de calcul"""
        methods = {}
        
        for principle_name, principle_data in self.principles_data.items():
            if "calculation_method" in principle_data:
                methods[principle_name] = {
                    "name": principle_data["name"],
                    "method": principle_data["calculation_method"]
                }
        
        return {
            "calculation_methods": methods,
            "transparency_note": "Toutes les méthodes sont documentées et auditables"
        }
    
    def get_thresholds_and_limits(self):
        """Retourne tous les seuils utilisés"""
        thresholds = {}
        
        for principle_name, principle_data in self.principles_data.items():
            principle_thresholds = {}
            
            # Extraire tous les seuils
            if "thresholds" in principle_data:
                principle_thresholds.update(principle_data["thresholds"])
            
            if "zones" in principle_data:
                for zone_name, zone_data in principle_data["zones"].items():
                    if isinstance(zone_data, dict):
                        for key, value in zone_data.items():
                            if "threshold" in key.lower():
                                principle_thresholds[f"{zone_name}_{key}"] = value
            
            if principle_thresholds:
                thresholds[principle_name] = principle_thresholds
        
        return {
            "thresholds": thresholds,
            "note": "Seuils basés sur recherche + expérience pratique",
            "adjustable": "Seuils peuvent être adaptés selon genre/contexte"
        }
    
    def get_confidence_metrics(self):
        """Retourne les métriques de confiance utilisées"""
        return {
            "confidence_factors": {
                "signal_length": "Signal > 30 secondes pour analyse fiable",
                "signal_quality": "Niveau suffisant (peak > 0.1) pour mesures précises",
                "frequency_coverage": "Spectre complet pour analyse fréquentielle",
                "stereo_information": "Information stéréo pour analyse spatiale"
            },
            "limitations": {
                "stft_resolution": "Compromis temps/fréquence en analyse spectrale",
                "compression_detection": "Détection statistique, pas mesure directe",
                "genre_classification": "Heuristiques, peut se tromper",
                "subjective_evaluation": "Algorithmes approximent perception humaine"
            },
            "validation": {
                "inter_analysis_coherence": "Vérification cohérence entre analyses",
                "plausibility_checks": "Détection valeurs aberrantes",
                "confidence_scoring": "Score 0-1 selon facteurs de fiabilité"
            }
        }
    
    def search_principles(self, query):
        """Recherche dans les principes par mot-clé"""
        results = []
        query_lower = query.lower()
        
        for principle_name, principle_data in self.principles_data.items():
            relevance_score = 0
            
            # Recherche dans le nom
            if query_lower in principle_data["name"].lower():
                relevance_score += 10
            
            # Recherche dans la description
            if query_lower in principle_data["description"].lower():
                relevance_score += 5
            
            # Recherche dans les quotes
            if "quote" in principle_data and query_lower in principle_data["quote"].lower():
                relevance_score += 8
            
            # Recherche dans le contenu
            content_str = json.dumps(principle_data).lower()
            if query_lower in content_str:
                relevance_score += 2
            
            if relevance_score > 0:
                results.append({
                    "principle_id": principle_name,
                    "name": principle_data["name"],
                    "description": principle_data["description"],
                    "relevance_score": relevance_score
                })
        
        # Tri par pertinence
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        return {
            "query": query,
            "results": results,
            "total_found": len(results)
        }
    
    def get_dashboard_integration(self):
        """Retourne les infos d'intégration dashboard"""
        return {
            "api_endpoints": {
                "list_principles": "GET /api/principles",
                "get_principle": "GET /api/principles/{principle_id}",
                "calculation_methods": "GET /api/principles/methods",
                "thresholds": "GET /api/principles/thresholds",
                "search": "GET /api/principles/search?q={query}",
                "confidence": "GET /api/principles/confidence"
            },
            "ui_components": {
                "tooltip_integration": "Hover sur graphiques → Explication principe",
                "learning_mode": "Mode apprentissage avec explications temps réel",
                "methodology_panel": "Panel détaillant calculs en cours",
                "confidence_indicators": "Scores de confiance visibles"
            },
            "educational_features": {
                "principle_library": "Bibliothèque consultable des principes",
                "calculation_demos": "Démos interactives des calculs",
                "threshold_visualization": "Visualisation seuils sur graphiques",
                "decision_history": "Historique des décisions d'analyse"
            }
        }


def main():
    """Test de l'API des principes"""
    api = MixingPrinciplesAPI()
    
    print("🎛️ API des Principes de Mixing")
    print("=" * 50)
    
    # Liste des principes
    principles = api.get_all_principles()
    print(f"\n📚 Principes disponibles ({principles['total_count']}):")
    for principle in principles['principles']:
        detail = api.get_principle_detail(principle)
        print(f"  • {detail['name']}")
    
    # Exemple de détail
    print(f"\n🎯 Détail du principe 'anchors':")
    anchors = api.get_principle_detail('anchors')
    print(f"Description: {anchors['description']}")
    print(f"Citation: \"{anchors['quote']}\"")
    
    # Méthodes de calcul
    print(f"\n🧮 Méthodes de calcul disponibles:")
    methods = api.get_calculation_methods()
    for method_name in methods['calculation_methods']:
        print(f"  • {method_name}")
    
    # Recherche
    print(f"\n🔍 Recherche 'compression':")
    search_results = api.search_principles('compression')
    for result in search_results['results'][:3]:
        print(f"  • {result['name']} (score: {result['relevance_score']})")
    
    print(f"\n✅ API des principes fonctionnelle et prête pour dashboard!")


if __name__ == "__main__":
    main()