"""
Balance Sheet Agent — investor-focused analysis of company financials.
Computes key ratios, identifies red flags, and generates investment signals.
"""
import os
import asyncio
import json
import re
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate


INVESTOR_SYSTEM_PROMPT = """You are an experienced equity research analyst and investor (think Warren Buffett meets a CFA charterholder).
Analyze the financial data from an investor's perspective. Focus on:
1. Profitability ratios (ROE, ROA, Net Margin, Gross Margin, EBITDA margin)
2. Liquidity ratios (Current Ratio, Quick Ratio, Cash Ratio)
3. Leverage ratios (Debt-to-Equity, Interest Coverage, Debt-to-Assets)
4. Efficiency ratios (Asset Turnover, Inventory Turnover if applicable)
5. Valuation signals (if data allows)
6. Red flags (high debt, declining margins, negative cash flow, revenue concentration)
7. Investment thesis (bull case, bear case)

Return structured JSON:
{{
  "company_overview": {{
    "name": "...",
    "sector": "...",
    "fiscal_period": "..."
  }},
  "key_metrics": {{
    "revenue": <number or null>,
    "net_profit": <number or null>,
    "total_assets": <number or null>,
    "total_liabilities": <number or null>,
    "equity": <number or null>,
    "cash_and_equivalents": <number or null>,
    "total_debt": <number or null>
  }},
  "ratios": {{
    "gross_margin_pct": <number or null>,
    "net_margin_pct": <number or null>,
    "roe_pct": <number or null>,
    "roa_pct": <number or null>,
    "current_ratio": <number or null>,
    "debt_to_equity": <number or null>,
    "interest_coverage": <number or null>
  }},
  "investment_signals": [
    {{"signal": "...", "type": "bullish|bearish|neutral", "importance": "high|medium|low"}}
  ],
  "red_flags": ["...", "..."],
  "strengths": ["...", "..."],
  "bull_case": "2-3 sentences on why to invest",
  "bear_case": "2-3 sentences on why to avoid",
  "overall_verdict": "Strong Buy|Buy|Hold|Sell|Strong Sell",
  "verdict_reasoning": "...",
  "investor_score": <0-100>
}}"""


class BalanceSheetAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.1,
            max_retries=1,
        )

    async def analyze(self, parsed_data: dict, analysis: dict) -> dict:
        """Run investor-focused balance sheet analysis."""
        # Prepare financial context
        full_text = parsed_data.get("full_text", "")[:6000]

        # Include column stats for quantitative context
        quant_context = ""
        if "column_stats" in parsed_data:
            quant_context = json.dumps(parsed_data["column_stats"], indent=2)[:2000]
        elif "sheet_data" in parsed_data:
            for sheet_name, sheet in parsed_data["sheet_data"].items():
                quant_context += f"\n{sheet_name}:\n"
                quant_context += json.dumps(sheet.get("column_stats", {}), indent=2)[:1000]

        analysis_context = json.dumps({
            "summary": analysis.get("summary"),
            "total_inflow": analysis.get("total_inflow"),
            "total_outflow": analysis.get("total_outflow"),
            "net_position": analysis.get("net_position"),
            "risk_flags": analysis.get("risk_flags"),
            "positive_signals": analysis.get("positive_signals"),
        }, indent=2)

        prompt = ChatPromptTemplate.from_messages([
            ("system", INVESTOR_SYSTEM_PROMPT),
            ("human", """Financial document content:
{text}

Quantitative data:
{quant}

Prior analysis context:
{analysis}

Provide your investor analysis:""")
        ])

        from utils.rate_limiter import rate_limited_call
        chain = prompt | self.llm
        response = await rate_limited_call(chain.invoke, {
            "text": full_text,
            "quant": quant_context,
            "analysis": analysis_context
        })

        text = response.content
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except Exception:
                pass

        return {"raw_analysis": text, "overall_verdict": "Hold", "investor_score": 50}
