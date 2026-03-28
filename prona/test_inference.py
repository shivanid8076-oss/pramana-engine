"""
Nyāya Pramāṇa Engine — Unit Tests
Covers: all 5 Pramāṇa types, 3 status outcomes, forward chaining, Vipareeta.
Run: pytest test_inference.py -v
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import pytest
from src.cli_engine       import NyayaEngine
from src.knowledge_base   import KnowledgeBase
from src.inference_engine import InferenceEngine
from src.models           import Evidence, Fact, Pramana, Rule


# ─────────────────────────────────────────────────────────────────
#  Fixtures
# ─────────────────────────────────────────────────────────────────

@pytest.fixture
def fresh_engine(tmp_path):
    """Isolated engine with no pre-loaded KB (no file on disk)."""
    eng = NyayaEngine(str(tmp_path / "kb.json"))
    # Wipe seeded defaults for predictable tests
    eng.knowledge_base._facts.clear()
    eng.knowledge_base._rules.clear()
    eng.knowledge_base._rule_index.clear()
    eng.inference_engine.clear_cache()
    return eng


# ─────────────────────────────────────────────────────────────────
#  Test 1 — Pratyakṣa (Direct Perception)
# ─────────────────────────────────────────────────────────────────

class TestPratyaksa:
    def test_high_confidence_is_valid(self, fresh_engine):
        eng = fresh_engine
        eng.add_fact(Fact(
            "The sky is blue",
            True,
            Evidence(Pramana.PRATYAKSA, "Direct observation", 0.95),
        ))
        result = eng.query("The sky is blue")
        assert result.status == "VALID"
        assert result.confidence >= 0.90
        assert result.pramana == "pratyaksa"

    def test_low_confidence_is_unjustified(self, fresh_engine):
        eng = fresh_engine
        eng.add_fact(Fact(
            "Unicorns exist",
            True,
            Evidence(Pramana.PRATYAKSA, "Claimed sighting", 0.05),
        ))
        result = eng.query("Unicorns exist")
        # Very low confidence → UNJUSTIFIED (conf < 0.30)
        assert result.status == "UNJUSTIFIED"

    def test_medium_confidence_is_suspended(self, fresh_engine):
        eng = fresh_engine
        eng.add_fact(Fact(
            "Water on Mars",
            True,
            Evidence(Pramana.PRATYAKSA, "Orbital spectrometry", 0.45),
        ))
        result = eng.query("Water on Mars")
        assert result.status == "SUSPENDED"
        assert 0.30 <= result.confidence < 0.60


# ─────────────────────────────────────────────────────────────────
#  Test 2 — Anumāna (Forward-chain Inference)
# ─────────────────────────────────────────────────────────────────

class TestAnumana:
    def test_modus_ponens(self, fresh_engine):
        """IF Smoke THEN Fire present — classic Nyāya syllogism."""
        eng = fresh_engine
        eng.add_fact(Fact(
            "Smoke",
            True,
            Evidence(Pramana.PRATYAKSA, "Witness", 0.90),
        ))
        eng.add_rule(Rule(
            antecedent="Smoke",
            consequent="Fire present",
            vyapti_score=0.90,
            source=Pramana.ANUMANA,
            trust_score=1.0,
            is_active=True,
        ))
        result = eng.query("Fire present")
        assert result.status in {"VALID", "INFERRED"}
        assert result.confidence > 0.60

    def test_chained_inference(self, fresh_engine):
        """A→B, B→C — two-hop chain."""
        eng = fresh_engine
        eng.add_fact(Fact("A is true", True, Evidence(Pramana.PRATYAKSA, "test", 0.90)))
        eng.add_rule(Rule("A is true",    "B is true", 0.90, Pramana.ANUMANA, 1.0, True))
        eng.add_rule(Rule("B is true",    "C is true", 0.85, Pramana.ANUMANA, 1.0, True))

        result = eng.query("C is true")
        assert result.status in {"VALID", "SUSPENDED", "INFERRED"}
        # Confidence must have been propagated (not 0)
        assert result.confidence > 0.0

    def test_missing_premise_stays_unjustified(self, fresh_engine):
        """Rule exists but premise is absent → cannot infer."""
        eng = fresh_engine
        eng.add_rule(Rule("Ghost presence", "Haunted", 0.95, Pramana.ANUMANA, 1.0, True))
        result = eng.query("Haunted")
        assert result.status == "UNJUSTIFIED"


# ─────────────────────────────────────────────────────────────────
#  Test 3 — Śabda (Testimony)
# ─────────────────────────────────────────────────────────────────

class TestSabda:
    def test_testimony_accepted(self, fresh_engine):
        eng = fresh_engine
        eng.add_fact(Fact(
            "Gravitational constant is 9.8 m/s^2",
            True,
            Evidence(Pramana.SABDA, "Physics textbook", 0.92),
        ))
        result = eng.query("Gravitational constant is 9.8 m/s^2")
        assert result.status == "VALID"
        assert result.pramana == "sabda"

    def test_case_insensitive_lookup(self, fresh_engine):
        """Lookup should be case-insensitive."""
        eng = fresh_engine
        eng.add_fact(Fact(
            "All men are mortal",
            True,
            Evidence(Pramana.SABDA, "Aristotle", 0.90),
        ))
        result = eng.query("all men are mortal")
        assert result.status == "VALID"


# ─────────────────────────────────────────────────────────────────
#  Test 4 — Upamāna (Comparison / Partial Match)
# ─────────────────────────────────────────────────────────────────

class TestUpamana:
    def test_partial_match_returns_suspended(self, fresh_engine):
        """Fuzzy match should give SUSPENDED, not VALID."""
        eng = fresh_engine
        eng.add_fact(Fact(
            "Fire produces intense heat",
            True,
            Evidence(Pramana.PRATYAKSA, "Experiment", 0.90),
        ))
        # Query a related but distinct claim
        result = eng.query("Fire is hot")
        assert result.status in {"SUSPENDED", "UNJUSTIFIED"}
        # Confidence should be dampened (< 0.60)
        assert result.confidence < 0.60


# ─────────────────────────────────────────────────────────────────
#  Test 5 — Anupalabdhi (Non-Apprehension / Absence)
# ─────────────────────────────────────────────────────────────────

class TestAnupalabdhi:
    def test_no_evidence_returns_unjustified(self, fresh_engine):
        result = fresh_engine.query("Dragons breathe fire")
        assert result.status == "UNJUSTIFIED"
        assert result.confidence == 0.0
        assert result.pramana == "anupalabdhi"

    def test_zero_confidence_rejected_on_add(self, fresh_engine):
        """add_fact must reject near-zero confidence facts."""
        fact = Fact("Nothing", True, Evidence(Pramana.ANUPALABDHI, "none", 0.01))
        ok = fresh_engine.add_fact(fact)
        assert ok is False


# ─────────────────────────────────────────────────────────────────
#  Test 6 — Vipareeta (Inverted-truth analysis)
# ─────────────────────────────────────────────────────────────────

class TestVipareeta:
    def test_contradiction_detected(self, fresh_engine):
        eng = fresh_engine
        eng.add_fact(Fact("Earth is round",     True, Evidence(Pramana.PRATYAKSA, "NASA", 0.99)))
        eng.add_fact(Fact("not Earth is round", True, Evidence(Pramana.SABDA, "FlatEarth.org", 0.40)))
        result = eng.vipareeta("Earth is round")
        # Contradiction detected → SUSPENDED
        assert result.status == "SUSPENDED"
        assert "PRATIKULA" in result.answer or "Contradicting" in result.answer

    def test_no_contradiction_stays_valid(self, fresh_engine):
        eng = fresh_engine
        eng.add_fact(Fact("Sun rises in east", True, Evidence(Pramana.PRATYAKSA, "observation", 0.99)))
        result = eng.vipareeta("Sun rises in east")
        assert result.status == "VALID"
        assert "VIPAREETA" in result.answer


# ─────────────────────────────────────────────────────────────────
#  Test 7 — AUTO mode (full synthesis)
# ─────────────────────────────────────────────────────────────────

class TestAutoMode:
    def test_auto_returns_all_sections(self, fresh_engine):
        eng = fresh_engine
        eng.add_fact(Fact("Water boils at 100C", True, Evidence(Pramana.PRATYAKSA, "lab", 0.95)))
        result = eng.auto("Water boils at 100C")
        assert result.status == "VALID"
        assert "Pramāṇa" in result.answer or "Status" in result.answer
        assert result.confidence >= 0.90

    def test_auto_unknown_returns_unjustified(self, fresh_engine):
        result = fresh_engine.auto("Yetis exist")
        assert result.status == "UNJUSTIFIED"


# ─────────────────────────────────────────────────────────────────
#  Test 8 — KB deduplication
# ─────────────────────────────────────────────────────────────────

class TestKBDedup:
    def test_duplicate_not_double_added(self, fresh_engine):
        eng = fresh_engine
        f = Fact("X is Y", True, Evidence(Pramana.SABDA, "src", 0.80))
        ok1 = eng.add_fact(f)
        ok2 = eng.add_fact(f)
        assert ok1 is True
        assert ok2 is False
        count = sum(1 for fact in eng.knowledge_base.facts if fact.statement == "X is Y")
        assert count == 1

    def test_higher_confidence_upgrades(self, fresh_engine):
        eng = fresh_engine
        eng.add_fact(Fact("Z is W", True, Evidence(Pramana.SABDA, "weak", 0.50)))
        eng.add_fact(Fact("Z is W", True, Evidence(Pramana.PRATYAKSA, "strong", 0.90)))
        fact = eng.knowledge_base.get_fact("Z is W")
        assert fact is not None
        assert fact.evidence.confidence == pytest.approx(0.90)
