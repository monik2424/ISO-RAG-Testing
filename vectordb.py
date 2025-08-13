import os
import chromadb
import re
import markdown
from typing import List
from langchain_community.document_loaders import DirectoryLoader, TextLoader, PyPDFium2Loader
from langchain_core.embeddings import Embeddings
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from config import VECTOR_DB_PATH, CHUNK_SIZE, CHUNK_OVERLAP


class MarkdownLoader:
    """Lightweight markdown loader that doesn't require unstructured"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
    
    def load(self) -> List[Document]:
        """Load markdown file and convert to Document"""
        with open(self.file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Convert markdown to plain text for better processing
        md = markdown.Markdown()
        text_content = md.convert(content)
        
        # Remove HTML tags if any
        text_content = re.sub('<[^<]+?>', '', text_content)
        
        return [Document(
            page_content=text_content,
            metadata={"source": self.file_path}
        )]


class VectorDB:
    """
    A wrapper class for Chroma vector database operations.
    Optimized version without heavy dependencies.
    """
    
    def __init__(self, embedding_fn: Embeddings, collection_name: str):
        """
        Initialize the VectorDB with an embedding function and collection name.
        
        Args:
            embedding_fn (Embeddings): The embedding function to use
            collection_name (str): The name of the collection
        """
        self.embedding = embedding_fn
        self.collection_name = collection_name
        self.client = chromadb.PersistentClient(path=VECTOR_DB_PATH)
        self.vectordb = Chroma(
            embedding_function=embedding_fn,
            client=self.client,
            collection_name=collection_name
        )
    
    def get_retriever(self, k: int = 3) -> BaseRetriever:
        """
        Get a retriever for the vector database.
        
        Args:
            k (int): Number of documents to retrieve
            
        Returns:
            BaseRetriever: A retriever for the vector database
        """
        return self.vectordb.as_retriever(search_kwargs={"k": k})
    
    def load_pdfs(self, path: str) -> List[Document]:
        """
        Load PDF documents from a directory.
        
        Args:
            path (str): Path to the directory containing PDF files
            
        Returns:
            List[Document]: List of loaded documents
        """
        loader = DirectoryLoader(path, glob="./*.pdf", loader_cls=PyPDFium2Loader)
        return loader.load()
    
    def load_texts(self, path: str) -> List[Document]:
        """
        Load text documents from a directory.
        
        Args:
            path (str): Path to the directory containing text files
            
        Returns:
            List[Document]: List of loaded documents
        """
        loader = DirectoryLoader(path, glob="./*.txt", loader_cls=TextLoader)
        return loader.load()
    
    def load_markdown(self, path: str) -> List[Document]:
        """
        Load markdown documents from a directory using lightweight loader.
        
        Args:
            path (str): Path to the directory containing markdown files
            
        Returns:
            List[Document]: List of loaded documents
        """
        documents = []
        for filename in os.listdir(path):
            if filename.endswith('.md'):
                file_path = os.path.join(path, filename)
                loader = MarkdownLoader(file_path)
                documents.extend(loader.load())
        return documents
    
    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        Split documents into chunks.
        
        Args:
            documents (List[Document]): List of documents to split
            
        Returns:
            List[Document]: List of document chunks
        """
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE, 
            chunk_overlap=CHUNK_OVERLAP
        )
        return text_splitter.split_documents(documents)
    
    def import_documents(self, path: str, doc_type: str, split_docs: bool = True) -> None:
        """
        Import documents into the vector database.
        
        Args:
            path (str): Path to the directory containing documents
            doc_type (str): Type of documents ('pdf', 'txt', or 'md')
            split_docs (bool): Whether to split documents into chunks
        """
        print(f"Importing {doc_type} documents from {path} to collection {self.collection_name}")
        
        # Load documents based on type
        if doc_type == "pdf":
            docs = self.load_pdfs(path)
            print(f"Loaded {len(docs)} PDF documents")
        elif doc_type == "txt":
            docs = self.load_texts(path)
            print(f"Loaded {len(docs)} text documents")
        elif doc_type == "md":
            docs = self.load_markdown(path)
            print(f"Loaded {len(docs)} markdown documents")
        else:
            raise ValueError(f"Invalid document type: {doc_type}")
        
        if not docs:
            print("No documents found!")
            return
        
        # Split documents if requested
        if split_docs:
            docs = self.split_documents(docs)
            print(f"Split into {len(docs)} chunks")
        
        # Add documents to vector database
        Chroma.from_documents(
            documents=docs,
            embedding=self.embedding,
            client=self.client,
            collection_name=self.collection_name
        )
        
        print(f"Successfully added documents to collection {self.collection_name}")
    
    @classmethod
    def list_collections(cls) -> List[str]:
        """
        List all available collections in the vector database.
        
        Returns:
            List[str]: List of collection names
        """
        client = chromadb.PersistentClient(path=VECTOR_DB_PATH)
        return [col.name for col in client.list_collections()]
    
    @classmethod
    def delete_collection(cls, collection_name: str) -> None:
        """
        Delete a collection from the vector database.
        
        Args:
            collection_name (str): Name of the collection to delete
        """
        client = chromadb.PersistentClient(path=VECTOR_DB_PATH)
        client.delete_collection(collection_name)
        print(f"Collection {collection_name} deleted") 