import json
import os
from datetime import datetime


def generate_knowledge_report():
    kb_path = "data/kb.json"
    report_path = "knowledge_report.txt"

    if not os.path.exists(kb_path):
        print("Error: KB file nahi mili!")
        return

    with open(kb_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    facts = []
    rules = []
    last_query = None

    # Current format: { "facts": {...}, "rules": [...], "last_query": {...} }
    if isinstance(data, dict) and ("facts" in data or "rules" in data):
        facts_map = data.get("facts", {})
        if isinstance(facts_map, dict):
            facts = [v for v in facts_map.values() if isinstance(v, dict) and "statement" in v]

        rules_list = data.get("rules", [])
        if isinstance(rules_list, list):
            rules = [
                r
                for r in rules_list
                if isinstance(r, dict) and "antecedent" in r and "consequent" in r
            ]

        last_query = data.get("last_query")

    # Legacy format: dict of facts
    elif isinstance(data, dict):
        facts = [v for v in data.values() if isinstance(v, dict) and "statement" in v]
        rules = []

    # Very old/alternate: list of records
    elif isinstance(data, list):
        facts = [item for item in data if isinstance(item, dict) and "statement" in item]
        rules = [
            item
            for item in data
            if isinstance(item, dict) and "antecedent" in item and "consequent" in item
        ]

    else:
        print("Error: KB format samajh nahi aaya (list/dict expected).")
        return

    with open(report_path, "w", encoding="utf-8") as r:
        r.write("=" * 40 + "\n")
        r.write("📜 PRAMANA KNOWLEDGE AUDIT REPORT\n")
        r.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        r.write("=" * 40 + "\n\n")

        r.write("📊 SUMMARY:\n")
        r.write(f"- Total Evidence (Facts): {len(facts)}\n")
        r.write(f"- Total Logic Rules (Vyapti): {len(rules)}\n\n")

        if isinstance(last_query, dict):
            status = last_query.get("status", "UNKNOWN")
            statement = last_query.get("statement", "")
            r.write("LAST QUERY RESULT:\n")
            r.write(f'- Statement: "{statement}"\n')
            r.write(f"  Status: [{status}]\n\n")

        r.write("✅ VERIFIED FACTS (Pratyaksha/Sabda):\n")
        for i, fact in enumerate(facts, 1):
            evidence = fact.get("evidence") if isinstance(fact.get("evidence"), dict) else {}
            source = fact.get("source") or evidence.get("source") or "Unknown"
            trust = fact.get("trust")
            if trust is None:
                trust = evidence.get("confidence", 0)
            statement = fact.get("statement", "")

            r.write(f"  {i}. [{source}] {statement} (Trust: {trust})\n")

        r.write("\n⚖️ LOGICAL RULES (Anumana):\n")
        for i, rule in enumerate(rules, 1):
            vyapti = rule.get("vyapti_score", rule.get("vyapti", 1.0))
            r.write(
                f"  {i}. IF {rule['antecedent']} -> THEN {rule['consequent']} "
                f"(Vyapti: {vyapti})\n"
            )

        r.write("\n" + "=" * 40 + "\n")
        r.write("End of Report\n")

    print(f"Report successfully generate ho gayi hai: {report_path}")


if __name__ == "__main__":
    generate_knowledge_report()
