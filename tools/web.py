from ddgs import DDGS
from typing import Dict, List, Optional, Tuple
import time
from urllib.parse import urlparse
import re
import logging
import json

class WebSearcher:
    """
    A tool for performing web searches using DuckDuckGo.
    Provides methods for basic search, filtered search, and returning summaries.
    """
    def __init__(self, default_max_results: int = 5):
        self.default_max_results = default_max_results

    def _analyze_and_optimize_query(self, query: str) -> Tuple[str, Optional[str]]:
        """Analyzes query for urgency and returns the query and a timelimit for the search API."""
        query_lower = query.lower()
        timelimit = None
        
        # Use DDG's built-in time filters for better results
        if any(word in query_lower for word in ["today", "now", "latest", "current", "breaking"]):
            timelimit = 'd'  # Last 24 hours
        elif any(word in query_lower for word in ["this week", "recent"]):
            timelimit = 'w'  # Last week
        elif any(word in query_lower for word in ["this month"]):
            timelimit = 'm'  # Last month
        elif any(word in query_lower for word in ["this year"]):
            timelimit = 'y'  # Last year

        return query, timelimit

    def _fallback_search(self, query: str) -> Dict:
        """Fallback search with a simplified query if the initial one fails."""
        try:
            # Simplify query by removing special characters and extra whitespace
            simplified_query = re.sub(r'[^\w\s]', '', query).strip()
            if not simplified_query or simplified_query == query:
                return {"status": "no_results", "query": query, "results": []}

            logging.info(f"Initial search failed, trying fallback with: '{simplified_query}'")
            raw_results = list(DDGS().text(simplified_query, max_results=3))

            if not raw_results:
                return {"status": "no_results", "query": query, "results": []}

            structured_results = [
                {
                    "title": r.get('title', 'No title'),
                    "url": r.get('href', ''),
                    "snippet": r.get('body', ''),
                    "source": self._extract_domain(r.get('href', ''))
                } for r in raw_results
            ]
            return {
                "status": "success_fallback",
                "query": query,
                "count": len(structured_results),
                "results": structured_results
            }
        except Exception as e:
            return {"status": "error", "query": query, "error": f"Fallback failed: {e}", "results": []}

    def _search_internal(self, query: str, max_results: Optional[int] = None) -> Dict:
        """
        Internal search method. Renamed from search() to be used by the public tool function.
        """
        max_results = max_results or self.default_max_results
        optimized_query, timelimit = self._analyze_and_optimize_query(query)
        
        try:
            # The DDGS context manager is no longer needed with the new library version
            results = DDGS().text(optimized_query, max_results=max_results, timelimit=timelimit)
            raw_results = list(results)

            if not raw_results:
                return self._fallback_search(query)

            structured_results = [
                {
                    "title": r.get('title', 'No title'),
                    "url": r.get('href', ''),
                    "snippet": r.get('body', ''),
                    "source": self._extract_domain(r.get('href', ''))
                }
                for r in raw_results
            ]

            return {
                "status": "success",
                "query": query,
                "count": len(structured_results),
                "results": structured_results
            }

        except Exception as e:
            return {
                "status": "error",
                "query": query,
                "error": str(e),
                "results": []
            }

    def get_summary(self, query: str) -> str:
        """
        Searches the web and returns a JSON string of structured search results.
        Ideal for answering questions about current events, facts, or finding specific information.
        Example: "What is the latest version of Next.js?"
        """
        search_result = self._search_internal(query, max_results=5) # Get top 5 results for the LLM
        
        if "error" in search_result or not search_result.get("results"):
            return json.dumps({
                "status": search_result.get('status', 'unknown'),
                "error": search_result.get('error', 'Search failed or no results found.')
            })

        # Return a curated list as a JSON string for the LLM to process.
        distilled_results = [
            {"title": r["title"], "url": r["url"], "snippet": r["snippet"]} 
            for r in search_result["results"]
        ]
        return json.dumps(distilled_results)

    def _extract_domain(self, url: str) -> str:
        """Extracts the domain from a URL for source attribution."""
        if not url:
            return "Unknown"
        try:
            return urlparse(url).netloc.replace('www.', '')
        except Exception:
            return "Unknown"