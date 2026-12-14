import logging

from app.schemas.research import (
    ResearchPlan,
    ResearchSource,
)

from app.services.search_service import SearchService
from app.services.deduplication import remove_duplicates
from app.services.source_quality import assess_source

from app.workflows.state import ResearchState

logger = logging.getLogger(__name__)


class ResearchAgent:

    def __init__(self):

        self.search_service = SearchService()

    def collect_sources(
        self,
        plan: ResearchPlan,
    ) -> tuple[list[ResearchSource], list[str]]:

        collected_sources = []
        errors = []

        for index, task in enumerate(
            plan.tasks,
            start=1,
        ):

            logger.info(
                "Executing research task %d of %d",
                index,
                len(plan.tasks),
            )

            try:

                sources = self.search_service.search(query=task.query)

                if not sources:

                    errors.append(f"No sources found for task {index}.")

                    continue

                for source in sources:

                    source.matched_queries = [task.query]

                    assessed_source = assess_source(source)

                    collected_sources.append(assessed_source)

            except Exception as exc:

                logger.warning(
                    "Research task %d failed: %s",
                    index,
                    type(exc).__name__,
                )

                errors.append(f"Research task {index} failed: " f"{type(exc).__name__}")

        if not collected_sources:

            raise RuntimeError(
                "Research Agent could not retrieve " "any usable sources."
            )

        logger.info(
            "Collected %d sources before deduplication",
            len(collected_sources),
        )

        unique_sources = remove_duplicates(collected_sources)

        unique_sources.sort(
            key=lambda source: source.quality_score,
            reverse=True,
        )

        # Assign stable citation IDs for this research run.
        for index, source in enumerate(
            unique_sources,
            start=1,
        ):

            source.source_id = index

        logger.info(
            "Retained %d unique sources",
            len(unique_sources),
        )

        return unique_sources, errors


def researcher_node(
    state: ResearchState,
) -> dict:

    if "plan" not in state:

        raise ValueError("A research plan is required before searching.")

    agent = ResearchAgent()

    sources, errors = agent.collect_sources(plan=state["plan"])

    return {
        "sources": sources,
        "status": "researched",
        "errors": state.get("errors", []) + errors,
    }
