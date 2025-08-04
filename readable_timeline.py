#!/usr/bin/env python3
"""
Générateur de timeline lisible en ASCII avec repères temporels
Alternative à la matrice d'activité trop dense
"""

import numpy as np
from pathlib import Path
import sys

def generate_ascii_timeline(temporal_data, time_resolution=10, max_width=80):
    """Génère une timeline ASCII lisible avec repères temporels"""
    
    if not temporal_data:
        print("Aucune donnée temporelle")
        return
    
    # Calcul de la durée maximale
    max_duration = max(data['temporal_analysis']['total_duration'] 
                      for data in temporal_data.values())
    
    # Création des bins temporels (par exemple toutes les 10 secondes)
    time_bins = np.arange(0, max_duration + time_resolution, time_resolution)
    display_width = min(len(time_bins), max_width - 20)  # Espace pour les noms
    
    print("🎵 TIMELINE ASCII - Vue d'ensemble du projet")
    print("=" * (display_width + 25))
    
    # En-tête avec repères temporels
    print("                    ", end="")
    for i in range(0, display_width, 10):
        time_mark = int(i * time_resolution)
        print(f"{time_mark:>3}s", end="     ")
    print()
    
    print("Piste               ", end="")
    for i in range(display_width):
        if i % 10 == 0:
            print("|", end="")
        elif i % 5 == 0:
            print(":", end="")
        else:
            print(".", end="")
    print()
    
    # Données par piste
    for track_name, data in temporal_data.items():
        temporal = data['temporal_analysis']
        
        # Nom de piste tronqué
        display_name = track_name[:18] + ".." if len(track_name) > 18 else track_name
        print(f"{display_name:<20}", end="")
        
        # Calcul de l'activité par bin temporal
        for i in range(display_width):
            bin_start = i * time_resolution
            bin_end = (i + 1) * time_resolution
            
            # Trouver l'activité dans cette tranche
            mask = (temporal['times'] >= bin_start) & (temporal['times'] < bin_end)
            
            if np.any(mask):
                # Calculer le pourcentage d'activité dans ce bin
                activity_in_bin = temporal['activity_flags'][mask]
                activity_ratio = np.mean(activity_in_bin) if len(activity_in_bin) > 0 else 0
                
                # Caractère selon l'intensité
                if activity_ratio > 0.8:
                    char = "█"  # Très actif
                elif activity_ratio > 0.5:
                    char = "▓"  # Actif
                elif activity_ratio > 0.2:
                    char = "▒"  # Peu actif
                elif activity_ratio > 0:
                    char = "░"  # Très peu actif
                else:
                    char = " "  # Silence
            else:
                char = " "  # Pas de données
            
            print(char, end="")
        
        # Statistiques de la piste
        activity_percent = temporal['activity_ratio'] * 100
        print(f" {activity_percent:5.1f}%")
    
    print("=" * (display_width + 25))
    print("Légende: █=très actif ▓=actif ▒=peu actif ░=traces  =silence")

def generate_compact_summary(temporal_data):
    """Génère un résumé compact et lisible"""
    
    print("\n📋 RÉSUMÉ COMPACT DES PISTES")
    print("=" * 60)
    print("Piste                     Activité   Durée    État")
    print("-" * 60)
    
    # Tri par pourcentage d'activité
    sorted_tracks = sorted(
        temporal_data.items(),
        key=lambda x: x[1]['temporal_analysis']['activity_ratio']
    )
    
    for track_name, data in sorted_tracks:
        temporal = data['temporal_analysis']
        ghost_issues = data.get('ghost_issues', [])
        
        # Nom tronqué
        name = track_name[:24] + ".." if len(track_name) > 24 else track_name
        
        # Pourcentage et durée
        activity_percent = temporal['activity_ratio'] * 100
        active_duration = temporal['active_duration']
        
        # État de la piste
        if activity_percent < 5:
            status = "👻 FANTÔME"
        elif activity_percent < 15:
            status = "⚠️  FAIBLE"
        elif activity_percent < 50:
            status = "✅ NORMALE"
        else:
            status = "🔥 DENSE"
        
        # Problèmes détectés
        if any(issue['severity'] == 'high' for issue in ghost_issues):
            status += " ❌"
        
        print(f"{name:<26} {activity_percent:6.1f}%  {active_duration:6.1f}s  {status}")

def generate_temporal_blocks(temporal_data, block_duration=30):
    """Divise le projet en blocs temporels pour analyse"""
    
    max_duration = max(data['temporal_analysis']['total_duration'] 
                      for data in temporal_data.values())
    
    num_blocks = int(np.ceil(max_duration / block_duration))
    
    print(f"\n⏱️ ANALYSE PAR BLOCS DE {block_duration}s")
    print("=" * 50)
    
    for block_idx in range(num_blocks):
        start_time = block_idx * block_duration
        end_time = min((block_idx + 1) * block_duration, max_duration)
        
        print(f"\n📍 Bloc {block_idx + 1}: {start_time:3.0f}s - {end_time:3.0f}s")
        print("-" * 30)
        
        active_tracks = []
        
        for track_name, data in temporal_data.items():
            temporal = data['temporal_analysis']
            
            # Vérifier l'activité dans ce bloc
            mask = (temporal['times'] >= start_time) & (temporal['times'] < end_time)
            
            if np.any(mask):
                block_activity = np.mean(temporal['activity_flags'][mask])
                
                if block_activity > 0.1:  # Plus de 10% d'activité
                    active_tracks.append((track_name, block_activity))
        
        # Tri par activité décroissante
        active_tracks.sort(key=lambda x: x[1], reverse=True)
        
        if active_tracks:
            print(f"🎵 {len(active_tracks)} pistes actives:")
            for track_name, activity in active_tracks[:5]:  # Top 5
                name = track_name[:25] + ".." if len(track_name) > 25 else track_name
                activity_bar = "█" * int(activity * 20)  # Barre de 0-20 caractères
                print(f"  {name:<28} {activity_bar:<20} {activity*100:5.1f}%")
            
            if len(active_tracks) > 5:
                print(f"  ... et {len(active_tracks) - 5} autres pistes")
        else:
            print("🔇 Aucune activité significative")

def analyze_ghost_candidates(temporal_data):
    """Analyse spécifique des candidats fantômes"""
    
    print(f"\n👻 CANDIDATS PISTES FANTÔMES (< 5% activité)")
    print("=" * 55)
    
    ghost_candidates = []
    
    for track_name, data in temporal_data.items():
        temporal = data['temporal_analysis']
        activity_percent = temporal['activity_ratio'] * 100
        
        if activity_percent < 5:
            ghost_candidates.append((track_name, temporal, data.get('ghost_issues', [])))
    
    if not ghost_candidates:
        print("✅ Aucune piste fantôme détectée !")
        return
    
    for track_name, temporal, issues in ghost_candidates:
        print(f"\n🔍 {track_name}")
        print(f"   Activité totale: {temporal['activity_ratio']*100:.1f}%")
        print(f"   Durée active: {temporal['active_duration']:.1f}s sur {temporal['total_duration']:.1f}s")
        
        # Trouver les moments d'activité
        active_times = temporal['times'][temporal['activity_flags']]
        if len(active_times) > 0:
            print(f"   Premiers moments actifs: {active_times[0]:.1f}s - {active_times[-1]:.1f}s")
            
            # Grouper les segments actifs
            segments = []
            current_start = active_times[0]
            last_time = active_times[0]
            
            for time in active_times[1:]:
                if time - last_time > 5:  # Gap de plus de 5s
                    segments.append((current_start, last_time))
                    current_start = time
                last_time = time
            segments.append((current_start, last_time))
            
            print(f"   Segments actifs: {len(segments)}")
            for i, (start, end) in enumerate(segments[:3]):  # Max 3 segments
                print(f"     {i+1}. {start:.1f}s → {end:.1f}s ({end-start:.1f}s)")
        
        # Recommandations
        for issue in issues:
            print(f"   ⚠️  {issue['message']}")
            print(f"   💡 {issue['suggestion']}")

def main():
    """Fonction principale pour tester les visualisations"""
    
    # Import du module de test
    try:
        from demo_enhanced_report import demo_enhanced_analysis
        from enhanced_audio_analyzer import EnhancedMultiTrackAnalyzer, EnhancedAudioAnalyzer
        from audio_analyzer import AudioAnalyzer
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
        return
    
    # Chargement des données de test (3 premières pistes)
    stems_folder = "./stems_renoise"
    audio_files = list(Path(stems_folder).glob("*.wav"))[:5]  # 5 pistes pour la démo
    
    if not audio_files:
        print("❌ Aucun fichier audio trouvé")
        return
    
    print("📊 Génération des visualisations alternatives...")
    print(f"🔍 Test sur {len(audio_files)} pistes")
    
    # Collecte des données temporelles
    temporal_data = {}
    
    for audio_file in audio_files:
        track_name = audio_file.stem
        print(f"  📈 {track_name[:30]}...")
        
        try:
            enhanced_analyzer = EnhancedAudioAnalyzer(str(audio_file))
            temporal_analysis = enhanced_analyzer.analyze_temporal_activity()
            ghost_issues = enhanced_analyzer.detect_ghost_track_issues(temporal_analysis)
            
            temporal_data[track_name] = {
                'temporal_analysis': temporal_analysis,
                'ghost_issues': ghost_issues
            }
            
        except Exception as e:
            print(f"    ❌ Erreur: {e}")
            continue
    
    if temporal_data:
        # Génération des différentes vues
        generate_ascii_timeline(temporal_data, time_resolution=15)
        generate_compact_summary(temporal_data)
        generate_temporal_blocks(temporal_data, block_duration=45)
        analyze_ghost_candidates(temporal_data)
        
        print(f"\n🎉 Visualisations alternatives générées !")
    else:
        print("❌ Aucune donnée collectée")

if __name__ == "__main__":
    main()