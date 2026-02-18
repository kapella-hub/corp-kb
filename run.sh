#!/bin/bash
# Quick start script for hackathon demo

echo "🚀 Starting Corporate Knowledge Base..."

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    echo "📥 Installing dependencies..."
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

# Check if data is ingested
if [ ! -d "chroma_db" ]; then
    echo "📄 Ingesting documents..."
    python ingest.py
fi

# Start API in background
echo "🔌 Starting API..."
python api.py &
API_PID=$!

# Wait for API to start
sleep 3

# Start Streamlit
echo "🎨 Starting UI..."
streamlit run app.py

# Cleanup on exit
trap "kill $API_PID" EXIT
