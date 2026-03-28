#!/bin/bash
export NYAYA_LLM_API_KEY="ollama"
export NYAYA_LLM_BASE_URL="http://localhost:11434/v1"
export NYAYA_LLM_MODEL="llama3:latest"
export NYAYA_LLM_TIMEOUT="60"
python3 -m prona.src.web_server
