#!/usr/bin/env python3
"""Download Neural Maximus Model"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from neural_maximus.core.model import ModelManager
import yaml

def main():
    print("=" * 50)
    print("Neural Maximus - Telechargement du Modele")
    print("=" * 50)
    
    with open(Path(__file__).parent.parent / "config.yaml") as f:
        config = yaml.safe_load(f)
    
    print(f"\nModele: {config['model']['name']}")
    print("Taille: ~400MB (optimise 2GB RAM)")
    print()
    
    mgr = ModelManager(config)
    path = mgr.download()
    
    print("\n" + "=" * 50)
    print("Telechargement termine!")
    print(f"Chemin: {path}")
    print()
    print("Utilisation:")
    print("  CLI: python -m neural_maximus.cli")
    print("  API: python -m neural_maximus.api.server")
    print("=" * 50)

if __name__ == "__main__":
    main()