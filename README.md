# ResearchAI — Multi-Agent AI Research Assistant

An intelligent, multi-agent research assistant that transforms user-defined research topics into structured, evidence-backed research reports using large language models, automated web research, and iterative quality assessment.

The application integrates Google Gemini, Tavily, LangGraph, and FastAPI to automate the research lifecycle, from initial planning to downloadable PDF and Markdown reports.

## Project Overview

ResearchAI addresses the challenge of manually collecting, organizing, validating, and synthesizing information from multiple online sources.

Instead of relying on a single LLM prompt, the application decomposes the research process into four specialized agents, each responsible for a distinct stage of the research workflow.

The system provides a web-based research workspace, a REST API, automated report review, and persistent document storage.

## Key Features

- Automated research planning and task decomposition
- Multi-source internet research using Tavily
- Source ranking using relevance and heuristic quality scores
- Duplicate URL and content detection
- TF-IDF and cosine similarity-based content comparison
- Evidence summarization and synthesis
- Structured report generation with inline citations
- Automated report review and bounded revision loops
- Markdown and PDF report export
- Interactive research dashboard
- Research history, search, and document downloads
- REST API with interactive Swagger documentation
- Docker-based deployment and reproducible dependencies

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core programming language |
| FastAPI | REST API and frontend hosting |
| Google Gemini | Planning, summarization, writing, and review |
| Tavily | Online research and evidence retrieval |
| LangGraph | Multi-agent workflow orchestration |
| Pydantic | Data validation and structured schemas |
| ReportLab | PDF report generation |
| HTML, CSS, JavaScript | Interactive frontend |
| Pytest | Automated testing |
| Docker | Containerized runtime environment |
| Docker Compose | Application deployment |
| Git | Version control |

## Multi-Agent Architecture

The research workflow consists of four specialized agents.

### Planner Agent

Analyzes the user's research topic and generates focused research tasks, search queries, and objectives before information retrieval begins.

### Research Agent

Executes the generated search queries using Tavily, collects relevant evidence, ranks sources, removes duplicate information, and assigns unique source identifiers.

### Writer Agent

Synthesizes the collected evidence into a structured research report containing inline citations and clearly organized sections.

### Reviewer Agent

Evaluates the report's structure, evidence coverage, citation validity, clarity, and consistency. When improvements are required, the report is returned to the Writer Agent through a bounded revision loop.

Reports that do not pass automated review within the configured revision limit are returned as unapproved drafts rather than exported as approved reports.

## Research Workflow

1. The user submits a research topic.
2. The Planner Agent generates a research plan.
3. The Research Agent collects and ranks evidence.
4. Duplicate sources are identified and removed.
5. Collected evidence is summarized.
6. The Writer Agent generates a structured report.
7. The Reviewer Agent evaluates the report.
8. The Writer Agent revises the report when necessary.
9. Approved reports receive automatically generated references.
10. The report is exported as Markdown and PDF.
11. Generated documents are stored and made available through the dashboard and REST API.

## Report Structure

Each research report contains the following sections:

- Executive Summary
- Key Findings
- Detailed Analysis
- Limitations
- Conclusion
- References

## Installation and Setup

### Prerequisites

- Git
- Docker
- Docker Compose
- A valid Google Gemini API key
- A valid Tavily API key
- Internet connectivity

### Step 1: Clone the Repository

Clone this repository using Git and navigate into the project directory.

### Step 2: Configure Environment Variables

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

On Linux or macOS:

```bash
cp .env.example .env
```

Open the `.env` file and configure the following variables:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
TAVILY_API_KEY=your_tavily_api_key
```

Select a Gemini model that is available to your API project, supports the required generation operations, and has sufficient quota.

Never commit the `.env` file or actual API credentials to version control.

### Step 3: Build and Start the Application

```bash
docker compose up --build -d
```

### Step 4: Verify the Application

```bash
docker compose ps
```

Once the application is running, access the following URLs:

| Interface | URL |
|---|---|
| Research Dashboard | http://localhost:8000/dashboard |
| Swagger API Documentation | http://localhost:8000/docs |
| OpenAPI Schema | http://localhost:8000/openapi.json |
| Health Check | http://localhost:8000/api/v1/health |

## Usage

1. Open the ResearchAI dashboard.
2. Enter a research topic or select an example topic.
3. Click Generate Research.
4. Review the generated report, research plan, source information, and automated review feedback.
5. Download approved reports in PDF or Markdown format.
6. Access previously generated reports through Research History.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/health` | Application health check |
| GET | `/api/v1/config/status` | Configuration status |
| POST | `/api/v1/research` | Generate a research report |
| GET | `/api/v1/reports` | List saved reports |
| GET | `/api/v1/reports/{report_id}` | Retrieve a saved report |
| GET | `/api/v1/reports/{report_id}/download/{file_format}` | Download a report |

Example research request:

```json
{
    "topic": "Applications and challenges of artificial intelligence in financial services"
}
```

Supported download formats are `md` and `pdf`.

## Environment Configuration

| Variable | Description |
|---|---|
| GEMINI_API_KEY | Google Gemini API credential |
| GEMINI_MODEL | Configured Gemini model identifier |
| TAVILY_API_KEY | Tavily API credential |
| MAX_RESEARCH_TASKS | Maximum generated research tasks |
| MAX_SOURCES_PER_TASK | Maximum retrieved sources per task |
| SIMILARITY_THRESHOLD | Content duplicate detection threshold |
| MAX_REVIEW_RETRIES | Maximum report revision attempts |
| REPORTS_DIR | Generated report storage directory |

## Testing

The application includes automated tests covering the backend, AI service integrations with mocked responses, individual agents, duplicate detection, citation validation, LangGraph orchestration, report export, REST API, and frontend asset availability.

Execute the test suite using:

```bash
docker compose run --rm --no-deps research-app python -m pytest -v
```

Live integration testing requires valid external API credentials and available API quotas.

## Persistent Storage

Generated research reports are stored in the `reports/` directory.

Each successfully exported report receives a unique identifier and contains:

```text
reports/
└── report_id/
    ├── report.md
    ├── report.pdf
    └── metadata.json
```

Docker Compose mounts this directory from the host machine, allowing reports to persist across container restarts.

## Known Limitations

- Research quality depends on the availability and reliability of retrieved online sources.
- Automated LLM review does not guarantee factual correctness.
- Source quality scores are heuristic estimates rather than independently validated credibility measurements.
- External API quotas and service availability can affect research execution.
- Research requests are synchronous and do not currently expose real-time individual agent progress.
- The application is designed as a local research workspace and does not include multi-user authentication.
- Markdown rendering supports a basic subset of Markdown syntax.
- PDF font support for multilingual content is limited.
- Saved report history preserves report content and basic metadata, rather than the complete internal agent state.

## Future Enhancements

- Asynchronous research execution and real-time progress streaming
- Semantic embedding-based duplicate detection
- Advanced source credibility assessment
- Improved claim-level citation verification
- Multi-provider LLM support
- Database-backed research storage
- User authentication and access control
- Enhanced Markdown and multilingual PDF support

## Additional Documentation

- [System Architecture](docs/architecture.md)
- [API Documentation](docs/api.md)
- [Engineering Design Decisions](docs/design-decisions.md)
- [Testing Strategy](docs/testing.md)

## Author

**Nishant Niraula**

Developed as an AI/ML engineering assignment demonstrating multi-agent orchestration, automated research, backend development, frontend integration, and containerized deployment.


## Application Screenshots

### Research Dashboard

![Research Dashboard](docs/screenshots/dashboard.png)

### Generated Research Report

![Research Report](docs/screenshots/research-report.png)

### Research Planning

![Research Plan](docs/screenshots/research-plan.png)

### Research Sources

![Research Sources](docs/screenshots/research-sources.png)


### Research History

![Research History](docs/screenshots/research-history.png)

### PDF Report Export

![PDF Export](docs/screenshots/pdf-report.png)

### Interactive API Documentation

![Swagger API](docs/screenshots/swagger-api.png)
