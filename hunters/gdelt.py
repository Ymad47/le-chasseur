"""
GDELT Hunter
Collects data from GDELT Project API
"""

import asyncio
import aiohttp
from typing import List, Dict, Any
from .base import BaseHunter

class GDELT(BaseHunter):
    """
    GDELT Project hunter
    
    API: https://api.gdeltproject.org/api/v2/doc/doc
    Rate limit: 1 request per 5 seconds
    Daily quota: ~100 requests
    """
    
    name = "gdelt"
    BASE_URL = "https://api.gdeltproject.org/api/v2/doc/doc"
    RATE_LIMIT = 5  # seconds
    
    async def validate(self) -> bool:
        """Test GDELT API connection"""
        try:
            async with aiohttp.ClientSession() as session:
                params = {"query": "test", "format": "json", "maxrecords": "1"}
                await asyncio.sleep(self.RATE_LIMIT)
                async with session.get(self.BASE_URL, params=params) as resp:
                    return resp.status == 200
        except Exception as e:
            print(f"GDELT validate error: {e}")
            return False
    
    async def fetch(self, query: str = "geopolitics", max_records: int = 100) -> List[Dict[str, Any]]:
        """
        Fetch entities from GDELT
        
        Args:
            query: Search query
            max_records: Max articles to fetch
        
        Returns:
            List of entities (organizations, persons, locations)
        """
        entities = []
        
        params = {
            "query": query,
            "format": "json",
            "maxrecords": str(min(max_records, 250))
        }
        
        try:
            await asyncio.sleep(self.RATE_LIMIT)  # Rate limit
            
            async with aiohttp.ClientSession() as session:
                async with session.get(self.BASE_URL, params=params) as resp:
                    if resp.status != 200:
                        print(f"GDELT error: {resp.status}")
                        return entities
                    
                    try:
                        data = await resp.json()
                    except:
                        print("GDELT: Invalid JSON response (rate limited?)")
                        return entities
                    
                    articles = data.get("articles", [])
                    
                    for article in articles:
                        # Extract organizations
                        for org in article.get("organizations", [])[:5]:
                            entities.append({
                                "id": f"gdelt_org_{org}",
                                "entity_type": "Organization",
                                "name": org,
                                "properties": {
                                    "source": "GDELT",
                                    "article_url": article.get("url"),
                                    "domain": article.get("domain"),
                                    "language": article.get("language"),
                                    "country": article.get("sourcecountry"),
                                    "date": article.get("seendate", "")[:8]
                                },
                                "sources": [article.get("url")]
                            })
                        
                        # Extract persons
                        for person in article.get("persons", [])[:5]:
                            entities.append({
                                "id": f"gdelt_person_{person}",
                                "entity_type": "Person",
                                "name": person,
                                "properties": {
                                    "source": "GDELT",
                                    "article_url": article.get("url"),
                                    "domain": article.get("domain"),
                                    "date": article.get("seendate", "")[:8]
                                },
                                "sources": [article.get("url")]
                            })
                        
                        # Extract locations
                        for loc in article.get("locations", [])[:5]:
                            entities.append({
                                "id": f"gdelt_loc_{loc}",
                                "entity_type": "Location",
                                "name": loc,
                                "properties": {
                                    "source": "GDELT",
                                    "article_url": article.get("url"),
                                    "domain": article.get("domain"),
                                    "date": article.get("seendate", "")[:8]
                                },
                                "sources": [article.get("url")]
                            })
        
        except Exception as e:
            print(f"GDELT fetch error: {e}")
        
        return entities
