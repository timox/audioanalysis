#!/bin/bash
echo "🚀 Lancement du Dashboard Audio Analysis"
echo "================================="
echo "📊 Ouverture dans votre navigateur..."
echo "🔗 URL: http://localhost:8501"
echo "⏹️  Pour arrêter: Ctrl+C"
echo ""

# Lancement du dashboard Streamlit
streamlit run audio_dashboard.py --server.port 8501 --server.address localhost