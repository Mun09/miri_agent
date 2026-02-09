from pydantic import BaseModel, Field
from typing import List
from app.core.llm_client import llm_client
import json

class Stakeholders(BaseModel):
    platform_role: str = Field(description="Role of the platform")
    users: List[str] = Field(description="List of user types")

class Mechanisms(BaseModel):
    money_flow: str = Field(description="How money moves")
    data_collection: List[str] = Field(description="What data is collected")
    service_delivery: str = Field(description="How service is delivered")

class BusinessModel(BaseModel):
    project_name: str = Field(description="Name of the project")
    business_type: str = Field(description="Type of business (e.g. O2O, Fintech)")
    stakeholders: Stakeholders
    mechanisms: Mechanisms
    regulatory_tags: List[str] = Field(description="List of relevant regulatory keywords")

class Structurer:
    SYSTEM_PROMPT = """
    You are a Harvard Business School Professor specializing in Strategy.
    Analyze the user's business idea and structure it into a detailed JSON format.
    Output MUST be valid JSON matching the schema:
    {
        "project_name": "...",
        "business_type": "...",
        "stakeholders": {
            "platform_role": "...",
            "users": ["..."]
        },
        "mechanisms": {
            "money_flow": "...",
            "data_collection": ["..."],
            "service_delivery": "..."
        },
        "regulatory_tags": ["..."]
    }
    Response MUST be in Korean.
    """

    async def execute(self, user_input: str) -> BusinessModel:
        response = await llm_client.generate(self.SYSTEM_PROMPT, user_input)
        try:
            # Basic cleaning of code blocks
            clean_response = response.replace("```json", "").replace("```", "").strip()
            data = json.loads(clean_response)
            return BusinessModel(**data)
        except Exception as e:
            print(f"Structure Error: {e}")
            # Return empty/default model on failure for robustness
            return BusinessModel(
                project_name="Error parsing",
                business_type="Error",
                stakeholders=Stakeholders(platform_role="Error", users=[]),
                mechanisms=Mechanisms(money_flow="Error", data_collection=[], service_delivery="Error"),
                regulatory_tags=[]
            )

structurer = Structurer()
