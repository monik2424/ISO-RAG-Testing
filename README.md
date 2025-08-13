# ChatDocs - Intelligent Document Q&A System

A powerful document-based question-answering system that supports both OpenAI models and local PowerInfer LLMs for fast, private inference.

## ✨ Core Features

- **🚀 Local LLM Support**: Fast local inference with PowerInfer (recommended)
- **☁️ OpenAI Integration**: Supports ChatGPT models as a fallback
- **📄 Multi-format Support**: PDF, TXT, and Markdown documents
- **🔍 Smart Retrieval**: Uses BGE embedding models for semantic document retrieval
- **🌐 Dual UI Interface**: Simple Flask UI + Modern React UI
- **⚡ High Performance**: Sparse activation optimized for consumer GPUs
- **💬 Chat Management**: Multi-chat windows, collection management, file upload

## 🎯 System Architecture

```
├── Backend Service (Flask API) - Port 5000
├── React Modern UI - Port 3000  
├── Flask Simple UI - Port 5000
├── Vector Database (ChromaDB)
├── LLM Service (OpenAI API / PowerInfer)
└── Embedding Model (BGE)
```

## 🚀 Full Run Guide

### 1. Environment Preparation

Ensure the following are installed:
- Python 3.10+
- Node.js 16+ (for React UI)
- Conda/Miniconda

### 2. Create and Activate Conda Environment

```bash
# Create dedicated environment
conda create -n chatdocs python=3.10
conda activate chatdocs
```

### 3. Install Python Dependencies

```bash
# Navigate to project directory
cd /path/to/ChatBot

# Install UI dependencies (recommended)
pip install -r "UI Folder/requirements-ui.txt"

# Or install basic dependencies
pip install -r requirements.txt
```

### 4. Environment Variables Configuration

Create a `.env` file:

```bash
# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_API_BASE=https://api.chatanywhere.org/v1
OPENAI_MODEL=gpt-3.5-turbo

# PowerInfer Local LLM Configuration
USE_LOCAL_LLM=false  # Set to true to use local LLM
POWERINFER_SERVER_URL=http://localhost:8080
POWERINFER_MODEL_NAME=bamboo
POWERINFER_TEMPERATURE=0.4
POWERINFER_MAX_TOKENS=512

# Embedding Model Configuration
DEVICE=cpu  # Set to cuda if GPU is available

# Vector Database Configuration
VECTOR_DB_PATH=./db
DEFAULT_COLLECTION=testdocs

# Document Processing Configuration
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
DEFAULT_RETRIEVAL_K=3
```

### 5. Launching the System

First, verify the environment
```
./test_system.sh
```

#### Method One: Quick Script Launch
```

chmod +x start.sh
./start.sh
```

#### Method Two: React Modern UI (Recommended)

**Terminal 1 - Start Flask Backend**:
```bash
conda activate chatdocs
cd /path/to/ChatBot
source .env  # Load environment variables
cd "UI Folder"
python app.py
```

**Terminal 2 - Start React Frontend**:
```bash
cd /path/to/ChatBot/ui/ui2
npm install  # Install dependencies on first run
npm start
```

Access addresses:
- **React UI**: http://localhost:3000 (Recommended)
- **API Endpoint**: http://localhost:5000/api/*

#### Method Three: Flask Simple UI

```bash
conda activate chatdocs
cd /path/to/ChatBot
source .env
cd "UI Folder" 
python app.py
```

Access address: http://localhost:5000

### 6. Installation Verification

Test API connection:
```bash
# Check collection list
curl http://localhost:5000/api/collections

# Test Q&A functionality
curl -X POST http://localhost:5000/api/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is artificial intelligence?", "collection": "testdocs"}'
```

Test command line functionality:
```bash
conda activate chatdocs
python chatdocs.py ask --collection testdocs --question "Test question"
```

## 🎮 Usage Guide

### Web UI Usage

1. **Select Interface**:
   - React UI (http://localhost:3000): Feature-rich, supports multi-chat, collection management
   - Flask UI (http://localhost:5000): Simple and easy to use, quick to get started

2. **Document Upload**:
   - Supports PDF, TXT, Markdown formats
   - Can select existing collections or create new ones
   - Supports batch upload

3. **Intelligent Q&A**:
   - Enter questions to get document-based answers
   - Answers include source document references
   - Supports contextual understanding

### Command Line Usage

```bash
# Activate environment
conda activate chatdocs

# Import documents
python chatdocs.py import --path docs/input/ --collection my_docs

# Q&A mode
python chatdocs.py ask --collection my_docs --question "Your question"

# Interactive mode
python chatdocs.py interactive --collection my_docs

# Manage collections
python chatdocs.py list                    # List all collections
python chatdocs.py delete --collection name # Delete collection
```

## 🔧 Advanced Configuration

### PowerInfer Local LLM Setup

1. **Configure PowerInfer Server** (Optional):
```bash
# Modify .env file
USE_LOCAL_LLM=true
POWERINFER_SERVER_URL=http://localhost:8080
```

2. **Start PowerInfer Server**:
```bash
# Refer to setup instructions in PowerInfer/ directory
# PowerInfer server needs to be running on port 8080
```

### GPU Acceleration

If GPU is available:
```bash
# Modify .env file
DEVICE=cuda 

else:
DEVICE=cpu
```

### Custom Embedding Model

```bash
# Modify embedding model configuration in config.py
EMBEDDING_MODEL_NAME = "BAAI/bge-large-en-v1.5"
```

## 📊 System Monitoring

### Running Status Check

```bash
# Check port usage
netstat -tlnp | grep 5000  # Flask Backend
netstat -tlnp | grep 3000  # React Frontend
netstat -tlnp | grep 8080  # PowerInfer (if used)

# Check processes
ps aux | grep "python app.py"     # Flask process
ps aux | grep "react-scripts"     # React process
```

### Log Analysis

Flask backend logs show:
- API request response status
- Document upload processing
- LLM call and response times
- Error messages and debugging information

## 🚨 Troubleshooting

```
./test_system.sh
```

if not solved, then ask ai.

### PowerInfer Related Issues

- **404 Error**: Server busy, system retries automatically
- **Connection Failed**: Check if PowerInfer server is running on port 8080
- **CUDA Out of Memory**: Use smaller context or quantized models

### Performance Optimization

- LangChain warnings are normal and do not affect functionality
- Set `DEVICE=cuda` for faster embedding processing (if GPU available)
- Adjust `CHUNK_SIZE` and `DEFAULT_RETRIEVAL_K` to optimize retrieval performance

## 📁 Project Structure

```
ChatBot/
├── README.md                    # This file
├── .env                        # Environment variables configuration
├── .env.example               # Environment variables template
├── requirements.txt           # Basic Python dependencies
├── config.py                  # System configuration
├── chatdocs.py               # Command-line tool
├── qa.py                     # Q&A core logic
├── vectordb.py               # Vector database operations
├── embeddings.py             # Embedding model
├── powerinfer_llm.py         # PowerInfer integration
├── UI Folder/                # Flask Simple UI
│   ├── app.py               # Flask application main file
│   ├── requirements-ui.txt  # UI dependencies
│   └── README.md           # UI instructions
├── ui/ui2/                   # React Modern UI
│   ├── package.json        # Node.js dependencies
│   ├── src/                # React source code
│   └── public/             # Static resources
├── db/                      # Vector database storage
├── docs/                    # Document storage
└── PowerInfer/             # PowerInfer LLM (Optional)
```


### Main API Endpoints

- `GET /api/collections` - Get all collections
- `POST /api/collections` - Create a new collection
- `DELETE /api/collections/{name}` - Delete a collection
- `POST /api/upload` - Upload documents
- `POST /api/ask` - Q&A interface

For detailed API documentation, please refer to `UI Folder/README.md`

## 🤝 Contribution Guide

Welcome to submit Issues and Pull Requests!

## 📄 License

This project is licensed under the MIT License. 