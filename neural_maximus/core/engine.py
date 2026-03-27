"""
Neural Maximus Engine - Core Engine
"""

import yaml
from pathlib import Path
from typing import Optional, Generator, Dict, Any
from .model import ModelManager
from .cloud import CloudClient

class NeuralMaximus:
    """Neural Maximus AI Engine"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
        self.mode = self.config.get("mode", "local")
        self.model: Optional[ModelManager] = None
        self.cloud: Optional[CloudClient] = None
        
    def _load_config(self, path: str) -> dict:
        config_file = Path(path)
        if config_file.exists():
            with open(config_file) as f:
                return yaml.safe_load(f)
        return self._default_config()
    
    def _default_config(self) -> dict:
        return {
            "mode": "local",
            "model": {
                "name": "Qwen/Qwen2.5-0.5B-Instruct-GGUF",
                "file": "qwen2.5-0.5b-instruct-q4_k_m.gguf",
                "context_length": 2048,
                "gpu_layers": 0,
                "threads": 2
            },
            "generation": {
                "temperature": 0.7,
                "max_tokens": 1024
            },
            "system_prompt": "Tu es Neural Maximus, un assistant IA."
        }
    
    def initialize(self):
        """Initialize the engine"""
        if self.mode == "local":
            self.model = ModelManager(self.config)
            self.model.load()
        elif self.mode == "cloud":
            self.cloud = CloudClient(self.config)
        print(f"Neural Maximus Engine initialized ({self.mode} mode)")
    
    def generate(self, prompt: str, stream: bool = False, **kwargs) -> str:
        """Generate response"""
        if self.mode == "local" and self.model:
            return self.model.generate(prompt, stream, **kwargs)
        elif self.mode == "cloud" and self.cloud:
            return self.cloud.generate(prompt, stream, **kwargs)
        raise RuntimeError("Engine not initialized")
    
    def chat(self, messages: list, stream: bool = False, **kwargs) -> str:
        """Chat with messages"""
        if self.mode == "local" and self.model:
            return self.model.chat(messages, stream, **kwargs)
        elif self.mode == "cloud" and self.cloud:
            return self.cloud.chat(messages, stream, **kwargs)
        raise RuntimeError("Engine not initialized")
    
    def switch_mode(self, mode: str):
        """Switch between local and cloud mode"""
        if mode == self.mode:
            return
        self.mode = mode
        if mode == "local":
            if not self.model:
                self.model = ModelManager(self.config)
                self.model.load()
            self.cloud = None
        elif mode == "cloud":
            if not self.cloud:
                self.cloud = CloudClient(self.config)
            self.model = None
        print(f"Switched to {mode} mode")