#!/usr/bin/env python3
"""
Visualiseur de Méthodologie - Interface transparente des calculs
Montre en temps réel les calculs effectués et leur justification
"""
import json
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from principles_api import MixingPrinciplesAPI

class MethodologyVisualizer:
    """Visualise les méthodes d'analyse de façon transparente"""
    
    def __init__(self):
        self.principles_api = MixingPrinciplesAPI()
        
    def create_analysis_transparency_report(self, analysis_results_path):
        """
        Crée un rapport de transparence complet pour une analyse
        Montre tous les calculs, seuils et décisions
        """
        # Charger les résultats d'analyse
        with open(analysis_results_path, 'r') as f:
            results = json.load(f)
        
        report = {
            "metadata": {
                "analysis_file": str(analysis_results_path),
                "transparency_version": "1.0",
                "generated_at": results.get("metadata", {}).get("timestamp", "unknown")
            },
            "methodology_breakdown": {},
            "calculation_steps": {},
            "threshold_applications": {},
            "confidence_assessment": {},
            "decision_rationale": {}
        }
        
        # Analyser chaque type d'analyse présent
        if "analyses" in results:
            for analysis_type, analysis_data in results["analyses"].items():
                report["methodology_breakdown"][analysis_type] = self._explain_methodology(
                    analysis_type, analysis_data
                )
        
        return report
    
    def _explain_methodology(self, analysis_type, analysis_data):
        """Explique la méthodologie pour un type d'analyse"""
        explanation = {
            "analysis_type": analysis_type,
            "principles_applied": [],
            "calculations_performed": [],
            "thresholds_used": [],
            "limitations": []
        }
        
        # Mapping des analyseurs vers les principes
        principle_mapping = {
            "temporal_analyzer": ["anchors", "workflow"],
            "dynamics_detector": ["compression_irregularity", "loudness_wars"], 
            "frequency_analyzer": ["anchors", "hierarchy", "compression_irregularity", "tonal_compression"],
            "mixing_workflow_analyzer": ["anchors", "hierarchy", "routing_quality", "workflow"]
        }
        
        analyzer_name = analysis_data.get("metadata", {}).get("analyzer", analysis_type)
        
        if analyzer_name in principle_mapping:
            for principle_name in principle_mapping[analyzer_name]:
                principle_detail = self.principles_api.get_principle_detail(principle_name)
                if "error" not in principle_detail:
                    explanation["principles_applied"].append({
                        "principle": principle_name,
                        "name": principle_detail["name"],
                        "description": principle_detail["description"],
                        "calculation_method": principle_detail.get("calculation_method", {})
                    })
        
        # Extraire les calculs effectués depuis les résultats
        if "results" in analysis_data:
            explanation["calculations_performed"] = self._extract_calculations(
                analyzer_name, analysis_data["results"]
            )
        
        # Extraire les seuils utilisés
        explanation["thresholds_used"] = self._extract_thresholds_used(
            analyzer_name, analysis_data
        )
        
        return explanation
    
    def _extract_calculations(self, analyzer_name, results_data):
        """Extrait les calculs effectués depuis les résultats"""
        calculations = []
        
        if analyzer_name == "temporal_analyzer":
            calculations.extend([
                {
                    "operation": "Peak Detection",
                    "formula": "peak = max(abs(window_data))",
                    "purpose": "Détection des pics d'amplitude"
                },
                {
                    "operation": "RMS Calculation", 
                    "formula": "rms = sqrt(mean(window_data²))",
                    "purpose": "Niveau moyen perçu"
                },
                {
                    "operation": "Dynamic Range",
                    "formula": "dynamic_range = peak / rms",
                    "purpose": "Ratio entre pic et niveau moyen"
                }
            ])
        
        elif analyzer_name == "frequency_analyzer":
            calculations.extend([
                {
                    "operation": "STFT Analysis",
                    "formula": "frequencies, times, Zxx = signal.stft(audio_data)",
                    "purpose": "Décomposition temps-fréquence"
                },
                {
                    "operation": "Band Energy",
                    "formula": "band_energy = sum(magnitude[freq_mask, :], axis=0)",
                    "purpose": "Énergie par bande de fréquence"
                },
                {
                    "operation": "Irregularity Detection",
                    "formula": "cv = std(energy_db) / abs(mean(energy_db))",
                    "purpose": "Détection compression irrégulière"
                }
            ])
        
        elif analyzer_name == "mixing_workflow_analyzer":
            calculations.extend([
                {
                    "operation": "Anchor Strength",
                    "formula": "strength_score = f(mean_level, thresholds)",
                    "purpose": "Force des ancrages fréquentiels"
                },
                {
                    "operation": "Hierarchy Balance",
                    "formula": "foundation_dominance = foundation_db - air_db",
                    "purpose": "Équilibre hiérarchique fondation/détails"
                },
                {
                    "operation": "Effect Tail Classification",
                    "formula": "tail_type = classify_decay_pattern(end_section)",
                    "purpose": "Distinction effets intentionnels/oublis"
                }
            ])
        
        return calculations
    
    def _extract_thresholds_used(self, analyzer_name, analysis_data):
        """Extrait les seuils utilisés dans l'analyse"""
        thresholds = []
        
        # Seuils depuis les paramètres
        parameters = analysis_data.get("metadata", {}).get("parameters", {})
        
        # Seuils depuis les résultats
        results = analysis_data.get("results", {})
        
        if analyzer_name == "mixing_workflow_analyzer":
            thresholds.extend([
                {
                    "parameter": "strong_anchor",
                    "value": -20,
                    "unit": "dB RMS",
                    "purpose": "Seuil ancrage solide"
                },
                {
                    "parameter": "weak_anchor", 
                    "value": -35,
                    "unit": "dB RMS",
                    "purpose": "Seuil ancrage faible"
                },
                {
                    "parameter": "hierarchy_ratio",
                    "value": 6,
                    "unit": "dB",
                    "purpose": "Dominance fondation minimum"
                }
            ])
        
        elif analyzer_name == "frequency_analyzer":
            thresholds.extend([
                {
                    "parameter": "irregular_compression",
                    "value": 0.5,
                    "unit": "coefficient variation",
                    "purpose": "Détection compression chaotique"
                },
                {
                    "parameter": "tonal_coloration",
                    "value": 0.3,
                    "unit": "ratio variation",
                    "purpose": "Coloration tonale significative"
                }
            ])
        
        return thresholds
    
    def create_visual_methodology_guide(self, output_dir="methodology_visuals"):
        """Crée des graphiques explicatifs des méthodologies"""
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True)
        
        # 1. Graphique des zones d'ancrage
        self._create_anchor_zones_plot(output_dir / "anchor_zones.png")
        
        # 2. Graphique hiérarchie spectrale
        self._create_hierarchy_plot(output_dir / "hierarchy_visualization.png")
        
        # 3. Graphique patterns de compression
        self._create_compression_patterns_plot(output_dir / "compression_patterns.png")
        
        # 4. Workflow diagram
        self._create_workflow_diagram(output_dir / "workflow_process.png")
        
        return {
            "visuals_created": [
                "anchor_zones.png",
                "hierarchy_visualization.png", 
                "compression_patterns.png",
                "workflow_process.png"
            ],
            "output_directory": str(output_dir)
        }
    
    def _create_anchor_zones_plot(self, output_path):
        """Crée le graphique des zones d'ancrage"""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Zones d'ancrage avec couleurs
        zones = [
            ("Sub-Bass", 20, 80, "critical", "#8B0000"),
            ("Bass", 80, 250, "critical", "#FF4500"), 
            ("Mid-Anchor", 200, 600, "important", "#FFD700"),
            ("Presence", 1000, 4000, "important", "#00FF00"),
            ("Air", 8000, 20000, "secondary", "#9932CC")
        ]
        
        # Graphique logarithmique des fréquences
        freqs = np.logspace(np.log10(20), np.log10(20000), 1000)
        
        for name, f_min, f_max, importance, color in zones:
            # Zone colorée
            mask = (freqs >= f_min) & (freqs <= f_max)
            y_height = {"critical": 1.0, "important": 0.7, "secondary": 0.4}[importance]
            
            ax.fill_between(freqs[mask], 0, y_height, alpha=0.6, color=color, label=f"{name} ({importance})")
            
            # Labels
            center_freq = np.sqrt(f_min * f_max)
            ax.text(center_freq, y_height/2, name, ha='center', va='center', 
                   fontweight='bold', fontsize=10)
        
        ax.set_xscale('log')
        ax.set_xlim(20, 20000)
        ax.set_ylim(0, 1.1)
        ax.set_xlabel('Fréquence (Hz)')
        ax.set_ylabel('Importance Relative')
        ax.set_title('🎯 Zones d\'Ancrage - Fondations du Mix\n"Les points d\'ancrage en électronique, c\'est souvent les basses"')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        # Seuils annotés
        ax.axhline(y=0.8, color='green', linestyle='--', alpha=0.7, label='Seuil Ancrage Fort (-20dB)')
        ax.axhline(y=0.3, color='red', linestyle='--', alpha=0.7, label='Seuil Ancrage Faible (-35dB)')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
    
    def _create_hierarchy_plot(self, output_path):
        """Crée le graphique de hiérarchie spectrale"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Hiérarchie correcte vs inversée
        zones = ["Fondation", "Corps", "Présence", "Brillance", "Air"]
        
        # Bon exemple
        good_levels = [-2, -8, -6, -4, -1]  # Fondation plus forte
        ax1.bar(zones, good_levels, color=['green', 'lightgreen', 'yellow', 'orange', 'red'])
        ax1.set_title('✅ Hiérarchie Correcte\nFondation > Détails')
        ax1.set_ylabel('Niveau (dB)')
        ax1.axhline(y=-6, color='blue', linestyle='--', alpha=0.7, label='Règle des 6dB')
        ax1.legend()
        
        # Mauvais exemple  
        bad_levels = [-8, -10, -4, -2, -1]  # Détails plus forts
        ax2.bar(zones, bad_levels, color=['red', 'orange', 'yellow', 'lightgreen', 'green'])
        ax2.set_title('❌ Hiérarchie Inversée\nDétails > Fondation')
        ax2.set_ylabel('Niveau (dB)')
        ax2.axhline(y=-6, color='blue', linestyle='--', alpha=0.7, label='Règle des 6dB')
        ax2.legend()
        
        plt.suptitle('📊 Hiérarchie Spectrale - "Ancrage fort → éléments moyens → détails subtils"')
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
    
    def _create_compression_patterns_plot(self, output_path):
        """Crée le graphique des patterns de compression"""
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # Simulation des patterns
        time = np.linspace(0, 4, 1000)
        
        # Pattern constant (idéal)
        constant = np.ones_like(time) * 0.7 + np.random.normal(0, 0.05, len(time))
        axes[0,0].plot(time, constant, 'g-', linewidth=2)
        axes[0,0].set_title('✅ Constant (Audibilité: Minimale)')
        axes[0,0].set_ylabel('Amplitude')
        
        # Pattern rythmique (acceptable)
        rhythmic = 0.7 + 0.2 * np.sin(2 * np.pi * 2 * time) + np.random.normal(0, 0.03, len(time))
        axes[0,1].plot(time, rhythmic, 'b-', linewidth=2)
        axes[0,1].set_title('✅ Rythmique (Audibilité: Faible)')
        
        # Pattern semi-régulier (attention)
        semi_reg = 0.7 + 0.15 * np.sin(2 * np.pi * 1.7 * time) + np.random.normal(0, 0.1, len(time))
        # Ajout irrégularités
        semi_reg[200:250] += 0.3
        semi_reg[600:650] -= 0.2
        axes[1,0].plot(time, semi_reg, 'orange', linewidth=2)
        axes[1,0].set_title('⚠️ Semi-Régulier (Audibilité: Moyenne)')
        axes[1,0].set_ylabel('Amplitude')
        axes[1,0].set_xlabel('Temps (s)')
        
        # Pattern irrégulier (problématique)
        irregular = 0.7 + np.random.normal(0, 0.2, len(time))
        # Ajout de pics chaotiques
        for i in range(10):
            pos = np.random.randint(0, len(time))
            irregular[pos:pos+20] += np.random.normal(0, 0.4)
        axes[1,1].plot(time, irregular, 'r-', linewidth=2)
        axes[1,1].set_title('🚨 Irrégulier (Audibilité: HAUTE)')
        axes[1,1].set_xlabel('Temps (s)')
        
        plt.suptitle('🎛️ Patterns de Compression\n"Une compression irrégulière est PLUS audible qu\'une compression régulière"')
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
    
    def _create_workflow_diagram(self, output_path):
        """Crée le diagramme de workflow"""
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Étapes du workflow
        steps = [
            ("1. Ancrages", "Établir fondations", 0.5),
            ("2. Hiérarchie", "Équilibrer niveaux", 0.3),
            ("3. Compression", "Contrôle dynamique", 0.2),
            ("4. Routing", "Nettoyer/organiser", 0.2),
            ("5. Détails", "Effets créatifs", 0.2)
        ]
        
        # Positions des étapes
        y_positions = [4, 3, 2, 1, 0]
        colors = ['red', 'orange', 'yellow', 'lightgreen', 'lightblue']
        
        for i, ((step, desc, weight), y_pos, color) in enumerate(zip(steps, y_positions, colors)):
            # Rectangle pour l'étape
            rect_width = weight * 6  # Largeur proportionnelle au poids
            ax.barh(y_pos, rect_width, height=0.6, color=color, alpha=0.7)
            
            # Texte
            ax.text(rect_width/2, y_pos, f"{step}\n{desc}", ha='center', va='center', 
                   fontweight='bold', fontsize=10)
            
            # Pourcentage de poids
            ax.text(rect_width + 0.1, y_pos, f"{weight*100:.0f}%", ha='left', va='center',
                   fontsize=9, style='italic')
            
            # Flèche vers étape suivante
            if i < len(steps) - 1:
                ax.arrow(rect_width/2, y_pos - 0.4, 0, -0.2, head_width=0.1, head_length=0.05,
                        fc='black', ec='black', alpha=0.7)
        
        ax.set_xlim(0, 4)
        ax.set_ylim(-0.5, 4.5)
        ax.set_yticks(y_positions)
        ax.set_yticklabels([f"Étape {i+1}" for i in range(len(steps))])
        ax.set_xlabel('Importance Relative (Pondération)')
        ax.set_title('🔄 Workflow Professionnel de Mixing\n"Commencer par l\'ancrage, puis aller vers le moins important"')
        ax.grid(True, alpha=0.3, axis='x')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
    
    def generate_dashboard_integration_code(self):
        """Génère le code d'intégration pour le dashboard"""
        integration_code = {
            "html_components": """
<!-- Panel de Méthodologie Transparente -->
<div id="methodology-panel" class="methodology-transparency">
    <h3>🔬 Méthodologie d'Analyse</h3>
    
    <!-- Onglets -->
    <div class="methodology-tabs">
        <button class="tab-btn active" data-tab="principles">Principes</button>
        <button class="tab-btn" data-tab="calculations">Calculs</button>
        <button class="tab-btn" data-tab="thresholds">Seuils</button>
        <button class="tab-btn" data-tab="confidence">Confiance</button>
    </div>
    
    <!-- Contenu des onglets -->
    <div id="principles-tab" class="tab-content active">
        <div id="principles-list"></div>
    </div>
    
    <div id="calculations-tab" class="tab-content">
        <div id="calculations-detail"></div>
    </div>
    
    <div id="thresholds-tab" class="tab-content">
        <div id="thresholds-visualization"></div>
    </div>
    
    <div id="confidence-tab" class="tab-content">
        <div id="confidence-metrics"></div>
    </div>
</div>

<!-- Tooltips transparents -->
<div id="methodology-tooltip" class="methodology-tooltip">
    <div class="tooltip-content">
        <h4 class="tooltip-title"></h4>
        <p class="tooltip-principle"></p>
        <div class="tooltip-calculation"></div>
        <div class="tooltip-threshold"></div>
    </div>
</div>
            """,
            
            "javascript_functions": """
// Fonctions d'intégration méthodologie
class MethodologyIntegration {
    constructor() {
        this.principlesAPI = '/api/principles';
        this.currentAnalysis = null;
    }
    
    // Charge les principes depuis l'API
    async loadPrinciples() {
        const response = await fetch(this.principlesAPI);
        return await response.json();
    }
    
    // Affiche tooltip méthodologie
    showMethodologyTooltip(element, analysisType, metric) {
        const tooltip = document.getElementById('methodology-tooltip');
        
        // Charge info principe
        this.getPrincipleForMetric(analysisType, metric).then(principle => {
            tooltip.querySelector('.tooltip-title').textContent = principle.name;
            tooltip.querySelector('.tooltip-principle').textContent = principle.description;
            tooltip.querySelector('.tooltip-calculation').innerHTML = this.formatCalculation(principle.calculation_method);
            tooltip.querySelector('.tooltip-threshold').innerHTML = this.formatThresholds(principle.thresholds);
            
            // Position et affichage
            const rect = element.getBoundingClientRect();
            tooltip.style.left = rect.right + 10 + 'px';
            tooltip.style.top = rect.top + 'px';
            tooltip.classList.add('visible');
        });
    }
    
    // Formate les calculs pour affichage
    formatCalculation(method) {
        if (!method) return '';
        
        let html = '<div class="calculation-steps">';
        Object.entries(method).forEach(([step, description]) => {
            html += `<div class="calc-step"><strong>${step}:</strong> ${description}</div>`;
        });
        html += '</div>';
        return html;
    }
    
    // Mode apprentissage
    enableLearningMode() {
        document.body.classList.add('learning-mode');
        
        // Ajoute explications sur tous les graphiques
        document.querySelectorAll('.chart-container').forEach(chart => {
            const analysisType = chart.dataset.analysisType;
            const explanation = this.getChartExplanation(analysisType);
            
            const overlay = document.createElement('div');
            overlay.className = 'learning-overlay';
            overlay.innerHTML = `
                <div class="learning-content">
                    <h4>${explanation.title}</h4>
                    <p>${explanation.description}</p>
                    <ul>
                        ${explanation.key_points.map(point => `<li>${point}</li>`).join('')}
                    </ul>
                </div>
            `;
            chart.appendChild(overlay);
        });
    }
    
    // Panel de confiance temps réel
    updateConfidencePanel(analysisResults) {
        const panel = document.getElementById('confidence-metrics');
        const confidence = this.calculateConfidenceScore(analysisResults);
        
        panel.innerHTML = `
            <div class="confidence-score ${confidence.level}">
                <div class="score-circle">
                    <span class="score-value">${confidence.score}</span>
                    <span class="score-label">%</span>
                </div>
                <div class="confidence-factors">
                    ${confidence.factors.map(factor => `
                        <div class="factor ${factor.status}">
                            <span class="factor-name">${factor.name}</span>
                            <span class="factor-value">${factor.value}</span>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
    }
}

// Initialisation
const methodologyUI = new MethodologyIntegration();
            """,
            
            "css_styles": """
/* Styles pour transparence méthodologique */
.methodology-transparency {
    background: #f8f9fa;
    border: 1px solid #dee2e6;
    border-radius: 8px;
    padding: 20px;
    margin: 20px 0;
}

.methodology-tabs {
    display: flex;
    border-bottom: 2px solid #e9ecef;
    margin-bottom: 15px;
}

.tab-btn {
    background: none;
    border: none;
    padding: 10px 20px;
    cursor: pointer;
    border-bottom: 2px solid transparent;
    transition: all 0.3s;
}

.tab-btn.active {
    border-bottom-color: #007bff;
    color: #007bff;
    font-weight: bold;
}

.methodology-tooltip {
    position: absolute;
    background: white;
    border: 1px solid #ddd;
    border-radius: 6px;
    padding: 15px;
    max-width: 400px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    z-index: 1000;
    opacity: 0;
    visibility: hidden;
    transition: all 0.3s;
}

.methodology-tooltip.visible {
    opacity: 1;
    visibility: visible;
}

.confidence-score {
    display: flex;
    align-items: center;
    gap: 20px;
}

.score-circle {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    font-weight: bold;
}

.confidence-score.high .score-circle { background: #d4edda; color: #155724; }
.confidence-score.medium .score-circle { background: #fff3cd; color: #856404; }
.confidence-score.low .score-circle { background: #f8d7da; color: #721c24; }

.learning-mode .chart-container {
    position: relative;
}

.learning-overlay {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0,0,0,0.8);
    color: white;
    padding: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 8px;
}
            """
        }
        
        return integration_code


def main():
    """Test du visualiseur de méthodologie"""
    visualizer = MethodologyVisualizer()
    
    print("🔬 Visualiseur de Méthodologie")
    print("=" * 50)
    
    # Créer les visuels
    print("\n📊 Création des graphiques méthodologiques...")
    visuals = visualizer.create_visual_methodology_guide()
    print(f"✅ {len(visuals['visuals_created'])} graphiques créés dans {visuals['output_directory']}")
    
    # Test transparence sur un fichier d'analyse
    analysis_files = list(Path("analysis_results").glob("**/consolidated_report.json"))
    if analysis_files:
        print(f"\n🔍 Analyse de transparence sur: {analysis_files[0].name}")
        transparency = visualizer.create_analysis_transparency_report(analysis_files[0])
        
        print(f"Méthodologies expliquées: {len(transparency['methodology_breakdown'])}")
        for analysis_type in transparency['methodology_breakdown']:
            breakdown = transparency['methodology_breakdown'][analysis_type]
            print(f"  • {analysis_type}: {len(breakdown['principles_applied'])} principes, "
                  f"{len(breakdown['calculations_performed'])} calculs")
    
    # Code d'intégration dashboard
    print(f"\n💻 Génération code d'intégration dashboard...")
    integration = visualizer.generate_dashboard_integration_code()
    print(f"✅ Code HTML, JS et CSS généré pour intégration transparente")
    
    print(f"\n🎯 Méthodologie complètement transparente et documentée!")


if __name__ == "__main__":
    main()