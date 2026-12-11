"""Basic text preparation helpers for checking claims against a reference."""

from __future__ import annotations

import re


# Common words usually do not help distinguish one claim from another.
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "but",
    "by", "do", "does", "did", "for", "from", "had", "has", "have", "he", "her", "his", "i",
    "in", "into", "is", "it", "its", "of", "on", "or", "our", "she",
    "that", "the", "their", "them", "they", "this", "to", "was", "we",
    "were", "which", "who", "will", "with", "you", "your",
}

# These words and phrases can reverse or qualify a claim's meaning.
NEGATION_MARKERS = {
    "not", "no", "never", "without",
}


def split_claims(answer: str) -> list[str]:
    """Split an AI answer into sentence-sized claims."""
    return _split_sentences(answer)


def split_evidence_sentences(reference: str) -> list[str]:
    """Split a reference document into sentence-sized evidence passages."""
    return _split_sentences(reference)


def _split_sentences(text: str) -> list[str]:
    """Split at sentence punctuation and discard empty pieces."""
    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", text.strip())
        if sentence.strip()
    ]


def normalize_text(text: str) -> str:
    """Lowercase text, standardize apostrophes, and collapse extra spaces."""
    text = text.lower().replace("\u2019", "'").replace("\u2018", "'")
    return " ".join(text.split())


def identify_important_details(text: str) -> dict[str, set[str]]:
    """Collect key words, numeric details, and negation markers from text.

    The result is deliberately simple so the checker can compare each group
    separately. Negation markers are retained even though they are common words.
    """
    normalized = normalize_text(text)
    words = re.findall(r"[a-z]+(?:'[a-z]+)?", normalized)
    important_words = {
        word for word in words
        if word not in STOPWORDS
        and word not in NEGATION_MARKERS
        and not word.endswith("n't")
    }
    numbers = set(re.findall(r"\b\d+(?:[.,]\d+)?%?", normalized))
    # Treat every detected negative word or contraction as the same marker.
    has_negation = any(
        word in NEGATION_MARKERS or word.endswith("n't")
        for word in words
    )
    negation = {"not"} if has_negation else set()

    return {
        "words": important_words,
        "numbers": numbers,
        "negation": negation,
    }


def find_best_evidence(claim: str, reference: str) -> dict[str, object]:
    """Find the reference sentence with the most important words in common.

    Word overlap only chooses a candidate. Numbers and negation are reported
    separately so later logic can check whether those details agree.
    """
    claim_details = identify_important_details(claim)
    best_evidence = None
    best_details = None
    best_score = 0.0

    for sentence in split_evidence_sentences(reference):
        evidence_details = identify_important_details(sentence)
        matching_words = claim_details["words"] & evidence_details["words"]

        # Divide by claim words to measure the proportion covered by this sentence.
        if claim_details["words"]:
            score = len(matching_words) / len(claim_details["words"])
        else:
            score = 0.0

        if score > best_score:
            best_evidence = sentence
            best_score = score
            best_details = {
                "claim_words": claim_details["words"],
                "evidence_words": evidence_details["words"],
                "matching_words": matching_words,
                "claim_numbers": claim_details["numbers"],
                "evidence_numbers": evidence_details["numbers"],
                "matching_numbers": claim_details["numbers"] & evidence_details["numbers"],
                "claim_negation": claim_details["negation"],
                "evidence_negation": evidence_details["negation"],
                "negation_matches": claim_details["negation"] == evidence_details["negation"],
            }

    if best_evidence is None:
        return {"evidence": None, "score": 0.0, "details": {}}

    return {"evidence": best_evidence, "score": best_score, "details": best_details}


def classify_claim(claim: str, reference: str) -> dict[str, object]:
    """Classify one claim using the best matching reference sentence."""
    match = find_best_evidence(claim, reference)
    evidence = match["evidence"]
    score = match["score"]
    details = match["details"]

    # No shared important words means there is no candidate evidence to assess.
    if evidence is None:
        return {
            "claim": claim,
            "verdict": "NOT SUPPORTED",
            "evidence": None,
            "score": 0.0,
            "explanation": "No relevant evidence sentence was found.",
        }

    claim_numbers = details["claim_numbers"]
    evidence_numbers = details["evidence_numbers"]

    # Different numbers with no value in common directly contradict each other.
    if claim_numbers and evidence_numbers and not (claim_numbers & evidence_numbers):
        verdict = "NOT SUPPORTED"
        explanation = "The claim's numbers conflict with the reference."
    elif not details["negation_matches"]:
        verdict = "NOT SUPPORTED"
        explanation = "The claim and reference have opposite negation or polarity."
    elif not claim_numbers <= evidence_numbers:
        verdict = "PARTIALLY SUPPORTED"
        explanation = "The evidence does not confirm all numbers in the claim."
    elif not details["claim_words"] <= details["evidence_words"]:
        verdict = "PARTIALLY SUPPORTED"
        explanation = "The evidence covers some claim details but leaves others unverified."
    else:
        verdict = "SUPPORTED"
        explanation = "The evidence covers the claim's important words and numbers, with matching polarity."

    return {
        "claim": claim,
        "verdict": verdict,
        "evidence": evidence,
        "score": score,
        "explanation": explanation,
    }


