"""
InferenceEngine — Pramāṇa-constrained forward chaining with full trace.

Status thresholds
─────────────────
  VALID       confidence ≥ 0.60  AND evidence is fresh
  SUSPENDED   confidence ∈ [0.30, 0.60)  OR  evidence is stale
  UNJUSTIFIED confidence < 0.30  OR  no evidence found
  INFERRED    derived via rule chains (may be any of the above statuses)
"""
from __future__ import annotations

import math
from typing import Dict, List, Optional, Set, Tuple

from .knowledge_base import KnowledgeBase, _norm, _idx_words
from .models import Pramana, QueryResult, Node, Edge, GraphData
from .conflict_resolver import ConflictResolver

# ─────────────────────────────────────────────────────────────────
#  Constants
# ─────────────────────────────────────────────────────────────────

VALID_THRESHOLD     = 0.85
SUSPENDED_THRESHOLD = 0.45
MAX_CHAIN_DEPTH     = 6


# ─────────────────────────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────────────────────────

def _geo_mean(values: List[float]) -> float:
    """Geometric mean — keeps combined confidence from inflating."""
    if not values:
        return 0.0
    product = math.prod(max(v, 1e-9) for v in values)
    return product ** (1.0 / len(values))


def _status(conf: float, fresh: bool = True) -> str:
    if conf >= VALID_THRESHOLD and fresh:
        return "VALID"
    if conf >= SUSPENDED_THRESHOLD:
        return "SUSPENDED"
    return "UNJUSTIFIED"


def _pramana_icon(p: str) -> str:
    return {
        "pratyaksa":   "👁️",
        "anumana":     "🧠",
        "sabda":       "📚",
        "upamana":     "🔍",
        "anupalabdhi": "🚫",
    }.get(p, "•")


def _safe_id(s: str) -> str:
    """Sanitize string for Mermaid node IDs."""
    import re
    return "id_" + re.sub(r'[^a-zA-Z0-9_]', '_', s)

def _safe_label(s: str) -> str:
    """Sanitize string for Mermaid: strictly alphanumeric + spaces (user-requested)."""
    import re
    # User-requested: re.sub(r'[^a-zA-Z0-9\s]', '', text)
    return re.sub(r'[^a-zA-Z0-9\s]', '', s).strip()


# ─────────────────────────────────────────────────────────────────
#  InferenceEngine
# ─────────────────────────────────────────────────────────────────

class InferenceEngine:
    def __init__(self, kb: KnowledgeBase, resolver: Optional[ConflictResolver] = None) -> None:
        self.kb = kb
        self.resolver = resolver or ConflictResolver()
        self._cache: Dict[str, QueryResult] = {}
        self._id_counter = 0

    def _gen_id(self, prefix: str = "n") -> str:
        self._id_counter += 1
        return f"{prefix}{self._id_counter}"

    def clear_cache(self) -> None:
        self._cache.clear()

    def _generate_mermaid(self, nodes: List[Node], edges: List[Edge]) -> str:
        """Generate Mermaid string from GraphData."""
        mermaid = "graph TD\n"
        for n in nodes:
            style = ""
            if n.type == "fact": style = ":::fact"
            elif n.type == "rule": style = ":::rule"
            elif n.type == "conclusion": style = ":::conclusion"
            if n.level: style += f" :::lev{n.level}"
            mermaid += f'  {n.id}["{n.label}"]{style}\n'
        for e in edges:
            label = f'|"{e.label}"|' if e.label else ""
            mermaid += f"  {e.source} --{label}--> {e.target}\n"
        return mermaid

    # ── Public API ────────────────────────────────────────────

    def query(self, statement: str) -> QueryResult:
        """Mode 1 — Query KB: direct lookup + forward-chaining inference."""
        key = _norm(statement)
        if key in self._cache:
            return self._cache[key]

        trace: List[str] = []
        trace.append(f"[PRATYAKSA] Query: '{statement}'")

        # 1️⃣  Direct KB lookup
        fact = self.kb.get_fact(statement)
        if fact:
            fresh = fact.evidence.is_fresh()
            # USE CONFLICT RESOLVER FOR DYNAMIC CONFIDENCE
            conf  = self.resolver.calculate_weighted_confidence(fact.evidence, fact.evidence.reliability)
            st    = _status(conf, fresh)
            icon  = _pramana_icon(fact.evidence.source.value)
            trace.append(f"[PRATYAKSA] Direct match found.")
            trace.append(
                f"{icon} Source: {fact.evidence.source.value} | "
                f"Dynamic Confidence: {conf:.0%} (Base: {fact.evidence.confidence:.0%}, Reliability: {fact.evidence.reliability:.0%}) | Fresh: {fresh}"
            )
            trace.append(f"[VALIDATION] Trace: {fact.evidence.trace}")
            answer = self._direct_answer(statement, st, conf, fact)
            
            # 4-Level Hierarchical Graph (Simplified IDs)
            self._id_counter = 0
            ev_id = self._gen_id()
            ch_id = self._gen_id()
            ru_id = self._gen_id()
            co_id = self._gen_id()

            gd = GraphData(
                nodes=[
                    Node(ev_id, _safe_label(f"Evidence: {statement}"), "fact", st.lower(), level=1),
                    Node(ch_id, _safe_label(f"Epistemic Check: {fact.evidence.source.value.upper()} Verified"), "fact", st.lower(), level=2),
                    Node(ru_id, _safe_label(f"Logic Rule: {fact.statement}"), "rule", "valid", level=3),
                    Node(co_id, _safe_label(f"Conclusion: {st}"), "conclusion", st.lower(), level=4)
                ],
                edges=[
                    Edge(ev_id, ch_id, _safe_label("verified by")),
                    Edge(ch_id, ru_id, _safe_label("supports")),
                    Edge(ru_id, co_id, _safe_label("concludes"))
                ]
            )
            
            j_trace = {
                "confidence": conf,
                "base_confidence": fact.evidence.confidence,
                "reliability": fact.evidence.reliability,
                "pramana": fact.evidence.source.value,
                "source_trace": fact.evidence.trace,
                "sutra": getattr(fact, 'sutra', 'N/A')
            }

            justification = f"The conclusion is Valid because the {fact.evidence.source.value} evidence is verified and matches the record."
            if not fresh:
                st = "SUSPENDED"
                justification = f"Judgement is Suspended because the {fact.evidence.source.value} evidence is stale (older than 1 year), making it unreliable."
            elif conf < VALID_THRESHOLD:
                st = "SUSPENDED"
                justification = f"Judgement is Suspended because the evidence reliability ({conf:.0%}) is below the required 85% threshold."

            result = QueryResult(st, statement, conf, answer, trace, fact.evidence.source.value, gd, j_trace, justification_text=justification)
            self._cache[key] = result
            return result

        trace.append("[ANUMANA] No direct match — running forward-chain inference...")

        # 2️⃣  Forward chaining
        inferred = self._chain(statement, depth=0, visited=set(), trace=trace)
        if inferred:
            conf, chain_text, gd, j_trace = inferred
            st = _status(conf)
            justification = f"The conclusion is Valid because the inferred logic chain matches the universal rules in the Knowledge Base."
            result = QueryResult(st, statement, conf, answer, trace, Pramana.ANUMANA.value, gd, j_trace, justification_text=justification)
            self._cache[key] = result
            return result

        # 3️⃣  Fuzzy / partial match
        similar = self.kb.search_facts(statement, top_k=5)
        if similar:
            trace.append(f"[UPAMANA] Fuzzy match: {len(similar)} related facts found.")
            
            # Re-calculate similarity carefully here
            best_fact = similar[0]
            q_w = _idx_words(_norm(statement))
            f_w = _idx_words(_norm(best_fact.statement))
            sim = len(q_w & f_w) / len(q_w | f_w) if (q_w | f_w) else 0.0
            
            # The final confidence is a product of match similarity and fact confidence
            conf = best_fact.evidence.confidence * sim
            
            # User requirement: If > 85%, then VALID
            if conf >= VALID_THRESHOLD:
                st = "VALID"
                p_val = Pramana.SABDA.value
                trace.append(f"⚖️ [NYAYA] High-confidence match ({conf:.0%}) promoted to VALID Sabda Pramāṇa.")
                justification = f"The conclusion is Valid because a highly similar and verified record was found in the Knowledge Base."
            elif conf >= SUSPENDED_THRESHOLD:
                st = "SUSPENDED"
                p_val = Pramana.UPAMANA.value
                justification = f"Judgement is Suspended because the match is only partial ({sim:.0%}) or the evidence reliability is insufficient."
            else:
                st = "UNJUSTIFIED"
                p_val = Pramana.ANUPALABDHI.value
                justification = f"Rejected because no high-confidence evidence or similar records were found in the Knowledge Base."

            answer = (
                f"{'[KB:verified]' if st=='VALID' else '[UNVERIFIED]'} Factual match found via Upamana/Sabda:\n"
                f"'{best_fact.statement}' [{best_fact.evidence.source.value}, {best_fact.evidence.confidence:.0%}, similarity: {sim:.0%}]"
            )
            
            self._id_counter = 0
            ev_id, ch_id, ru_id, co_id = self._gen_id(), self._gen_id(), self._gen_id(), self._gen_id()

            gd = GraphData(
                nodes=[
                    Node(ev_id, _safe_label(f"Evidence: {statement}"), "fact", st.lower(), level=1),
                    Node(ch_id, _safe_label(f"Epistemic Check: {best_fact.evidence.source.value.upper()} Verified"), "fact", st.lower(), level=2),
                    Node(ru_id, _safe_label(f"Logic Rule: {best_fact.statement}"), "rule", "valid", level=3),
                    Node(co_id, _safe_label(f"Conclusion: {st}"), "conclusion", st.lower(), level=4)
                ],
                edges=[
                    Edge(ev_id, ch_id, _safe_label("verified by")),
                    Edge(ch_id, ru_id, _safe_label("supports")),
                    Edge(ru_id, co_id, _safe_label("concludes"))
                ]
            )
            
            j_trace = {
                "confidence": conf,
                "match_similarity": sim,
                "best_match": best_fact.statement,
                "sutra": "Upamana-Sutra"
            }

            result = QueryResult(st, statement, conf, answer, trace, p_val, gd, j_trace, justification_text=justification)
            self._cache[key] = result
            return result

        # 4️⃣  Not found
        trace.append("[ANUPALABDHI] No evidence found anywhere in the KB.")
        result = QueryResult(
            "UNJUSTIFIED", statement, 0.0,
            "[UNVERIFIED] No evidence for this claim exists in the Knowledge Base.",
            trace, Pramana.ANUPALABDHI.value,
            GraphData(nodes=[Node("conclusion", _safe_label(statement), "conclusion", "unjustified")]),
            justification_text="Rejected because no justified evidence found in the Knowledge Base."
        )
        self._cache[key] = result
        return result

    # ─────────────────────────────────────────────────────────

    def analyze(self, statement: str) -> QueryResult:
        """Mode 2 — Analyze: deep Pramāṇa breakdown with corpus stats."""
        base    = self.query(statement)
        trace   = list(base.trace)
        related = self.kb.search_facts(statement, top_k=12)

        # Pramāṇa distribution
        pramana_map: Dict[str, int] = {}
        conf_list: List[float] = []
        for f in related:
            p = f.evidence.source.value
            pramana_map[p] = pramana_map.get(p, 0) + 1
            conf_list.append(f.evidence.confidence)

        avg_conf = sum(conf_list) / len(conf_list) if conf_list else 0.0

        trace.append(f"\n[ANALYSIS] Corpus: {len(related)} related facts")
        trace.append(f"[ANALYSIS] Avg confidence: {avg_conf:.0%}")
        trace.append(f"[ANALYSIS] Pramāṇa distribution: {pramana_map}")

        # Build answer
        answer  = f"{base.answer}\n\n"
        answer += "**Pramāṇa Analysis Report:**\n"
        answer += f"• Total related evidence: {len(related)} facts\n"
        answer += f"• Corpus average confidence: {avg_conf:.0%}\n\n"
        answer += "**Evidence by Pramāṇa type:**\n"
        for p, cnt in sorted(pramana_map.items(), key=lambda x: -x[1]):
            answer += f"  {_pramana_icon(p)} {p}: {cnt} fact(s)\n"

        # Confidence gate check
        answer += "\n**Epistemic Gate Check (per Nyāya Sūtra):**\n"
        for label, threshold in [("VALID ≥ 60%", 0.60), ("SUSPENDED ≥ 30%", 0.30)]:
            met = base.confidence >= threshold
            answer += f"  {'✅' if met else '❌'} {label} — {'PASS' if met else 'FAIL'}\n"

        return QueryResult(
            base.status, statement, base.confidence, answer, trace, base.pramana, base.graph_data, base.json_trace
        )

    # ─────────────────────────────────────────────────────────

    def vipareeta(self, statement: str) -> QueryResult:
        """Mode 3 — Vipareeta: inverted-truth analysis (Vipareeta-khyāti)."""
        trace: List[str] = []
        trace.append(f"[VIPAREETA] Inverting: '{statement}'")

        direct = self.query(statement)
        trace.extend(direct.trace)

        # Check negation forms
        neg_forms = [
            f"not {statement}",
            f"absence of {statement}",
            f"{statement} is false",
            f"no {statement}",
        ]
        negations_found = []
        for nf in neg_forms:
            nf_fact = self.kb.get_fact(nf)
            if nf_fact:
                negations_found.append((nf, nf_fact.evidence.confidence))
                trace.append(f"[VIPAREETA] Negation found: '{nf}' (conf: {nf_fact.evidence.confidence:.0%})")

        # Check contradicting rules  (rules that infer NOT statement)
        contra_rules = self.kb.rules_with_consequent(f"not {statement}")

        # Build answer
        answer  = f"🎯 PAKSHA: '{statement}' → {direct.status} (conf: {direct.confidence:.0%})\n\n"

        if negations_found:
            answer += "⚡ PRATIKULA (Contradicting Evidence Found):\n"
            for neg_s, neg_c in negations_found:
                answer += f"  • '{neg_s}' (conf: {neg_c:.0%})\n"

        if contra_rules:
            answer += "\n⚡ Contradicting Inference Rules:\n"
            for r in contra_rules:
                answer += f"  • IF {r.antecedent} → NOT {statement} (vyapti: {r.vyapti_score:.2f})\n"

        if not negations_found and not contra_rules:
            answer += (
                f"🌌 VIPAREETA: No contradiction found.\n"
                f"  The inverted claim 'NOT {statement}' has no KB support.\n"
                f"  The original claim is epistemically consistent."
            )
        else:
            answer += (
                f"\n⚠️  EPISTEMIC CONFLICT: Both '{statement}' and its negation "
                f"have supporting evidence — claim is SUSPENDED pending resolution."
            )

        final_st = (
            "SUSPENDED"
            if (negations_found or contra_rules) and direct.status == "VALID"
            else direct.status
        )

        # USE CONFLICT RESOLVER FOR FINAL DECISION
        if negations_found or contra_rules:
            # Create a list of QueryResults for the resolver
            conflict_findings = [direct]
            for nf, nf_conf in negations_found:
                # Mock a Result for the resolver
                conflict_findings.append(QueryResult("VALID", nf, nf_conf, "", [], "sabda"))
            
            best = self.resolver.resolve_conflict(statement, conflict_findings)
            if best.statement != statement:
                answer += f"\n\n⚖️ **RESOLVED:** Conflict resolved in favor of '{best.statement}' due to higher epistemic weight."
                final_st = "SUSPENDED" # Still suspended because there is a strong challenger
            else:
                answer += f"\n\n⚖️ **RESOLVED:** Original claim '{statement}' maintained as it has higher epistemic weight."

        return QueryResult(
            final_st, statement, direct.confidence, answer, trace, Pramana.ANUPALABDHI.value, direct.graph_data, direct.json_trace
        )

    # ─────────────────────────────────────────────────────────

    def auto(self, statement: str) -> QueryResult:
        """
        Mode 4 — AUTO / Nyāya mode: runs all sub-modes and synthesises
        a single comprehensive answer in one pass.
        """
        trace: List[str] = []
        trace.append(f"[NYAYA-AUTO] Full Pramāṇa analysis: '{statement}'")

        # Sub-results
        base     = self.query(statement)
        related  = self.kb.search_facts(statement, top_k=8)

        # Pramāṇa corpus stats
        pramana_map: Dict[str, int] = {}
        conf_list: List[float] = []
        for f in related:
            p = f.evidence.source.value
            pramana_map[p] = pramana_map.get(p, 0) + 1
            conf_list.append(f.evidence.confidence)
        avg_conf = sum(conf_list) / len(conf_list) if conf_list else 0.0

        # Vipareeta check (light version — no recursion)
        neg_found = any(
            self.kb.get_fact(nf) for nf in [f"not {statement}", f"absence of {statement}"]
        )

        trace.extend(base.trace)
        trace.append(f"[AUTO] Corpus: {len(related)} related | Avg conf: {avg_conf:.0%}")
        if neg_found:
            trace.append("[AUTO] Contradicting evidence detected — status downgraded to SUSPENDED")

        # ── Compose answer ─────────────────────────────────────

        st_icon = {"VALID": "✅", "SUSPENDED": "⏸️", "UNJUSTIFIED": "❌", "INFERRED": "🔗"}.get(
            base.status, "•"
        )
        answer  = f"**Statement:** {statement}\n"
        answer += f"**Status:** {st_icon} {base.status}  (confidence: {base.confidence:.0%})\n\n"

        # Evidence verdict
        if base.status == "VALID":
            answer += "[KB:verified] This claim has verified, epistemically justified evidence.\n"
        elif base.status == "SUSPENDED":
            answer += "[UNVERIFIED] Evidence is weak, stale, or contradicted — judgement suspended.\n"
        else:
            answer += "[UNVERIFIED] No justified evidence found in the Knowledge Base.\n"

        # Related facts
        if related:
            answer += "\n**Related Knowledge (top matches):**\n"
            for rf in related[:5]:
                icon = "✅" if rf.evidence.confidence >= 0.7 else ("⏸️" if rf.evidence.confidence >= 0.4 else "⚠️")
                answer += (
                    f"  {icon} {rf.statement}  "
                    f"[{_pramana_icon(rf.evidence.source.value)} {rf.evidence.source.value}, "
                    f"{rf.evidence.confidence:.0%}]\n"
                )

        # Pramāṇa breakdown
        if pramana_map:
            answer += "\n**Pramāṇa Corpus:**\n"
            for p, cnt in sorted(pramana_map.items(), key=lambda x: -x[1]):
                answer += f"  {_pramana_icon(p)} {p}: {cnt}\n"
            answer += f"  Avg corpus confidence: {avg_conf:.0%}\n"

        # Epistemic gate
        answer += "\n**Epistemic Gate:**\n"
        c = base.confidence
        answer += f"  • Confidence: {c:.0%} → {'✅ PASS' if c >= 0.6 else ('⏸️ SUSPENDED' if c >= 0.3 else '❌ FAIL')}\n"

        # Vipareeta warning
        if neg_found:
            answer += "\n⚡ **Vipareeta Alert:** Contradicting evidence detected in KB.\n"

        # Primary Pramāṇa used
        if base.pramana:
            from .models import Pramana as P
            try:
                p_label = P(base.pramana).label
            except ValueError:
                p_label = base.pramana
            answer += f"\n**Primary Pramāṇa:** {p_label}\n"

        final_st = "SUSPENDED" if (neg_found and base.status == "VALID") else base.status
        justification = base.justification_text
        if neg_found and base.status == "VALID":
            justification = f"Judgement is Suspended because contradicting evidence was detected (Vipareeta), creating doubt in the original claim."

        return QueryResult(final_st, statement, base.confidence, answer, trace, base.pramana, base.graph_data, base.json_trace, justification_text=justification)

    # ── Internal: forward-chain inference ─────────────────────

    def _chain(
        self,
        target: str,
        depth: int,
        visited: Set[str],
        trace: List[str],
    ) -> Optional[Tuple[float, List[str], GraphData, dict]]:
        """
        Backward-style forward chaining: find rules whose consequent matches
        `target`, then verify (or recursively derive) their antecedent.
        """
        if depth >= MAX_CHAIN_DEPTH:
            return None

        t_key = _norm(target)
        if t_key in visited:
            return None
        visited.add(t_key)

        gd = GraphData()
        # Level 1: Evidence (starting target)
        gd.nodes.append(Node(self._gen_id(), _safe_label(f"Evidence: {target}"), "fact", "valid", 1))

        for rule in self.kb.rules_with_consequent(target):
            # DETECT SAVYABHICHARA (IRREGULARITY)
            context_facts = list(self.kb._facts.keys())
            if self.resolver.detect_savyabhichara(rule, context_facts):
                trace.append(f"⚠️ [SAVYABHICHARA] Irregularity detected for rule '{rule.antecedent} -> {rule.consequent}'. Rule bypassed.")
                continue

            ant_fact = self.kb.get_fact(rule.antecedent)
            if ant_fact:
                res = self._chain_direct(target, ant_fact, rule)
                if res:
                    trace.extend(res[1])
                    return res

            # Recurse: try to derive antecedent
            sub = self._chain(rule.antecedent, depth + 1, visited.copy(), trace)
            if sub:
                ant_conf, sub_chain, sub_gd, sub_j, sub_just = sub

                # DETECT SAVYABHICHARA (IRREGULARITY)
                if self.resolver.detect_savyabhichara(rule, context_facts):
                    trace.append(f"⚠️ [SAVYABHICHARA] Irregularity detected (chained) for rule '{rule.antecedent} -> {rule.consequent}'.")
                    continue

                conf = _geo_mean([ant_conf, rule.vyapti_score, rule.trust_score])
                chain = [f"[ANUMANA] Chained: '{rule.antecedent}' → '{rule.consequent}' (conf: {conf:.0%})"]
                trace.extend(chain)
                
                # Merge sub-graph
                gd.nodes.extend(sub_gd.nodes)
                gd.edges.extend(sub_gd.edges)
                
                rule_id = self._gen_id()
                con_id = self._gen_id()
                gd.nodes.append(Node(rule_id, _safe_label(f"Logic Rule: {rule.antecedent} to {rule.consequent}"), "rule", "valid", level=3))
                gd.nodes.append(Node(con_id, _safe_label(f"Conclusion: {target}"), "conclusion", "valid", level=4))
                
                sub_res_node = next((n for n in sub_gd.nodes if n.level == 4), None)
                sub_res_id = sub_res_node.id if sub_res_node else self._gen_id()

                ch_id = self._gen_id()
                gd.nodes.append(Node(ch_id, _safe_label("Epistemic Check: Logic Consistency Verified"), "fact", "valid", level=2))
                gd.edges.append(Edge(sub_res_id, ch_id, _safe_label("verified by")))
                gd.edges.append(Edge(ch_id, rule_id, _safe_label("supports")))
                gd.edges.append(Edge(rule_id, con_id, _safe_label("concludes")))
                
                j_trace = {
                    "confidence": conf,
                    "chained_from": sub_chain[0] if sub_chain else "N/A",
                    "rule": f"{rule.antecedent} -> {rule.consequent}",
                    "sutra": getattr(rule, 'sutra', 'N/A')
                }
                justification = f"The conclusion is Valid because the inferred logic chain matches the universal '{rule.antecedent} -> {rule.consequent}' rule."
                return conf, chain, gd, j_trace, justification

        return None

    def _chain_direct(self, statement: str, fact: Fact, rule: Rule) -> Tuple[float, List[str], GraphData, dict, str]:
        conf = _geo_mean([
            fact.evidence.confidence,
            rule.vyapti_score,
            rule.trust_score,
        ])
        chain = [
            f"[ANUMANA] Rule: IF '{rule.antecedent}' THEN '{rule.consequent}'",
            f"  Premise: '{fact.statement}' (conf: {fact.evidence.confidence:.0%})",
            f"  Vyapti: {rule.vyapti_score:.2f} | Derived: {conf:.0%}",
        ]
        
        # Graph construction...
        ev_id, ch_id, ru_id, co_id = self._gen_id(), self._gen_id(), self._gen_id(), self._gen_id()
        gd = GraphData(
            nodes=[
                Node(ev_id, _safe_label(f"Evidence: {fact.statement}"), "fact", "valid", level=1),
                Node(ch_id, _safe_label(f"Epistemic Check: {fact.evidence.source.value.upper()} Verified"), "fact", "valid", level=2),
                Node(ru_id, _safe_label(f"Logic Rule: {rule.antecedent} to {rule.consequent}"), "rule", "valid", level=3),
                Node(co_id, _safe_label(f"Conclusion: {rule.consequent}"), "conclusion", "valid", level=4)
            ],
            edges=[
                Edge(ev_id, ch_id, _safe_label("verified by")),
                Edge(ch_id, ru_id, _safe_label("supports")),
                Edge(ru_id, co_id, _safe_label("concludes"))
            ]
        )
        
        j_trace = {
            "confidence": conf,
            "rule": f"{rule.antecedent} -> {rule.consequent}",
            "sutra": getattr(rule, 'sutra', 'N/A'),
            "type": "anumana"
        }
        
        justification = f"The conclusion is Valid because the {fact.evidence.source.value} evidence matches the universal '{rule.antecedent} -> {rule.consequent}' rule."
        return conf, chain, gd, j_trace, justification

        return None

    @staticmethod
    def _direct_answer(statement: str, status: str, conf: float, fact) -> str:
        icon = _pramana_icon(fact.evidence.source.value)
        prefix = {
            "VALID":       "[KB:verified]",
            "SUSPENDED":   "[UNVERIFIED]",
            "UNJUSTIFIED": "[UNVERIFIED]",
        }.get(status, "")
        return (
            f"{prefix} '{statement}' is **{status}**\n"
            f"{icon} Pramāṇa: {fact.evidence.source.value} | Confidence: {conf:.0%}\n"
            f"Source: {fact.evidence.trace}"
        )

    # ── Answer formatting ─────────────────────────────────────

def generate_reasoning_trace(statement: str, kb_path: str = "data/kb.json") -> dict:
    """
    Plug-and-play function for Streamlit.
    Returns a dict with 'mermaid' string and 'json_trace' object.
    """
    from src.knowledge_base import KnowledgeBase
    kb = KnowledgeBase()
    kb.load(kb_path)
    engine = InferenceEngine(kb)
    result = engine.auto(statement)
    
    return {
        "mermaid": engine._generate_mermaid(result.graph_data.nodes, result.graph_data.edges),
        "json_trace": result.json_trace,
        "status": result.status,
        "confidence": result.confidence,
        "justification": result.justification_text
    }

if __name__ == "__main__":
    # Example usage / test
    trace = generate_reasoning_trace("Socrates is mortal", "prona/data/kb.json")
    print("STATUS:", trace["status"])
    print("MERMAID:\n", trace["mermaid"])
