# System Architecture

## Architecture Overview

ResearchAI follows a modular layered architecture that separates presentation, API handling, agent orchestration, external services, and persistent storage.

```mermaid
flowchart TD
    U[User] --> F[Frontend Dashboard]
    F <-->|HTTP and JSON| A[FastAPI REST API]

    subgraph Application
        A --> W[LangGraph Workflow]
        W --> P[Planner Agent]
        P --> R[Research Agent]
        R --> S[Evidence Summarization]
        S --> WR[Writer Agent]
        WR --> RV[Reviewer Agent]

        RV --> D{Report Approved?}
        D -->|Yes| E[Report Finalization]
        D -->|No and retries remain| WR
        D -->|Revision limit reached| X[Unapproved Draft]

        E --> EX[Report Export Service]
        A --> RP[Report Repository]
    end

    P <--> G[Gemini API]
    S <--> G
    WR <--> G
    RV <--> G
    R <--> T[Tavily API]

    EX --> ST[Persistent Report Storage]
    RP <--> ST
```

## Application Layers

### Presentation Layer

The frontend is implemented using HTML, CSS, and vanilla JavaScript. It provides research submission, result visualization, source inspection, reviewer feedback, report history, and file downloads.

### API Layer

FastAPI exposes REST endpoints, validates incoming requests, coordinates research execution, and returns structured responses.

### Orchestration Layer

LangGraph manages shared research state, node execution, conditional routing, report revisions, and workflow termination.

### Agent Layer

Four specialized agents perform planning, evidence retrieval, report generation, and quality assessment.

### Service Layer

Reusable services provide LLM communication, online search, source quality assessment, duplicate detection, evidence summarization, citation validation, and report export.

### Storage Layer

A filesystem-based repository stores generated Markdown files, PDF documents, and report metadata.

## Shared Research State

The workflow maintains a shared state containing:

| Field | Responsibility |
|---|---|
| topic | User-defined research topic |
| plan | Generated research plan |
| sources | Retrieved and deduplicated evidence |
| summarized_evidence | Consolidated research information |
| draft_report | Current report draft |
| final_report | Approved report with references |
| review | Automated quality assessment |
| revision_count | Number of revisions performed |
| status | Current workflow outcome |
| errors | Research warnings |

Each agent receives the shared state and returns the fields it has updated.

## Conditional Review Workflow

```mermaid
flowchart TD
    A([Start]) --> B[Planner]
    B --> C[Researcher]
    C --> D[Writer]
    D --> E[Reviewer]
    E --> F{Approved?}
    F -->|Yes| G[Finalize Report]
    F -->|No| H{Retries Remaining?}
    H -->|Yes| I[Increment Revision Count]
    I --> D
    H -->|No| J[Unapproved Draft]
    G --> K([End])
    J --> K
```

The conditional review loop improves report quality while enforcing a configurable maximum number of revision attempts.

## Duplicate Detection

The duplicate detection pipeline combines normalized URL comparison and content similarity.

1. Normalize source URLs and remove tracking parameters.
2. Rank sources using relevance and heuristic quality.
3. Remove duplicate normalized URLs.
4. Tokenize source content into words and bigrams.
5. Calculate TF-IDF vectors.
6. Compute cosine similarity between sources.
7. Retain distinct evidence according to the configured similarity threshold.
8. Assign unique source identifiers.

TF-IDF emphasizes terms that are informative within the collected document corpus. Cosine similarity measures the similarity of normalized document vectors.

This approach detects lexical similarity but may not identify semantically equivalent passages that use substantially different vocabulary.

## Citation Management

The Writer Agent generates inline source citations using assigned source identifiers.

The citation service extracts citation identifiers, validates them against the available source collection, and generates references programmatically.

Citation identifier validation does not independently establish that every cited source supports its associated claim.

## Error Handling

External API failures are handled through retry configuration, research warnings, bounded execution, and structured HTTP error responses.

If individual searches fail, the research workflow can continue when sufficient source results remain available.

If all searches fail, research execution terminates.

Unapproved drafts are not exported as approved reports.

## Deployment Architecture

```mermaid
flowchart LR
    B[Local Browser] <-->|Port 8000| C

    subgraph C[Docker Container]
        F[FastAPI and Uvicorn]
        A[Research Agents]
        W[LangGraph]
        R[Report Services]

        F --> W
        W --> A
        W --> R
    end

    A <-->|HTTPS| G[Gemini API]
    A <-->|HTTPS| T[Tavily API]
    R <-->|Bind Mount| S[Host Reports Directory]
```

Docker Compose manages application startup, runtime environment variables, local port binding, container health checks, and persistent report storage.