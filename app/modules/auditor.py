from pydantic import BaseModel, Field
from app.core.llm_client import llm_client
from app.modules.simulator import Scenario
from app.modules.investigator import LegalEvidence
import json
import json_repair

class RiskReport(BaseModel):
    risk_level: str = Field(description="Critical, Warning, or Safe")
    verdict: str = Field(description="Detailed analysis of the risk")
    citation: str = Field(description="Specific law or precedent cited")

class Auditor:
    SYSTEM_PROMPT = """
    You are a Senior Legal Auditor.
    Compare the 'Scenario' (User Action) with the 'Legal Evidence' (Laws/Precedents).
    Judge the risk level (Critical/Warning/Safe).
    Cite the specific law or precedent that justifies your verdict.
    Output JSON Format Template:
    {
        "risk_level": "Critical | Warning | Safe",
        "verdict": "Detailed legal reasoning...",
        "citation": "Specific Law Name Article X"
    }
    Response MUST be valid JSON only. No markdown formatting.
    Response MUST be in Korean.
    """

    async def execute(self, scenario: Scenario, evidence: LegalEvidence) -> RiskReport:
        prompt = f"""
        Scenario: {scenario.model_dump_json()}
        Evidence Summary: {evidence.summary}
        Evidence Details: {evidence.relevant_laws}
        """
        response = await llm_client.generate(self.SYSTEM_PROMPT, prompt)
        try:
            data = json_repair.loads(response)
            return RiskReport(**data)
        except Exception as e:
            print(f"Audit Error: {e}")
            return RiskReport(risk_level="Unknown", verdict="Audit Failed", citation="")

auditor = Auditor()
