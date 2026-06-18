from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Any


STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "how", "i", "in", "is", "it",
    "of", "on", "or", "that", "the", "this", "to", "we", "what", "when", "where", "which", "with", "would",
}

TECH_TERMS = {
    "api", "architecture", "cache", "database", "design", "latency", "load", "model", "queue", "react",
    "reliability", "scalability", "security", "server", "state", "system", "testing", "tradeoff", "user",
}


@dataclass
class QualityResult:
    valid: bool
    score: int
    feedback: str
    relevance: float
    coherence: float
    reasons: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "score": self.score,
            "feedback": self.feedback,
            "relevance": round(self.relevance, 2),
            "coherence": round(self.coherence, 2),
            "reasons": self.reasons,
        }


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z][a-z0-9+#.-]{1,}", text.lower())


def content_tokens(text: str) -> set[str]:
    return {token for token in tokenize(text) if token not in STOPWORDS and len(token) > 2}


def has_keyboard_smash(text: str) -> bool:
    compact = re.sub(r"[^a-z0-9]", "", text.lower())
    if len(compact) < 6:
        return True
    if re.search(r"(asdf|qwer|zxcv|hjkl|123123|ababab|sdfsdf)", compact):
        return True
    if re.search(r"([a-z0-9])\1{4,}", compact):
        return True
    alpha = re.sub(r"[^a-z]", "", compact)
    if len(alpha) >= 8:
        vowel_ratio = sum(1 for char in alpha if char in "aeiou") / len(alpha)
        if vowel_ratio < 0.18 or vowel_ratio > 0.75:
            return True
    chunks = re.findall(r"[a-z]{5,}", text.lower())
    gibberish_chunks = 0
    for chunk in chunks:
        if SequenceMatcher(None, chunk, "asdf").ratio() > 0.62 or SequenceMatcher(None, chunk, "qwerty").ratio() > 0.62:
            gibberish_chunks += 1
        elif len(set(chunk)) <= 3 and len(chunk) >= 6:
            gibberish_chunks += 1
    return gibberish_chunks >= max(1, len(chunks) // 2)


def repetition_ratio(words: list[str]) -> float:
    if not words:
        return 1.0
    counts = Counter(words)
    repeated = sum(count for count in counts.values() if count > 1)
    return repeated / len(words)


def sentence_structure_score(answer: str, words: list[str]) -> float:
    if len(words) < 12:
        return 0.15
    sentences = [part.strip() for part in re.split(r"[.!?]+", answer) if part.strip()]
    connector_hits = sum(1 for token in words if token in {"because", "first", "then", "however", "therefore", "tradeoff", "example", "measure", "risk"})
    punctuation_bonus = 0.2 if len(sentences) >= 1 and any(mark in answer for mark in ".!?") else 0.0
    length_score = min(0.45, len(words) / 80)
    connector_score = min(0.25, connector_hits * 0.06)
    return min(1.0, length_score + connector_score + punctuation_bonus + 0.1)


def relevance_score(question: str, answer: str, topic: str, role: str) -> float:
    prompt_terms = content_tokens(" ".join([question, topic, role]))
    answer_terms = content_tokens(answer)
    if not answer_terms:
        return 0.0
    overlap = len(prompt_terms & answer_terms) / max(3, min(len(prompt_terms), 10))
    tech_overlap = len(TECH_TERMS & answer_terms) / 5
    topic_phrase_bonus = 0.12 if topic.lower() in answer.lower() else 0.0
    role_bonus = 0.08 if role and any(part.lower() in answer.lower() for part in role.split() if len(part) > 3) else 0.0
    return min(1.0, overlap * 0.75 + tech_overlap * 0.55 + topic_phrase_bonus + role_bonus)


def evaluate_answer_quality(question: str, answer: str, topic: str, role: str = "") -> QualityResult:
    normalized = re.sub(r"\s+", " ", answer).strip()
    words = tokenize(normalized)
    reasons: list[str] = []

    if len(words) < 18:
        reasons.append("Answer is too short to evaluate reliably.")
    if has_keyboard_smash(normalized):
        reasons.append("Answer appears to contain random or repeated keyboard input.")
    if repetition_ratio(words) > 0.42:
        reasons.append("Answer repeats the same words too often.")
    unique_meaningful = {word for word in words if word not in STOPWORDS and len(word) > 3}
    if len(unique_meaningful) < 8:
        reasons.append("Answer does not include enough meaningful vocabulary.")

    coherence = sentence_structure_score(normalized, words)
    relevance = relevance_score(question, normalized, topic, role)

    if coherence < 0.42:
        reasons.append("Answer lacks sentence structure or coherent explanation.")
    if relevance < 0.16:
        reasons.append("Answer does not meaningfully address the question, topic, or role.")

    if reasons:
        return QualityResult(
            valid=False,
            score=0,
            feedback="Please provide a meaningful answer that directly addresses the interview question.",
            relevance=relevance,
            coherence=coherence,
            reasons=reasons,
        )

    return QualityResult(
        valid=True,
        score=0,
        feedback="Answer passed quality checks.",
        relevance=relevance,
        coherence=coherence,
        reasons=[],
    )
