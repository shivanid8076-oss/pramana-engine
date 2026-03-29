"""
Pramāṇa Inference Engine — Core Data Models
Fact, Evidence, Rule, QueryResult with full serialisation support.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import List, NamedTuple, Optional


# ─────────────────────────────────────────────────────────────────
#  Pramāṇa — Five epistemological sources of valid knowledge
# ─────────────────────────────────────────────────────────────────

class Pramana(Enum):
    PRATYAKSA   = "pratyaksa"    # 👁️  Direct perception
    ANUMANA     = "anumana"      # 🧠  Logical inference
    SABDA       = "sabda"        # 📚  Testimony / scripture
    UPAMANA     = "upamana"      # 🔍  Comparison / analogy
    ANUPALABDHI = "anupalabdhi"  # 🚫  Non-apprehension (absence)

    # Pretty labels
    @property
    def label(self) -> str:
        return {
            "pratyaksa":   "👁️ Pratyakṣa (Perception)",
            "anumana":     "🧠 Anumāna (Inference)",
            "sabda":       "📚 Śabda (Testimony)",
            "upamana":     "🔍 Upamāna (Comparison)",
            "anupalabdhi": "🚫 Anupalabdhi (Non-apprehension)",
        }.get(self.value, self.value)

    # Default confidence level per Pramāṇa type
    @property
    def default_confidence(self) -> float:
        return {
            "pratyaksa":   0.90,
            "anumana":     0.75,
            "sabda":       0.70,
            "upamana":     0.55,
            "anupalabdhi": 0.60,
        }.get(self.value, 0.70)


# ─────────────────────────────────────────────────────────────────
#  Evidence
# ─────────────────────────────────────────────────────────────────

@dataclass
class Evidence:
    source:      Pramana
    trace:       str            # Human-readable source description
    confidence:  float = 1.0   # 0.0 – 1.0
    reliability: float = 1.0   # 0.0 – 1.0 (Dynamic confidence scaling)
    timestamp:   float = field(default_factory=time.time)
    source_hash: Optional[str] = None   # Hash of originating PDF/file

    # ── Freshness check ────────────────────────────────────────

    def is_fresh(self, max_age_days: int = 365) -> bool:
        """Evidence younger than `max_age_days` is considered fresh."""
        return (time.time() - self.timestamp) < (max_age_days * 86_400)

    # ── Serialisation ──────────────────────────────────────────

    def to_dict(self) -> dict:
        return {
            "source":      self.source.value,
            "trace":       self.trace,
            "confidence":  self.confidence,
            "reliability": self.reliability,
            "timestamp":   self.timestamp,
            "source_hash": self.source_hash,
        }

    @classmethod
    def from_dict(cls, d: dict) -> Evidence:
        src = d.get("source", "sabda")
        try:
            pramana = Pramana(src)
        except ValueError:
            pramana = Pramana.SABDA
        return cls(
            source=pramana,
            trace=d.get("trace", ""),
            confidence=float(d.get("confidence", 0.85)),
            reliability=float(d.get("reliability", 1.0)),
            timestamp=float(d.get("timestamp", time.time())),
            source_hash=d.get("source_hash"),
        )


# ─────────────────────────────────────────────────────────────────
#  Fact  (Proposition with epistemic justification)
# ─────────────────────────────────────────────────────────────────

@dataclass
class Fact:
    statement: str
    is_true:   bool
    evidence:  Evidence

    # ── Serialisation ──────────────────────────────────────────

    def to_dict(self) -> dict:
        return {
            "statement": self.statement,
            "is_true":   self.is_true,
            "evidence":  self.evidence.to_dict(),
            # Legacy-compatible flat fields used by generate_report.py
            "source":    self.evidence.source.value,
            "trust":     self.evidence.confidence,
        }

    @classmethod
    def from_dict(cls, d: dict) -> Fact:
        ev_raw = d.get("evidence", {})
        if isinstance(ev_raw, dict) and ev_raw:
            evidence = Evidence.from_dict(ev_raw)
        else:
            # Migrate legacy flat format
            evidence = Evidence(
                source=Pramana.SABDA,
                trace=d.get("source", "imported"),
                confidence=float(d.get("trust", d.get("confidence", 0.85))),
            )
        return cls(
            statement=d.get("statement", ""),
            is_true=bool(d.get("is_true", True)),
            evidence=evidence,
        )


# ─────────────────────────────────────────────────────────────────
#  Rule  (Vyapti — pervasion / inference rule)
# ─────────────────────────────────────────────────────────────────

@dataclass
class Rule:
    antecedent:   str
    consequent:   str
    vyapti_score: float   = 1.0              # Strength of the pervasion
    source:       Pramana = Pramana.ANUMANA
    trust_score:  float   = 1.0
    is_active:    bool    = True
    vipaksha:     List[str] = field(default_factory=list) # Counter-examples for Savyabhichara

    def to_dict(self) -> dict:
        return {
            "antecedent":   self.antecedent,
            "consequent":   self.consequent,
            "vyapti_score": self.vyapti_score,
            "source":       self.source.value,
            "trust_score":  self.trust_score,
            "is_active":    self.is_active,
            "vipaksha":     self.vipaksha,
        }

    @classmethod
    def from_dict(cls, d: dict) -> Rule:
        src = d.get("source", "anumana")
        try:
            pramana = Pramana(src)
        except ValueError:
            pramana = Pramana.ANUMANA
        return cls(
            antecedent=d.get("antecedent", ""),
            consequent=d.get("consequent", ""),
            vyapti_score=float(d.get("vyapti_score", d.get("vyapti", 1.0))),
            source=pramana,
            trust_score=float(d.get("trust_score", 1.0)),
            is_active=bool(d.get("is_active", True)),
            vipaksha=d.get("vipaksha", []),
        )


@dataclass
class Node:
    id:    str
    label: str
    type:  str  # fact | rule | conclusion
    status: str # valid | suspended | unjustified
    level:  int = 0

    def _asdict(self):
        return {
            "id": self.id,
            "label": self.label,
            "type": self.type,
            "status": self.status,
            "level": self.level
        }

@dataclass
class Edge:
    source: str
    target: str
    label:  str = ""
    style:  str = "solid" # solid | dotted
    color:  str = "green" # green | red | gray

    def _asdict(self):
        return {
            "source": self.source,
            "target": self.target,
            "label":  self.label,
            "style":  self.style,
            "color":  self.color
        }

@dataclass
class GraphData:
    nodes: List[Node] = field(default_factory=list)
    edges: List[Edge] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "nodes": [n._asdict() for n in self.nodes],
            "edges": [e._asdict() for e in self.edges],
        }

# ─────────────────────────────────────────────────────────────────
#  QueryResult  (immutable output of the inference engine)
# ─────────────────────────────────────────────────────────────────

@dataclass
class QueryResult:
    status:     str            # VALID | SUSPENDED | UNJUSTIFIED | INFERRED
    statement:  str
    confidence: float
    answer:     str
    trace:      List[str]
    pramana:           Optional[str] = None
    graph_data:        Optional[GraphData] = None
    json_trace:        Optional[dict] = None
    justification_text: Optional[str] = None
