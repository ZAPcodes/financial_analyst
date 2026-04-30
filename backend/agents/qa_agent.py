"""
Q&A Agent — RAG-based conversational interface over uploaded financial documents.
"""
import os
import asyncio
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate
from utils.vector_store import similarity_search


class QAAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.2,
            max_retries=1,
        )

    async def answer(self, query: str, vector_store, context: dict) -> str:
        """Answer a user question using relevant document chunks + analysis context."""
        # Retrieve relevant chunks if vector_store exists
        if vector_store:
            relevant_chunks = similarity_search(vector_store, query, k=5)
            context_text = "\n\n---\n\n".join(relevant_chunks)
        else:
            context_text = "Detailed document text is unavailable due to indexing limits. Please rely on the analysis summary below."

        # Include analysis summary for better context
        analysis_summary = ""
        if context:
            analysis_summary = f"""
Key figures from analysis:
- Total inflow: {context.get('total_inflow', 'N/A')}
- Total outflow: {context.get('total_outflow', 'N/A')}
- Net position: {context.get('net_position', 'N/A')}
- Risk flags: {', '.join(context.get('risk_flags', [])[:3])}
"""

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a financial analyst assistant. Answer questions about the financial document
using ONLY the provided context. If the answer isn't in the context, say so clearly.
Be precise with numbers. Keep answers concise but complete."""),
            ("human", """Document context:
{context}

{analysis_summary}

Question: {query}

Answer:""")
        ])

        from utils.rate_limiter import rate_limited_call
        chain = prompt | self.llm
        response = await rate_limited_call(chain.invoke, {
            "context": context_text,
            "analysis_summary": analysis_summary,
            "query": query
        })

        return response.content
