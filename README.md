# Nyaya Pramana Engine

A philosophy-inspired epistemic reasoning engine based on Nyaya thought.
It evaluates claims through evidence, verification, inference rules, and final judgement.

The project includes:
- A Python backend inference engine
- A browser UI with reasoning graph visualization
- Optional LLM enrichment via OpenAI-compatible APIs (including Ollama)

## What This Project Does

For each claim, the engine follows a 4-level reasoning flow:
1. Evidence input
2. Epistemic check (source and reliability)
3. Logic rule application (vyapti)
4. Final verdict

Possible verdicts:
- VALID
- SUSPENDED
- UNJUSTIFIED

## Core Features

- Nyaya-inspired multi-pramana reasoning (Pratyaksha, Anumana, Shabda, Upamana, Anupalabdhi)
- Conflict-aware confidence scoring via `conflict_resolver.py`
- Forward-chaining rule inference
- Natural-language justification for outcomes
- Graph trace output (Mermaid-friendly data)
- JSON trace export for programmatic use
- Optional LLM response enrichment

## Project Structure

```text
.
├── data/
│   └── kb.json
├── src/
│   ├── cli_engine.py
│   ├── conflict_resolver.py
│   ├── inference_engine.py
│   ├── knowledge_base.py
│   ├── models.py
│   ├── pdf_loader.py
│   └── web_server.py
├── ui/
│   └── index.html
├── facts_and_rules_complete.txt
├── kb.json
├── populate_from_txt.py
├── start_with_llm.sh
└── test_conflict.py
```

## Requirements

Minimum:
- Python 3.10+

Optional (only if you use advanced features):
- Ollama or any OpenAI-compatible endpoint for LLM mode
- PDF support dependencies (for OCR/text extraction):
    - `PyPDF2`
    - `pytesseract`
    - `Pillow`
    - `PyMuPDF`
    - System Tesseract binary

## Quick Start

### 1) Run the web app

From project root:

```bash
python3 -m src.web_server --host 127.0.0.1 --port 8000
```

Open:

```text
http://127.0.0.1:8000
```

### 2) Enable LLM mode (Ollama example)

If Ollama is running locally:

```bash
bash start_with_llm.sh
```

This script sets:
- `NYAYA_LLM_API_KEY=ollama`
- `NYAYA_LLM_BASE_URL=http://localhost:11434/v1`
- `NYAYA_LLM_MODEL=llama3:latest`

## API Endpoints

The web server exposes:

- `GET /api/status`
    - Returns fact count, rule count, and LLM enabled status
- `POST /api/query`
    - Body: `{ "cmd": "AUTO", "arg": "your statement" }`

Also served:
- `GET /` -> UI (`ui/index.html`)
- `GET /poster` -> Poster page if available

## Query Modes

Supported command values for `/api/query`:
- `AUTO` (recommended default)
- `QUERY`
- `ANALYZE`
- `VIPAREETA` (UI may send `ANTIGRAVITY` alias)
- `ASK_LLM`
- `ADD_FACT`
- `ADD_RULE`
- `SAVE`

Example:

```bash
curl -X POST http://127.0.0.1:8000/api/query \
    -H 'Content-Type: application/json' \
    -d '{"cmd":"AUTO","arg":"Smoke indicates fire"}'
```

## Knowledge Base and Data

- Primary KB file: `data/kb.json`
- Engine auto-loads the KB on server startup
- If KB is empty, default seed facts/rules are added
- Changes can be persisted using `SAVE` command or server shutdown flow

### Import facts and rules from text

`populate_from_txt.py` reads `facts_and_rules_complete.txt` and writes to `data/kb.json`.

Run:

```bash
python3 populate_from_txt.py
```

## Testing

Run conflict logic demo test:

```bash
python3 test_conflict.py
```

This checks:
- Epistemic weighting
- Reliability impact on confidence
- Savyabhichara-style irregularity handling

## Troubleshooting

- Port busy:
    - Change `--port` value
- LLM shows OFF:
    - Confirm `NYAYA_LLM_*` environment variables are set
    - Confirm Ollama/API endpoint is reachable
- UI not loading:
    - Ensure server is started from project root
    - Ensure `ui/index.html` exists
- PDF import fails:
    - Install optional PDF/OCR dependencies and system tesseract

## Philosophy Mapping (Nyaya)

- Anumana: rule-based inference chains
- Vipareeta-khyati: contradiction/inverted truth checks
- Savyabhichara: irregular premise detection
- Pramana-based credibility weighting in final judgement

## License

Add your preferred license here (MIT, Apache-2.0, etc.).