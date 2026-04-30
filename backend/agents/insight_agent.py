"""
Insight Agent — converts raw analysis into actionable plain-English insights.
"""
import os
import json
import asyncio
import re
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate


class InsightAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.3,
            max_retries=1,
        )

    async def generate_insights(self, analysis: dict, parsed_summary: dict) -> dict:
        """Generate human-friendly insights from analysis results."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a financial advisor generating clear, actionable insights from analysis data.
Generate insights a non-expert can understand. Be concise, direct, and helpful.

Return JSON:
{{
  "headline": "One powerful sentence summarizing the financial health",
  "key_insights": [
    {{"title": "...", "detail": "...", "type": "warning|opportunity|neutral|positive"}}
  ],
  "recommended_actions": ["...", "..."],
  "health_score": <0-100 integer>,
  "health_label": "Critical|Poor|Fair|Good|Excellent"
}}"""),
            ("human", "Analysis data:\n{analysis}\n\nDocument summary:\n{summary}")
        ])

        from utils.rate_limiter import rate_limited_call
        chain = prompt | self.llm
        response = await rate_limited_call(chain.invoke, {
            "analysis": json.dumps(analysis, indent=2)[:3000],
            "summary": json.dumps(parsed_summary, indent=2)
        })

        text = response.content
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except Exception:
                pass

        return {
            "headline": "Analysis complete",
            "key_insights": [],
            "recommended_actions": [],
            "health_score": 50,
            "health_label": "Fair"
        }
