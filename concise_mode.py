"""Concise Answer Mode prototype.

Shortens a long answer to a word budget by selecting the most relevant sentences,
while meeting the product requirement "preserve important safety information":
sentences with safety language are always kept.

Sentence relevance = TF-IDF similarity to the question + similarity to the whole
answer (centrality), with a small bonus for earlier sentences.
"""
from __future__ import annotations

import re

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

SAFETY = re.compile(r"\b(never|do not|don't|warning|not (financial|medical|legal) advice|call 911|"
                    r"leave immediately|permanently|confirm that)\b", re.I)


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", text) if s.strip()]


def concise(question: str, answer: str, max_words: int = 60) -> str:
    sents = split_sentences(answer)
    if len(answer.split()) <= max_words:
        return answer
    vec = TfidfVectorizer(stop_words="english").fit(sents + [question])
    S = vec.transform(sents)
    q = vec.transform([question])
    centroid = np.asarray(S.mean(axis=0))
    rel = (S @ q.T).toarray().ravel()
    cen = (S @ centroid.T).ravel()
    pos = np.linspace(0.1, 0, len(sents))
    score = rel + cen + pos

    keep = {i for i, s in enumerate(sents) if SAFETY.search(s)}
    budget = max_words - sum(len(sents[i].split()) for i in keep)
    for i in np.argsort(-score):
        if i in keep:
            continue
        n = len(sents[i].split())
        if n <= budget:
            keep.add(int(i))
            budget -= n
    return " ".join(sents[i] for i in sorted(keep))


def truncate(answer: str, max_words: int = 60) -> str:
    """Naive baseline: cut after max_words."""
    words = answer.split()
    return " ".join(words[:max_words]) + ("..." if len(words) > max_words else "")
