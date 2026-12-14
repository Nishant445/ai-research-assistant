from typing import TypedDict, NotRequired

from app.schemas.research import (
    ResearchPlan,
    ResearchSource,
    ReviewResult,
)


class ResearchState(TypedDict):
    topic: str

    plan: NotRequired[ResearchPlan]

    sources: NotRequired[list[ResearchSource]]

    summarized_evidence: NotRequired[str]

    draft_report: NotRequired[str]

    final_report: NotRequired[str]

    review: NotRequired[ReviewResult]

    revision_count: NotRequired[int]

    status: NotRequired[str]

    errors: NotRequired[list[str]]
