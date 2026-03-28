"""
Nyāya Pramāṇa Engine — CLI entry point.
Usage: python main.py
"""
import ast
import json
import shlex
import sys

from src.cli_engine import NyayaEngine
from src.models     import Evidence, Fact, Pramana, Rule

# ─────────────────────────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────────────────────────

def _configure_stdout() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
        except Exception:
            pass


def _precmd(line: str) -> str:
    """Normalise input: strip leading slash, lowercase the command token."""
    line = line.strip()
    if line.startswith("/"):
        line = line[1:]
    parts = line.split(maxsplit=1)
    if not parts:
        return line
    command = parts[0].lower()
    args    = parts[1] if len(parts) > 1 else ""
    return f"{command} {args}".strip()


def _parse_pramana(token: str) -> Pramana:
    t = (token or "").strip().lower()
    mapping = {
        "perception": Pramana.PRATYAKSA, "pratyaksa": Pramana.PRATYAKSA, "pratyaksha": Pramana.PRATYAKSA,
        "inference":  Pramana.ANUMANA,   "anumana":   Pramana.ANUMANA,
        "testimony":  Pramana.SABDA,     "sabda":     Pramana.SABDA,     "shabda":     Pramana.SABDA,
        "comparison": Pramana.UPAMANA,   "upamana":   Pramana.UPAMANA,
        "non-apprehension": Pramana.ANUPALABDHI, "anupalabdhi": Pramana.ANUPALABDHI,
    }
    if t in mapping:
        return mapping[t]
    raise ValueError(f"Unknown pramana type: '{token}'")


def _parse_premises(raw_args: str) -> list:
    """Extract list of premises from a bracketed string."""
    start = raw_args.find("[")
    end   = raw_args.rfind("]")
    if start == -1 or end < start:
        return []
    bracket = raw_args[start : end + 1]
    try:
        parsed = json.loads(bracket)
    except Exception:
        try:
            parsed = ast.literal_eval(bracket)
        except Exception:
            inner = bracket[1:-1].strip().strip("\"'")
            return [inner] if inner else []
    if isinstance(parsed, str):
        return [parsed]
    if isinstance(parsed, list):
        return [str(x) for x in parsed if str(x).strip()]
    return []


# ─────────────────────────────────────────────────────────────────
#  Help text
# ─────────────────────────────────────────────────────────────────

HELP = """
  Commands:
  ─────────────────────────────────────────────────────
  auto   "statement"                    — Full Nyaya AUTO analysis (recommended)
  query  "statement"                    — Quick KB lookup
  ask    "statement"                    — Same as query (alias)
  analyze "statement"                   — Deep Pramana breakdown
  vipareeta "statement"                 — Inverted-truth analysis

  add    "fact" perception "source" 0.9 — Add fact with evidence
  add_fact "fact"                       — Add fact (defaults: Sabda, 0.9)
  rule   ["premise"] "consequent" 0.9   — Add inference rule
  add_rule "antecedent" "consequent" 0.9

  load   <pdf_path> <authority>         — Load facts from PDF
  list                                  — List last PDF's facts
  status                                — Show KB statistics
  save                                  — Save KB to disk
  help                                  — Show this help
  exit                                  — Save & quit
  ─────────────────────────────────────────────────────
"""


# ─────────────────────────────────────────────────────────────────
#  Main loop
# ─────────────────────────────────────────────────────────────────

def main() -> None:
    _configure_stdout()
    print("─────────────────────────────────────────────")
    print("🕉️   Nyāya Pramāṇa Inference Engine  (CLI)")
    print("─────────────────────────────────────────────")
    print('Type "help" for commands or "exit" to quit.\n')

    engine       = NyayaEngine("data/kb.json")
    last_pdf_hash: str | None = None

    stats = engine.knowledge_base.stats()
    print(f"📊 KB loaded — Facts: {stats['facts']} | Rules: {stats['rules']}")

    while True:
        try:
            user_input = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n💾 Saving and exiting...")
            engine.save_kb()
            break

        if not user_input:
            continue

        line  = _precmd(user_input)
        parts = line.split(" ", 1)
        cmd   = parts[0].lower() if parts else ""
        arg   = parts[1].strip() if len(parts) > 1 else ""

        try:
            # ── LOAD ──────────────────────────────────────────
            if cmd == "load":
                sub = arg.rsplit(" ", 1)
                if len(sub) != 2:
                    print("❌ Usage: load <pdf_path> <authority>")
                    continue
                result = engine.load_pdf(sub[0], sub[1]) or {}
                last_pdf_hash = result.get("file_hash")
                if result.get("ok"):
                    print(
                        f"✅ Loaded: {sub[0]}\n"
                        f"   New: {result.get('facts_new', 0)} | "
                        f"Accepted: {result.get('facts_accepted', 0)} | "
                        f"Rules: {result.get('rules_added', 0)} | "
                        f"OCR pages: {result.get('ocr_pages_used', 0)}"
                    )
                else:
                    print(f"⚠️  Load failed: {result.get('error', 'unknown error')}")

            # ── ADD FACT ───────────────────────────────────────
            elif cmd in {"add", "add_fact", "addfact"}:
                try:
                    tokens = shlex.split(arg)
                    if cmd in {"add_fact", "addfact"} and len(tokens) == 1:
                        fact_text = tokens[0]
                        evidence  = Evidence(Pramana.SABDA, "Manual entry", 0.90)
                    elif len(tokens) >= 4:
                        fact_text = tokens[0]
                        evidence  = Evidence(
                            _parse_pramana(tokens[1]), tokens[2], float(tokens[3])
                        )
                    elif len(tokens) == 1:
                        fact_text = tokens[0]
                        evidence  = Evidence(Pramana.SABDA, "Manual entry", 0.90)
                    else:
                        print('❌ Usage: add "fact" perception "source" 0.9')
                        continue

                    ok = engine.add_fact(Fact(fact_text, True, evidence))
                    engine.save_kb()
                    print("✅ Fact added." if ok else "⚠️  Fact already exists (not duplicated).")
                except Exception as exc:
                    print(f"⚠️  Error adding fact: {exc}")

            # ── ADD RULE ───────────────────────────────────────
            elif cmd in {"rule", "add_rule", "addrule"}:
                try:
                    if cmd in {"add_rule", "addrule"}:
                        tokens = shlex.split(arg)
                        if len(tokens) < 2:
                            print('❌ Usage: add_rule "antecedent" "consequent" 0.9')
                            continue
                        ant    = tokens[0]
                        con    = tokens[1]
                        vyapti = float(tokens[2]) if len(tokens) > 2 else 1.0
                    else:
                        premises = _parse_premises(arg)
                        if not premises:
                            print('❌ Usage: rule ["premise"] "conclusion" 0.9')
                            continue
                        end = arg.rfind("]")
                        tail = shlex.split(arg[end + 1:].strip())
                        if not tail:
                            print('❌ Missing conclusion.')
                            continue
                        ant    = premises[0]
                        con    = tail[0]
                        vyapti = float(tail[1]) if len(tail) > 1 else 1.0

                    engine.add_rule(Rule(ant, con, vyapti, Pramana.SABDA, 1.0, True))
                    engine.save_kb()
                    print("✅ Rule added.")
                except Exception as exc:
                    print(f"⚠️  Error adding rule: {exc}")

            # ── QUERY MODES ────────────────────────────────────
            elif cmd in {"auto", "nyaya"}:
                tokens = shlex.split(arg) if arg else []
                stmt   = tokens[0] if tokens else arg
                res    = engine.auto(stmt)
                engine.save_kb()
                print(f"\n{res.answer}")
                print(f"\n[Status: {res.status} | Confidence: {res.confidence:.0%}]")

            elif cmd in {"ask", "query"}:
                tokens = shlex.split(arg) if arg else []
                stmt   = tokens[0] if tokens else arg
                res    = engine.query(stmt)
                engine.save_kb()
                print(f"\n{res.answer}")
                print(f"\n[Status: {res.status} | Confidence: {res.confidence:.0%}]")

            elif cmd == "analyze":
                tokens = shlex.split(arg) if arg else []
                stmt   = tokens[0] if tokens else arg
                res    = engine.analyze(stmt)
                engine.save_kb()
                print(f"\n{res.answer}")

            elif cmd == "vipareeta":
                tokens = shlex.split(arg) if arg else []
                stmt   = tokens[0] if tokens else arg
                res    = engine.vipareeta(stmt)
                engine.save_kb()
                print(f"\n{res.answer}")

            # ── UTILITY ────────────────────────────────────────
            elif cmd == "list":
                if not last_pdf_hash:
                    print("⚠️  Load a PDF first, then use LIST.")
                    continue
                facts = [
                    f for f in engine.knowledge_base.facts
                    if getattr(f.evidence, "source_hash", None) == last_pdf_hash
                ]
                if not facts:
                    print("⚠️  No facts from last PDF.")
                else:
                    print(f"--- Top {min(10, len(facts))} facts from last PDF ---")
                    for i, f in enumerate(facts[:10], 1):
                        print(f"  {i}. {f.statement}")

            elif cmd == "status":
                s = engine.knowledge_base.stats()
                print(f"📊 Facts: {s['facts']} | Rules: {s['rules']} | Avg conf: {s['avg_confidence']:.0%}")
                print(f"   Pramāṇa: {s['pramana_dist']}")

            elif cmd == "save":
                engine.save_kb()
                print("💾 Knowledge Base saved.")

            elif cmd == "help":
                print(HELP)

            elif cmd in {"exit", "quit", "bye"}:
                engine.save_kb()
                print("💾 Saved. Śubham. 🕉️")
                break

            else:
                print(f"❌ Unknown command: '{cmd}'.  Type 'help' for commands.")

        except Exception as exc:
            print(f"⚠️  Unexpected error: {exc}")


if __name__ == "__main__":
    main()
