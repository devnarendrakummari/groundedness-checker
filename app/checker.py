"""A small, deterministic groundedness checker.

This is an intentionally transparent baseline, not a full natural-language
entailment model. It uses token overlap, numeric consistency, and negation
checks to classify answer claims against reference sentences.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Iterable

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "to", "of", "and", "or", "in", "on", "at", "for", "by", "with",
    "can", "could", "may", "might", "must", "should", "will", "would",
    "this", "that", "these", "those", "it", "its", "per", "each",
}
NEGATIONS = {"no", "not", "never", "cannot", "can't", "isn't", "aren't",
             "wasn't", "weren't", "without", "unable"}
WORD_RE = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")

@dataclass
class ClaimVerdict:
    claim: str
    verdict: str
    evidence: str | None
    explanation: str


def _sentences(text: str) -> list[str]:
    """Split plain text into sentences; handles common punctuation."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|\n+", text.strip())
            if part.strip()]


def _tokens(text: str) -> set[str]:
    return {w for w in WORD_RE.findall(text.lower()) if w not in STOP_WORDS}


def _numbers(text: str) -> set[str]:
    return set(re.findall(r"\b\d+(?:\.\d+)?\b", text))


def _has_negation(text: str) -> bool:
    words = set(WORD_RE.findall(text.lower()))
    return bool(words & NEGATIONS)


def _similarity(claim: str, sentence: str) -> float:
    claim_tokens, sentence_tokens = _tokens(claim), _tokens(sentence)
    if not claim_tokens:
        return 0.0
    return len(claim_tokens & sentence_tokens) / len(claim_tokens)


def _best_evidence(claim: str, references: list[str]) -> tuple[str | None, float]:
    if not references:
        return None, 0.0
    scored = [(sentence, _similarity(claim, sentence)) for sentence in references]
    return max(scored, key=lambda item: item[1])


def check_groundedness(reference: str, answer: str) -> dict:
    """Return per-claim verdicts and an overall verdict.

    Verdicts:
      SUPPORTED: a reference sentence closely matches the claim.
      UNSUPPORTED: no sufficiently similar reference evidence is found.
      PARTIALLY_SUPPORTED: some answer claims are supported and others are not.
      CONTRADICTED: a close reference match has opposite negation or numbers.
    """
    references = _sentences(reference)
    claims = _sentences(answer)
    results: list[ClaimVerdict] = []

    for claim in claims:
        evidence, score = _best_evidence(claim, references)
        if evidence is None or score < 0.45:
            results.append(ClaimVerdict(
                claim, "UNSUPPORTED", evidence,
                "No reference sentence has enough meaningful word overlap."
            ))
            continue

        claim_numbers, evidence_numbers = _numbers(claim), _numbers(evidence)
        if claim_numbers and evidence_numbers and claim_numbers != evidence_numbers:
            results.append(ClaimVerdict(
                claim, "CONTRADICTED", evidence,
                f"Numeric details differ: answer has {sorted(claim_numbers)}, "
                f"reference has {sorted(evidence_numbers)}."
            ))
            continue

        if _has_negation(claim) != _has_negation(evidence):
            results.append(ClaimVerdict(
                claim, "CONTRADICTED", evidence,
                "The answer and reference differ in whether the statement is negated."
            ))
            continue

        if score >= 0.75:
            results.append(ClaimVerdict(
                claim, "SUPPORTED", evidence,
                f"Meaningful token overlap is {score:.0%}; no obvious numeric or negation conflict."
            ))
        else:
            results.append(ClaimVerdict(
                claim, "UNSUPPORTED", evidence,
                f"Only {score:.0%} of the claim's meaningful tokens appear in the closest reference sentence."
            ))

    verdicts = [item.verdict for item in results]
    if not verdicts:
        overall = "NO_CLAIMS"
    elif all(v == "SUPPORTED" for v in verdicts):
        overall = "SUPPORTED"
    elif any(v == "SUPPORTED" for v in verdicts):
        overall = "PARTIALLY_SUPPORTED"
    elif any(v == "CONTRADICTED" for v in verdicts):
        overall = "CONTRADICTED"
    else:
        overall = "UNSUPPORTED"

    return {
        "overall_verdict": overall,
        "claims": [asdict(item) for item in results],
        "note": "Heuristic baseline: review evidence and limitations before relying on verdicts."
    }
