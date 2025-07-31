# ChatDocs - Document Chat System with PowerInfer Integration

A powerful document-based question-answering system that supports both OpenAI models and **local PowerInfer LLMs** for fast, private inference.

## ✨ Features

- **🚀 Local LLM Support**: Fast inference with PowerInfer (recommended)
- **☁️ OpenAI Fallback**: Support for ChatGPT models
- **📄 Multi-format**: PDF, TXT, and Markdown documents
- **🔍 Smart Search**: BGE embeddings for semantic document retrieval
- **🌐 Web Interface**: User-friendly chat interface
- **⚡ Performance**: Optimized for consumer GPUs with sparse activation

## 🚀 Quick Start

### 1. Setup Environment
```bash
conda create -n chatdocs python=3.10
conda activate chatdocs
pip install -r requirements.txt
```

### 2. PowerInfer Setup (Recommended for Local LLM)
```bash
# Set environment for local LLM
export USE_LOCAL_LLM=true
export POWERINFER_SERVER_URL=http://localhost:8080

# PowerInfer should be running on port 8080
# See PowerInfer/ directory for setup instructions
```

### 3. Basic Usage
```bash
# Import documents
python chatdocs.py import --path docs/input/ --collection testdocs

# Ask questions using local PowerInfer LLM
python chatdocs.py ask --collection testdocs --question "Does the cost of energy contribute to unaffordable housing and results in homelessness in N.W.T.?"

# Interactive mode with PowerInfer
python chatdocs.py interactive --collection testdocs

# Web interface
cd "UI Folder" && python app.py
# Open http://localhost:5000
```


## ⚙️ Configuration

Create `.env` file:
```bash
# PowerInfer Local LLM (Default)
USE_LOCAL_LLM=true
POWERINFER_SERVER_URL=http://localhost:8080
POWERINFER_MODEL_NAME=bamboo
POWERINFER_TEMPERATURE=0.4
POWERINFER_MAX_TOKENS=512

# OpenAI Fallback (Optional)
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-3.5-turbo

# Other settings
DEVICE=cpu
VECTOR_DB_PATH=./db
DEFAULT_RETRIEVAL_K=3
```

## 💬 Commands

```bash
# Import documents
python chatdocs.py import --path <path> --type <pdf|txt|md> --collection <name>

# Ask questions (uses PowerInfer if configured)
python chatdocs.py ask --question "Your question" --collection <name>

# Interactive chat
python chatdocs.py interactive --collection <name>

# Manage collections
python chatdocs.py list
python chatdocs.py delete --collection <name>
```

## 📁 Supported Formats
- PDF (.pdf) 
- Markdown (.md, .markdown)
- Plain text (.txt)

## 🔧 PowerInfer vs OpenAI

| Feature | PowerInfer (Local) | OpenAI (Cloud) |
|---------|-------------------|----------------|
| **Privacy** | ✅ 100% Local | ❌ Data sent to OpenAI |
| **Cost** | ✅ Free after setup | ❌ Pay per API call |
| **Speed** | ✅ Fast with GPU | ⚡ Variable |
| **Setup** | ⚠️ Requires model download | ✅ Just API key |
| **Offline** | ✅ Works offline | ❌ Requires internet |

## 🚨 Troubleshooting

**PowerInfer Issues:**
- `404 Error`: Server busy, system retries automatically
- `Connection Failed`: Check PowerInfer server on port 8080
- `CUDA Out of Memory`: Use smaller context or quantized models

**General:**
- LangChain warnings are normal and don't affect functionality
- Set `DEVICE=cuda` for faster embedding processing (if GPU available) 