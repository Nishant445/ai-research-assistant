import logging
import time

from app.workflows.research_graph import run_research
from app.services.citation_service import build_references

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)


def main():

    topic = input("Enter your research topic: ").strip()

    start_time = time.perf_counter()

    print("\nStarting LangGraph research workflow...\n")

    result = run_research(topic)

    elapsed = time.perf_counter() - start_time

    print("\n" + "=" * 70)
    print("WORKFLOW RESULT")
    print("=" * 70)

    print(f"Topic: {result['topic']}")
    print(f"Status: {result['status']}")

    print(f"Research tasks: " f"{len(result['plan'].tasks)}")

    print(f"Sources collected: " f"{len(result['sources'])}")

    print(f"Revisions: " f"{result['revision_count']}")

    print(f"Approved: " f"{result['review'].approved}")

    print(f"Execution time: {elapsed:.2f} seconds")

    print("\nREVIEW FEEDBACK")
    print("=" * 70)

    print(result["review"].feedback)

    for issue in result["review"].issues:
        print(f"Issue: {issue}")

    for warning in result.get("errors", []):
        print(f"Research warning: {warning}")

    if result["status"] == "completed":

        print("\nFINAL RESEARCH REPORT")
        print("=" * 70)

        print(result["final_report"])

    else:

        print("\nUNAPPROVED DRAFT")
        print("=" * 70)

        print(result["draft_report"])

        print(
            build_references(
                result["draft_report"],
                result["sources"],
            )
        )


if __name__ == "__main__":
    main()
