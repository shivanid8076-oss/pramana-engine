"""
KnowledgeBase — Optimised: O(1) fact lookup + inverted-word-index search.
"""
from __future__ import annotations
import json, os
from collections import defaultdict
from typing import Dict, List, Optional, Set
from .models import Evidence, Fact, Pramana, Rule

_STOP = {
    "a","an","the","is","are","was","were","be","been","being",
    "have","has","had","do","does","did","will","would","shall",
    "should","may","might","can","could","of","in","on","at",
    "to","for","and","or","not","it","its","this","that","with",
}

def _norm(s: str) -> str:
    return s.strip().lower().replace("_"," ").replace('"',"").replace("'","")

def _idx_words(key: str) -> Set[str]:
    return {w for w in key.split() if w not in _STOP and len(w) > 1}

class KnowledgeBase:
    def __init__(self) -> None:
        self._facts: Dict[str, Fact] = {}
        self._rules: List[Rule] = []
        self._rule_index: Dict[str, List[Rule]] = {}
        self._rule_con_idx: Dict[str, List[Rule]] = {}
        self._word_idx: Dict[str, Set[str]] = defaultdict(set)
        self.last_query: Optional[dict] = None

    @property
    def facts(self) -> List[Fact]:
        return list(self._facts.values())

    @property
    def rules(self) -> List[Rule]:
        return self._rules

    def add_fact(self, fact: Fact) -> bool:
        key = _norm(fact.statement)
        existing = self._facts.get(key)
        if existing is not None:
            if fact.evidence.confidence > existing.evidence.confidence:
                self._facts[key] = fact
            return False
        self._facts[key] = fact
        for word in _idx_words(key):
            self._word_idx[word].add(key)
        return True

    def get_fact(self, statement: str) -> Optional[Fact]:
        return self._facts.get(_norm(statement))

    def search_facts(self, query: str, top_k: int = 6) -> List[Fact]:
        """Inverted-index search — only scans facts sharing a keyword."""
        q_words = _idx_words(_norm(query))
        if not q_words:
            return []
        candidates: Dict[str, int] = {}
        for w in q_words:
            for key in self._word_idx.get(w, set()):
                candidates[key] = candidates.get(key, 0) + 1
        if not candidates:
            return []
        scored = []
        for key, inter in candidates.items():
            f_words = _idx_words(key)
            union = len(q_words | f_words)
            if union:
                scored.append((inter / union, self._facts[key]))
        scored.sort(key=lambda x: -x[0])
        return [f for _, f in scored[:top_k]]

    def add_rule(self, rule: Rule) -> bool:
        norm_ant = _norm(rule.antecedent)
        norm_con = _norm(rule.consequent)
        # Check for exact duplicate (same normalized ant, con, and vyapti)
        existing = self._rule_index.get(norm_ant, [])
        for ex in existing:
            if _norm(ex.consequent) == norm_con and abs(ex.vyapti_score - rule.vyapti_score) < 0.001:
                return False
        
        self._rules.append(rule)
        self._rule_index.setdefault(norm_ant, []).append(rule)
        self._rule_con_idx.setdefault(norm_con, []).append(rule)
        return True

    def get_rules_for(self, antecedent: str) -> List[Rule]:
        return self._rule_index.get(_norm(antecedent), [])

    def rules_with_consequent(self, consequent: str) -> List[Rule]:
        return [r for r in self._rule_con_idx.get(_norm(consequent), []) if r.is_active]

    def save(self, path: str) -> None:
        dir_part = os.path.dirname(path)
        if dir_part:
            os.makedirs(dir_part, exist_ok=True)
        data = {
            "facts": {k: v.to_dict() for k, v in self._facts.items()},
            "rules": [r.to_dict() for r in self._rules],
        }
        if self.last_query:
            data["last_query"] = self.last_query
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)

    def load(self, path: str) -> None:
        if not os.path.exists(path):
            return
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        self._facts = {}
        self._rules = []
        self._rule_index = {}
        self._rule_con_idx = {}
        self._word_idx = defaultdict(set)
        self.last_query = None

        if isinstance(data, dict):
            for v in data.get("facts", {}).values():
                if isinstance(v, dict) and "statement" in v:
                    f = Fact.from_dict(v)
                    key = _norm(f.statement)
                    self._facts[key] = f
                    for word in _idx_words(key):
                        self._word_idx[word].add(key)
            for r in data.get("rules", []):
                if isinstance(r, dict) and "antecedent" in r:
                    rule = Rule.from_dict(r)
                    self._rules.append(rule)
                    self._rule_index.setdefault(_norm(rule.antecedent), []).append(rule)
                    self._rule_con_idx.setdefault(_norm(rule.consequent), []).append(rule)
            self.last_query = data.get("last_query")
        elif isinstance(data, list):
            for item in data:
                if not isinstance(item, dict):
                    continue
                if "statement" in item:
                    f = Fact.from_dict(item)
                    key = _norm(f.statement)
                    self._facts[key] = f
                    for word in _idx_words(key):
                        self._word_idx[word].add(key)
                elif "antecedent" in item:
                    rule = Rule.from_dict(item)
                    self._rules.append(rule)
                    self._rule_index.setdefault(_norm(rule.antecedent), []).append(rule)
                    self._rule_con_idx.setdefault(_norm(rule.consequent), []).append(rule)

    def stats(self) -> dict:
        pramana_counts: Dict[str, int] = {}
        total_conf = 0.0
        for f in self._facts.values():
            p = f.evidence.source.value
            pramana_counts[p] = pramana_counts.get(p, 0) + 1
            total_conf += f.evidence.confidence
        n = len(self._facts)
        return {
            "facts": n, "rules": len(self._rules),
            "avg_confidence": round(total_conf / n, 3) if n else 0,
            "pramana_dist": pramana_counts,
        }
