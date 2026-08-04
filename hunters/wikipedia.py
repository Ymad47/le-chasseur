"""
Wikipedia Hunter
Collects data from Wikipedia API
"""

import asyncio
import aiohttp
from typing import List, Dict, Any
from .base import BaseHunter

class Wikipedia(BaseHunter):
    """
    Wikipedia hunter
    
    API: https://en.wikipedia.org/w/api.php
    Rate limit: 2 seconds between requests
    No API key required
    """
    
    name = "wikipedia"
    BASE_URL = "https://en.wikipedia.org/w/api.php"
    RATE_LIMIT = 2  # seconds
    
    async def validate(self) -> bool:
        """Test Wikipedia API connection"""
        headers = {
            "User-Agent": "Le-Chasseur/1.0 (OSINT collector for Le Coq)"
        }
        try:
            async with aiohttp.ClientSession(headers=headers) as session:
                params = {
                    "action": "query",
                    "format": "json",
                    "titles": "Test"
                }
                await asyncio.sleep(self.RATE_LIMIT)
                async with session.get(self.BASE_URL, params=params) as resp:
                    return resp.status == 200
        except Exception as e:
            print(f"Wikipedia validate error: {e}")
            return False
    
    async def fetch(self, query: str = "France", max_results: int = 5) -> List[Dict[str, Any]]:
        """
        Fetch entities from Wikipedia
        
        Args:
            query: Search query
            max_results: Max articles to fetch
        
        Returns:
            List of entities (articles as entities)
        """
        entities = []
        
        # Search
        search_params = {
            "action": "query",
            "format": "json",
            "list": "search",
            "srsearch": query,
            "srlimit": max_results
        }
        
        headers = {
            "User-Agent": "Le-Chasseur/1.0 (OSINT collector for Le Coq; https://github.com/Ymad47/le-chasseur)"
        }
        
        try:
            await asyncio.sleep(self.RATE_LIMIT)
            
            async with aiohttp.ClientSession(headers=headers) as session:
                async with session.get(self.BASE_URL, params=search_params) as resp:
                    if resp.status != 200:
                        return entities
                    
                    data = await resp.json()
                    search_results = data.get("query", {}).get("search", [])
                    
                    # Fetch full article for each result
                    for result in search_results:
                        title = result.get("title")
                        
                        # Get full article info
                        info_params = {
                            "action": "query",
                            "format": "json",
                            "titles": title,
                            "prop": "info|categories|links",
                            "cllimit": "10",
                            "pllimit": "10"
                        }
                        
                        await asyncio.sleep(self.RATE_LIMIT)
                        
                        async with session.get(self.BASE_URL, params=info_params) as info_resp:
                            if info_resp.status != 200:
                                continue
                            
                            info_data = await info_resp.json()
                            pages = info_data.get("query", {}).get("pages", {})
                            
                            for page_id, page in pages.items():
                                if page_id == "-1":
                                    continue
                                
                                categories = [
                                    c.get("title", "").replace("Category:", "")
                                    for c in page.get("categories", [])
                                ]
                                
                                entities.append({
                                    "id": f"wiki_{title.replace(' ', '_')}",
                                    "entity_type": "Article",
                                    "name": title,
                                    "properties": {
                                        "source": "Wikipedia",
                                        "url": f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}",
                                        "snippet": result.get("snippet", ""),
                                        "categories": categories,
                                        "wordcount": result.get("wordcount", 0)
                                    },
                                    "sources": [f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}"]
                                })
        
        except Exception as e:
            print(f"Wikipedia fetch error: {e}")
        
        return entities
