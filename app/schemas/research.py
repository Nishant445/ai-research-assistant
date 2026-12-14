from pydantic import BaseModel, Field, HttpUrl


class ResearchRequest(BaseModel):
    topic: str = Field(
        min_length=5,
        max_length=500,
    )


class ResearchTask(BaseModel):
    title: str
    query: str
    objective: str


class ResearchPlan(BaseModel):
    topic: str
    objective: str
    tasks: list[ResearchTask]


class ResearchSource(BaseModel):
    source_id: int | None = None

    title: str
    url: HttpUrl
    content: str = Field(min_length=1)

    score: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
    )

    query: str

    domain: str = ""
    quality_score: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
    )

    matched_queries: list[str] = Field(default_factory=list)


class ReviewResult(BaseModel):
    approved: bool
    feedback: str
    issues: list[str]


class ReportExportResult(BaseModel):
    report_id: str
    topic: str
    created_at: str
    markdown_path: str
    pdf_path: str


class SourceResponse(BaseModel):
    source_id: int | None = None
    title: str
    url: HttpUrl
    domain: str
    relevance_score: float
    quality_score: float


class ReportMetadata(BaseModel):
    report_id: str
    topic: str
    created_at: str
    status: str
    formats: list[str]


class ReportDetail(ReportMetadata):
    content: str
    markdown_download_url: str
    pdf_download_url: str


class ResearchResponse(BaseModel):
    topic: str
    status: str

    report_id: str | None = None
    created_at: str | None = None

    plan: ResearchPlan
    sources: list[SourceResponse]
    review: ReviewResult

    revision_count: int
    report: str

    warnings: list[str] = Field(default_factory=list)

    markdown_download_url: str | None = None
    pdf_download_url: str | None = None
