#!/usr/bin/env python3
"""
Diagnostic Audio Simple - Version locale
"""

import json
from pathlib import Path

def analyze_stems_renoise():
    """Analyser le projet stems_renoise et afficher le diagnostic"""
    
    project_path = Path("stems_renoise")
    
    print("🎵 DIAGNOSTIC AUDIO - stems_renoise")
    print("=" * 50)
    
    # Lire la comparaison master/référence
    comparison_file = project_path / "master_to_reference_comparison.json"
    
    if not comparison_file.exists():
        print("❌ Fichier de comparaison non trouvé")
        return
    
    try:
        with open(comparison_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ Erreur lecture fichier: {e}")
        return
    
    problems = []
    
    # Analyser les bandes de fréquences
    if "traditional_band_comparison" in data:
        bands = data["traditional_band_comparison"]["band_comparison"]
        
        # Vérifier les aigus
        if "treble" in bands:
            treble = bands["treble"]
            energy_ratio = float(treble.get("energy_ratio", 1))
            
            if energy_ratio > 1.2:
                problems.append({
                    "type": "🔊 Aigus trop présents",
                    "severity": "MOYEN",
                    "frequency": "4000-20000Hz",
                    "value": f"Ratio: {energy_ratio:.2f}x",
                    "explanation": "Tes aigus sont trop forts. Ça fatigue l'oreille et rend l'écoute désagréable.",
                    "solutions": [
                        "🎛️ Réduire 8-12kHz de 2-4dB",
                        "🎶 Utiliser un de-esser sur les voix",
                        "🔊 Baisser les cymbales et hi-hats"
                    ]
                })
        
        # Vérifier les corrélations (problèmes de phase)
        phase_problems = []
        for band_name, band_data in bands.items():
            correlation = float(band_data.get("temporal_correlation", 1))
            if correlation < 0.3:
                band_info = band_data.get("band_info", {})
                freq_name = band_info.get("name", band_name)
                phase_problems.append(f"{freq_name} ({correlation:.3f})")
        
        if phase_problems:
            problems.append({
                "type": "⚡ Problèmes de phase",
                "severity": "CRITIQUE",
                "frequency": ", ".join(phase_problems),
                "value": "Corrélations très faibles",
                "explanation": "Problème de phase entre tes pistes. Ça annule certaines fréquences et affaiblit le son.",
                "solutions": [
                    "🔄 Inverser la phase sur une des pistes",
                    "⏱️ Ajuster le timing/delay entre pistes", 
                    "👂 Écouter en mono pour détecter les annulations",
                    "🎤 Vérifier le placement des micros"
                ]
            })
        
        # Vérifier la similarité avec la référence
        similarity_issues = []
        for band_name, band_data in bands.items():
            similarity = float(band_data.get("overall_similarity", 1))
            if similarity < 0.7:
                band_info = band_data.get("band_info", {})
                freq_name = band_info.get("name", band_name)
                similarity_issues.append(f"{freq_name} ({similarity:.1%})")
        
        if similarity_issues:
            problems.append({
                "type": "📊 Éloignement de la référence",
                "severity": "MOYEN", 
                "frequency": ", ".join(similarity_issues),
                "value": "Similarité faible",
                "explanation": "Ton mix s'éloigne trop de ta référence. L'équilibre spectral est différent.",
                "solutions": [
                    "📊 Utiliser un analyseur spectral pour comparer",
                    "🎛️ Ajuster l'EQ pour se rapprocher de la référence",
                    "👂 A/B test constant avec la référence",
                    "🔊 Vérifier tes conditions d'écoute"
                ]
            })
    
    # Affichage des résultats
    if not problems:
        print("🎉 EXCELLENT ! Aucun problème majeur détecté.")
        print("Ton mix semble bien équilibré.")
        return
    
    # Score de qualité
    severity_weights = {"CRITIQUE": 3, "MOYEN": 2, "FAIBLE": 1}
    severity_score = sum(severity_weights.get(p["severity"], 1) for p in problems)
    max_score = len(problems) * 3
    quality_score = max(0, 100 - (severity_score / max_score) * 100)
    
    print(f"📊 SCORE DE QUALITÉ: {quality_score:.0f}/100")
    if quality_score > 70:
        print("✅ Bon niveau - Quelques ajustements mineurs")
    elif quality_score > 40:
        print("⚠️ Correct - Améliorations recommandées") 
    else:
        print("🚨 À retravailler - Problèmes importants")
    
    print(f"🔍 {len(problems)} problème(s) détecté(s)")
    print()
    
    # Corrections prioritaires
    critical_problems = [p for p in problems if p["severity"] == "CRITIQUE"]
    if critical_problems:
        print("🚨 CORRECTIONS PRIORITAIRES:")
        for i, problem in enumerate(critical_problems, 1):
            print(f"   {i}. {problem['type']}")
        print()
    
    # Détail des problèmes
    print("🔧 DÉTAIL DES PROBLÈMES ET SOLUTIONS:")
    print("-" * 50)
    
    for i, problem in enumerate(problems, 1):
        print(f"\n{i}. {problem['type']} ({problem['severity']})")
        print(f"   📊 Fréquences: {problem['frequency']}")
        print(f"   📈 Valeur: {problem['value']}")
        print(f"   💡 Explication: {problem['explanation']}")
        print(f"   🔧 Solutions:")
        for solution in problem['solutions']:
            print(f"      • {solution}")

if __name__ == "__main__":
    analyze_stems_renoise()