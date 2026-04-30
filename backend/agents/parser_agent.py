"""
Parser Agent — extracts and structures raw document content.
"""
import os
import asyncio
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate
from utils.document_processor import process_document


class ParserAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.1,
            max_retries=1,
        )

    async def parse(self, file_path: str, file_type: str) -> dict:
        """Parse the document and generate a structured summary."""
        parsed = process_document(file_path, file_type)

        # Get a text preview for LLM summarization
        preview = parsed.get("full_text", "")[:3000]

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a financial document parser. Given a snippet from a financial document,
identify: document type (bank statement, invoice, balance sheet, P&L, cash flow, general ledger, etc.),
the currency used, the time period covered, the entity name, and a 2-sentence description.
Respond in JSON format only:
{{
  "document_type": "...",
  "entity_name": "...",
  "currency": "...",
  "time_period": "...",
  "description": "...",
  "key_fields_detected": ["...", "..."]
}}"""),
            ("human", "Document content preview:\n{preview}")
        ])

        from utils.rate_limiter import rate_limited_call
        chain = prompt | self.llm
        response = await rate_limited_call(chain.invoke, {"preview": preview})

        import json, re
        text = response.content
        match = re.search(r'\{.*\}', text, re.DOTALL)
        summary = {}
        if match:
            try:
                summary = json.loads(match.group())
            except Exception:
                summary = {"raw": text}

        parsed["parsed_summary"] = summary
        return parsed
