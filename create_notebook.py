import json
import base64

# --- 1. Header (Updated title) ---
c1_src = [
    "# Miri - Regulatory Risk Simulation (EXAONE-3.5 GGUF Edition)",
    "",
    "This notebook runs the **Miri** pipeline using **LGAI-EXAONE/EXAONE-3.5-7.8B-Instruct-GGUF** (Q4_K_M) via **llama-cpp-python**.",
    "This version is optimized for lower GPU RAM usage in Colab.",
    "",
    "### **Runtime Setting**",
    "**Important:** Change Runtime type to **T4 GPU**.",
    "1. Menu > Runtime > Change runtime type",
    "2. Hardware accelerator: **GPU**"
]

# --- 2. Install (llama-cpp-python with CUDA) ---
c2_src = [
    "# 1. Install Dependencies",
    "# Ensure CUDA support for llama-cpp-python",
    "!CMAKE_ARGS=\"-DGGML_CUDA=on\" pip install llama-cpp-python",
    "!pip install huggingface_hub xmltodict pydantic langchain json_repair"
]

# --- 3. Imports ---
c3_src = [
    "# 2. Imports & Configuration",
    "from huggingface_hub import hf_hub_download",
    "from llama_cpp import Llama",
    "from pydantic import BaseModel, Field",
    "from typing import List, Dict, Any, Tuple",
    "import json",
    "import asyncio",
    "import xmltodict",
    "import aiohttp",
    "import re",
    "import json_repair",
    "",
    "print(\"Libraries imported.\")"
]

# --- 4. Load Model (GGUF) ---
c4_src = [
    "# 3. Load EXAONE-3.5 GGUF Model",
    "REPO_ID = \"LGAI-EXAONE/EXAONE-3.5-7.8B-Instruct-GGUF\"",
    "FILENAME = \"EXAONE-3.5-7.8B-Instruct-Q4_K_M.gguf\"",
    "",
    "print(f\"Downloading {FILENAME} from {REPO_ID}...\")",
    "model_path = hf_hub_download(repo_id=REPO_ID, filename=FILENAME)",
    "",
    "print(\"Loading model into GPU with llama-cpp-python...\")",
    "llm = Llama(",
    "    model_path=model_path,",
    "    n_gpu_layers=-1, # Offload all layers to GPU",
    "    n_ctx=4096,      # Context window",
    "    verbose=True",
    ")",
    "",
    "print(\"Model loaded successfully.\")"
]

# --- 5. LLM Client (Adapted for llama-cpp) ---
c5_src = [
    "# 4. Define LLM Client (Wrapper for Llama-cpp)",
    "class EXAONEClient:",
    "    async def generate(self, system_prompt: str, user_input: str) -> str:",
    "        # Construct prompt manually for EXAONE format",
    "        full_prompt = f\"[|System|]{system_prompt}[|User|]{user_input}[|Assistant|]\"",
    "        ",
    "        try:",
    "            # Run inference",
    "            # Note: llama-cpp is synchronous. In a real async app, use run_in_executor.",
    "            # For this notebook demo, direct call is fine.",
    "            output = llm(",
    "                full_prompt,",
    "                max_tokens=2048,",
    "                temperature=0.7,",
    "                top_p=0.9,",
    "                stop=[\"[|End|]\"], # Stop token",
    "                echo=False",
    "            )",
    "            ",
    "            response = output['choices'][0]['text']",
    "            return response.strip()",
    "        except Exception as e:",
    "            print(f\"LLM Error: {e}\")",
    "            return \"Error\"",
    "",
    "llm_client = EXAONEClient()"
]

# --- 6. API Handler (Same) ---
c6_src = [
    "# 5. Law API Handler (Async + Mock Mode Support)",
    "",
    "class NationalLawAPI:",
    "    def __init__(self, api_id=\"\", base_url=\"http://www.law.go.kr/DRF\"):",
    "        self.base_url = base_url",
    "        self.api_id = api_id",
    "        self.is_mock = not bool(self.api_id)",
    "",
    "    def _force_list(self, data: Any) -> List[Any]:",
    "        if not data: return []",
    "        if isinstance(data, list): return data",
    "        return [data]",
    "",
    "    async def _fetch(self, url: str) -> Dict[str, Any]:",
    "        async with aiohttp.ClientSession() as session:",
    "            try:",
    "                async with session.get(url) as response:",
    "                    if response.status != 200: return {}",
    "                    content = await response.text()",
    "                    return xmltodict.parse(content)",
    "            except: return {}",
    "",
    "    def get_public_url(self, target: str, id: str) -> str:",
    "        if target == 'law': return f\"https://www.law.go.kr/LSW/lsInfoP.do?lsiSeq={id}\"",
    "        elif target == 'admrul': return f\"https://www.law.go.kr/LSW/admRulLsInfoP.do?admRulSeq={id}\"",
    "        elif target == 'prec': return f\"https://www.law.go.kr/LSW/precInfoP.do?precSeq={id}\"",
    "        return \"\"",
    "",
    "    async def search_list(self, target: str, query: str) -> List[Dict[str, Any]]:",
    "        if self.is_mock: return self._mock_search(target, query)",
    "        url = f\"{self.base_url}/url/LawSearch.do?OC={self.api_id}&target={target}&type=XML&query={query}\"",
    "        data = await self._fetch(url)",
    "        root_key = {'law': 'LawSearch', 'admrul': 'AdmrulSearch', 'prec': 'PrecSearch'}.get(target, 'LawSearch')",
    "        try:",
    "            search_data = data.get(root_key, {})",
    "            result = search_data.get(target, [])",
    "            return self._force_list(result)",
    "        except AttributeError: return []",
    "",
    "    async def get_detail(self, target: str, id: str) -> str:",
    "        if self.is_mock: return self._mock_detail(target, id)",
    "        service_url = {'law': 'LawService', 'admrul': 'LawService', 'prec': 'PrecService'}.get(target, 'LawService')",
    "        url = f\"{self.base_url}/url/{service_url}.do?OC={self.api_id}&target={target}&ID={id}&type=XML\"",
    "        data = await self._fetch(url)",
    "        try: return str(data)",
    "        except: return \"Error\"",
    "",
    "    def _mock_search(self, target: str, query: str) -> List[Dict[str, Any]]:",
    "        return [{",
    "            \"MST\": 12345, ",
    "            \"법령명한글\": f\"Mock Law about {query}\", ",
    "            \"법령일련번호\": \"24680\",",
    "            \"판례일련번호\": \"13579\",",
    "            \"행정규칙일련번호\": \"98765\"",
    "        }]",
    "",
    "    def _mock_detail(self, target: str, id: str) -> str:",
    "        return f\"[Mock Detail for {target} {id}]: Relevant legal text regarding this issue...\"",
    "",
    "law_api = NationalLawAPI() # Defaults to Mock Mode"
]

# 7. Schemas (Same)
c7_src = [
    "# 6. Define Module Schemas",
    "",
    "class Stakeholders(BaseModel):",
    "    platform_role: str = Field(description=\"Role of the platform\")",
    "    users: List[str] = Field(description=\"List of user types\")",
    "",
    "class Mechanisms(BaseModel):",
    "    money_flow: str = Field(description=\"How money moves\")",
    "    data_collection: List[str] = Field(description=\"What data is collected\")",
    "    service_delivery: str = Field(description=\"How service is delivered\")",
    "",
    "class BusinessModel(BaseModel):",
    "    project_name: str = Field(description=\"Name of the project\")",
    "    business_type: str = Field(description=\"Type of business\")",
    "    stakeholders: Stakeholders",
    "    mechanisms: Mechanisms",
    "    regulatory_tags: List[str] = Field(description=\"List of regulatory keywords\")",
    "",
    "class AtomicAction(BaseModel):",
    "    actor: str",
    "    action: str",
    "    object: str",
    "",
    "class Scenario(BaseModel):",
    "    name: str",
    "    type: str",
    "    actions: List[AtomicAction]",
    "",
    "class LegalEvidence(BaseModel):",
    "    relevant_laws: List[str] = Field(default_factory=list)",
    "    summary: str",
    "",
    "class RiskReport(BaseModel):",
    "    risk_level: str",
    "    verdict: str",
    "    citation: str",
    "",
    "print(\"Classes defined.\")"
]

# 8. Modules (Same logic, prompt strings defined here)
c_structurer_prompt = """
    당신은 하버드 비즈니스 스쿨의 전략 담당 교수입니다.
    사용자의 비즈니스 아이디어를 분석하여 상세한 JSON 포맷으로 구조화하십시오.
    반드시 다음 스키마와 일치하는 유효한 JSON만 출력해야 합니다:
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
    응답은 반드시 한국어로 작성하십시오.
"""

c_simulator_prompt = """
    당신은 시뮬레이션 전문가입니다.
    비즈니스 모델을 바탕으로 Happy(성공), Risk(위험), Edge(예외) 3가지 시나리오를 생성하십시오.
    각 시나리오는 'actor', 'action', 'object' 키를 가진 'actions' 리스트를 포함해야 합니다.
    반드시 다음 JSON List 형식을 엄격히 준수하여 출력하십시오:
    [
      {
        "name": "Happy Path Scenario",
        "type": "happy",
        "actions": [
          {"actor": "User", "action": "Request", "object": "Refund"}
        ]
      },
      { "name": "Risk Path...", ... }
    ]
    응답은 오직 JSON List만 출력하고, 다른 설명은 포함하지 마십시오.
"""

c_structurer = [
    "class Structurer:",
    "    SYSTEM_PROMPT = \"\"\"" + c_structurer_prompt + "\"\"\"",
    "    async def execute(self, user_input: str) -> BusinessModel:",
    "        print(\"\\n[1] Structuring Business Model...\")",
    "        response = await llm_client.generate(self.SYSTEM_PROMPT, user_input)",
    "        try:",
    "            return BusinessModel(**json_repair.loads(response))",
    "        except Exception as e:",
    "            print(f\"Structurer Error: {e}\")",
    "            print(f\"Raw: {response}\")",
    "            raise e"
]

c_simulator = [
    "class Simulator:",
    "    SYSTEM_PROMPT = \"\"\"" + c_simulator_prompt + "\"\"\"",
    "    async def execute(self, model: BusinessModel) -> List[Scenario]:",
    "        print(\"\\n[2] Simulating Scenarios...\")",
    "        prompt = f\"Business Model: {model.json()}\"",
    "        response = await llm_client.generate(self.SYSTEM_PROMPT, prompt)",
    "        try:",
    "            data = json_repair.loads(response)",
    "            return [Scenario(**s) for s in data]",
    "        except Exception as e:",
    "            print(f\"Simulator Error: {e}\")",
    "            return []"
]

c_investigator = [
    "class Investigator:",
    "    async def _expand_query(self, action: AtomicAction) -> List[str]:",
    "        prompt = f\"Action: {action.actor} {action.action} {action.object}\\n한국 법률 검색을 위한 3가지 검색 키워드로 변환하십시오 (JSON 리스트 문자열만 출력).\"",
    "        response = await llm_client.generate(\"JSON 리스트 문자열만 출력하십시오.\", prompt)",
    "        try: return json_repair.loads(response)",
    "        except: return [action.object]",
    "",
    "    async def execute(self, scenario: Scenario) -> LegalEvidence:",
    "        print(f\"\\n[3] Investigating Scenario: {scenario.name}...\")",
    "        evidence = LegalEvidence(summary=\"\", relevant_laws=[])",
    "        ",
    "        targets = ['law', 'prec', 'admrul'] # 법령(Law), 판례(Precedent), 행정규칙(Administrative Rule)",
    "        target_names = {'law': '법령', 'prec': '판례', 'admrul': '행정규칙'}",
    "        ",
    "        for action in scenario.actions[:2]:",
    "            keywords = await self._expand_query(action)",
    "            print(f\"   Action '{action.action}' -> Keywords: {keywords}\")",
    "            ",
    "            for kw in keywords:",
    "                for target in targets:",
    "                    res = await law_api.search_list(target, kw)",
    "                    if res:",
    "                        # Extract ID based on target type (Mock data has all keys available)",
    "                        item = res[0]",
    "                        doc_id = item.get('법령일련번호') or item.get('판례일련번호') or item.get('행정규칙일련번호')",
    "                        if not doc_id: continue",
    "                        ",
    "                        link = law_api.get_public_url(target, doc_id)",
    "                        type_name = target_names.get(target, target)",
    "                        evidence.relevant_laws.append(f\"[{type_name}] {kw} 관련 규정 (Source: {link})\")",
    "        ",
    "        # Remove duplicates",
    "        evidence.relevant_laws = list(set(evidence.relevant_laws))",
    "        evidence.summary = f\"Found {len(evidence.relevant_laws)} docs (Laws, Precedents, Rules).\"",
    "        return evidence"
]

c_auditor = [
    "class Auditor:",
    "    async def execute(self, scenario: Scenario, evidence: LegalEvidence) -> RiskReport:",
    "        print(\"\\n[4] Auditing Risks...\")",
    "        prompt = f\"Scenario: {scenario.json()}\\nEvidence: {evidence.summary}\\n위험 수준(Critical/Warning/Safe), 판결(Verdict), 근거(Citation)를 결정하십시오.\"",
    "        system_prompt = \"\"\"\n    당신은 법률 감사관입니다.\n    제공된 시나리오와 법적 증거를 바탕으로 위험을 평가하십시오.\n    반드시 다음 JSON 형식을 엄격히 준수하여 출력하십시오:\n    {\n        \"risk_level\": \"Critical\",\n        \"verdict\": \"본 행위는 외국환거래법 제...조에 위배될 소지가 있습니다.\",\n        \"citation\": \"외국환거래법 제8조\"\n    }\n    응답은 오직 JSON 객체만 출력하고, 다른 설명은 포함하지 마십시오.\n    \"\"\"",
    "        response = await llm_client.generate(system_prompt, prompt)",
    "        try:",
    "            return RiskReport(**json_repair.loads(response))",
    "        except:",
    "            return RiskReport(risk_level=\"Unknown\", verdict=\"Parse Error\", citation=\"\")",
    "",
    "structurer = Structurer()",
    "simulator = Simulator()",
    "investigator = Investigator()",
    "auditor = Auditor()"
]

# 9. Run
c9_src = [
    "# 8. Run the Pipeline",
    "",
    "async def run_demo():",
    "    user_idea = \"Users trade leftover foreign currency directly with neighbors (C2C exchange).\"",
    "    print(f\"User Idea: {user_idea}\")",
    "    ",
    "    # 1. Structure",
    "    model = await structurer.execute(user_idea)",
    "    print(\"\\n=== Business Model ===\")",
    "    print(json.dumps(json.loads(model.json()), indent=2, ensure_ascii=False))",
    "    ",
    "    # 2. Simulate",
    "    scenarios = await simulator.execute(model)",
    "    ",
    "    # 3. Investigate & Audit Loop",
    "    for i, scen in enumerate(scenarios):",
    "        print(f\"\\n--- Scenario {i+1}: {scen.name} ---\")",
    "        evidence = await investigator.execute(scen)",
    "        report = await auditor.execute(scen, evidence)",
    "        ",
    "        print(\"\\n[Risk Report]\")",
    "        print(f\"Level: {report.risk_level}\")",
    "        print(f\"Verdict: {report.verdict}\")",
    "        print(f\"Citation: {report.citation}\")",
    "",
    "# Run in Colab",
    "await run_demo()"
]

# Assemble the notebook
notebook = {
    "cells": [
        {"cell_type": "markdown", "metadata": {}, "source": ["\n".join(c1_src)]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["\n".join(c2_src)]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["\n".join(c3_src)]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["\n".join(c4_src)]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["\n".join(c5_src)]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["\n".join(c6_src)]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["\n".join(c7_src)]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [
            "\n".join(c_structurer + ["", ""] + c_simulator + ["", ""] + c_investigator + ["", ""] + c_auditor)
        ]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["\n".join(c9_src)]}
    ],
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"codemirror_mode": {"name": "ipython", "version": 3}, "file_extension": ".py", "mimetype": "text/x-python", "name": "python", "nbconvert_exporter": "python", "pygments_lexer": "ipython3", "version": "3.10.12"},
        "accelerator": "GPU"
    },
    "nbformat": 4,
    "nbformat_minor": 2
}

with open("miri_exaone_colab.ipynb", "w", encoding="utf-8") as f:
    json.dump(notebook, f, indent=1, ensure_ascii=False)
