#!/usr/bin/env bash
set -euo pipefail

CHAT_MODEL=${1:-llama3.1}
EMBED_MODEL=${2:-nomic-embed-text}

echo "Pulling chat model: ${CHAT_MODEL}"
docker compose exec -T ollama ollama pull "${CHAT_MODEL}"

echo "Pulling embedding model: ${EMBED_MODEL}"
docker compose exec -T ollama ollama pull "${EMBED_MODEL}"

echo "Done."
