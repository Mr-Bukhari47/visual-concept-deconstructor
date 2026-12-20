"""Lightweight, fast, pure-Python Hybrid BM25 + Phrase RAG engine for session documents."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field


_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "he",
    "in", "is", "it", "its", "of", "on", "that", "the", "to", "was", "were",
    "will", "with", "this", "these", "those", "or", "if", "can", "could",
    "what", "which", "who", "whom", "how", "why", "when", "where", "explain",
    "describe", "tell", "me", "about", "please", "give", "into", "their",
}


def _tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-zA-Z0-9_]+", (text or "").lower())
    return [t for t in tokens if len(t) > 1 and t not in _STOPWORDS]


@dataclass
class RagChunk:
    chunk_id: str
    source_name: str
    page_label: str
    text: str
    tokens: list[str] = field(default_factory=list)
    tf: Counter = field(default_factory=Counter)


@dataclass
class RetrievedChunk:
    chunk: RagChunk
    score: float


class SessionRAGIndex:
    """In-memory BM25 + exact-phrase hybrid retriever for uploaded PDFs, notes, and pages."""

    def __init__(self, chunk_size: int = 750, overlap: int = 140) -> None:
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.chunks: list[RagChunk] = []
        self.sources: dict[str, int] = {}  # source_name -> chunk_count
        self._df: Counter = Counter()
        self._avg_len: float = 1.0

    def add_document(self, text: str, source_name: str, page_label: str = "") -> int:
        """Split text into overlapping chunks and index them in memory."""
        raw = (text or "").strip()
        if not raw:
            return 0

        # If text has [Page N] markers, split per page first for accurate citations
        page_sections = re.split(r"(\[Page\s+\d+\])", raw)
        segments: list[tuple[str, str]] = []
        if len(page_sections) > 1:
            current_page = page_label or "Page 1"
            for part in page_sections:
                part_s = part.strip()
                if not part_s:
                    continue
                if re.match(r"^\[Page\s+\d+\]$", part_s):
                    current_page = part_s.strip("[]")
                else:
                    segments.append((current_page, part_s))
        else:
            segments.append((page_label or "Excerpt", raw))

        added = 0
        for p_lbl, seg_text in segments:
            start = 0
            n = len(seg_text)
            while start < n:
                end = min(n, start + self.chunk_size)
                # Snap to nearest whitespace/newline if not at end
                if end < n:
                    snap = seg_text.rfind(" ", start + int(self.chunk_size * 0.6), end)
                    if snap != -1:
                        end = snap
                piece = seg_text[start:end].strip()
                if len(piece) >= 25:
                    toks = _tokenize(piece)
                    if toks:
                        cid = f"{len(self.chunks) + 1}"
                        chunk = RagChunk(
                            chunk_id=cid,
                            source_name=source_name,
                            page_label=p_lbl,
                            text=piece,
                            tokens=toks,
                            tf=Counter(toks),
                        )
                        self.chunks.append(chunk)
                        added += 1
                if end >= n:
                    break
                start = max(end - self.overlap, start + 1)

        if added:
            self.sources[source_name] = self.sources.get(source_name, 0) + added
            self._rebuild_stats()
        return added

    def _rebuild_stats(self) -> None:
        self._df = Counter()
        total_len = 0
        for ch in self.chunks:
            total_len += len(ch.tokens)
            for term in set(ch.tokens):
                self._df[term] += 1
        self._avg_len = (total_len / len(self.chunks)) if self.chunks else 1.0

    def retrieve(self, query: str, top_k: int = 5) -> list[RetrievedChunk]:
        """Retrieve top_k most relevant chunks using BM25 + phrase match bonus."""
        if not self.chunks:
            return []

        q_tokens = _tokenize(query)
        if not q_tokens:
            # Return latest chunks if query has only stopwords
            return [RetrievedChunk(chunk=c, score=1.0) for c in self.chunks[-top_k:]]

        n_docs = len(self.chunks)
        k1 = 1.5
        b = 0.75
        q_lower = query.lower().strip()
        scored: list[RetrievedChunk] = []

        for ch in self.chunks:
            dl = len(ch.tokens) or 1
            score = 0.0
            for term in q_tokens:
                tf = ch.tf.get(term, 0)
                if tf == 0:
                    continue
                df = self._df.get(term, 0)
                idf = math.log((n_docs - df + 0.5) / (df + 0.5) + 1.0)
                denom = tf + k1 * (1.0 - b + b * (dl / self._avg_len))
                score += idf * ((tf * (k1 + 1.0)) / denom)

            # Bonus for exact multi-word phrase match
            if len(q_lower) >= 6 and q_lower in ch.text.lower():
                score += 2.5

            if score > 0:
                scored.append(RetrievedChunk(chunk=ch, score=round(score, 3)))

        scored.sort(key=lambda r: r.score, reverse=True)
        if not scored:
            return [RetrievedChunk(chunk=c, score=0.1) for c in self.chunks[:top_k]]
        return scored[:top_k]

    def clear(self) -> None:
        self.chunks.clear()
        self.sources.clear()
        self._df.clear()
        self._avg_len = 1.0
