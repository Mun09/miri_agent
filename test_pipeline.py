import asyncio
import sys
import os

# Ensure app is in python path
sys.path.append(os.getcwd())

from app.modules.structurer import structurer
from app.modules.simulator import simulator
from app.modules.investigator import investigator
from app.modules.auditor import auditor
from app.api.routes import AnalyzeRequest, analyze_idea
from app.core.config import settings

# Force Mock Mode for testing
settings.LAW_API_ID = ""

async def test_pipeline():
    print(">>> Starting Miri Pipeline Test (Mock Mode) <<<")
    
    test_idea = "A platform where users can rent their unused parking spots to others."
    print(f"Input Idea: {test_idea}\n")

    # 1. Structure
    print("--- Stage 1: Structurer ---")
    model = await structurer.execute(test_idea)
    print(f"Business Model: {model.model_dump_json(indent=2)}\n")

    # 2. Simulate
    print("--- Stage 2: Simulator ---")
    scenarios = await simulator.execute(model)
    print(f"Generated {len(scenarios)} scenarios.")
    for s in scenarios:
        print(f"- [{s.type}] {s.name}")
    print()

    # 3. Investigate & Audit (Run for the first scenario only to save time/tokens)
    if scenarios:
        target_scenario = scenarios[0]
        print(f"--- Stage 3: Investigator (Testing on '{target_scenario.name}') ---")
        evidence = await investigator.execute(target_scenario)
        print(f"Evidence Summary: {evidence.summary}")
        print(f"Laws Found: {len(evidence.relevant_laws)}\n")

        print("--- Stage 4: Auditor ---")
        report = await auditor.execute(target_scenario, evidence)
        print(f"Risk Level: {report.risk_level}")
        print(f"Verdict: {report.verdict}")
        print(f"Citation: {report.citation}\n")

    print(">>> Test Complete <<<")

if __name__ == "__main__":
    asyncio.run(test_pipeline())
