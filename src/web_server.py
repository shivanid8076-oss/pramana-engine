"""
Nyāya Pramāṇa Engine — Web Server
────────────────────────────────────
Pure-stdlib HTTP server (no Flask/FastAPI required).

Run:
    python -m src.web_server                            # default 127.0.0.1:8000
    python -m src.web_server --host 0.0.0.0 --port 9000

Optional LLM (OpenAI-compatible):
    export NYAYA_LLM_API_KEY="sk-..."
    export NYAYA_LLM_BASE_URL="https://api.openai.com/v1"   # default
    export NYAYA_LLM_MODEL="gpt-4o-mini"                    # default
    export NYAYA_LLM_TIMEOUT="6"                            # seconds

Endpoints:
    GET  /              → serves index.html
    GET  /api/status    → {"facts":N,"rules":N,"llm":bool}
    POST /api/query     → {"cmd":"...","arg":"..."} → result JSON
"""
from __future__ import annotations

import argparse
import json
import os
import shlex
import sys
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from .cli_engine import NyayaEngine
from .models     import Evidence, Fact, Pramana, Rule

# ─────────────────────────────────────────────────────────────────
#  LLM integration (optional)
# ─────────────────────────────────────────────────────────────────

LLM_KEY     = os.getenv("NYAYA_LLM_API_KEY", "")
LLM_URL     = os.getenv("NYAYA_LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
LLM_MODEL   = os.getenv("NYAYA_LLM_MODEL",    "gpt-4o-mini")
LLM_TIMEOUT = int(os.getenv("NYAYA_LLM_TIMEOUT", "6"))


def _llm(system: str, user: str) -> str:
    """Call LLM API. Returns '' on any failure or if no key is set."""
    if not LLM_KEY:
        return ""
    try:
        payload = json.dumps({
            "model":      LLM_MODEL,
            "max_tokens": 500,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user",   "content": user},
            ],
        }).encode()
        req = urllib.request.Request(
            f"{LLM_URL}/chat/completions",
            data=payload,
            headers={
                "Content-Type":  "application/json",
                "Authorization": f"Bearer {LLM_KEY}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=LLM_TIMEOUT) as resp:
            data = json.loads(resp.read().decode())
            return data["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"DEBUG: LLM call failed: {e}")
        return ""


def _llm_context(engine: NyayaEngine, query: str) -> str:
    """Build a compact KB context string for LLM prompts."""
    related = engine.knowledge_base.search_facts(query, top_k=8)
    lines = [
        f"- {f.statement} [{f.evidence.source.value}, {f.evidence.confidence:.0%}]"
        for f in related
    ]
    return "\n".join(lines) if lines else "(No related facts in KB)"


# ─────────────────────────────────────────────────────────────────
#  Global engine singleton
# ─────────────────────────────────────────────────────────────────

_engine: NyayaEngine | None = None
_engine_lock = threading.Lock()

# The HTML file is looked for relative to the server's CWD or parent dirs.
_HTML_SEARCH_PATHS = [
    Path("ui/index.html"),
    Path("ui/index(1).html"),
    Path("index.html"),
]

_POSTER_SEARCH_PATHS = [
    Path("ui/poster.html"),
    Path("poster.html"),
]


def get_engine() -> NyayaEngine:
    global _engine
    if _engine is None:
        with _engine_lock:
            if _engine is None:
                _engine = NyayaEngine("data/kb.json")
    return _engine


# ─────────────────────────────────────────────────────────────────
#  Status handler
# ─────────────────────────────────────────────────────────────────

def api_status() -> dict:
    eng = get_engine()
    return {
        "facts": len(eng.knowledge_base.facts),
        "rules": len(eng.knowledge_base.rules),
        "llm":   bool(LLM_KEY),
    }


# ─────────────────────────────────────────────────────────────────
#  Query handler — all CMD modes
# ─────────────────────────────────────────────────────────────────

def api_query(cmd: str, arg: str) -> dict:
    eng  = get_engine()
    cmd  = (cmd or "AUTO").upper().strip()
    arg  = (arg or "").strip().strip('"').strip("'")

    # ── SAVE ──────────────────────────────────────────────────
    if cmd == "SAVE":
        eng.save_kb()
        return {"answer": "💾 Knowledge Base saved.", "status": "OK"}

    # ── ADD_FACT ──────────────────────────────────────────────
    if cmd == "ADD_FACT":
        return _handle_add_fact(eng, arg)

    # ── ADD_RULE ──────────────────────────────────────────────
    if cmd == "ADD_RULE":
        return _handle_add_rule(eng, arg)

    # ── Query modes ───────────────────────────────────────────
    if not arg:
        return {"answer": "Please provide a statement.", "status": "UNJUSTIFIED", "trace": []}

    try:
        if cmd == "QUERY":
            result = eng.query(arg)

        elif cmd == "ANALYZE":
            result = eng.analyze(arg)

        elif cmd in ("VIPAREETA", "ANTIGRAVITY"):
            result = eng.vipareeta(arg)

        elif cmd in ("AUTO", "NYAYA"):
            result = eng.auto(arg)
            # Optional: enrich with LLM
            if LLM_KEY:
                ctx = _llm_context(eng, arg)
                llm_ans = _llm(
                    "You are a Nyāya Pramāṇa reasoning assistant. "
                    "Use KB evidence to reason. Tag: [KB:verified], [WEB:testimony], [UNVERIFIED]. "
                    "Be concise (3-4 sentences).",
                    f"Statement: '{arg}'\nKB Evidence:\n{ctx}\n\nNyāya analysis:",
                )
                if llm_ans:
                    result.answer = result.answer + f"\n\n[WEB:testimony] **LLM Enrichment:**\n{llm_ans}"

        elif cmd == "ASK_LLM":
            # Always run local AUTO first for KB context
            result = eng.auto(arg)
            if LLM_KEY:
                ctx = _llm_context(eng, arg)
                llm_ans = _llm(
                    "You are a Nyāya Pramāṇa reasoning assistant with access to a Knowledge Base. "
                    "Answer using KB evidence when available. "
                    "Tag knowledge: [KB:verified] for KB facts, [WEB:testimony] for external, "
                    "[UNVERIFIED] for uncertain claims. Be informative and precise.",
                    f"Question: '{arg}'\n\nKB Evidence:\n{ctx}\n\nAnswer with Pramāṇa analysis:",
                )
                if llm_ans:
                    result.answer = llm_ans
            # If no LLM, AUTO result already used

        else:
            result = eng.query(arg)

        eng.save_kb()

        return {
            "type":       "query",
            "status":     result.status,
            "statement":  result.statement,
            "confidence": result.confidence,
            "answer":     result.answer,
            "trace":      result.trace,
            "pramana":    result.pramana,
            "graph_data": result.graph_data.to_dict() if result.graph_data else None,
            "json_trace": result.json_trace,
            "justification": result.justification_text
        }

    except Exception as exc:
        return {
            "answer": f"Engine error: {exc}",
            "status": "UNJUSTIFIED",
            "trace":  [],
        }


# ─────────────────────────────────────────────────────────────────
#  Sub-handlers
# ─────────────────────────────────────────────────────────────────

def _parse_pramana(token: str) -> Pramana:
    t = (token or "").strip().lower()
    mapping = {
        "perception": Pramana.PRATYAKSA, "pratyaksa": Pramana.PRATYAKSA,
        "inference":  Pramana.ANUMANA,   "anumana":   Pramana.ANUMANA,
        "testimony":  Pramana.SABDA,     "sabda":     Pramana.SABDA,
        "comparison": Pramana.UPAMANA,   "upamana":   Pramana.UPAMANA,
        "absence":    Pramana.ANUPALABDHI,
    }
    return mapping.get(t, Pramana.SABDA)


def _handle_add_fact(eng: NyayaEngine, arg: str) -> dict:
    try:
        tokens    = shlex.split(arg) if arg else []
        fact_text = tokens[0] if tokens else arg
        pramana   = _parse_pramana(tokens[1]) if len(tokens) > 1 else Pramana.SABDA
        source    = tokens[2] if len(tokens) > 2 else "Manual entry"
        conf      = float(tokens[3]) if len(tokens) > 3 else 0.90

        fact = Fact(
            statement=fact_text,
            is_true=True,
            evidence=Evidence(source=pramana, trace=source, confidence=conf),
        )
        ok = eng.add_fact(fact)
        if ok:
            eng.save_kb()
            return {
                "answer":  f"[KB:verified] Fact added: '{fact_text}'",
                "status":  "VALID",
                "trace":   [f"Added with {pramana.value}, confidence {conf:.0%}"],
            }
        return {
            "answer": f"Fact already exists (or rejected): '{fact_text}'",
            "status": "SUSPENDED",
            "trace":  [],
        }
    except Exception as exc:
        return {"answer": f"Error adding fact: {exc}", "status": "UNJUSTIFIED", "trace": []}


def _handle_add_rule(eng: NyayaEngine, arg: str) -> dict:
    try:
        tokens = shlex.split(arg) if arg else []
        if len(tokens) < 2:
            return {"answer": 'Usage: ADD_RULE "antecedent" "consequent" [vyapti]', "status": "UNJUSTIFIED"}
        ant    = tokens[0]
        con    = tokens[1]
        vyapti = float(tokens[2]) if len(tokens) > 2 else 1.0
        eng.add_rule(Rule(
            antecedent=ant, consequent=con,
            vyapti_score=vyapti, source=Pramana.ANUMANA,
            trust_score=1.0, is_active=True,
        ))
        eng.save_kb()
        return {
            "answer": f"[KB:verified] Rule added: IF '{ant}' THEN '{con}' (vyapti: {vyapti:.2f})",
            "status": "VALID",
            "trace":  [],
        }
    except Exception as exc:
        return {"answer": f"Error adding rule: {exc}", "status": "UNJUSTIFIED", "trace": []}


# ─────────────────────────────────────────────────────────────────
#  HTTP Handler
# ─────────────────────────────────────────────────────────────────

class _Handler(BaseHTTPRequestHandler):
    """Minimal HTTP/1.1 handler with CORS support."""

    def log_message(self, fmt: str, *args) -> None:
        # Minimal request logging to stdout
        print(f"  {self.command} {self.path}", flush=True)

    # ── Helpers ──────────────────────────────────────────────

    def _json(self, data: dict, code: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type",   "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def _file(self, path: Path, ctype: str) -> None:
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type",   ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _cors(self) -> None:
        self.send_header("Access-Control-Allow-Origin",  "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    # ── Verbs ─────────────────────────────────────────────────

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self) -> None:
        path = self.path.split("?")[0]

        if path == "/api/status":
            self._json(api_status())
            return

        if path in ("/", "/index.html", "/index(1).html"):
            for candidate in _HTML_SEARCH_PATHS:
                if candidate.exists():
                    self._file(candidate, "text/html; charset=utf-8")
                    return
            self._json({"error": "index.html not found. Place it beside the prona/ folder."}, 404)
            return

        if path in ("/poster", "/poster.html"):
            for candidate in _POSTER_SEARCH_PATHS:
                if candidate.exists():
                    self._file(candidate, "text/html; charset=utf-8")
                    return
            self._json({"error": "poster.html not found. Place it beside the prona/ folder."}, 404)
            return

        self.send_error(404, "Not found")

    def do_POST(self) -> None:
        if self.path != "/api/query":
            self.send_error(404, "Not found")
            return

        length = int(self.headers.get("Content-Length", 0))
        body   = self.rfile.read(length)
        try:
            payload = json.loads(body.decode("utf-8"))
            result  = api_query(payload.get("cmd", "AUTO"), payload.get("arg", ""))
            self._json(result)
        except Exception as exc:
            self._json({"answer": f"Server error: {exc}", "status": "UNJUSTIFIED", "trace": []}, 500)


# ─────────────────────────────────────────────────────────────────
#  Entry point
# ─────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(description="Nyāya Pramāṇa Engine — Web Server")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Bind port (default: 8000)")
    args = parser.parse_args()

    print("🔷  Nyāya Engine — loading knowledge base...", flush=True)
    eng = get_engine()
    stats = eng.knowledge_base.stats()
    print(f"    Facts : {stats['facts']}", flush=True)
    print(f"    Rules : {stats['rules']}", flush=True)
    print(f"    LLM   : {'ON  model=' + LLM_MODEL if LLM_KEY else 'OFF  (local fast-reasoning)'}", flush=True)

    server = HTTPServer((args.host, args.port), _Handler)
    print(f"\n🕉️   Server ready → http://{args.host}:{args.port}/", flush=True)
    print("    Press Ctrl+C to stop.\n", flush=True)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n💾  Saving KB before exit...", flush=True)
        get_engine().save_kb()
        print("    Done. Śubham.", flush=True)
        server.server_close()


if __name__ == "__main__":
    main()
