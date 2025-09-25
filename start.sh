#!/bin/bash

# RAG Chatbot Startup Script
# This script ensures the virtual environment is activated and runs the application

echo "🚀 Starting RAG Chatbot..."

# Check if we're in the project directory
if [ ! -f "app.py" ]; then
    echo "❌ Error: app.py not found. Please run this script from the project directory."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Error: Virtual environment not found. Please run 'python3 -m venv venv' first."
    exit 1
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if GEMINI_API_KEY is set
if [ -z "$GEMINI_API_KEY" ]; then
    echo "⚠️  Warning: GEMINI_API_KEY environment variable not set."
    echo "   You can either:"
    echo "   1. Set it now: export GEMINI_API_KEY='your_api_key_here'"
    echo "   2. Enter it in the Streamlit UI when the app starts"
    echo ""
fi

# Find an available port
PORT=5000
while lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1; do
    echo "🔍 Port $PORT is busy, trying $((PORT+1))..."
    PORT=$((PORT+1))
    if [ $PORT -gt 5010 ]; then
        echo "❌ Error: Could not find an available port between 5000-5010"
        exit 1
    fi
done

echo "🌟 Starting application on port $PORT..."
echo "📱 Open your browser to: http://localhost:$PORT"
echo ""
echo "💡 Tip: Press Ctrl+C to stop the application"
echo ""

# Run the application
streamlit run app.py --server.port $PORT