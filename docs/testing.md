# Testing Strategy and Verification

## Overview

ResearchAI uses automated and manual testing to verify the functionality, reliability, and consistency of its research pipeline.

The testing strategy separates deterministic application logic from external API behavior to reduce unnecessary API consumption and improve repeatability.

## Testing Framework

The project uses Pytest for automated testing and FastAPI TestClient for REST API and frontend asset verification.

External Gemini and Tavily responses are mocked where appropriate to isolate application logic from external service availability.

## Test Categories

### Unit Testing

Unit tests verify individual components independently.

The tested functionality includes:

- Research request validation
- Research plan generation and filtering
- URL normalization
- TF-IDF and cosine similarity-based duplicate detection
- Source quality assessment
- Citation identifier extraction
- Citation validation
- Reference generation
- Report section validation
- Revision count management

### Mocked Integration Testing

Mocked integration tests verify the interaction between multiple application components without requiring live external API requests.

These tests cover:

- Gemini service integration
- Tavily search service integration
- Planner and Research Agent behavior
- Writer and Reviewer Agent behavior
- LangGraph workflow execution
- Conditional review routing
- Approved and unapproved research outcomes
- Report export and API integration

### Report Export Testing

The report export tests verify:

- Markdown document creation
- PDF document creation
- Report metadata generation
- Unique report identifiers
- Cleanup following failed exports
- Prevention of approved exports for unapproved drafts

### REST API Testing

FastAPI TestClient is used to verify:

- Research generation requests
- Invalid research topic handling
- Unapproved draft responses
- Research history retrieval
- Individual report retrieval
- Markdown downloads
- PDF downloads
- Unsupported download format handling
- Missing report handling
- Internal research failure responses

### Frontend Smoke Testing

Frontend smoke tests verify:

- Dashboard accessibility
- Required HTML elements
- CSS asset availability
- Main JavaScript asset availability
- Markdown renderer availability
- JavaScript loading order
- Missing static asset responses

These tests verify essential frontend resources but do not execute JavaScript within a real browser.

## Automated Test Suite

| Test Module | Number of Tests | Responsibility |
|---|---:|---|
| test_api.py | 3 | Backend foundation |
| test_services.py | 3 | External API services |
| test_planner.py | 6 | Research planning |
| test_researcher.py | 10 | Search, ranking, and deduplication |
| test_writer_reviewer.py | 12 | Writing, review, and citations |
| test_workflow.py | 10 | LangGraph orchestration |
| test_report_export.py | 6 | Markdown and PDF generation |
| test_research_api.py | 10 | Research REST API |
| test_frontend.py | 7 | Frontend smoke testing |
| **Total** | **67** | |

## Executing Automated Tests

Build the application image:

```bash
docker compose build
```

Execute the complete test suite:

```bash
docker compose run --rm --no-deps research-app python -m pytest -v
```

Execute a concise test run:

```bash
docker compose run --rm --no-deps research-app python -m pytest -q
```

The automated suite uses mocked external responses and does not require live research requests.

## Live Integration Testing

Live integration testing verifies communication with external providers and the execution of the complete research pipeline using real research evidence.

The following scripts support live verification:

| Script | Purpose |
|---|---|
| scripts/list_models.py | Verify Gemini model availability |
| scripts/test_llm.py | Verify LLM communication |
| scripts/test_search.py | Verify Tavily search |
| scripts/test_integration.py | Verify LLM and search integration |
| scripts/test_planner.py | Verify research planning |
| scripts/test_researcher.py | Verify evidence collection |
| scripts/test_writer_reviewer.py | Verify report generation and review |
| scripts/test_workflow.py | Verify complete LangGraph execution |
| scripts/test_full_pipeline.py | Verify research and report export |

Execute the complete live pipeline using:

```bash
docker compose run --rm --no-deps research-app python -m scripts.test_full_pipeline
```

Live integration testing requires valid Gemini and Tavily API credentials, internet connectivity, and sufficient API quota.

An approved research result should produce Markdown, PDF, and metadata files in the persistent reports directory.

## Manual Frontend Acceptance Testing

The frontend is manually evaluated through the ResearchAI dashboard.

The acceptance criteria include:

- Dashboard loads successfully.
- Backend health status is displayed.
- Research topic input and character counting function correctly.
- Example topics populate the research input.
- Duplicate submissions are prevented during active research.
- Loading indicators accurately represent ongoing requests.
- Generated reports display correctly.
- Research plan, sources, and review tabs are accessible.
- Source links open the original websites.
- Approved reports provide PDF and Markdown downloads.
- Unapproved drafts are clearly identified.
- Research history can be searched and refreshed.
- Previously generated reports can be reopened.
- Report content can be copied.
- New Research resets the workspace.
- The layout adapts to different screen sizes.
- API errors are communicated through readable messages.

## Persistence Testing

Persistent report storage can be verified by generating an approved research report, stopping the application, and restarting the Docker Compose service.

```bash
docker compose down
docker compose up -d
```

Previously generated reports should remain accessible through Research History because the reports directory is mounted from the host filesystem.

## Error Handling Verification

The application includes mechanisms for handling:

- Invalid research requests
- Missing reports
- Unsupported file formats
- Duplicate evidence
- Partial search failures
- Complete research failures
- Invalid citation identifiers
- Unapproved reports
- Exhausted revision attempts
- External API quota limitations
- Temporary provider unavailability
- Failed report exports

Error handling prevents common failures from being silently treated as successful research outcomes.

## Test Results

A verified backend test run completed with the following results:

| Metric | Result |
|---|---|
| Execution environment | Linux Docker container |
| Python version | 3.12.16 |
| Testing framework | Pytest 9.2.0 |
| Tests executed | 60 |
| Passed | 60 |
| Failed | 0 |
| Execution duration | 1.26 seconds |

Seven frontend smoke tests were subsequently introduced, increasing the expected automated test suite to 67 tests.

The latest complete test results should be obtained by executing the automated test command against the final submitted source code.

## Testing Limitations

- Mocked tests cannot guarantee external API availability.
- Automated review does not guarantee the factual correctness of research reports.
- Citation validation checks citation identifiers rather than independently verifying every factual claim.
- Source quality scores are heuristic estimates.
- Frontend smoke tests do not replace browser-based end-to-end testing.
- External provider behavior and available quotas may change.
- Passing test counts do not represent measured source-code coverage.

## Conclusion

The testing strategy combines deterministic unit testing, mocked integration testing, API verification, frontend smoke testing, and live integration procedures.

This provides a repeatable foundation for evaluating application behavior while minimizing unnecessary external API consumption.