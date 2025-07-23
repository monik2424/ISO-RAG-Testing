from langchain.embeddings import HuggingFaceBgeEmbeddings
from config import DEVICE


def get_embedding_model():
    """
    Initialize and return a BGE embedding model.
    
    Returns:
        HuggingFaceBgeEmbeddings: The initialized embedding model
    """
    print("Loading BGE embedding model...")
    model_kwargs = {'device': DEVICE}
    encode_kwargs = {'normalize_embeddings': True, 'show_progress_bar': True}
    
    return HuggingFaceBgeEmbeddings(
        model_name="BAAI/bge-base-en",
        model_kwargs=model_kwargs,
        encode_kwargs=encode_kwargs
    ) 