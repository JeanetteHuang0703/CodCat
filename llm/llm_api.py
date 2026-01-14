"""
LLM API Client
==============

OpenAI-compatible LLM client for consensus code analysis.
"""

import httpx
from typing import Dict, List, Optional, Any
from .prompts import get_consensus_analysis_prompt


class LLMClient:
    """
    OpenAI-compatible LLM API client.
    
    Supports:
    - OpenAI GPT models
    - Moonshot/Kimi API
    - DeepSeek API
    - Any OpenAI-compatible endpoint
    """
    
    def __init__(self, config: Dict):
        """
        Initialize the LLM client.
        
        Args:
            config: Configuration dictionary containing:
                - llm.api_key: API key
                - llm.base_url: API endpoint URL
                - llm.model: Model name
                - llm.temperature: Sampling temperature
        """
        llm_config = config.get('llm', {})
        
        self.api_key: str = llm_config.get('api_key', '')
        self.base_url: str = llm_config.get('base_url', 'https://api.openai.com/v1')
        self.model: str = llm_config.get('model', 'gpt-4')
        self.temperature: float = llm_config.get('temperature', 0.3)
        self.max_tokens: int = llm_config.get('max_tokens', 4096)
        self.timeout: int = llm_config.get('timeout', 120)
        
        # Normalize base URL
        self.base_url = self.base_url.rstrip('/')
        if not self.base_url.endswith('/v1'):
            if '/v1' not in self.base_url:
                self.base_url = f"{self.base_url}/v1"
    
    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Send a chat completion request to the LLM.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Override default temperature
            max_tokens: Override default max tokens
        
        Returns:
            Generated response text
        
        Raises:
            Exception: If API call fails
        """
        if not self.api_key:
            raise ValueError("API key not configured")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature or self.temperature,
            "max_tokens": max_tokens or self.max_tokens
        }
        
        endpoint = f"{self.base_url}/chat/completions"
        
        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(
                    endpoint,
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                
                data = response.json()
                return data['choices'][0]['message']['content']
                
        except httpx.HTTPStatusError as e:
            raise Exception(f"API request failed: {e.response.status_code} - {e.response.text}")
        except Exception as e:
            raise Exception(f"LLM API error: {str(e)}")
    
    def analyze_consensus_modification(
        self,
        analysis_data: Dict[str, Any]
    ) -> str:
        """
        Analyze a blockchain project and suggest consensus modifications.
        
        Args:
            analysis_data: Dictionary containing:
                - project_type: Type of blockchain project
                - consensus_algorithm: Detected consensus algorithm
                - key_files: Important consensus files
                - interfaces: Key interfaces
                - entry_points: Constructor functions
                - log_locations: Files with logging
                - loc_stats: Lines of code statistics
                - depth_stats: Code depth statistics
        
        Returns:
            Detailed modification guide from LLM
        """
        prompt = get_consensus_analysis_prompt(analysis_data)
        
        messages = [
            {
                "role": "system",
                "content": self._get_system_prompt()
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
        
        return self.chat(messages)
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for consensus analysis."""
        return """You are an expert blockchain engineer specializing in consensus mechanisms.

Your expertise includes:
- Ethereum (Ethash, Clique, Casper FFG, Beacon Chain)
- Tendermint/CometBFT
- Hyperledger Fabric (Raft, Kafka)
- Cosmos SDK staking
- Polkadot/Substrate consensus
- General BFT protocols (PBFT, HotStuff)
- Proof of Work, Proof of Stake, DPoS

When analyzing code:
1. Identify critical consensus components
2. Explain modification points clearly
3. Provide specific file paths and function names
4. Suggest safe modification approaches
5. Warn about potential risks
6. Include testing recommendations

Respond in a structured format with clear sections.
Use code examples where helpful.
Be precise and practical in your recommendations."""
    
    def is_configured(self) -> bool:
        """Check if the LLM client is properly configured."""
        return bool(self.api_key and self.base_url and self.model)
    
    def test_connection(self) -> bool:
        """Test the API connection with a simple request."""
        try:
            response = self.chat([
                {"role": "user", "content": "Hello"}
            ], max_tokens=10)
            return bool(response)
        except Exception:
            return False
