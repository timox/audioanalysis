#!/usr/bin/env python3
"""
Résumé Audio Rapide - Version ultra-simplifiée
Analyse juste les métadonnées des fichiers WAV
"""

import os
import wave
from pathlib import Path

def quick_audio_summary(folder_path="."):
    """Analyse rapide et robuste des fichiers audio"""
    
    folder = Path(folder_path)
    print(f"🔍 RÉSUMÉ AUDIO RAPIDE - {folder.absolute()}")
    print("=" * 50)
    
    # Trouve tous les fichiers WAV
    wav_files = list(folder.glob("*.wav"))
    
    if not wav_files:
        print("❌ Aucun fichier WAV trouvé")
        return
    
    print(f"📊 {len(wav_files)} fichiers WAV détectés")
    print()
    
    successful_analyses = []
    failed_analyses = []
    
    # Analyse chaque fichier
    for wav_file in wav_files:
        try:
            with wave.open(str(wav_file), 'rb') as wf:
                frames = wf.getnframes()
                sample_rate = wf.getframerate()
                channels = wf.getnchannels()
                sample_width = wf.getsampwidth()
                duration = frames / sample_rate if sample_rate > 0 else 0
                
                file_info = {
                    'name': wav_file.name,
                    'duration': duration,
                    'sample_rate': sample_rate,
                    'channels': channels,
                    'sample_width': sample_width,
                    'size_mb': wav_file.stat().st_size / (1024 * 1024)
                }
                
                successful_analyses.append(file_info)
                
                # Affichage court
                is_master = 'master' in wav_file.name.lower()
                icon = "🎯" if is_master else "🎵"
                print(f"{icon} {wav_file.name[:50]:<50} | {duration:6.1f}s | {sample_rate:>6}Hz | {file_info['size_mb']:5.1f}MB")
                
        except Exception as e:
            failed_analyses.append({'name': wav_file.name, 'error': str(e)})
            print(f"❌ {wav_file.name[:50]:<50} | ERREUR: {str(e)[:30]}")
    
    # Résumé global
    if successful_analyses:
        print("\n" + "=" * 50)
        print("📊 RÉSUMÉ DU PROJET")
        print("=" * 50)
        
        durations = [f['duration'] for f in successful_analyses]
        sample_rates = [f['sample_rate'] for f in successful_analyses]
        total_size = sum(f['size_mb'] for f in successful_analyses)
        
        print(f"✅ Fichiers analysés: {len(successful_analyses)}")
        print(f"❌ Fichiers en erreur: {len(failed_analyses)}")
        print(f"⏱️  Durée totale: {sum(durations):.1f}s ({sum(durations)/60:.1f}min)")
        print(f"📏 Durée moyenne: {sum(durations)/len(durations):.1f}s")
        print(f"🎵 Sample rate: {sample_rates[0]}Hz" + (" (cohérent)" if len(set(sample_rates)) == 1 else " (INCOHÉRENT!)"))
        print(f"💾 Taille totale: {total_size:.1f}MB")
        
        # Classification basique
        masters = [f for f in successful_analyses if 'master' in f['name'].lower()]
        stems = [f for f in successful_analyses if 'master' not in f['name'].lower()]
        
        print(f"\n🎯 Masters détectés: {len(masters)}")
        for master in masters:
            print(f"    • {master['name']}")
        
        print(f"🎼 Stems: {len(stems)}")
        
        # Estimation du genre basée sur la durée et taille
        avg_duration = sum(durations) / len(durations)
        avg_size = total_size / len(successful_analyses)
        
        if avg_duration > 300 and avg_size > 100:  # >5min, >100MB
            estimated_genre = "Expérimental/Long"
        elif 60 < avg_duration < 300 and 30 < avg_size < 100:  # 1-5min, 30-100MB
            estimated_genre = "Électronique/Danse"
        elif avg_duration < 60:  # <1min
            estimated_genre = "Samples/Loops"
        else:
            estimated_genre = "Indéterminé"
        
        print(f"\n🎨 Genre estimé: {estimated_genre}")
        print(f"⭐ Complexité: {'Élevée' if len(stems) > 20 else 'Moyenne' if len(stems) > 10 else 'Simple'}")
        
        # Recommandations basiques
        print(f"\n💡 RECOMMANDATIONS:")
        
        if len(masters) == 0:
            print("⚠️  Aucun master détecté - ajoutez un fichier master pour validation")
        elif len(masters) > 1:
            print("⚠️  Plusieurs masters détectés - vérifiez lequel utiliser")
        else:
            print("✅ Master unique détecté - validation possible")
        
        if len(set(sample_rates)) > 1:
            print("⚠️  Sample rates incohérents - normalisez avant mastering")
        
        if avg_size > 150:
            print("📊 Fichiers très volumineux - projet complexe ou haute qualité")
        
        if len(stems) > 30:
            print("🎛️  Beaucoup de stems - organisation recommandée")
    
    else:
        print("\n❌ Aucun fichier analysé avec succès")
    
    return {
        'successful': len(successful_analyses),
        'failed': len(failed_analyses),
        'analyses': successful_analyses
    }

if __name__ == "__main__":
    import sys
    folder = sys.argv[1] if len(sys.argv) > 1 else "."
    quick_audio_summary(folder)