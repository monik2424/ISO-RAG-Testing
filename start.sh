#!/bin/bash

echo "🚀 Starting ChatDocs Smart Document Q&A System..."

# Check if conda is available
if ! command -v conda &> /dev/null; then
    echo "❌ Error: conda command not found. Please ensure Anaconda/Miniconda is installed."
    exit 1
fi

# Check if chatdocs environment exists
if ! conda env list | grep -q chatdocs; then
    echo "❌ Error: chatdocs environment not found. Please run first:"
    echo "   conda create -n chatdocs python=3.10"
    echo "   conda activate chatdocs"
    echo "   pip install -r \"UI Folder/requirements-ui.txt\""
    exit 1
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "❌ Error: .env file not found. Please configure environment variables first."
    echo "   You can refer to .env.example to create .env"
    exit 1
fi

# Get current directory
PROJECT_DIR=$(pwd)

echo "📂 Project Directory: $PROJECT_DIR"

# Start Flask backend
echo "🔧 Starting Flask Backend Service..."
cd "$PROJECT_DIR/UI Folder"

# Start Flask service and get PID
(
    source "$PROJECT_DIR/.env"
    export USE_LOCAL_LLM=false  # Default to OpenAI API
    conda run -n chatdocs python app.py
) &
FLASK_PID=$!

echo "✅ Flask Backend started (PID: $FLASK_PID)"

# Wait for Flask to start
echo "⏳ Waiting for Flask service to start..."
sleep 8

# Check if Flask started successfully
if ! curl -s http://localhost:5000/api/collections > /dev/null; then
    echo "❌ Flask Backend failed to start, please check error messages."
    kill $FLASK_PID 2>/dev/null
    exit 1
fi

echo "✅ Flask Backend started successfully"

# Start React frontend
echo "⚛️  Starting React Frontend..."
cd "$PROJECT_DIR/ui/ui2"

# Check if npm dependencies are installed
if [ ! -d "node_modules" ]; then
    echo "📦 First run, installing npm dependencies..."
    npm install
fi

# Start React service
npm start &
REACT_PID=$!

echo "✅ React Frontend started (PID: $REACT_PID)"

# Wait for React to start
echo "⏳ Waiting for React service to start..."
sleep 15

# Check if React started successfully
if ! curl -s http://localhost:3000 > /dev/null; then
    echo "⚠️  React Frontend might have issues starting, but Flask Backend is running."
else
    echo "✅ React Frontend started successfully"
fi

echo ""
echo "🎉 ChatDocs system started!"
echo ""
echo "📱 Access Addresses:"
echo "   React Modern UI: http://localhost:3000 (Recommended)"
echo "   Flask Simple UI: http://localhost:5000"
echo "   API Interface Docs: http://localhost:5000/api/collections"
echo ""
echo "💡 Usage Tips:"
echo "   1. Select or create a document collection"
echo "   2. Upload PDF/TXT/Markdown documents"
echo "   3. Start intelligent Q&A"
echo ""
echo "🛑 Stop Service: Press Ctrl+C"
echo ""

# Define cleanup function
cleanup() {
    echo ""
    echo "🛑 Stopping services..."
    kill $FLASK_PID 2>/dev/null && echo "✅ Flask Backend stopped"
    kill $REACT_PID 2>/dev/null && echo "✅ React Frontend stopped"
    echo "👋 ChatDocs system shut down"
    exit 0
}

# Capture interrupt signal
trap cleanup INT TERM

# Wait for user interrupt
echo "⌚ System running... (Press Ctrl+C to stop)"
wait