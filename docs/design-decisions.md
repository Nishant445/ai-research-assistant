# Engineering Design Decisions

## Introduction

This document describes the major architectural and technical decisions made during the development of ResearchAI. Each decision considers the implementation requirements, maintainability, reliability, development complexity, and associated trade-offs.

## ADR-001 — Multi-Agent Architecture

### Problem

A single LLM prompt is responsible for multiple complex research activities, including planning, evidence collection, synthesis, and quality assessment. Combining these responsibilities can make the system difficult to maintain and evaluate.

### Decision

The application implements four specialized agents: Planner, Researcher, Writer, and Reviewer. Each agent has a clearly defined responsibility and communicates through shared research state.

### Trade-off

Multi-agent execution introduces additional orchestration complexity, API requests, and processing time. However, it improves modularity, transparency, and separation of concerns.

## ADR-002 — LangGraph for Workflow Orchestration

### Problem

The research workflow requires sequential execution, conditional decisions, shared state, and iterative report improvements.

### Decision

LangGraph was selected to coordinate agent execution using a state graph. Conditional edges determine whether a report should be finalized, revised, or returned as an unapproved draft.

### Trade-off

LangGraph introduces an additional framework dependency and learning requirements. In return, it provides structured execution and makes complex workflow transitions easier to manage.

## ADR-003 — Google Gemini as the LLM Provider

### Problem

The system requires a language model capable of research planning, evidence summarization, structured output generation, report writing, and automated review.

### Decision

Google Gemini was integrated through a dedicated LLM service. The model identifier and API credentials are configurable through environment variables.

### Trade-off

The application depends on external API availability, provider-specific behavior, and usage quotas. Encapsulating the integration within a dedicated service reduces coupling and supports future provider replacement.

## ADR-004 — Tavily for Online Research

### Problem

Generating evidence-backed research requires access to external information rather than relying exclusively on the language model's internal knowledge.

### Decision

Tavily was selected as the online search provider. The Research Agent executes planned search queries and collects source titles, URLs, content, and relevance scores.

### Trade-off

Search results depend on the provider's indexing, ranking, availability, and usage limits. Retrieved information is not automatically guaranteed to be accurate or reliable.

## ADR-005 — Pydantic for Data Validation

### Problem

Agents and API endpoints exchange structured information that must remain consistent throughout the research workflow.

### Decision

Pydantic models define research requests, research plans, tasks, sources, review results, export metadata, and API responses.

### Trade-off

Schema validation introduces additional implementation requirements. However, it reduces malformed data, improves type consistency, and provides clearer API contracts.

## ADR-006 — TF-IDF and Cosine Similarity for Duplicate Detection

### Problem

Multiple research queries can return overlapping sources and repeated content. Processing duplicate evidence increases input size and may introduce repetition into research reports.

### Decision

The application combines normalized URL comparison with TF-IDF vectorization and cosine similarity. Sources exceeding the configured similarity threshold are treated as potential duplicates.

The implementation uses Python's standard library rather than Scikit-learn because native dependencies encountered compatibility issues in the original Windows development environment.

### Trade-off

The approach is lightweight and suitable for the application's relatively small source collections. However, lexical similarity may not identify semantically equivalent content expressed using different vocabulary.

Embedding-based similarity could improve semantic duplicate detection in future versions.

## ADR-007 — Heuristic Source Quality Assessment

### Problem

Retrieved sources differ in relevance, content availability, and potential reliability.

### Decision

The application calculates a heuristic quality score using domain characteristics, search relevance, and available content length.

Sources are ranked before duplicate removal so that higher-ranked evidence is preferentially retained.

### Trade-off

The scoring method provides a transparent prioritization mechanism without requiring additional API requests. However, it is not an independently validated measure of source credibility or factual accuracy.

## ADR-008 — Evidence Summarization Before Report Generation

### Problem

Passing large quantities of raw web content directly into the report-generation stage can increase token consumption and introduce irrelevant or repetitive information.

### Decision

A dedicated summarization service consolidates collected evidence before report writing. The summarized evidence is reused during subsequent report revisions.

The Writer Agent also receives source excerpts to support evidence-grounded generation.

### Trade-off

Summarization introduces an additional LLM request and may omit relevant details. Reusing the summary during revision reduces repeated computation and unnecessary API consumption.

## ADR-009 — Bounded Report Revision Loop

### Problem

An unrestricted automated review loop could repeatedly regenerate reports, increasing execution time and API costs without guaranteeing improvement.

### Decision

The Reviewer Agent evaluates each report and returns structured feedback. LangGraph routes rejected drafts back to the Writer Agent only while revision attempts remain available.

When the configured revision limit is reached, the workflow terminates with an unapproved draft.

### Trade-off

A bounded revision loop controls execution costs and prevents infinite iterations. However, some reports may remain unapproved even after the available revisions have been completed.

## ADR-010 — Programmatic Citation Validation

### Problem

LLM-generated reports may contain missing, inconsistent, or invented citation identifiers.

### Decision

Retrieved sources receive unique identifiers. The Writer Agent is instructed to cite these identifiers, and a deterministic citation service checks that referenced identifiers exist within the collected source set.

The reference section is generated programmatically from cited sources.

### Trade-off

This approach improves citation consistency and prevents unknown identifiers from appearing in approved references. However, identifier validation alone cannot guarantee that every source supports the specific claim associated with it.

## ADR-011 — Filesystem-Based Report Storage

### Problem

The application requires persistent storage for generated documents and research history.

### Decision

Each exported report receives a unique UUID-based directory containing Markdown, PDF, and JSON metadata files.

A repository component provides report listing, retrieval, and download functionality.

### Trade-off

Filesystem storage is simple to implement and does not require a separate database service. However, it provides limited support for large-scale querying, multi-user access, and advanced metadata management.

## ADR-012 — Transaction-Like Report Export

### Problem

An export operation could fail after creating one report format but before completing the remaining files.

### Decision

Markdown, PDF, and metadata files are initially generated in a temporary directory. The directory is renamed to its final report identifier only after all export operations succeed.

Incomplete temporary exports are removed when an exception occurs.

### Trade-off

The approach introduces additional filesystem operations but reduces the risk of incomplete reports appearing in research history.

It does not provide the full transactional guarantees of a database.

## ADR-013 — FastAPI and Synchronous Research Requests

### Problem

The frontend requires a structured interface for submitting research topics and retrieving generated documents.

### Decision

FastAPI exposes REST endpoints for research generation, report listing, report retrieval, file downloads, and application health monitoring.

Research execution uses synchronous endpoint functions because the existing research services perform synchronous operations.

### Trade-off

This approach integrates directly with the implemented services and keeps the architecture simple. However, long-running requests remain open until research execution finishes, and individual agent progress is not streamed to the client.

A background job queue could improve scalability in future versions.

## ADR-014 — Vanilla JavaScript Frontend

### Problem

The application requires an interactive and responsive interface without introducing unnecessary build tools or framework complexity.

### Decision

The frontend uses HTML, CSS, and vanilla JavaScript. FastAPI serves both the frontend assets and the REST API from the same origin.

The interface includes research submission, report visualization, source cards, reviewer feedback, research history, and document downloads.

### Trade-off

Vanilla JavaScript reduces external dependencies and simplifies deployment. However, larger applications may benefit from the component management and state abstractions provided by frontend frameworks.

## ADR-015 — Safe Rendering of Generated Content

### Problem

Research content originates from external websites and LLM responses and must be treated as untrusted input.

### Decision

The frontend renders research content using DOM creation methods and textContent rather than inserting raw HTML.

A lightweight Markdown renderer supports basic headings, paragraphs, lists, and inline formatting. External source URLs are restricted to HTTP and HTTPS protocols.

### Trade-off

The implementation reduces the risk of executing malicious generated HTML. However, it supports a smaller Markdown feature set than a complete Markdown rendering library.

## ADR-016 — ReportLab for PDF Generation

### Problem

The assignment requires downloadable PDF and Markdown research reports.

### Decision

Markdown documents are saved directly, while ReportLab converts research content into formatted PDF documents with headings, paragraphs, page numbers, and references.

### Trade-off

ReportLab supports deterministic document generation without additional LLM requests. The current implementation has limited support for complex Markdown structures and multilingual typography.

## ADR-017 — Docker-Based Deployment

### Problem

Native Python dependencies encountered compatibility issues under Windows Application Control. Different development environments can also produce inconsistent application behavior.

### Decision

The application executes inside a Python 3.12 Linux Docker container. Docker Compose manages application startup, environment variables, local port binding, health checks, and persistent report storage.

### Trade-off

Docker requires additional runtime software and computing resources. However, it provides a more consistent development and evaluation environment.

## ADR-018 — Dependency Version Pinning

### Problem

Installing dependencies without version constraints can introduce unexpected breaking changes when packages are updated.

### Decision

Direct dependencies are documented in requirements.in, while requirements.txt records installed package versions from the working Linux container environment.

### Trade-off

Pinned versions improve reproducibility but require periodic maintenance and security updates.

## ADR-019 — Environment-Based Secret Management

### Problem

External API credentials must not be embedded in source code or exposed through version control.

### Decision

Actual Gemini and Tavily API credentials are supplied through a private .env file. A sanitized .env.example file documents the required configuration without exposing credentials.

Docker receives the application configuration at runtime.

### Trade-off

Users must configure their own credentials before performing live research. However, this separates application code from sensitive configuration and improves deployment flexibility.

## ADR-020 — Mocked Automated Testing

### Problem

Live API requests introduce network dependency, variable outputs, execution delays, and quota consumption during automated testing.

### Decision

Pytest is used to verify application components, with mocked external API responses where appropriate.

Separate live integration scripts verify communication with Gemini and Tavily.

Frontend smoke tests verify dashboard routing, asset availability, and script registration.

### Trade-off

Mocked tests provide fast and repeatable verification but cannot fully reproduce external provider behavior or browser interactions.

Live integration testing and manual frontend verification remain necessary.

## ADR-021 — Local-Only Deployment Scope

### Problem

Production-grade authentication, access control, infrastructure monitoring, and distributed execution would significantly increase the complexity of the assignment.

### Decision

ResearchAI is designed as a local research workspace. Docker Compose binds the application port to the local machine, and the current implementation uses a single application container.

### Trade-off

This architecture is appropriate for local demonstration and assignment evaluation but is not intended for unrestricted public deployment.

Production deployment would require authentication, authorization, request throttling, improved storage isolation, and additional operational security controls.

## Conclusion

The architectural decisions prioritize modularity, maintainability, transparent research execution, reproducible deployment, and practical implementation within the assignment scope.

The system establishes a functional foundation for future improvements such as semantic retrieval, advanced citation verification, asynchronous research execution, multi-provider LLM support, and database-backed storage.