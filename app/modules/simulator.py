from pydantic import BaseModel, Field
from typing import List
from app.core.llm_client import llm_client
from app.modules.structurer import BusinessModel
import json
import json_repair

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
    Based on the provided Business Model, generate 3 specific scenarios (Happy, Risk, Edge).
    
    Output format MUST be a valid JSON LIST like:
    [
      {
        "name": "Scenario Name",
        "type": "happy",
        "actions": [
          {"actor": "User", "action": "Login", "object": "App"}
        ]
      }
    ]
    Response MUST be valid JSON only. No markdown formatting.
    """

    async def execute(self, model: BusinessModel) -> List[Scenario]:
        prompt = f"Business Model: {model.model_dump_json()}"
        response = await llm_client.generate(self.SYSTEM_PROMPT, prompt)
        try:
            # Robust parsing
            data = json_repair.loads(response)
            scenarios = []
            if isinstance(data, list):
                for item in data:
                    scenarios.append(Scenario(**item))
            return scenarios
        except Exception as e:
            print(f"Simulation Error: {e}")
            return []

simulator = Simulator()
