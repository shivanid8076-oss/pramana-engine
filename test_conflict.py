import sys
import os

# Add the parent directory to sys.path to import from src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "prona")))

from src.models import Pramana, Evidence, Fact, Rule
from src.knowledge_base import KnowledgeBase
from src.inference_engine import InferenceEngine
from src.conflict_resolver import ConflictResolver

def test_conflict_resolution():
    kb = KnowledgeBase()
    engine = InferenceEngine(kb)

    print("--- Test 1: Epistemic Weighting & Tie-Breaker ---")
    # Sensor (Pratyaksha) says Fire is present (conf 0.8)
    # Expert (Sabda) says Fire is absent (conf 0.9)
    # Even though Expert has higher raw confidence, Sensor has higher weight (0.9 vs 0.7)
    
    sensor_ev = Evidence(Pramana.PRATYAKSA, "Sensor read 100°C", confidence=0.8, reliability=1.0)
    expert_ev = Evidence(Pramana.SABDA, "Expert says no fire", confidence=0.9, reliability=1.0)
    
    kb.add_fact(Fact("fire is present", True, sensor_ev))
    kb.add_fact(Fact("not fire is present", True, expert_ev))

    result = engine.vipareeta("fire is present")
    print(result.answer)
    print(f"Final Status: {result.status}")
    print("-" * 50)

    print("\n--- Test 2: Dynamic Confidence (Reliability) ---")
    # Fact with low reliability source
    shaky_ev = Evidence(Pramana.PRATYAKSA, "Blurry photo", confidence=0.9, reliability=0.4)
    kb.add_fact(Fact("mountain is near", True, shaky_ev))
    
    result = engine.query("mountain is near")
    print(f"Statement: {result.statement}")
    print(f"Raw Confidence In Trace: {result.trace[-1]}")
    print(f"Calculated Confidence: {result.confidence:.2f}")
    print(f"Status: {result.status}")
    print("-" * 50)

    print("\n--- Test 3: Savyabhichara (Irregularity) ---")
    kb = KnowledgeBase() # Fresh KB
    engine = InferenceEngine(kb)
    # Rule: Smoke -> Fire
    # Counter-example: Smoke is present in red-hot iron ball (but no fire/flame)
    rule = Rule("smoke is present", "fire is present", vyapti_score=1.0)
    rule.vipaksha = ["red-hot iron ball is present"]
    kb.add_rule(rule)
    
    # Premise: Smoke is present
    smoke_ev = Evidence(Pramana.PRATYAKSA, "Visual smoke", confidence=1.0)
    kb.add_fact(Fact("smoke is present", True, smoke_ev))
    
    # 1. Without counter-example
    engine.clear_cache()
    result = engine.query("fire is present")
    print("Scenario 1: No counter-example")
    print(f"Fire result: {result.status} (conf {result.confidence:.2f})")
    
    # 2. With counter-example present in KB
    iron_ev = Evidence(Pramana.PRATYAKSA, "Touch test", confidence=1.0)
    kb.add_fact(Fact("red-hot iron ball is present", True, iron_ev))
    
    engine.clear_cache()
    result = engine.query("fire is present")
    print("\nScenario 2: Counter-example 'red-hot iron ball' present")
    print(f"Fire result: {result.status} (conf {result.confidence:.2f})")
    for t in result.trace:
        if "SAVYABHICHARA" in t:
            print(f"Trace finding: {t}")

if __name__ == "__main__":
    test_conflict_resolution()
