import aiohttp
import xmltodict
import asyncio
from typing import List, Dict, Any, Union
from app.core.config import settings

class NationalLawAPI:
    def __init__(self):
        self.base_url = settings.LAW_API_BASE_URL
        self.api_id = settings.LAW_API_ID
        self.is_mock = not bool(self.api_id)

    def _force_list(self, data: Any) -> List[Any]:
        """Ensures the result is always a list."""
        if not data:
            return []
        if isinstance(data, list):
            return data
        return [data]

    async def _fetch(self, url: str) -> Dict[str, Any]:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status != 200:
                    return {}
                content = await response.text()
                try:
                    return xmltodict.parse(content)
                except Exception:
                    return {}

    async def search_list(self, target: str, query: str) -> List[Dict[str, Any]]:
        """
        Search for laws, rules, or precedents.
        target: 'law', 'admrul', 'prec'
        """
        if self.is_mock:
            return self._mock_search(target, query)

        # Base URL for everything is typically LawSearch.do for listing
        # According to doc: lawSearch.do?target=law / admrul / prec
        url = f"{self.base_url}/url/LawSearch.do?OC={self.api_id}&target={target}&type=XML&query={query}"
        data = await self._fetch(url)
        
        root_key = {
            'law': 'LawSearch',
            'admrul': 'AdmrulSearch', # Check if this key matches API response
            'prec': 'PrecSearch'
        }.get(target, 'LawSearch')

        try:
            # The API response structure key for list items
            # law -> 'law'
            # admrul -> 'admrul' (Guessing based on pattern, to be safe iterate or check commonly used keys)
            # prec -> 'prec'
            search_data = data.get(root_key, {})
            result = search_data.get(target, []) # Most likely keys match target name
            return self._force_list(result)
        except AttributeError:
            return []

    async def get_detail(self, target: str, id: str) -> str:
        """Get full text of a specific law/precedent."""
        if self.is_mock:
            return self._mock_detail(target, id)

        service_url = {
            'law': 'LawService',
            'admrul': 'LawService', # Admrul also uses LawService according to doc
            'prec': 'PrecService'
        }.get(target, 'LawService')

        url = f"{self.base_url}/url/{service_url}.do?OC={self.api_id}&target={target}&ID={id}&type=XML"
        data = await self._fetch(url)

        try:
             # Just return stringified dict for now as structure is complex
             return str(data)
        except Exception:
            return "Content extraction failed."

    def get_public_url(self, target: str, id: str) -> str:
        """Returns the public URL for the user to view the law/precedent."""
        # Standard Public URLs for National Law Information Center
        if target == 'law':
            return f"https://www.law.go.kr/LSW/lsInfoP.do?lsiSeq={id}"
        elif target == 'admrul':
            return f"https://www.law.go.kr/LSW/admRulLsInfoP.do?admRulSeq={id}"
        elif target == 'prec':
            return f"https://www.law.go.kr/LSW/precInfoP.do?precSeq={id}"
        return ""

    def _mock_search(self, target: str, query: str) -> List[Dict[str, Any]]:
        # Return mock with IDs that look somewhat real for testing links
        return [
            {
                "MST": 12345, 
                "법령명한글": f"Mock Law for {query}", 
                "법령일련번호": "24680", # Real-ish ID format
                "판례일련번호": "12345", 
                "행정규칙일련번호": "13579"
            }
        ]

    def _mock_detail(self, target: str, id: str) -> str:
        return f"This is the full text for {target} ID {id}. Contains strict regulations on {id}."

law_api = NationalLawAPI()
