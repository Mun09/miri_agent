import asyncio
from typing import List, Dict, Tuple
from pydantic import BaseModel, Field
from app.core.llm_client import llm_client
from app.utils.law_api_handler import law_api
from app.modules.simulator import Scenario, AtomicAction
import json

class LegalEvidence(BaseModel):
    relevant_laws: List[str] = Field(default_factory=list)
    precedents: List[str] = Field(default_factory=list)
    summary: str = Field(description="Condensed summary of findings")

class Investigator:
    """
    Async ReAct Agent for Legal Investigation.
    """
    
    EXPANSION_PROMPT = """
    You are a Legal Search Assistant.
    Convert the following 'User Action' into 3 specific Korean legal search keywords.
    Focus on relevant laws (e.g., 'Puppy Snack' -> ['Feed Management Act', 'Animal Protection Act']).
    Output JSON list of strings: ["Keyword1", "Keyword2", "Keyword3"]
    """

    SUMMARIZATION_PROMPT = """
    You are a Legal Assistant.
    Summarize the following legal text into key points relevant to regulatory compliance.
    Keep it concise (max 3 sentences).
    """

    async def _expand_query(self, action: AtomicAction) -> List[str]:
        prompt = f"Action: {action.actor} {action.action} {action.object}"
        response = await llm_client.generate(self.EXPANSION_PROMPT, prompt)
        try:
            return json.loads(response.replace("```json", "").replace("```", "").strip())
        except:
            return [action.object] # Fallback

    async def _search_and_fetch(self, keywords: List[str]) -> Dict[str, List[Tuple[str, str]]]:
        """
        Searches Law, AdmRul, Prec in Parallel for all keywords.
        Returns a dict of aggregated results.
        """
        results = {"law": [], "admrul": [], "prec": []}
        
        # Create all search tasks
        tasks = []
        for keyword in keywords:
            tasks.append(law_api.search_list('law', keyword))
            tasks.append(law_api.search_list('admrul', keyword))
            tasks.append(law_api.search_list('prec', keyword))
        
        # Execute all searches concurrently
        search_results = await asyncio.gather(*tasks)
        
        # Process results (Naive aggregation)
        # TODO: In a real system, we'd rank these or filter by relevance
        # For MVP, take top 1 from each successful search to avoid overflow
        for i, res in enumerate(search_results):
            if res:
                # We need to map index back to type. 
                # tasks index mod 3: 0->law, 1->admrul, 2->prec
                type_idx = i % 3
                target = ['law', 'admrul', 'prec'][type_idx]
                
                # Extract ID and fetch detail
                # API keys for IDs: law='법령일련번호', prec='판례일련번호', admrul='행정규칙일련번호'
                # Mock uses same keys or generic '일련번호' from earlier mock logic
                item = res[0]
                doc_id = item.get('법령일련번호') or item.get('판례일련번호') or item.get('행정규칙일련번호') or item.get('일련번호')
                
                if doc_id:
                     # Fetch detail immediately
                    detail = await law_api.get_detail(target, doc_id)
                    # Generate Citation Link
                    link = law_api.get_public_url(target, doc_id)
                    results[target].append((detail, link))
        
        return results

    async def _summarize_text(self, text: str) -> str:
        if len(text) < 500: return text
        return await llm_client.generate(self.SUMMARIZATION_PROMPT, text[:3000]) # Cap input

    async def execute(self, scenario: Scenario) -> LegalEvidence:
        print(f"Investigating Scenario: {scenario.name}")
        
        target_actions = scenario.actions[:2] 
        
        evidence = LegalEvidence(summary="")
        
        for action in target_actions:
            # Step 1: Query Expansion
            keywords = await self._expand_query(action)
            print(f"  Action: {action.action} -> Keywords: {keywords}")
            
            # Step 2: Parallel Search & Fetch
            raw_data = await self._search_and_fetch(keywords)
            
            # Step 3: Summarize & Collect with Citations
            for category in ['law', 'admrul', 'prec']:
                for text, link in raw_data[category]:
                    summary = await self._summarize_text(text)
                    evidence.relevant_laws.append(f"[{category.upper()}] {summary} (Source: {link})")
        
        evidence.summary = f"Found {len(evidence.relevant_laws)} relevant legal documents."
        return evidence

investigator = Investigator()
