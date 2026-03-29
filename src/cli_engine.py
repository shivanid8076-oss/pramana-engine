"""
NyayaEngine — Unified façade for the Pramāṇa inference system.
Combines KnowledgeBase + InferenceEngine + PDF loading.
"""
from __future__ import annotations

from .inference_engine import InferenceEngine
from .knowledge_base  import KnowledgeBase
from .models          import Evidence, Fact, Pramana, QueryResult, Rule

DEFAULT_KB_PATH = "data/kb.json"


class NyayaEngine:
    def __init__(self, kb_path: str = DEFAULT_KB_PATH) -> None:
        self.knowledge_base   = KnowledgeBase()
        self.inference_engine = InferenceEngine(self.knowledge_base)
        self._kb_path         = kb_path
        self._load_kb(kb_path)

    # ── Init helpers ──────────────────────────────────────────

    def _load_kb(self, path: str) -> None:
        self.knowledge_base.load(path)
        if not self.knowledge_base.facts:
            self._seed_defaults()

    def _seed_defaults(self) -> None:
        """Pre-populate with canonical Nyāya examples."""
        seeds = [
            ("Sky is blue",                     Pramana.PRATYAKSA,  "Direct observation",     0.95),
            ("Fire produces smoke",              Pramana.PRATYAKSA,  "Direct observation",     0.95),
            ("Smoke indicates fire",             Pramana.ANUMANA,    "Vyapti (pervasion)",     0.90),
            ("Mountain has fire",                Pramana.ANUMANA,    "Smoke on mountain",      0.85),
            ("Valid knowledge requires evidence",Pramana.SABDA,      "Nyāya Sūtra 1.1.1",     0.92),
            ("Perception is the primary pramana",Pramana.SABDA,      "Gautama Nyāya Sūtra",   0.90),
            ("All men are mortal",               Pramana.ANUMANA,    "Universal generalisation",0.90),
            ("Socrates is a man",                Pramana.PRATYAKSA,  "Historical record",      0.90),
            ("Socrates is mortal",               Pramana.ANUMANA,    "Derived from syllogism", 0.85),
            ("Knowledge by absence is valid",    Pramana.SABDA,      "Nyāya Sūtra",           0.80),
        ]
        for stmt, pramana, trace, conf in seeds:
            self.knowledge_base.add_fact(Fact(
                statement=stmt,
                is_true=True,
                evidence=Evidence(source=pramana, trace=trace, confidence=conf),
            ))

        # Default Vyapti rules
        for ant, con, vyapti in [
            ("Smoke",        "Fire present",    0.90),
            ("All men are mortal; Socrates is a man", "Socrates is mortal", 0.90),
        ]:
            self.knowledge_base.add_rule(Rule(
                antecedent=ant, consequent=con,
                vyapti_score=vyapti, source=Pramana.ANUMANA,
                trust_score=1.0, is_active=True,
            ))

    # ── Public API ────────────────────────────────────────────

    def add_fact(self, fact: Fact) -> bool:
        if fact.evidence.confidence < 0.05:
            return False                        # reject near-zero confidence
        added = self.knowledge_base.add_fact(fact)
        self.inference_engine.clear_cache()
        return added

    def add_rule(self, rule: Rule) -> None:
        self.knowledge_base.add_rule(rule)
        self.inference_engine.clear_cache()

    # ── Query modes ───────────────────────────────────────────

    def query(self, statement: str) -> QueryResult:
        result = self.inference_engine.query(statement)
        self._record_query(statement, result)
        return result

    def analyze(self, statement: str) -> QueryResult:
        result = self.inference_engine.analyze(statement)
        self._record_query(statement, result)
        return result

    def vipareeta(self, statement: str) -> QueryResult:
        result = self.inference_engine.vipareeta(statement)
        self._record_query(statement, result)
        return result

    def auto(self, statement: str) -> QueryResult:
        result = self.inference_engine.auto(statement)
        self._record_query(statement, result)
        return result

    def _record_query(self, statement: str, result: QueryResult) -> None:
        self.knowledge_base.last_query = {
            "statement":  statement,
            "status":     result.status,
            "confidence": result.confidence,
        }

    # ── Persistence ───────────────────────────────────────────

    def save_kb(self, path: str | None = None) -> None:
        self.knowledge_base.save(path or self._kb_path)

    # ── PDF loading ───────────────────────────────────────────

    def load_pdf(self, path: str, authority: str) -> dict:
        try:
            from .pdf_loader import load_pdf_facts
            result = load_pdf_facts(path, authority, self.knowledge_base)
            if result.get("facts_accepted", 0) > 0:
                self.inference_engine.clear_cache()
            return result
        except Exception as exc:
            return {"ok": False, "error": str(exc),
                    "facts_new": 0, "facts_accepted": 0,
                    "rules_added": 0, "ocr_pages_used": 0}
