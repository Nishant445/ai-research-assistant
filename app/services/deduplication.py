import math
import re

from collections import Counter
from urllib.parse import (
    urlsplit,
    urlunsplit,
    parse_qsl,
    urlencode,
)

from app.config import settings
from app.schemas.research import ResearchSource


def normalize_url(url: str) -> str:

    parts = urlsplit(url)

    query_parameters = [
        (key, value)
        for key, value in parse_qsl(
            parts.query,
            keep_blank_values=True,
        )
        if not key.lower().startswith("utm_")
        and key.lower()
        not in {
            "fbclid",
            "gclid",
        }
    ]

    return urlunsplit(
        (
            parts.scheme.lower(),
            parts.netloc.lower(),
            parts.path.rstrip("/") or "/",
            urlencode(sorted(query_parameters)),
            "",
        )
    )


def tokenize(text: str) -> list[str]:

    words = re.findall(
        r"\b\w{2,}\b",
        text.lower(),
    )

    bigrams = [f"{words[i]} {words[i + 1]}" for i in range(len(words) - 1)]

    return words + bigrams


def build_tfidf_vectors(
    documents: list[str],
) -> list[dict[str, float]]:

    tokenized_documents = [tokenize(document) for document in documents]

    document_count = len(documents)

    document_frequency = Counter()

    for tokens in tokenized_documents:

        document_frequency.update(set(tokens))

    vectors = []

    for tokens in tokenized_documents:

        term_frequency = Counter(tokens)

        vector = {}

        for term, frequency in term_frequency.items():

            idf = math.log((1 + document_count) / (1 + document_frequency[term])) + 1

            vector[term] = frequency * idf

        magnitude = math.sqrt(sum(weight**2 for weight in vector.values()))

        if magnitude:

            vector = {term: weight / magnitude for term, weight in vector.items()}

        vectors.append(vector)

    return vectors


def calculate_similarity(
    vector_a: dict[str, float],
    vector_b: dict[str, float],
) -> float:

    similarity = sum(
        weight * vector_b.get(term, 0.0) for term, weight in vector_a.items()
    )

    return max(0.0, min(1.0, similarity))


def merge_queries(
    retained: ResearchSource,
    duplicate: ResearchSource,
) -> None:

    retained.matched_queries = list(
        dict.fromkeys(
            retained.matched_queries
            + [retained.query]
            + duplicate.matched_queries
            + [duplicate.query]
        )
    )


def remove_duplicates(
    sources: list[ResearchSource],
    threshold: float | None = None,
) -> list[ResearchSource]:

    if threshold is None:

        threshold = settings.similarity_threshold

    if not 0 <= threshold <= 1:

        raise ValueError("Similarity threshold must be between 0 and 1.")

    if not sources:

        return []

    ranked_sources = sorted(
        [source.model_copy(deep=True) for source in sources],
        key=lambda source: (
            source.quality_score,
            source.score,
            len(source.content),
        ),
        reverse=True,
    )

    # Stage 1: URL-based duplicate detection.

    unique_by_url = {}

    for source in ranked_sources:

        normalized_url = normalize_url(str(source.url))

        if normalized_url in unique_by_url:

            merge_queries(
                unique_by_url[normalized_url],
                source,
            )

        else:

            unique_by_url[normalized_url] = source

    unique_sources = list(unique_by_url.values())

    if len(unique_sources) <= 1:

        return unique_sources

    # Stage 2: Content-based duplicate detection.

    documents = [source.content for source in unique_sources]

    vectors = build_tfidf_vectors(documents)

    retained_indices = []

    for index, source in enumerate(unique_sources):

        duplicate_index = None

        for retained_index in retained_indices:

            similarity = calculate_similarity(
                vectors[index],
                vectors[retained_index],
            )

            if similarity >= threshold:

                duplicate_index = retained_index

                break

        if duplicate_index is not None:

            merge_queries(
                unique_sources[duplicate_index],
                source,
            )

        else:

            retained_indices.append(index)

    return [unique_sources[index] for index in retained_indices]
