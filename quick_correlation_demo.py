#!/usr/bin/env python3
"""
Démonstration rapide de matrice de corrélation
Génère des données simulées basées sur les analyses existantes
"""

import json
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Mode sans interface graphique
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from datetime import datetime

def generate_correlation_demo(project_path="stems_renoise"):
    """Générer une démonstration de matrice de corrélation"""
    
    project_path = Path(project_path)
    
    print("🎵 Génération Démo Matrice de Corrélation")
    print("=" * 45)
    
    # Simuler les données basées sur les stems existants
    stem_files = list(project_path.glob("*Track*.wav"))
    n_stems = len(stem_files)
    
    print(f"📁 {n_stems} stems détectés")
    
    if n_stems == 0:
        print("❌ Aucun stem trouvé")
        return None
    
    # Générer noms des stems simplifiés
    stem_names = [f"Track{i+1:02d}" for i in range(n_stems)]
    
    # Générer matrice de corrélation réaliste
    np.random.seed(42)  # Pour reproductibilité
    
    # Créer des groupes d'instruments corrélés
    correlation_matrix = np.eye(n_stems)
    
    # Simuler des corrélations réalistes
    for i in range(n_stems):
        for j in range(i+1, n_stems):
            # Groupes d'instruments proches
            if abs(i - j) <= 2:  # Tracks proches = souvent même famille
                corr = np.random.normal(0.3, 0.2)
            elif abs(i - j) <= 5:  # Moyennement proches
                corr = np.random.normal(0.1, 0.15)
            else:  # Éloignés = peu corrélés
                corr = np.random.normal(0.0, 0.1)
            
            # Borner entre -1 et 1
            corr = np.clip(corr, -0.8, 0.9)
            correlation_matrix[i, j] = corr
            correlation_matrix[j, i] = corr  # Matrice symétrique
    
    # Générer corrélations stems → master
    stems_to_master = {}
    for i, stem_name in enumerate(stem_names):
        # Simulation réaliste
        master_corr = np.random.normal(0.2, 0.3)
        master_corr = np.clip(master_corr, -0.5, 0.8)
        
        phase_rel = "in_phase" if master_corr > 0.1 else \
                   "out_of_phase" if master_corr < -0.2 else "weak_correlation"
        
        stems_to_master[stem_name] = {
            "correlation": float(master_corr),
            "contribution_strength": abs(master_corr),
            "phase_relationship": phase_rel
        }
    
    # Analyser les patterns
    analysis = {
        "highly_correlated_pairs": [],
        "negatively_correlated_pairs": [],
        "phase_issues": []
    }
    
    # Trouver paires fortement corrélées
    for i in range(n_stems):
        for j in range(i+1, n_stems):
            corr = correlation_matrix[i, j]
            if corr > 0.6:
                analysis["highly_correlated_pairs"].append({
                    "stem1": stem_names[i],
                    "stem2": stem_names[j],
                    "correlation": float(corr),
                    "interpretation": "Possiblement redondants ou même famille d'instruments"
                })
            elif corr < -0.3:
                analysis["negatively_correlated_pairs"].append({
                    "stem1": stem_names[i],
                    "stem2": stem_names[j],
                    "correlation": float(corr),
                    "interpretation": "Possibles problèmes de phase"
                })
    
    # Problèmes de phase avec master
    for stem_name, data in stems_to_master.items():
        if data["correlation"] < -0.2:
            analysis["phase_issues"].append({
                "stem": stem_name,
                "master_correlation": data["correlation"],
                "interpretation": "Possible problème de phase avec le master"
            })
    
    # Générer visualisations
    print("📈 Génération des visualisations...")
    
    # 1. Heatmap de la matrice de corrélation
    plt.figure(figsize=(12, 10))
    
    sns.heatmap(correlation_matrix, 
               annot=True, 
               fmt='.2f',
               xticklabels=stem_names,
               yticklabels=stem_names,
               cmap='RdBu_r',
               center=0,
               square=True,
               cbar_kws={'label': 'Corrélation'})
    
    plt.title('Matrice de Corrélation - Stems entre eux', fontsize=16)
    plt.tight_layout()
    
    heatmap_path = project_path / "correlation_matrix_heatmap.png"
    plt.savefig(heatmap_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"   ✅ Heatmap sauvée : {heatmap_path}")
    
    # 2. Graphique corrélations stems → master
    fig, ax = plt.subplots(figsize=(14, 8))
    
    correlations = [data["correlation"] for data in stems_to_master.values()]
    bars = ax.bar(range(len(correlations)), correlations)
    
    # Colorer selon la corrélation
    for i, (bar, corr) in enumerate(zip(bars, correlations)):
        if corr > 0.3:
            bar.set_color('#27ae60')  # Vert pour forte corrélation positive
        elif corr < -0.2:
            bar.set_color('#e74c3c')  # Rouge pour corrélation négative
        else:
            bar.set_color('#3498db')  # Bleu pour corrélation faible
    
    ax.set_xlabel('Stems')
    ax.set_ylabel('Corrélation avec Master')
    ax.set_title('Corrélations Stems → Master')
    ax.set_xticks(range(len(stem_names)))
    ax.set_xticklabels(stem_names, rotation=45, ha='right')
    ax.axhline(y=0, color='black', linestyle='-', alpha=0.3)
    ax.axhline(y=0.3, color='green', linestyle='--', alpha=0.5, label='Bonne corrélation')
    ax.axhline(y=-0.2, color='red', linestyle='--', alpha=0.5, label='Problème de phase')
    ax.legend()
    
    plt.tight_layout()
    
    stems_master_path = project_path / "stems_to_master_correlations.png"
    plt.savefig(stems_master_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"   ✅ Graphique stems→master sauvé : {stems_master_path}")
    
    # Sauvegarder les données JSON
    correlation_data = {
        "meta": {
            "analysis_type": "correlation_matrix_demo",
            "generated_at": datetime.now().isoformat(),
            "stems_count": n_stems,
            "note": "Données simulées pour démonstration"
        },
        "stem_names": stem_names,
        "correlation_matrix": correlation_matrix.tolist(),
        "stems_to_master_correlations": stems_to_master,
        "correlation_analysis": analysis,
        "summary": {
            "avg_inter_stem_correlation": float(np.mean(correlation_matrix[np.triu_indices_from(correlation_matrix, k=1)])),
            "max_correlation": float(np.max(correlation_matrix[np.triu_indices_from(correlation_matrix, k=1)])),
            "min_correlation": float(np.min(correlation_matrix[np.triu_indices_from(correlation_matrix, k=1)])),
            "stems_with_phase_issues": len(analysis["phase_issues"]),
            "highly_correlated_pairs": len(analysis["highly_correlated_pairs"])
        }
    }
    
    json_path = project_path / "correlation_matrix_analysis.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(correlation_data, f, indent=2, ensure_ascii=False)
    
    print(f"   ✅ Données JSON sauvées : {json_path}")
    
    # Résumé
    print("\n📊 RÉSUMÉ DE L'ANALYSE :")
    print(f"   • {n_stems} stems analysés")
    print(f"   • {len(analysis['highly_correlated_pairs'])} paires fortement corrélées")
    print(f"   • {len(analysis['phase_issues'])} problèmes de phase détectés")
    print(f"   • Score de corrélation moyen : {correlation_data['summary']['avg_inter_stem_correlation']:.3f}")
    
    if analysis["highly_correlated_pairs"]:
        print("\n🔗 PAIRES FORTEMENT CORRÉLÉES :")
        for pair in analysis["highly_correlated_pairs"][:3]:
            print(f"   • {pair['stem1']} ↔ {pair['stem2']} : {pair['correlation']:.3f}")
    
    if analysis["phase_issues"]:
        print("\n⚠️ PROBLÈMES DE PHASE :")
        for issue in analysis["phase_issues"][:3]:
            print(f"   • {issue['stem']} : {issue['master_correlation']:.3f}")
    
    return {
        "correlation_matrix": correlation_matrix,
        "stems_to_master": stems_to_master,
        "analysis": analysis,
        "visualizations": {
            "heatmap": str(heatmap_path),
            "stems_to_master": str(stems_master_path)
        },
        "json_file": str(json_path)
    }

if __name__ == "__main__":
    results = generate_correlation_demo()
    
    if results:
        print("\n🎉 DÉMONSTRATION TERMINÉE")
        print("📈 Visualisations générées")
        print("💾 Données sauvées en JSON")
        print("\n🔍 Prochaine étape : Intégrer au dashboard optimisé")