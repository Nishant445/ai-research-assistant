import logging

from app.config import settings
from app.agents.planner import planner_node
from app.agents.researcher import researcher_node
from app.agents.writer import writer_node
from app.agents.reviewer import reviewer_node
from app.services.citation_service import build_references
from app.workflows.state import ResearchState

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)


def main():

    topic = input("Enter your research topic: ").strip()

    state: ResearchState = {
        "topic": topic,
    }

    print("\nPHASE 1: PLANNING\n")
    state.update(planner_node(state))

    print("\nPHASE 2: RESEARCH\n")
    state.update(researcher_node(state))

    print(f"Sources collected: {len(state['sources'])}")

    print("\nPHASE 3: REPORT WRITING\n")
    state.update(writer_node(state))

    print("\nPHASE 4: REPORT REVIEW\n")
    state.update(reviewer_node(state))

    while (
        not state["review"].approved
        and state["revision_count"] < settings.max_review_retries
    ):

        state["revision_count"] += 1

        print(f"\nREVISION {state['revision_count']}\n")

        state.update(writer_node(state))
        state.update(reviewer_node(state))

    review = state["review"]

    report = state["draft_report"]

    references = build_references(
        report,
        state["sources"],
    )

    print("\nREPORT")
    print("=" * 70)
    print(report)
    print("\n" + references)

    print("\nQUALITY REVIEW")
    print("=" * 70)
    print(f"Approved: {review.approved}")
    print(f"Feedback: {review.feedback}")

    for issue in review.issues:
        print(f"Issue: {issue}")

    for warning in state.get("errors", []):
        print(f"Research warning: {warning}")

    print(f"\nRevisions: {state['revision_count']}")

    if review.approved:
        print("Status: Approved")
    else:
        print("Status: Unapproved draft — " "revision limit reached.")


if __name__ == "__main__":
    main()
