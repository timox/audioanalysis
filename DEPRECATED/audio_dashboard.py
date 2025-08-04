#!/usr/bin/env python3
"""
Dashboard Streamlit pour l'Analyse Audio
Interface interactive pour visualiser les rapports JSON d'analyse audio
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import json
import numpy as np
from pathlib import Path
import io

# Configuration de la page
st.set_page_config(
    page_title="🎵 Audio Analysis Dashboard",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #3498db;
        margin: 0.5rem 0;
    }
    .alert-success {
        background: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #28a745;
    }
    .alert-warning {
        background: #fff3cd;
        color: #856404;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #ffc107;
    }
    .alert-danger {
        background: #f8d7da;
        color: #721c24;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #dc3545;
    }
</style>
""", unsafe_allow_html=True)

class AudioDashboard:
    """Dashboard principal pour l'analyse audio"""
    
    def __init__(self):
        self.data = None
        self.report_type = None
    
    def load_data(self, json_data):
        """Charge les données JSON"""
        self.data = json_data
        self.report_type = self._detect_report_type(json_data)
    
    def _detect_report_type(self, data):
        """Détecte le type de rapport"""
        if "traditional_band_comparison" in data:
            return "comparison"
        elif "project_summary" in data:
            return "project"
        elif "files" in data and "meta" in data:
            return "basic_analysis"
        else:
            return "generic"
    
    def render_header(self):
        """Affiche l'en-tête du dashboard"""
        st.markdown("""
        <div class="main-header">
            <h1>🎵 Audio Analysis Dashboard</h1>
            <p>Visualisation interactive de vos analyses audio</p>
        </div>
        """, unsafe_allow_html=True)
    
    def render_sidebar(self):
        """Affiche la sidebar avec les contrôles"""
        st.sidebar.markdown("## 📁 Charger un rapport")
        
        # Upload de fichier
        uploaded_file = st.sidebar.file_uploader(
            "Sélectionnez un fichier JSON",
            type=['json'],
            help="Téléchargez un rapport d'analyse audio au format JSON"
        )
        
        if uploaded_file is not None:
            try:
                json_data = json.load(uploaded_file)
                self.load_data(json_data)
                st.sidebar.success(f"✅ Fichier chargé: {uploaded_file.name}")
                st.sidebar.markdown(f"**Type:** {self.report_type}")
                return True
            except Exception as e:
                st.sidebar.error(f"❌ Erreur: {str(e)}")
                return False
        
        # Fichiers d'exemple
        st.sidebar.markdown("## 📂 Fichiers d'exemple")
        example_files = self._get_example_files()
        
        if example_files:
            selected_example = st.sidebar.selectbox(
                "Choisir un exemple",
                ["Aucun"] + [f.name for f in example_files],
                help="Sélectionnez un fichier d'exemple pour tester"
            )
            
            if selected_example != "Aucun":
                example_path = next(f for f in example_files if f.name == selected_example)
                try:
                    with open(example_path, 'r', encoding='utf-8') as f:
                        json_data = json.load(f)
                    self.load_data(json_data)
                    st.sidebar.success(f"✅ Exemple chargé: {selected_example}")
                    return True
                except Exception as e:
                    st.sidebar.error(f"❌ Erreur: {str(e)}")
        
        return False
    
    def _get_example_files(self):
        """Trouve les fichiers JSON d'exemple"""
        current_dir = Path(".")
        example_files = []
        
        # Recherche dans le dossier courant et stems_renoise
        for pattern in ["*.json", "stems_renoise/*.json"]:
            example_files.extend(current_dir.glob(pattern))
        
        # Filtrer les fichiers d'analyse audio
        audio_files = []
        for file in example_files:
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                if self._is_audio_report(data):
                    audio_files.append(file)
            except:
                continue
        
        return audio_files[:10]  # Limiter à 10 fichiers
    
    def _is_audio_report(self, data):
        """Vérifie si c'est un rapport d'analyse audio"""
        signatures = [
            "traditional_band_comparison",
            "project_summary",
            "audio_analysis",
            "meta",
            "files"
        ]
        return any(sig in data for sig in signatures)
    
    def render_dashboard(self):
        """Affiche le dashboard principal"""
        if not self.data:
            st.info("👆 Sélectionnez un fichier JSON dans la sidebar pour commencer")
            return
        
        if self.report_type == "comparison":
            self._render_comparison_dashboard()
        elif self.report_type == "project":
            self._render_project_dashboard()
        elif self.report_type == "basic_analysis":
            self._render_basic_analysis_dashboard()
        else:
            self._render_generic_dashboard()
    
    def _render_comparison_dashboard(self):
        """Dashboard pour les rapports de comparaison"""
        st.markdown("## 🎛️ Analyse Comparative Multi-Bandes")
        
        # Données principales
        traditional = self.data.get("traditional_band_comparison", {})
        global_analysis = traditional.get("global_analysis", {})
        bands = traditional.get("band_comparison", {})
        
        # Métriques principales
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            similarity = float(global_analysis.get("overall_similarity_score", 0))
            st.metric(
                "Score Similarité",
                f"{similarity:.3f}",
                delta=f"{(similarity - 0.5):.3f} vs neutre",
                delta_color="normal" if similarity > 0.7 else "inverse"
            )
        
        with col2:
            avg_diff = float(global_analysis.get("average_energy_difference_db", 0))
            st.metric(
                "Différence Moyenne",
                f"{avg_diff:.1f} dB",
                delta=f"{abs(avg_diff):.1f} dB écart",
                delta_color="normal" if abs(avg_diff) < 3 else "inverse"
            )
        
        with col3:
            problem_count = global_analysis.get("significant_differences_count", 0)
            st.metric(
                "Bandes Problématiques",
                f"{problem_count}",
                delta="Problèmes détectés" if problem_count > 0 else "Aucun problème"
            )
        
        with col4:
            balance = global_analysis.get("balance_quality", "unknown")
            color = "🟢" if balance == "excellent" else "🟡" if balance == "bon" else "🔴"
            st.metric(
                "Qualité Équilibre",
                f"{color} {balance}",
                delta="Correction EQ" if global_analysis.get("needs_eq_correction") else "OK"
            )
        
        # Graphiques
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📊 Différences d'Énergie par Bande")
            fig = self._create_energy_difference_chart(bands)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("### 🎯 Similarité par Bande")
            fig = self._create_similarity_radar_chart(bands)
            st.plotly_chart(fig, use_container_width=True)
        
        # Analyse détaillée par bande
        st.markdown("### 🔍 Analyse Détaillée par Bande")
        
        # Sélecteur de bande
        band_names = list(bands.keys())
        selected_band = st.selectbox("Choisir une bande", band_names)
        
        if selected_band:
            self._render_band_analysis(bands[selected_band])
        
        # Recommandations
        st.markdown("### 💡 Recommandations")
        self._render_recommendations(global_analysis)
    
    def _create_energy_difference_chart(self, bands):
        """Crée le graphique des différences d'énergie"""
        labels = []
        values = []
        colors = []
        
        for band_key, band_data in bands.items():
            band_info = band_data.get("band_info", {})
            labels.append(band_info.get("name", band_key))
            
            energy_diff = float(band_data.get("energy_difference_db", 0))
            values.append(energy_diff)
            
            # Couleur selon la direction
            if energy_diff > 3:
                colors.append("#e74c3c")  # Rouge pour trop élevé
            elif energy_diff < -3:
                colors.append("#3498db")  # Bleu pour trop faible
            else:
                colors.append("#27ae60")  # Vert pour OK
        
        fig = go.Figure(data=[
            go.Bar(
                x=labels,
                y=values,
                marker_color=colors,
                text=[f"{v:.1f} dB" for v in values],
                textposition="auto"
            )
        ])
        
        fig.update_layout(
            title="Différences d'Énergie par Bande de Fréquence",
            xaxis_title="Bandes de Fréquence",
            yaxis_title="Différence (dB)",
            height=400,
            showlegend=False
        )
        
        fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
        fig.add_hline(y=3, line_dash="dot", line_color="red", opacity=0.3)
        fig.add_hline(y=-3, line_dash="dot", line_color="blue", opacity=0.3)
        
        return fig
    
    def _create_similarity_radar_chart(self, bands):
        """Crée le graphique radar de similarité"""
        labels = []
        values = []
        
        for band_key, band_data in bands.items():
            band_info = band_data.get("band_info", {})
            labels.append(band_info.get("name", band_key))
            
            similarity = float(band_data.get("overall_similarity", 0)) * 100
            values.append(similarity)
        
        fig = go.Figure(data=go.Scatterpolar(
            r=values,
            theta=labels,
            fill='toself',
            marker_color='rgba(52, 152, 219, 0.6)',
            line_color='rgba(52, 152, 219, 1)',
            name='Similarité'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )
            ),
            title="Similarité par Bande de Fréquence (%)",
            height=400
        )
        
        return fig
    
    def _render_band_analysis(self, band_data):
        """Affiche l'analyse détaillée d'une bande"""
        band_info = band_data.get("band_info", {})
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 📊 Informations de la Bande")
            freq_range = band_info.get("frequency_range", [0, 0])
            st.markdown(f"**Plage de fréquence:** {freq_range[0]}-{freq_range[1]} Hz")
            st.markdown(f"**Énergie totale:** {band_info.get('total_energy', 'N/A')}")
            st.markdown(f"**Niveau RMS:** {band_info.get('rms_level', 'N/A')}")
            st.markdown(f"**Pic maximum:** {band_info.get('peak_level', 'N/A')}")
        
        with col2:
            st.markdown("#### 🔍 Métriques de Comparaison")
            st.markdown(f"**Différence d'énergie:** {band_data.get('energy_difference_db', 'N/A')} dB")
            st.markdown(f"**Corrélation temporelle:** {band_data.get('temporal_correlation', 'N/A')}")
            st.markdown(f"**Similarité globale:** {band_data.get('overall_similarity', 'N/A')}")
            
            # Indicateur d'attention
            if band_data.get('needs_attention') == 'True':
                st.warning("⚠️ Cette bande nécessite une attention particulière")
        
        # Recommandations spécifiques
        actions = band_data.get('recommended_action', [])
        if actions:
            st.markdown("#### 💡 Actions Recommandées")
            for action in actions:
                st.markdown(f"• {action}")
    
    def _render_recommendations(self, global_analysis):
        """Affiche les recommandations"""
        problem_bands = global_analysis.get('problem_bands', [])
        
        if not problem_bands:
            st.markdown("""
            <div class="alert-success">
                <strong>✅ Excellent équilibre !</strong><br>
                Aucune correction majeure nécessaire.
            </div>
            """, unsafe_allow_html=True)
            return
        
        # Recommandations par problème
        st.markdown("#### 🎛️ Corrections EQ Suggérées")
        
        for band in problem_bands:
            band_name = band.get('band', 'Unknown')
            difference = float(band.get('difference_db', 0))
            direction = band.get('direction', 'unknown')
            
            if direction == 'increase':
                icon = "📈"
                action = "Réduire"
                color = "danger"
            else:
                icon = "📉"
                action = "Augmenter"
                color = "warning"
            
            st.markdown(f"""
            <div class="alert-{color}">
                <strong>{icon} {band_name}:</strong><br>
                {action} de {abs(difference):.1f} dB
            </div>
            """, unsafe_allow_html=True)
    
    def _render_project_dashboard(self):
        """Dashboard pour les rapports de projet"""
        st.markdown("## 📊 Analyse de Projet")
        
        project_summary = self.data.get("project_summary", {})
        global_stats = project_summary.get("global_stats", {})
        classification = project_summary.get("file_classification", {})
        characteristics = project_summary.get("project_characteristics", {})
        
        # Métriques principales
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            duration_min = global_stats.get("total_duration", 0) / 60
            st.metric("Durée Totale", f"{duration_min:.1f} min")
        
        with col2:
            sample_rate = global_stats.get("main_sample_rate", 0) / 1000
            st.metric("Sample Rate", f"{sample_rate:.1f} kHz")
        
        with col3:
            rms = global_stats.get("average_rms", 0)
            st.metric("RMS Moyen", f"{rms:.3f}")
        
        with col4:
            stems_count = classification.get("total_stems", 0)
            st.metric("Stems", f"{stems_count}")
        
        # Graphiques
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📁 Classification des Fichiers")
            fig = self._create_file_classification_chart(classification)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("### 🎨 Caractéristiques du Projet")
            self._render_project_characteristics(characteristics)
        
        # Analyse détaillée des fichiers
        if self.data.get("files"):
            st.markdown("### 📄 Détails des Fichiers")
            self._render_file_details()
    
    def _create_file_classification_chart(self, classification):
        """Crée le graphique de classification des fichiers"""
        categories = ["Actifs", "Silencieux", "Clippés", "Dynamiques", "Masters"]
        values = [
            len(classification.get("active_files", [])),
            len(classification.get("silent_files", [])),
            len(classification.get("clipped_files", [])),
            len(classification.get("dynamic_files", [])),
            len(classification.get("master_candidates", []))
        ]
        
        colors = ["#27ae60", "#95a5a6", "#e74c3c", "#f39c12", "#9b59b6"]
        
        fig = go.Figure(data=[go.Pie(
            labels=categories,
            values=values,
            hole=0.3,
            marker_colors=colors,
            textinfo="label+percent",
            textposition="outside"
        )])
        
        fig.update_layout(
            title="Répartition des Types de Fichiers",
            height=400
        )
        
        return fig
    
    def _render_project_characteristics(self, characteristics):
        """Affiche les caractéristiques du projet"""
        genre = characteristics.get("estimated_genre", "Unknown")
        complexity = characteristics.get("complexity_level", "Unknown")
        attrs = characteristics.get("characteristics", [])
        
        st.markdown(f"**Genre estimé:** {genre}")
        st.markdown(f"**Complexité:** {complexity}")
        st.markdown(f"**Attributs:** {', '.join(attrs)}")
        
        # Métriques audio
        audio_metrics = characteristics.get("audio_metrics", {})
        if audio_metrics:
            st.markdown("#### 🎵 Métriques Audio")
            st.markdown(f"**RMS moyen:** {audio_metrics.get('average_rms', 0):.3f}")
            st.markdown(f"**Peak moyen:** {audio_metrics.get('average_peak', 0):.3f}")
            st.markdown(f"**Dynamique moyenne:** {audio_metrics.get('average_dynamic_range', 0):.3f}")
    
    def _render_file_details(self):
        """Affiche les détails des fichiers"""
        files = self.data.get("files", {})
        
        # Créer un DataFrame pour l'affichage
        file_data = []
        for filename, file_info in files.items():
            if file_info.get("status") == "success":
                audio_analysis = file_info.get("audio_analysis", {})
                file_details = file_info.get("file_info", {})
                
                file_data.append({
                    "Fichier": filename,
                    "Durée (s)": file_details.get("duration", 0),
                    "Sample Rate": file_details.get("sample_rate", 0),
                    "RMS": audio_analysis.get("rms_level", 0),
                    "Peak": audio_analysis.get("peak_level", 0),
                    "Silencieux": "✅" if audio_analysis.get("is_likely_silent") else "❌",
                    "Clipping": "⚠️" if audio_analysis.get("has_clipping") else "✅",
                    "Actif": "✅" if audio_analysis.get("is_active") else "❌"
                })
        
        if file_data:
            df = pd.DataFrame(file_data)
            st.dataframe(df, use_container_width=True)
    
    def _render_basic_analysis_dashboard(self):
        """Dashboard pour l'analyse basique"""
        st.markdown("## 📋 Analyse Basique")
        
        meta = self.data.get("meta", {})
        
        # Métriques de base
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Fichiers Total", meta.get("total_files", 0))
        
        with col2:
            files = self.data.get("files", {})
            success_count = len([f for f in files.values() if f.get("status") == "success"])
            st.metric("Analyses Réussies", success_count)
        
        # Affichage des fichiers
        st.markdown("### 📁 Fichiers Analysés")
        self._render_file_details()
    
    def _render_generic_dashboard(self):
        """Dashboard pour les rapports génériques"""
        st.markdown("## 📋 Rapport Générique")
        st.warning("Type de rapport non reconnu. Affichage des données brutes.")
        
        # Affichage JSON avec syntaxe colorée
        st.json(self.data)

def main():
    """Point d'entrée principal"""
    dashboard = AudioDashboard()
    
    # Rendu de l'interface
    dashboard.render_header()
    
    # Sidebar
    data_loaded = dashboard.render_sidebar()
    
    # Dashboard principal
    dashboard.render_dashboard()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; font-size: 0.8em;">
        🎵 Audio Analysis Dashboard | Powered by Streamlit & Plotly
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()