import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# OpenAI API configuration
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
OPENAI_API_BASE = os.environ.get("OPENAI_API_BASE")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-3.5-turbo")

# PowerInfer configuration
USE_LOCAL_LLM = os.environ.get("USE_LOCAL_LLM", "false").lower() == "true"
POWERINFER_SERVER_URL = os.environ.get("POWERINFER_SERVER_URL", "http://localhost:8080")
POWERINFER_MODEL_NAME = os.environ.get("POWERINFER_MODEL_NAME", "bamboo")
POWERINFER_TEMPERATURE = float(os.environ.get("POWERINFER_TEMPERATURE", "0.4"))
POWERINFER_MAX_TOKENS = int(os.environ.get("POWERINFER_MAX_TOKENS", "512"))

# Device configuration (for embedding model)
DEVICE = os.environ.get("DEVICE", "cpu")

# Vector database configuration
VECTOR_DB_PATH = os.environ.get("VECTOR_DB_PATH", "./db")

# Default prompt template
DEFAULT_PROMPT_TEMPLATE = """
You are an AI assistant hired by xxx to answer users' or potentials users' questions about documents.
Your job is to provide clear, engaging, and comprehensive answers to users' questions about xxx's documentation.

Please follow these guidelines:
1. Don't make things up—say "I don't know" if the answer isn't in the context.
2.


Context:
{context}

Question: {question}

Answer:
"""

# Retrieval configuration
DEFAULT_RETRIEVAL_K = int(os.environ.get("DEFAULT_RETRIEVAL_K", "3"))
CHUNK_SIZE = int(os.environ.get("CHUNK_SIZE", "1000"))
CHUNK_OVERLAP = int(os.environ.get("CHUNK_OVERLAP", "200"))

DEFAULT_COLLECTION = os.environ.get("DEFAULT_COLLECTION", "testdocs") 