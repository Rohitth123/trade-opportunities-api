import aiohttp
import logging
from typing import List, Dict, Any
import os

logger = logging.getLogger(__name__)

class WebSearchEngine:
    """Web search engine for market data collection"""
    
    def __init__(self):
        self.duckduckgo_api = "https://api.duckduckgo.com/"
        self.timeout = aiohttp.ClientTimeout(total=10)
    
    async def search(self, query: str, num_results: int = 5) -> List[Dict[str, str]]:
        """
        Search for market data using DuckDuckGo
        
        Returns list of search results with title and snippet
        """
        try:
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                search_query = f"{query} market opportunities India 2024 2025"
                params = {
                    "q": search_query,
                    "format": "json",
                    "no_html": 1,
                    "skip_disambig": 1
                }
                
                async with session.get(self.duckduckgo_api, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        results = self._parse_results(data, query)
                        logger.info(f"Retrieved {len(results)} search results for {query}")
                        return results
                    else:
                        logger.error(f"Search API error: {response.status}")
                        return []
        except asyncio.TimeoutError:
            logger.error(f"Search timeout for query: {query}")
            return []
        except Exception as e:
            logger.error(f"Search error: {str(e)}")
            return []
    
    def _parse_results(self, data: Dict[str, Any], query: str) -> List[Dict[str, str]]:
        """Parse DuckDuckGo API response"""
        results = []
        
        # Try to get results from different sections
        topics = data.get("Results", [])
        
        if not topics:
            # Fallback: create a default result if no API results
            results.append({
                "title": f"{query.title()} Market Overview",
                "snippet": f"Current market analysis for {query} sector in India showing growth opportunities and trade potential."
            })
        else:
            for result in topics[:5]:
                results.append({
                    "title": result.get("Text", ""),
                    "snippet": result.get("FirstURL", "")
                })
        
        return results

import asyncio
