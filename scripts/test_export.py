from app.services.report_export import ReportExportService

SAMPLE_REPORT = """
# Research Report

## Executive Summary

This is a synthetic report used to test the
AI Research Assistant export engine.

## Key Findings

- **Fraud detection:** Illustrative finding [1].
- **Risk assessment:** Illustrative finding [1].
- Automated financial services research.

## Detailed Analysis

This section demonstrates paragraph formatting,
inline citations and document generation.

### Financial Applications

This is sample text, not verified research evidence.

## Limitations

The contents of this report are synthetic test data.

## Conclusion

The purpose of this document is to verify
Markdown and PDF generation.

## References

[1] Example test source — https://example.com
"""


def main():

    service = ReportExportService()

    result = service.export_report(
        topic="AI in Finance — Export Test",
        report=SAMPLE_REPORT,
    )

    print("\nREPORT EXPORT SUCCESSFUL")
    print("=" * 60)

    print(f"Report ID: {result.report_id}")
    print(f"Topic: {result.topic}")
    print(f"Created at: {result.created_at}")

    print(f"\nMarkdown: {result.markdown_path}")
    print(f"PDF: {result.pdf_path}")

    print("\nBoth report formats generated successfully.")


if __name__ == "__main__":
    main()
