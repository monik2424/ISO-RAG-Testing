from langchain_huggingface import HuggingFaceEmbeddings
from config import DEVICE


def get_embedding_model():
    """
    Initialize and return a BGE embedding model.
    
    Returns:
        HuggingFaceEmbeddings: The initialized embedding model
    """
    print("Loading BGE embedding model...")
    
    # Use CPU to avoid device issues
    model_kwargs = {'device': 'cpu'}
    encode_kwargs = {'normalize_embeddings': True}
    
    return HuggingFaceEmbeddings(
        model_name="BAAI/bge-base-en",
        model_kwargs=model_kwargs,
        encode_kwargs=encode_kwargs
    ) 