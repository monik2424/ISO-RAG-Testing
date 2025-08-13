from langchain.chains import RetrievalQA
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.embeddings import Embeddings
from typing import Dict, List, Optional, Any
import os

from config import (
    OPENAI_API_KEY, OPENAI_API_BASE, OPENAI_MODEL, 
    DEFAULT_PROMPT_TEMPLATE, DEFAULT_RETRIEVAL_K,
    USE_LOCAL_LLM, POWERINFER_SERVER_URL, POWERINFER_MODEL_NAME,
    POWERINFER_TEMPERATURE, POWERINFER_MAX_TOKENS
)
from vectordb import VectorDB
from powerinfer_llm import create_powerinfer_llm


class QAEngine:
    """
    Question answering engine that uses a language model and vector database retrieval.
    """
    
    def __init__(
        self, 
        embedding_model: Embeddings,
        collection_name: str,
        model_name: Optional[str] = None,
        prompt_template: Optional[str] = None,
        k: Optional[int] = None,
        use_local_llm: Optional[bool] = None
    ):
        """
        Initialize the QA engine.
        
        Args:
            embedding_model (Embeddings): Embedding model for document retrieval
            collection_name (str): Name of the collection to use
            model_name (Optional[str]): Name of the language model to use
            prompt_template (Optional[str]): Custom prompt template
            k (Optional[int]): Number of documents to retrieve
            use_local_llm (Optional[bool]): Whether to use PowerInfer local LLM
        """
        self.embedding_model = embedding_model
        self.collection_name = collection_name
        self.model_name = model_name or OPENAI_MODEL
        self.k = k or DEFAULT_RETRIEVAL_K
        self.use_local_llm = use_local_llm if use_local_llm is not None else USE_LOCAL_LLM
        
        # Initialize language model
        if self.use_local_llm:
            # Use PowerInfer local LLM
            self.llm = create_powerinfer_llm(
                server_url=POWERINFER_SERVER_URL,
                model_name=POWERINFER_MODEL_NAME,
                temperature=POWERINFER_TEMPERATURE,
                max_tokens=POWERINFER_MAX_TOKENS
            )
            print(f"Using PowerInfer local LLM at {POWERINFER_SERVER_URL}")
        else:
            # Use OpenAI ChatGPT
            model_kwargs = {}
            if OPENAI_API_BASE:
                model_kwargs["base_url"] = OPENAI_API_BASE
                
            self.llm = ChatOpenAI(
                model_name=self.model_name,
                temperature=0.4,
                api_key=OPENAI_API_KEY,
                **model_kwargs
            )
            print(f"Using OpenAI model: {self.model_name}")
        
        # Initialize prompt template
        self.prompt = PromptTemplate(
            template=prompt_template or DEFAULT_PROMPT_TEMPLATE,
            input_variables=["context", "question"]
        )
        
        # Initialize vector database
        self.vector_db = VectorDB(embedding_model, collection_name)
        
        # Initialize retrieval chain
        self.qa_chain = self._create_qa_chain()
        
    def _create_qa_chain(self) -> RetrievalQA:
        """
        Create a retrieval QA chain.
        
        Returns:
            RetrievalQA: The retrieval QA chain
        """
        retriever = self.vector_db.get_retriever(k=self.k)
        
        return RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=retriever,
            chain_type_kwargs={"prompt": self.prompt},
            return_source_documents=True
        )
    
    def ask(self, question: str) -> Dict[str, Any]:
        """
        Ask a question and get an answer.
        
        Args:
            question (str): The question to ask
            
        Returns:
            Dict[str, Any]: The answer and source documents
        """
        llm_type = "PowerInfer (Local)" if self.use_local_llm else f"OpenAI ({self.model_name})"
        print(f"Querying collection '{self.collection_name}' with k={self.k}")
        print(f"Using LLM: {llm_type}")
        
        response = self.qa_chain.invoke({"query": question})
        
        # 调试：打印响应的键
        print(f"Response keys: {list(response.keys())}")
        
        # 处理不同的响应格式
        answer_key = None
        if "result" in response:
            answer_key = "result"
        elif "answer" in response:
            answer_key = "answer"
        else:
            # 如果都没有，尝试第一个非source_documents的键
            for key in response.keys():
                if key != "source_documents":
                    answer_key = key
                    break
        
        if not answer_key:
            raise ValueError(f"无法找到答案键，响应键: {list(response.keys())}")
        
        return {
            "answer": response[answer_key],
            "source_documents": response.get("source_documents", [])
        }
    
    def format_response(self, response: Dict[str, Any], show_sources: bool = True) -> str:
        """
        Format the response for display.
        
        Args:
            response (Dict[str, Any]): The response from the ask method
            show_sources (bool): Whether to show source documents
            
        Returns:
            str: Formatted response
        """
        result = f"Answer: {response['answer']}\n"
        
        if show_sources:
            result += "\nSources:\n"
            # 创建一个集合来存储唯一的文档名称
            unique_sources = set()
            
            for doc in response["source_documents"]:
                source_path = doc.metadata.get('source', 'Unknown source')
                # 提取文件名
                filename = os.path.basename(source_path)
                unique_sources.add(filename)
            
            # 按字母顺序输出唯一的文件名
            for i, filename in enumerate(sorted(unique_sources)):
                result += f"[{i+1}] {filename}\n"
        
        return result 