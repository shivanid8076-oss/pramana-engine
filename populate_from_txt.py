import re
import sys
import os

# Add prona to path
sys.path.append(os.path.join(os.getcwd(), 'prona'))

from src.cli_engine import NyayaEngine
from src.models import Fact, Evidence, Rule, Pramana

def populate():
    input_file = "facts_and_rules_complete.txt"
    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found.")
        return

    eng = NyayaEngine("data/kb.json")
    
    with open(input_file, 'r') as f:
        lines = f.readlines()
    
    current_pramana = Pramana.SABDA
    facts_added = 0
    rules_added = 0
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
            
        # Section Detection
        if "[PRATYAKSHA" in line:
            current_pramana = Pramana.PRATYAKSA
            i += 1
            continue
        elif "[ANUMANA" in line:
            current_pramana = Pramana.ANUMANA
            i += 1
            continue
        elif "[SHABDA" in line:
            current_pramana = Pramana.SABDA
            i += 1
            continue
        elif "[UPAMANA" in line:
            current_pramana = Pramana.UPAMANA
            i += 1
            continue
        elif "[ANUPALABDHI" in line:
            current_pramana = Pramana.ANUPALABDHI
            i += 1
            continue
        elif "INFERENCE RULES" in line:
            current_pramana = Pramana.ANUMANA # Standard for rules
            i += 1
            continue

        # Check for Rules first to avoid matching them as facts
        # Example: "    1. IF   : Smoke"
        rule_match = re.search(r'^\s*\d+\.\s+IF\s+:\s*(.+)$', lines[i])
        if rule_match:
            ant = rule_match.group(1).strip()
            con = ""
            vyapti = 0.90
            
            # Find THEN
            j = i + 1
            while j < len(lines) and "THEN" not in lines[j]:
                j += 1
            if j < len(lines):
                con = lines[j].split(":", 1)[1].strip()
                
                # Find Vyapti
                k = j + 1
                while k < len(lines) and "Vyapti" not in lines[k]:
                    k += 1
                if k < len(lines):
                    v_str = lines[k].split(":", 1)[1].strip()
                    try: vyapti = float(v_str)
                    except: vyapti = 0.90
                    
            eng.add_rule(Rule(ant, con, vyapti, current_pramana, 1.0, True))
            rules_added += 1
            i = j + 2 # Skip ahead
            continue

        # Check for Facts
        # Example: "    1. Sky is blue"
        fact_match = re.search(r'^\s*\d+\.\s+(.+)$', lines[i])
        if fact_match:
            stmt = fact_match.group(1).strip()
            source = "imported"
            conf = 0.85
            
            # Find Source
            j = i + 1
            while j < len(lines) and "Source" not in lines[j] and not re.search(r'^\s*\d+\.', lines[j]):
                j += 1
            
            if j < len(lines) and "Source" in lines[j]:
                source = lines[j].split(":", 1)[1].strip()
                
                # Find Confidence
                k = j + 1
                while k < len(lines) and "Confidence" not in lines[k] and not re.search(r'^\s*\d+\.', lines[k]):
                    k += 1
                if k < len(lines) and "Confidence" in lines[k]:
                    c_str = lines[k].split(":", 1)[1].strip().replace("%", "")
                    try: conf = float(c_str) / 100.0
                    except: conf = 0.85
            
            eng.add_fact(Fact(stmt, True, Evidence(current_pramana, source, conf)))
            facts_added += 1
            i = j + 1
            continue
            
        i += 1
        
    eng.save_kb("data/kb.json")
    print(f"Success: Imported {facts_added} facts and {rules_added} rules.")
    stats = eng.knowledge_base.stats()
    print(f"Total KB Stats: {stats['facts']} facts, {stats['rules']} rules.")

if __name__ == "__main__":
    populate()
