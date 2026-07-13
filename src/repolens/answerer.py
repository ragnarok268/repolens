from __future__ import annotations

from .types import SearchResult


def answer_from_results(
    question: str,
    results: list[SearchResult],
    min_score: float = 0.4,
) -> dict[str, object]:
    useful = [result for result in results if result.score >= min_score]
    if not useful:
        return {
            "answer": "Insufficient evidence in the indexed repository to answer this question.",
            "evidence": [],
            "citations": [],
            "confidence": "low",
        }

    evidence = []
    citations = []
    for result in useful[:3]:
        snippet = " ".join(result.chunk.text.strip().split())
        evidence.append(snippet[:360])
        citations.append(result.citation)

    best = useful[0]
    confidence = "high" if best.score >= 0.55 else "medium"
    return {
        "answer": (
            f"Based on the retrieved repository evidence for '{question}', the strongest match is "
            f"{best.citation}. The answer should be limited to the evidence below."
        ),
        "evidence": evidence,
        "citations": citations,
        "confidence": confidence,
    }
