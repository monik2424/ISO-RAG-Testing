"""
PowerInfer LLM wrapper for LangChain integration.
"""

import json
import requests
from typing import List, Optional, Any
from langchain.llms.base import LLM
from langchain.callbacks.manager import CallbackManagerForLLMRun
from pydantic import Field


class PowerInferLLM(LLM):
    """PowerInfer local LLM wrapper for LangChain."""
    
    server_url: str = Field(default="http://localhost:8080")
    model_name: str = Field(default="bamboo")
    temperature: float = Field(default=0.4)
    max_tokens: int = Field(default=512)
    timeout: int = Field(default=120)
    max_retries: int = Field(default=3)
    
    @property
    def _llm_type(self) -> str:
        return "powerinfer"
    
    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> str:
        """Call PowerInfer server with retry logic."""
        import time
        
        for attempt in range(self.max_retries):
            try:
                # Wait a bit if this is a retry
                if attempt > 0:
                    time.sleep(2 ** attempt)  # Exponential backoff
                
                payload = {
                    "prompt": prompt,
                    "n_predict": kwargs.get("max_tokens", self.max_tokens),
                    "temperature": kwargs.get("temperature", self.temperature),
                    "stop": stop or [],
                    "stream": False
                }
                
                response = requests.post(
                    f"{self.server_url}/completion",
                    json=payload,
                    timeout=self.timeout,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result.get("content", "").strip()
                elif response.status_code == 404:
                    if attempt < self.max_retries - 1:
                        print(f"PowerInfer server busy, retrying... (attempt {attempt + 1})")
                        continue
                    else:
                        raise Exception("PowerInfer server unavailable after retries")
                else:
                    raise Exception(f"PowerInfer error: {response.status_code} - {response.text}")
                    
            except requests.exceptions.Timeout:
                if attempt < self.max_retries - 1:
                    print(f"PowerInfer request timeout, retrying... (attempt {attempt + 1})")
                    continue
                else:
                    raise Exception("PowerInfer server timeout after retries")
            except requests.exceptions.RequestException as e:
                if attempt < self.max_retries - 1:
                    print(f"PowerInfer connection error, retrying... (attempt {attempt + 1})")
                    continue
                else:
                    raise Exception(f"PowerInfer connection failed: {e}")
        
        raise Exception("PowerInfer request failed after all retries")


def create_powerinfer_llm(server_url="http://localhost:8080", **kwargs):
    """Create PowerInfer LLM instance."""
    return PowerInferLLM(server_url=server_url, **kwargs)
 