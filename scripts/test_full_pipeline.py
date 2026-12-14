import logging
import time

from app.workflows.research_graph import (
    run_and_export_research,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)


def main():

    topic = input("Enter your research topic: ").strip()

    start = time.perf_counter()

    result, exported = run_and_export_research(topic)

    print("\nRESEARCH RESULT")
    print("=" * 60)

    print(f"Topic: {result['topic']}")
    print(f"Status: {result['status']}")
    print(f"Sources: {len(result['sources'])}")
    print(f"Revisions: {result['revision_count']}")
    print(f"Approved: {result['review'].approved}")

    print(f"Execution time: " f"{time.perf_counter() - start:.2f} seconds")

    if exported is None:

        print("\nReport was not approved for export.")
        print(result["review"].feedback)

        for issue in result["review"].issues:
            print(f"Issue: {issue}")

        return

    print("\nEXPORTED REPORTS")
    print("=" * 60)

    print(f"Report ID: {exported.report_id}")
    print(f"Markdown: {exported.markdown_path}")
    print(f"PDF: {exported.pdf_path}")

    print("\nResearch and report generation completed.")


if __name__ == "__main__":
    main()
