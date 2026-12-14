from urllib.parse import urlsplit

from app.schemas.research import ResearchSource

HIGH_AUTHORITY_DOMAINS = {
    "who.int",
    "worldbank.org",
    "imf.org",
    "oecd.org",
    "un.org",
    "nih.gov",
    "fda.gov",
    "nber.org",
    "bis.org",
    "arxiv.org",
    "nature.com",
    "science.org",
    "ieee.org",
    "acm.org",
}


LOW_PRIORITY_DOMAINS = {
    "slideshare.net",
    "pinterest.com",
    "quora.com",
    "reddit.com",
}


def matches_domain(
    domain: str,
    known_domain: str,
) -> bool:

    return domain == known_domain or domain.endswith("." + known_domain)


def assess_source(
    source: ResearchSource,
) -> ResearchSource:

    result = source.model_copy(deep=True)

    domain = (urlsplit(str(result.url)).hostname or "").lower()

    result.domain = domain

    authority_score = 0.5

    if (
        domain.endswith(".gov")
        or domain.endswith(".edu")
        or domain.endswith(".gov.uk")
        or domain.endswith(".gov.np")
        or domain.endswith(".ac.uk")
        or domain.endswith(".edu.np")
    ):

        authority_score = 0.9

    elif any(matches_domain(domain, known) for known in HIGH_AUTHORITY_DOMAINS):

        authority_score = 0.85

    elif any(matches_domain(domain, known) for known in LOW_PRIORITY_DOMAINS):

        authority_score = 0.25

    content_score = min(
        len(result.content.strip()) / 2000,
        1.0,
    )

    result.quality_score = round(
        0.50 * authority_score + 0.35 * result.score + 0.15 * content_score,
        4,
    )

    return result
