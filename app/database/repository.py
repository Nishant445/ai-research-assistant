import json
import re

from pathlib import Path

from app.config import settings
from app.schemas.research import ReportMetadata


class ReportRepository:

    def __init__(self, reports_dir: Path | None = None):

        self.reports_dir = (
            Path(reports_dir) if reports_dir is not None else settings.reports_dir
        )

        self.reports_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    def get_report_folder(
        self,
        report_id: str,
    ) -> Path:

        if not re.fullmatch(
            r"[a-f0-9]{32}",
            report_id,
        ):
            raise FileNotFoundError("Invalid report identifier.")

        folder = self.reports_dir / report_id

        if not folder.is_dir():
            raise FileNotFoundError("Report not found.")

        return folder

    def get_metadata(
        self,
        report_id: str,
    ) -> ReportMetadata:

        folder = self.get_report_folder(report_id)

        metadata_path = folder / "metadata.json"

        data = json.loads(metadata_path.read_text(encoding="utf-8"))

        metadata = ReportMetadata.model_validate(data)

        if metadata.report_id != report_id:
            raise ValueError("Report metadata mismatch.")

        return metadata

    def get_content(
        self,
        report_id: str,
    ) -> str:

        folder = self.get_report_folder(report_id)

        return (folder / "report.md").read_text(encoding="utf-8")

    def get_download_path(
        self,
        report_id: str,
        file_format: str,
    ) -> Path:

        if file_format not in {"md", "pdf"}:
            raise ValueError("Unsupported report format.")

        folder = self.get_report_folder(report_id)

        path = folder / f"report.{file_format}"

        if not path.is_file():
            raise FileNotFoundError("Report file not found.")

        return path

    def list_reports(self) -> list[ReportMetadata]:

        reports = []

        for folder in self.reports_dir.iterdir():

            if not folder.is_dir():
                continue

            if not re.fullmatch(
                r"[a-f0-9]{32}",
                folder.name,
            ):
                continue

            try:

                metadata = self.get_metadata(folder.name)

                reports.append(metadata)

            except (OSError, ValueError):
                continue

        return sorted(
            reports,
            key=lambda report: report.created_at,
            reverse=True,
        )
