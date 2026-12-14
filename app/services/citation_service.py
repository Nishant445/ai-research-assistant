import re

from app.schemas.research import ResearchSource

CITATION_PATTERN = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\](?!\()")


def extract_citation_ids(report: str) -> set[int]:

    citation_ids = set()

    for match in CITATION_PATTERN.finditer(report):

        numbers = match.group(1).split(",")

        citation_ids.update(int(number.strip()) for number in numbers)

    return citation_ids


def validate_citations(
    report: str,
    sources: list[ResearchSource],
) -> list[str]:

    valid_ids = {source.source_id for source in sources if source.source_id is not None}

    cited_ids = extract_citation_ids(report)

    issues = []

    if not cited_ids:
        issues.append("The report contains no inline citations.")

    invalid_ids = cited_ids - valid_ids

    if invalid_ids:
        issues.append(f"Invalid citation IDs: {sorted(invalid_ids)}")

    return issues


def build_references(
    report: str,
    sources: list[ResearchSource],
) -> str:

    cited_ids = extract_citation_ids(report)

    references = ["## References", ""]

    for source in sorted(
        sources,
        key=lambda item: item.source_id or 0,
    ):

        if source.source_id not in cited_ids:
            continue

        title = " ".join(source.title.split())

        references.append(f"[{source.source_id}] {title} — " f"{source.url}")

        references.append("")

    return "\n".join(references)
