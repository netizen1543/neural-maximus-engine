"""
Neural Maximus Engine - Model Manager
Optimized for 2GB RAM
"""

import os
from pathlib import Path
from typing import Optional, Generator

try:
    from llama_cpp import Llama
    LLAMA_OK = True
except ImportError:
    LLAMA_OK = False

class ModelManager:
    """Local Model Manager - Optimized for low memory"""
    
    def __init__(self, config: dict):
        self.config = config
        self.model_config = config.get("model", {})
        self.gen_config = config.get("generation", {})
        self.memory_config = config.get("memory", {})
        self.llm: Optional[Llama] = None
        self.model_path = self._get_model_path()
        
    def _get_model_path(self) -> Path:
        models_dir = Path(__file__).parent.parent.parent / "models"
        models_dir.mkdir(exist_ok=True)
        return models_dir / self.model_config.get("file", "model.gguf")
    
    def download(self) -> Path:
        """Download model from HuggingFace"""
        if self.model_path.exists():
            print(f"Model exists: {self.model_path}")
            return self.model_path
        
        from huggingface_hub import hf_hub_download
        
        print(f"Downloading {self.model_config['name']}...")
        path = hf_hub_download(
            repo_id=self.model_config["name"],
            filename=self.model_config["file"],
            local_dir=self.model_path.parent
        )
        print(f"Downloaded to: {path}")
        return Path(path)
    
    def load(self):
        """Load model with memory optimization"""
        if not LLAMA_OK:
            raise RuntimeError("Install llama-cpp-python: pip install llama-cpp-python")
        
        if not self.model_path.exists():
            self.download()
        
        print(f"Loading model (optimized for 2GB RAM)...")
        
        # Memory-optimized settings
        self.llm = Llama(
            model_path=str(self.model_path),
            n_ctx=self.model_config.get("context_length", 2048),
            n_gpu_layers=self.model_config.get("gpu_layers", 0),
            n_threads=self.model_config.get("threads", 2),
            n_batch=self.model_config.get("batch_size", 256),
            use_mmap=self.memory_config.get("mmap", True),
            use_mlock=self.memory_config.get("mlock", False),
            verbose=False
        )
        print("Model loaded!")
    
    def format_prompt(self, user: str, system: str = None) -> str:
        """Format for Qwen/ChatML"""
        sys = system or self.config.get("system_prompt", "You are Neural Maximus.")
        return f"<|im_start|>system\n{sys}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n"
    
    def generate(self, prompt: str, stream: bool = False, **kwargs) -> str | Generator:
        """Generate response"""
        if not self.llm:
            self.load()
        
        cfg = {**self.gen_config, **kwargs}
        full_prompt = self.format_prompt(prompt)
        
        if stream:
            return self._stream(full_prompt, cfg)
        
        out = self.llm(
            full_prompt,
            max_tokens=cfg.get("max_tokens", 1024),
            temperature=cfg.get("temperature", 0.7),
            top_p=cfg.get("top_p", 0.9),
            top_k=cfg.get("top_k", 40),
            repeat_penalty=cfg.get("repeat_penalty", 1.1),
            stop=["<|im_end|>", "<|endoftext|>"]
        )
        return out["choices"][0]["text"].strip()
    
    def _stream(self, prompt: str, cfg: dict) -> Generator:
        """Stream response"""
        for chunk in self.llm(
            prompt,
            max_tokens=cfg.get("max_tokens", 1024),
            temperature=cfg.get("temperature", 0.7),
            stream=True,
            stop=["<|im_end|>", "<|endoftext|>"]
        ):
            text = chunk["choices"][0].get("text", "")
            if text:
                yield text
    
    def chat(self, messages: list, stream: bool = False, **kwargs) -> str:
        """Chat with history"""
        if not self.llm:
            self.load()
        
        prompt = ""
        for m in messages:
            role = m.get("role", "user")
            content = m.get("content", "")
            prompt += f"<|im_start|>{role}\n{content}<|im_end|>\n"
        prompt += "<|im_start|>assistant\n"
        
        cfg = {**self.gen_config, **kwargs}
        
        out = self.llm(
            prompt,
            max_tokens=cfg.get("max_tokens", 1024),
            temperature=cfg.get("temperature", 0.7),
            stop=["<|im_end|>", "<|endoftext|>"]
        )
        return out["choices"][0]["text"].strip()