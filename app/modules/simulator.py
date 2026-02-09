from pydantic import BaseModel, Field
from typing import List
from app.core.llm_client import llm_client
from app.modules.structurer import BusinessModel
import json

class AtomicAction(BaseModel):
    actor: str = Field(description="Who performs the action")
    action: str = Field(description="What action is performed")
    object: str = Field(description="On what object")

class Scenario(BaseModel):
    name: str = Field(description="Name of the scenario (Happy/Risk/Edge)")
    type: str = Field(description="Type of scenario: happy, risk, edge")
    actions: List[AtomicAction] = Field(description="Sequence of atomic actions")

class Simulator:
    SYSTEM_PROMPT = """
    You are a Simulation Expert.
    Based on the provided Business Model, generate 3 specific scenarios:
    1. Happy Path: Standard successful transaction.
    2. Risk Path: Potential failure in Money Flow or Data Flow.
    3. Edge Case: Dispute, Refund, or unexpected user behavior.

    For each scenario, break it down into a sequence of "Atomic Actions".
    Example Action: {"actor": "User", "action": "Deposit", "object": "Money"}

    Output MUST be a JSON list of 3 Scenario objects.
    Response MUST be in Korean.
    """

    async def execute(self, model: BusinessModel) -> List[Scenario]:
        prompt = f"Business Model: {model.model_dump_json()}"
        response = await llm_client.generate(self.SYSTEM_PROMPT, prompt)
        try:
            clean_response = response.replace("```json", "").replace("```", "").strip()
            data = json.loads(clean_response)
            scenarios = []
            for item in data:
                scenarios.append(Scenario(**item))
            return scenarios
        except Exception as e:
            print(f"Simulation Error: {e}")
            return []

simulator = Simulator()
