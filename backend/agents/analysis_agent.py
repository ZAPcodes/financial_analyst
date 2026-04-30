"""
Analysis Agent — finds patterns, trends, and anomalies in financial data.
"""
import os
import json
import asyncio
import re
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate


class AnalysisAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.2,
            max_retries=1,
        )

    async def analyze(self, parsed_data: dict) -> dict:
        """Analyze parsed document for patterns, anomalies, and trends."""
        # Prepare context for LLM
        text_context = parsed_data.get("full_text", "")[:5000]
        doc_type = parsed_data.get("parsed_summary", {}).get("document_type", "financial document")

        # Include column stats if available
        stats_context = ""
        if "column_stats" in parsed_data:
            stats_context = f"\nColumn statistics:\n{json.dumps(parsed_data['column_stats'], indent=2)[:2000]}"
        elif "sheet_data" in parsed_data:
            for sheet_name, sheet in parsed_data["sheet_data"].items():
                if "column_stats" in sheet:
                    stats_context += f"\n{sheet_name} stats: {json.dumps(sheet['column_stats'], indent=2)[:1000]}"

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a senior financial analyst. Analyze the provided financial document data
and return a structured JSON analysis. Be specific with numbers and percentages when available.

Return JSON with this exact structure:
{{
  "summary": "2-3 sentence executive summary",
  "total_transactions": <number or null>,
  "total_inflow": <number or null>,
  "total_outflow": <number or null>,
  "net_position": <number or null>,
  "anomalies": [
    {{"description": "...", "severity": "high|medium|low", "amount": <number or null>, "date": "..."}}
  ],
  "top_categories": [
    {{"category": "...", "amount": <number>, "percentage": <number>}}
  ],
  "trends": [
    {{"period": "...", "observation": "...", "direction": "up|down|stable"}}
  ],
  "risk_flags": ["...", "..."],
  "positive_signals": ["...", "..."]
}}"""),
            ("human", "Document type: {doc_type}\n\nContent:\n{text}\n\nStats:{stats}")
        ])

        from utils.rate_limiter import rate_limited_call
        chain = prompt | self.llm
        response = await rate_limited_call(chain.invoke, {
            "doc_type": doc_type,
            "text": text_context,
            "stats": stats_context
        })

        text = response.content
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except Exception:
                pass

        return {"summary": text, "anomalies": [], "trends": [], "risk_flags": [], "positive_signals": []}
