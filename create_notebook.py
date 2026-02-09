import json
import base64

# Helper to avoid string escaping issues: define raw content parts and join them.

# 3. Imports
c3_src = [
    "# 2. Imports & Configuration",
    "import torch",
    "from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, pipeline",
    "from pydantic import BaseModel, Field",
    "from typing import List, Dict, Any, Tuple",
    "import json",
    "import asyncio",
    "import xmltodict",
    "import aiohttp",
    "import re",
    "",
    "print(\"Libraries imported.\")"
]

# 4. Load Model
c4_src = [
    "# 3. Load EXAONE-3.5 Model (Quantized for Colab)",
    "MODEL_ID = \"LGAI-EXAONE/EXAONE-3.5-7.8B-Instruct\"",
    "",
    "print(f\"Loading {MODEL_ID}... (This may take a few minutes)\")",
    "",
    "bnb_config = BitsAndBytesConfig(",
    "    load_in_4bit=True,",
    "    bnb_4bit_use_double_quant=True,",
    "    bnb_4bit_quant_type=\"nf4\",",
    "    bnb_4bit_compute_dtype=torch.float16",
    ")",
    "",
    "tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, trust_remote_code=True)",
    "model = AutoModelForCausalLM.from_pretrained(",
    "    MODEL_ID,",
    "    quantization_config=bnb_config,",
    "    device_map=\"auto\",",
    "    trust_remote_code=True",
    ")",
    "",
    "text_pipeline = pipeline(",
    "    \"text-generation\",",
    "    model=model,",
    "    tokenizer=tokenizer,",
    "    max_new_tokens=2048,",
    "    temperature=0.7,",
    "    top_p=0.9,",
    "    repetition_penalty=1.1,",
    "    do_sample=True",
    ")",
    "",
    "print(\"Model loaded successfully.\")"
]

# 5. LLM Client
c5_src = [
    "# 4. Define LLM Client (Wrapper for EXAONE)",
    "class EXAONEClient:",
    "    async def generate(self, system_prompt: str, user_input: str) -> str:",
    "        # Fallback manual template construction",
    "        full_prompt = f\"[|System|]{system_prompt}[|User|]{user_input}[|Assistant|]\"",
    "        ",
    "        try:",
    "            outputs = text_pipeline(full_prompt)",
    "            generated_text = outputs[0][\"generated_text\"]",
    "            ",
    "            if \"[|Assistant|]\" in generated_text:",
    "                response = generated_text.split(\"[|Assistant|]\")[-1].strip()",
    "            else:",
    "                response = generated_text.strip()",
    "                ",
    "            response = response.replace(\"[|End|]\", \"\").strip()",
    "            return response",
    "        except Exception as e:",
    "            print(f\"LLM Error: {e}\")",
    "            return \"Error\"",
    "",
    "llm_client = EXAONEClient()"
]

# 6. Law API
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

# 7. Modules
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

c_structurer = [
    "def clean_json(text):",
    "    text = text.replace(\"```json\", \"\").replace(\"```\", \"\").strip()",
    "    start = text.find(\"{\")",
    "    end = text.rfind(\"}\")",
    "    if start != -1 and end != -1:",
    "        return text[start:end+1]",
    "    return text",
    "",
    "class Structurer:",
    "    SYSTEM_PROMPT = \"\"\"" + c_structurer_prompt + "\"\"\"",
    "    async def execute(self, user_input: str) -> BusinessModel:",
    "        print(\"\\n[1] Structuring Business Model...\")",
    "        response = await llm_client.generate(self.SYSTEM_PROMPT, user_input)",
    "        try:",
    "            return BusinessModel(**json.loads(clean_json(response)))",
    "        except Exception as e:",
    "            print(f\"Structurer Error: {e}\")",
    "            print(f\"Raw: {response}\")",
    "            raise e"
]

c_simulator_prompt = """
    당신은 시뮬레이션 전문가입니다.
    비즈니스 모델을 바탕으로 Happy(성공), Risk(위험), Edge(예외) 3가지 시나리오를 생성하십시오.
    각 시나리오는 'actions' (actor, action, object)를 포함하는 유효한 JSON 리스트여야 합니다.
    응답은 반드시 한국어로 작성하십시오.
"""

c_simulator = [
    "class Simulator:",
    "    SYSTEM_PROMPT = \"\"\"" + c_simulator_prompt + "\"\"\"",
    "    async def execute(self, model: BusinessModel) -> List[Scenario]:",
    "        print(\"\\n[2] Simulating Scenarios...\")",
    "        prompt = f\"Business Model: {model.json()}\"",
    "        response = await llm_client.generate(self.SYSTEM_PROMPT, prompt)",
    "        try:",
    "            data = json.loads(clean_json(response))",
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
    "        try: return json.loads(clean_json(response))",
    "        except: return [action.object]",
    "",
    "    async def execute(self, scenario: Scenario) -> LegalEvidence:",
    "        print(f\"\\n[3] Investigating Scenario: {scenario.name}...\")",
    "        evidence = LegalEvidence(summary=\"\", relevant_laws=[])",
    "        ",
    "        for action in scenario.actions[:2]:",
    "            keywords = await self._expand_query(action)",
    "            print(f\"   Action '{action.action}' -> Keywords: {keywords}\")",
    "            ",
    "            for kw in keywords:",
    "                res = await law_api.search_list('law', kw)",
    "                if res:",
    "                    doc_id = res[0].get('법령일련번호', '0000')",
    "                    link = law_api.get_public_url('law', doc_id)",
    "                    evidence.relevant_laws.append(f\"Law about {kw} (Source: {link})\")",
    "        ",
    "        evidence.summary = f\"Found {len(evidence.relevant_laws)} docs.\"",
    "        return evidence"
]

c_auditor = [
    "class Auditor:",
    "    async def execute(self, scenario: Scenario, evidence: LegalEvidence) -> RiskReport:",
    "        print(\"\\n[4] Auditing Risks...\")",
    "        prompt = f\"Scenario: {scenario.json()}\\nEvidence: {evidence.summary}\\n위험 수준(Critical/Warning/Safe), 판결(Verdict), 근거(Citation)를 결정하십시오.\"",
    "        response = await llm_client.generate(\"위험을 판단하고 JSON으로 출력하십시오.\", prompt)",
    "        try:",
    "            return RiskReport(**json.loads(clean_json(response)))",
    "        except:",
    "            return RiskReport(risk_level=\"Unknown\", verdict=\"Parse Error\", citation=\"\")",
    "",
    "structurer = Structurer()",
    "simulator = Simulator()",
    "investigator = Investigator()",
    "auditor = Auditor()"
]

# 8. Schemas
c_schemas = [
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
        # Cell 1: Markdown (Header)
        {"cell_type": "markdown", "metadata": {}, "source": [
            "# Miri - Regulatory Risk Simulation (EXAONE-3.5 Edition)\n",
            "\n",
            "This notebook runs the **Miri** pipeline using **LGAI-EXAONE/EXAONE-3.5-7.8B-Instruct** directly in Google Colab.\n",
            "\n",
            "### **Runtime Setting**\n",
            "**Important:** Change Runtime type to **T4 GPU** (or A100 if available).\n"
        ]},
        # Cell 2: Install
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["!pip install -q transformers accelerate bitsandbytes sentencepiece xmltodict pydantic langchain"]},
        # Cell 3: Imports
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["\n".join(c3_src)]},
        # Cell 4: Load Model
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["\n".join(c4_src)]},
        # Cell 5: Client
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["\n".join(c5_src)]},
        # Cell 6: Law API
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["\n".join(c6_src)]},
         # Cell 7: Schemas (Must be before modules)
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": ["\n".join(c_schemas)]},
        # Cell 8: Modules
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [
            "\n".join(c_structurer + ["", ""] + c_simulator + ["", ""] + c_investigator + ["", ""] + c_auditor)
        ]},
        # Cell 9: Run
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
