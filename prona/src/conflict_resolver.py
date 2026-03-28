from __future__ import annotations
from typing import List, Dict, Optional, Tuple
from .models import Pramana, QueryResult, Evidence, Rule

class ConflictResolver:
    """
    Nyāya Conflict Resolution Strategy.
    Handles epistemic weighting, tie-breaker logic, and dynamic confidence.
    """

    def __init__(self, weights: Optional[Dict[Pramana, float]] = None):
        # Default Epistemic Weights (Nyāya priority)
        self.weights = weights or {
            Pramana.PRATYAKSA: 0.9,   # Perception (Sensor)
            Pramana.SABDA: 0.7,       # Testimony (Expert)
            Pramana.ANUMANA: 0.8,     # Inference (Logic)
            Pramana.UPAMANA: 0.5,     # Comparison
            Pramana.ANUPALABDHI: 0.4  # Absence
        }
        # Strict priority order for tie-breakers
        self.priority = [
            Pramana.PRATYAKSA,
            Pramana.SABDA,
            Pramana.ANUMANA,
            Pramana.UPAMANA,
            Pramana.ANUPALABDHI
        ]

    def calculate_weighted_confidence(self, evidence: Evidence, reliability: float = 1.0) -> float:
        """
        Calculate dynamic confidence based on source reliability and Pramāṇa weight.
        Formula: Final Confidence = Base Confidence * Source Weight * Reliability
        """
        base_weight = self.weights.get(evidence.source, 0.5)
        return evidence.confidence * base_weight * reliability

    def resolve_conflict(self, statement: str, findings: List[QueryResult]) -> QueryResult:
        """
        Decide between conflicting evidence sources (True vs False).
        Uses weighted confidence and Nyāya priority as a tie-breaker.
        """
        if not findings:
            return None

        # Sort findings by weighted confidence (highest first)
        # In case of tie, use self.priority index
        def score_finding(q: QueryResult) -> Tuple[float, int]:
            # We assume QueryResult might need to be enhanced with weighted confidence
            # For now, we recalculate based on its pramana and confidence
            try:
                p = Pramana(q.pramana)
            except (ValueError, TypeError):
                p = Pramana.ANUPALABDHI
            
            weight = self.weights.get(p, 0.5)
            weighted_conf = q.confidence * weight
            
            # Priority tie-breaker: lower index in self.priority is better
            try:
                p_rank = -self.priority.index(p)
            except ValueError:
                p_rank = -10
                
            return (weighted_conf, p_rank)

        sorted_findings = sorted(findings, key=score_finding, reverse=True)
        best_finding = sorted_findings[0]
        
        # Check if there's a significant contradiction
        # If the best finding is significantly challenged by a different truth value
        # we might still want to mark it as SUSPENDED if the scores are close.
        
        return best_finding

    def detect_savyabhichara(self, rule: Rule, context_facts: List[str]) -> bool:
        """
        Detect Savyabhichara (Irregularity): a rule shouldn't be applied if its
        consequent is known to be false in similar circumstances (Vipaksha).
        """
        vipaksha = getattr(rule, 'vipaksha', [])
        normalized_facts = {f.strip().lower() for f in context_facts}
        for counter_example in vipaksha:
            if counter_example.strip().lower() in normalized_facts:
                return True # Irregularity detected
        return False
