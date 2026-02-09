from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any

from app.modules.structurer import structurer, BusinessModel
from app.modules.simulator import simulator, Scenario
from app.modules.investigator import investigator, LegalEvidence
from app.modules.auditor import auditor, RiskReport

router = APIRouter()

class AnalyzeRequest(BaseModel):
    idea: str

class ScenarioResult(BaseModel):
    scenario: Scenario
    evidence: LegalEvidence
    risk_report: RiskReport

class AnalyzeResponse(BaseModel):
    business_model: BusinessModel
    results: List[ScenarioResult]

@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_idea(request: AnalyzeRequest):
    # 1. Structure the Idea
    try:
        model = await structurer.execute(request.idea)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Structuring failed: {str(e)}")

    # 2. Simulate Scenarios
    try:
        scenarios = await simulator.execute(model)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation failed: {str(e)}")

    # 3. Investigate & Audit Loop
    results = []
    for scenario in scenarios:
        # Investigate (Search laws)
        evidence = await investigator.execute(scenario)
        
        # Audit (Check risks)
        report = await auditor.execute(scenario, evidence)
        
        results.append(ScenarioResult(
            scenario=scenario,
            evidence=evidence,
            risk_report=report
        ))

    return AnalyzeResponse(business_model=model, results=results)
