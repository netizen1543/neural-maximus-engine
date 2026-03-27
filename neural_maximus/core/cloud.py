"""
Neural Maximus Engine - Cloud Client
Support for MiniMax, Groq, OpenAI, etc.
"""

import httpx
from typing import Optional, Generator

class CloudClient:
    """Cloud API Client with auto-fallback"""
    
    PROVIDERS = {
        "minimax": {
            "base_url": "https://api.minimax.chat/v1",
            "model": "abab6.5s-chat"
        },
        "groq": {
            "base_url": "https://api.groq.com/openai/v1",
            "model": "llama-3.1-8b-instant"
        },
        "openai": {
            "base_url": "https://api.openai.com/v1",
            "model": "gpt-3.5-turbo"
        }
    }
    
    def __init__(self, config: dict):
        self.config = config.get("cloud", {})
        self.provider = self.config.get("provider", "minimax")
        self.api_key = self.config.get("api_key", "")
        self.base_url = self.config.get("base_url") or self.PROVIDERS.get(self.provider, {}).get("base_url", "")
        self.model = self.config.get("model") or self.PROVIDERS.get(self.provider, {}).get("model", "")
        self.fallback = self.config.get("fallback", True)
        
    def _headers(self) -> dict:
        if self.provider == "minimax":
            return {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def generate(self, prompt: str, stream: bool = False, **kwargs) -> str:
        """Generate via cloud API"""
        messages = [{"role": "user", "content": prompt}]
        return self.chat(messages, stream, **kwargs)
    
    def chat(self, messages: list, stream: bool = False, **kwargs) -> str:
        """Chat via cloud API"""
        url = f"{self.base_url}/chat/completions"
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": kwargs.get("temperature", 0.7),
            "max_tokens": kwargs.get("max_tokens", 1024),
            "stream": stream
        }
        
        try:
            with httpx.Client(timeout=60.0) as client:
                resp = client.post(url, headers=self._headers(), json=payload)
                resp.raise_for_status()
                data = resp.json()
                return data["choices"][0]["message"]["content"]
        except Exception as e:
            if self.fallback:
                print(f"Cloud error: {e}, trying fallback...")
                return self._fallback(messages)
            raise
    
    def _fallback(self, messages: list) -> str:
        """Try fallback providers"""
        for provider, cfg in self.PROVIDERS.items():
            if provider == self.provider:
                continue
            # Would need API keys for other providers
            print(f"Fallback to {provider} not configured")
        return "Error: Cloud API unavailable. Switch to local mode."