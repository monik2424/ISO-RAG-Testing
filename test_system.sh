#!/bin/bash

echo "🧪 ChatDocs System Test Script"
echo "=========================="

# Check conda environment
echo "1. Checking conda environment..."
if conda env list | grep -q chatdocs; then
    echo "✅ chatdocs environment exists"
else
    echo "❌ chatdocs environment does not exist"
    exit 1
fi

# Check .env file
echo "2. Checking environment configuration..."
if [ -f ".env" ]; then
    echo "✅ .env file exists"
else
    echo "❌ .env file not found, please configure environment variables first."
    exit 1
fi

# Check Python dependencies
echo "3. Checking Python dependencies..."
conda activate chatdocs
if python -c "import flask_cors" 2>/dev/null; then
    echo "✅ Python dependencies are complete"
else
    echo "❌ Missing Python dependencies, please run:"
    echo "   conda activate chatdocs"
    echo "   pip install -r \"UI Folder/requirements-ui.txt\""
    exit 1
fi

# Check Node.js dependencies
echo "4. Checking Node.js dependencies..."
if [ -d "ui/ui2/node_modules" ]; then
    echo "✅ Node.js dependencies installed"
else
    echo "⚠️  Node.js dependencies not installed, will be installed automatically on first run."
fi

# Test command line functionality
echo "5. Testing command line functionality..."
if python chatdocs.py list 2>/dev/null; then
    echo "✅ Command line functionality is normal"
else
    echo "❌ Command line functionality is abnormal"
    exit 1
fi

echo ""
echo "🎉 System check complete! All components are normal."
echo "💡 You can now run ./start.sh to launch the system."
