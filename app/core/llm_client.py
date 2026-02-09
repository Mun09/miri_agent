from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from app.core.config import settings

class LLMClient:
    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY
        self.is_mock = not self.api_key or self.api_key.strip() == ""
        
        if not self.is_mock:
            self.llm = ChatOpenAI(
                model="gpt-4o",
                api_key=self.api_key,
                temperature=0.7
            )

    async def generate(self, system_prompt: str, user_input: str) -> str:
        if self.is_mock:
            return self._mock_generate(system_prompt)

        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_input)
            ]
            response = await self.llm.ainvoke(messages)
            return response.content
        except Exception as e:
            print(f"LLM Error: {e}")
            return "Error generating response."

    def _mock_generate(self, system_prompt: str) -> str:
        """Return dummy JSON or text based on context."""
        if "Hardware" in system_prompt or "Harvard" in system_prompt:
             # Structurer
            return """
            {
                "project_name": "Mock Project",
                "business_type": "Mock Type",
                "stakeholders": {
                    "platform_role": "Mock Broker",
                    "users": ["User", "Provider"]
                },
                "mechanisms": {
                    "money_flow": "Direct",
                    "data_collection": ["Location", "Chat"],
                    "service_delivery": "Offline"
                },
                "regulatory_tags": ["Tag1", "Tag2"]
            }
            """
        elif "Simulation Expert" in system_prompt:
             # Simulator
            return """
            [
                {
                    "name": "Happy Path",
                    "type": "happy",
                    "actions": [{"actor": "User", "action": "Login", "object": "App"}]
                },
                {
                    "name": "Risk Path",
                    "type": "risk",
                    "actions": [{"actor": "Hacker", "action": "Steal", "object": "Data"}]
                },
                {
                    "name": "Edge Case",
                    "type": "edge",
                    "actions": [{"actor": "Server", "action": "Crash", "object": "System"}]
                }
            ]
            """
        elif "Legal Search Assistant" in system_prompt:
            return '["Mock Law", "Mock Regulation", "Mock Precedent"]'
        elif "Legal Auditor" in system_prompt:
             return """
            {
                "risk_level": "Safe",
                "verdict": "This is a mock verdict.",
                "citation": "Mock Law Art. 1"
            }
            """
        else:
            return "Mock LLM Response."

llm_client = LLMClient()
