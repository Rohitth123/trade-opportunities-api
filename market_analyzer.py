import google.generativeai as genai
import logging
from typing import List, Dict
import os

logger = logging.getLogger(__name__)

class MarketAnalyzer:
    """Analyzes market data using Gemini API"""
    
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY", "")
        if api_key:
            genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-1.5-flash")
    
    async def analyze(self, sector: str, search_results: List[Dict[str, str]]) -> str:
        """
        Generate market analysis report using Gemini
        
        Returns markdown formatted report
        """
        try:
            # Prepare context from search results
            context = self._format_context(search_results)
            
            # Create analysis prompt
            prompt = self._create_prompt(sector, context)
            
            logger.info(f"Generating analysis for sector: {sector}")
            
            # Generate content using Gemini
            response = self.model.generate_content(prompt)
            
            if response.text:
                return response.text
            else:
                logger.warning(f"Empty response from Gemini for sector: {sector}")
                return self._generate_fallback_report(sector)
        
        except Exception as e:
            logger.error(f"Gemini API error: {str(e)}")
            return self._generate_fallback_report(sector)
    
    def _format_context(self, results: List[Dict[str, str]]) -> str:
        """Format search results as context"""
        context_lines = []
        for i, result in enumerate(results, 1):
            context_lines.append(f"{i}. {result.get('title', 'N/A')}")
            context_lines.append(f"   Source: {result.get('snippet', 'N/A')}")
        return "\n".join(context_lines)
    
    def _create_prompt(self, sector: str, context: str) -> str:
        """Create analysis prompt for Gemini"""
        return f"""Analyze the trade opportunities for the {sector} sector in India based on current market data.

Market Data Context:
{context}

Generate a comprehensive markdown report with the following sections:
1. **Sector Overview** - Brief overview of the {sector} sector in India
2. **Current Market Trends** - Recent trends and developments
3. **Trade Opportunities** - Specific opportunities for traders and businesses (at least 3-5 bullet points)
4. **Key Players** - Major companies or organizations in this sector
5. **Growth Potential** - Expected growth and future prospects
6. **Risk Factors** - Potential challenges and risks
7. **Recommendations** - Actionable recommendations for market participants

Ensure the report is data-driven, includes specific insights about the Indian market, and provides practical value for traders and business decision-makers.

Format the output as well-structured markdown with clear headings and bullet points."""
    
    def _generate_fallback_report(self, sector: str) -> str:
        """Generate fallback report if API fails"""
        return f"""# Trade Opportunities Analysis: {sector.title()} Sector in India

## Sector Overview
The {sector} sector in India represents a significant opportunity for traders and investors.

## Current Market Trends
- Growing domestic demand
- Increasing international interest
- Technology integration trends

## Trade Opportunities
- Export opportunities
- Import substitution
- Regional expansion
- Value-added services
- Partnership opportunities

## Key Players
Major organizations and companies are driving growth in this sector.

## Growth Potential
The sector shows promising growth prospects with increasing market demand.

## Risk Factors
- Market volatility
- Regulatory changes
- Competition
- Supply chain challenges

## Recommendations
1. Conduct detailed market research specific to your business
2. Identify key partnerships and suppliers
3. Develop a comprehensive business plan
4. Monitor regulatory developments

**Note:** This is a preliminary report. For detailed analysis with real-time data, please enable the API key configuration."""
