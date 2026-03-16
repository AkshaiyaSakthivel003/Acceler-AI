"""
AI Analyzer Service — pitch deck PDF analysis + ChromaDB vector search

Architecture:
  1. Extract text from PDF (PyPDF2)
  2. Send to OpenRouter LLM with structured prompt
  3. Parse JSON response: score, strengths, weaknesses, suggestions, summary
  4. Upsert embedding into ChromaDB for semantic similarity search
"""

import json
import re
import httpx
from typing import Any, Dict, List

try:
    import PyPDF2
    from io import BytesIO
    _pypdf2_available = True
except ImportError:
    _pypdf2_available = False

try:
    import chromadb
    _chroma_available = True
except ImportError:
    _chroma_available = False

from core.config import Settings


class AIAnalyzerService:
    """Analyzes pitch deck PDFs and provides semantic similarity search."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.api_key  = settings.api_key
        self.base_url = settings.openrouter_base_url
        self.model    = settings.default_ai_model

        # Initialize ChromaDB (in-memory; persists per process)
        if _chroma_available:
            self._chroma = chromadb.Client()
            try:
                self._collection = self._chroma.get_collection("startups")
            except Exception:
                self._collection = self._chroma.create_collection("startups")
        else:
            self._chroma = None
            self._collection = None

    # ─────────────────────────────────────────────────────────────────────
    # PDF Text Extraction
    # ─────────────────────────────────────────────────────────────────────

    def _extract_pdf_text(self, pdf_bytes: bytes) -> str:
        """Extract text from a PDF file."""
        if not _pypdf2_available:
            return "[PDF parsing unavailable — install PyPDF2]"
        try:
            reader = PyPDF2.PdfReader(BytesIO(pdf_bytes))
            pages = [page.extract_text() or "" for page in reader.pages]
            return "\n".join(pages)[:8000]  # cap at ~8k chars
        except Exception as e:
            return f"[PDF extraction error: {e}]"

    # ─────────────────────────────────────────────────────────────────────
    # LLM Analysis
    # ─────────────────────────────────────────────────────────────────────

    _ANALYSIS_PROMPT = """You are an expert startup investment analyst. Analyze this pitch deck and return ONLY valid JSON with this exact structure:

{{
  "score": <number 0-100>,
  "summary": "<2-3 sentence executive summary>",
  "strengths": ["<strength 1>", "<strength 2>", "<strength 3>"],
  "weaknesses": ["<weakness 1>", "<weakness 2>", "<weakness 3>"],
  "suggestions": {{
    "problem": "<feedback on problem definition>",
    "solution": "<feedback on solution>",
    "market": "<feedback on market size>",
    "traction": "<feedback on traction/metrics>",
    "team": "<feedback on team>",
    "financials": "<feedback on financials/ask>"
  }}
}}

Scoring rubric (each 0-20 points):
- Problem clarity & market pain (20)
- Solution differentiation & moat (20)
- Market size & growth potential (20)
- Traction & validation metrics (20)
- Team experience & execution (20)

Startup: {startup_name}

Pitch Deck Content:
{pitch_text}

Return ONLY the JSON object, no markdown, no explanation."""

    async def analyze_pitch_deck(
        self,
        pdf_bytes: bytes,
        model: str,
        startup_id: int,
        startup_name: str,
    ) -> Dict[str, Any]:
        """Full analysis pipeline: extract → prompt → parse → index."""
        pitch_text = self._extract_pdf_text(pdf_bytes)
        prompt = self._ANALYSIS_PROMPT.format(
            startup_name=startup_name,
            pitch_text=pitch_text,
        )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8000",
            "X-Title": "IFAVHUB Pitch Analyzer",
        }
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
            "max_tokens": 1000,
        }

        async with httpx.AsyncClient(timeout=90.0) as client:
            resp = await client.post(self.base_url, headers=headers, json=payload)
            if resp.status_code != 200:
                raise Exception(f"OpenRouter error {resp.status_code}: {resp.text[:300]}")

        raw = resp.json()["choices"][0]["message"]["content"].strip()

        # Extract JSON from potential markdown fence
        json_match = re.search(r"\{[\s\S]*\}", raw)
        if not json_match:
            raise Exception(f"No JSON found in LLM response: {raw[:200]}")

        analysis = json.loads(json_match.group())

        # Upsert into ChromaDB for similarity search
        self._index_startup(
            startup_id=startup_id,
            startup_name=startup_name,
            score=analysis.get("score", 0),
            summary=analysis.get("summary", ""),
            pitch_text=pitch_text[:500],
        )

        return analysis

    # ─────────────────────────────────────────────────────────────────────
    # ChromaDB Vector Search
    # ─────────────────────────────────────────────────────────────────────

    def _index_startup(
        self,
        startup_id: int,
        startup_name: str,
        score: float,
        summary: str,
        pitch_text: str,
    ) -> None:
        """Add or update a startup embedding in ChromaDB."""
        if not self._collection:
            return
        doc = f"{startup_name}: {summary} {pitch_text}"
        self._collection.upsert(
            ids=[str(startup_id)],
            documents=[doc],
            metadatas=[{"startup_id": startup_id, "startup_name": startup_name, "score": score}],
        )

    def find_similar_startups(self, query: str, n_results: int = 4) -> List[Dict[str, Any]]:
        """Semantic similarity search using ChromaDB."""
        if not self._collection:
            return []
        try:
            results = self._collection.query(
                query_texts=[query],
                n_results=min(n_results, self._collection.count() or 1),
            )
            output = []
            for i, doc_id in enumerate(results["ids"][0]):
                meta = results["metadatas"][0][i]
                distance = results["distances"][0][i] if results.get("distances") else 0
                relevance = max(0.0, round(1 - distance, 3))
                output.append({
                    "startup_id":   int(doc_id),
                    "startup_name": meta.get("startup_name", ""),
                    "score":        meta.get("score", 0),
                    "relevance":    relevance,
                    "summary":      results["documents"][0][i][:200],
                })
            return output
        except Exception:
            return []
