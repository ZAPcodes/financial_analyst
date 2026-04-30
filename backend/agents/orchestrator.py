"""
Orchestrator — coordinates all agents using LangGraph StateGraph.
Manages the full pipeline: Parse → Analyze → Insights → VectorStore
"""
import os
import asyncio
from typing import TypedDict, Optional, Any
from langgraph.graph import StateGraph, END

from agents.parser_agent import ParserAgent
from agents.analysis_agent import AnalysisAgent
from agents.insight_agent import InsightAgent
from agents.qa_agent import QAAgent
from agents.balance_sheet_agent import BalanceSheetAgent
from utils.document_processor import get_text_chunks
from utils.vector_store import build_vector_store


class PipelineState(TypedDict):
    file_path: str
    file_type: str
    parsed_data: Optional[dict]
    parsed_summary: Optional[dict]
    analysis: Optional[dict]
    insights: Optional[dict]
    vector_store: Optional[Any]
    error: Optional[str]


class DocumentOrchestrator:
    def __init__(self):
        self.parser_agent = ParserAgent()
        self.analysis_agent = AnalysisAgent()
        self.insight_agent = InsightAgent()
        self.qa_agent = QAAgent()
        self.balance_sheet_agent = BalanceSheetAgent()
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph pipeline."""
        graph = StateGraph(PipelineState)

        graph.add_node("parse", self._parse_node)
        graph.add_node("analyze", self._analyze_node)
        # NOTE: PipelineState already defines the `insights` key; using the same
        # string for a node name causes LangGraph to raise a collision error.
        graph.add_node("generate_insights", self._insight_node)
        graph.add_node("vectorize", self._vectorize_node)

        graph.set_entry_point("parse")
        graph.add_edge("parse", "analyze")
        graph.add_edge("analyze", "generate_insights")
        graph.add_edge("generate_insights", "vectorize")
        graph.add_edge("vectorize", END)

        return graph.compile()

    async def _parse_node(self, state: PipelineState) -> PipelineState:
        """Node 1: Parse document."""
        try:
            parsed = await self.parser_agent.parse(state["file_path"], state["file_type"])
            state["parsed_data"] = parsed
            state["parsed_summary"] = parsed.get("parsed_summary", {})
        except Exception as e:
            state["error"] = f"Parse error: {str(e)}"
        return state

    async def _analyze_node(self, state: PipelineState) -> PipelineState:
        """Node 2: Analyze parsed data."""
        if state.get("error") or not state.get("parsed_data"):
            return state
        try:
            analysis = await self.analysis_agent.analyze(state["parsed_data"])
            state["analysis"] = analysis
        except Exception as e:
            state["error"] = f"Analysis error: {str(e)}"
        return state

    async def _insight_node(self, state: PipelineState) -> PipelineState:
        """Node 3: Generate insights."""
        if state.get("error") or not state.get("analysis"):
            return state
        try:
            insights = await self.insight_agent.generate_insights(
                state["analysis"],
                state.get("parsed_summary", {})
            )
            state["insights"] = insights
        except Exception as e:
            state["error"] = f"Insight error: {str(e)}"
        return state

    async def _vectorize_node(self, state: PipelineState) -> PipelineState:
        """Node 4: Build FAISS vector store for Q&A."""
        if state.get("error") or not state.get("parsed_data"):
            return state
        try:
            chunks = get_text_chunks(state["parsed_data"])
            if chunks:
                # FAISS index building + embeddings generation is CPU/network heavy;
                # offload to a thread so the event loop stays responsive.
                from utils.rate_limiter import rate_limited_call
                vs = await rate_limited_call(
                    build_vector_store,
                    chunks,
                    metadata={"filename": state["file_path"]},
                )
                state["vector_store"] = vs
        except Exception as e:
            # Vector store failure is non-fatal
            print(f"Vectorize warning: {e}")
        return state

    async def run_pipeline(self, session: dict) -> dict:
        """Run the full pipeline for a session."""
        initial_state: PipelineState = {
            "file_path": session["file_path"],
            "file_type": session["file_type"],
            "parsed_data": None,
            "parsed_summary": None,
            "analysis": None,
            "insights": None,
            "vector_store": None,
            "error": None,
        }

        final_state = await self.graph.ainvoke(initial_state)

        if final_state.get("error"):
            raise Exception(final_state["error"])

        return {
            "parsed_data": final_state["parsed_data"],
            "parsed_summary": final_state["parsed_summary"],
            "analysis": final_state["analysis"],
            "insights": final_state["insights"],
            "vector_store": final_state["vector_store"],
        }
