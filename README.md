<p align="center">
  <img src="https://img.shields.io/badge/Neural%20Maximus-Engine-blue?style=for-the-badge" alt="Neural Maximus Engine">
  <img src="https://img.shields.io/badge/Python-3.9+-green?style=for-the-badge" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" alt="License">
</p>

<h1 align="center">Neural Maximus Engine</h1>
<h3 align="center">Moteur IA Local Ultra-Puissant et Optimise</h3>

---

## Caracteristiques

- **Modele**: Qwen2.5-0.5B-Instruct (Quantise Q4_K_M) - Ultra-leger ~400MB
- **RAM Requise**: 2GB minimum
- **API**: Compatible Ollama/OpenAI
- **Vitesse**: Generation rapide meme sur CPU
- **Mode Cloud**: Support API externe (MiniMax, Groq, etc.)
- **Interface**: CLI interactive avec streaming

## Installation Rapide

```bash
# Cloner
git clone https://github.com/netizen1543/neural-maximus-engine.git
cd neural-maximus-engine

# Installer
pip install -r requirements.txt

# Lancer CLI
python -m neural_maximus.cli

# Lancer API
python -m neural_maximus.api.server
```

## Utilisation API

```bash
# Style Ollama
curl http://localhost:11434/api/generate -d '{"prompt": "Bonjour!"}'

# Style OpenAI
curl http://localhost:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "Salut!"}]}'
```

## Configuration Mode Cloud

Pour utiliser MiniMax ou autre API cloud, editez `config.yaml`:

```yaml
mode: cloud  # local ou cloud
cloud:
  provider: minimax
  api_key: YOUR_API_KEY
  model: minimax-m2.7
```

## Performance

| Modele | RAM | Vitesse CPU | Qualite |
|--------|-----|-------------|---------|
| Qwen2.5-0.5B | 2GB | 30 tok/s | *** |
| Qwen2.5-1.5B | 4GB | 15 tok/s | **** |
| Qwen2.5-3B | 6GB | 8 tok/s | ***** |

## Licence

MIT - Libre d'utilisation

---

Cree par Hermes AI pour netizen1543