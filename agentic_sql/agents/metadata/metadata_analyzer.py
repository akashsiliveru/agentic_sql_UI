from typing import Any
from decimal import Decimal

from agentic_sql.core.chart_keywords import COLUMN_SEMANTICS
from agentic_sql.utils.logging_utils import get_logger

logger = get_logger(__name__)


class MetadataAnalyzer:
    """Analyze available dataset metadata without interpreting user intent."""

    def __init__(self) -> None:
        self._columns: list[str] = []
        self._sample_rows: list[dict[str, Any]] = []
        self._column_metadata: list[dict[str, Any]] = []
        self._numeric_columns: list[str] = []
        self._category_columns: list[str] = []
        self._time_columns: list[str] = []
        self._location_columns: list[str] = []
        self._status_columns: list[str] = []
        self._identifier_columns: list[str] = []

    def analyze(self, columns: list[str], sample_rows: list[dict[str, Any]]) -> dict[str, Any]:
        self._columns = columns
        self._sample_rows = sample_rows
        self._column_metadata = self._describe_columns(columns, sample_rows)
        self._numeric_columns = self._rank_numeric_columns(columns, sample_rows, self._column_metadata)
        self._category_columns = self._rank_category_columns(columns, sample_rows, self._column_metadata)
        self._time_columns = self._filter_columns_by_role("time")
        self._location_columns = self._filter_columns_by_role("location")
        self._status_columns = self._filter_columns_by_role("status")
        self._identifier_columns = self._filter_columns_by_role("identifier")

        metadata = {
            "columns": self._columns,
            "sample_rows": self._sample_rows,
            "column_metadata": self._column_metadata,
            "numeric_columns": self._numeric_columns,
            "category_columns": self._category_columns,
            "time_columns": self._time_columns,
            "location_columns": self._location_columns,
            "status_columns": self._status_columns,
            "identifier_columns": self._identifier_columns,
            "statistics": self._build_column_statistics(columns, sample_rows),
            "semantic_information": self._build_semantic_summary(),
        }

        logger.info(
            "Metadata Analyzer | numeric_columns=%s category_columns=%s time_columns=%s",
            self._numeric_columns,
            self._category_columns,
            self._time_columns,
        )
        return metadata

    def get_numeric_columns(self) -> list[str]:
        if not self._numeric_columns:
            self._numeric_columns = self._rank_numeric_columns(self._columns, self._sample_rows, self._column_metadata)
        return self._numeric_columns

    def get_category_columns(self) -> list[str]:
        if not self._category_columns:
            self._category_columns = self._rank_category_columns(self._columns, self._sample_rows, self._column_metadata)
        return self._category_columns

    def get_column_metadata(self) -> list[dict[str, Any]]:
        return self._column_metadata

    def _filter_columns_by_role(self, role: str) -> list[str]:
        return [column["name"] for column in self._column_metadata if column.get("role") == role]

    def _build_column_statistics(self, columns: list[str], sample_rows: list[dict[str, Any]]) -> dict[str, Any]:
        return {column: self._column_stats(column, sample_rows) for column in columns}

    def _build_semantic_summary(self) -> dict[str, Any]:
        summary: dict[str, Any] = {}
        for column in self._column_metadata:
            summary[column["name"]] = {
                "role": column.get("role"),
                "semantic": column.get("semantic"),
                "type": column.get("type"),
            }
        return summary

    def _column_stats(self, column: str, sample_rows: list[dict[str, Any]]) -> dict[str, Any]:
        values = [row.get(column) for row in sample_rows]
        non_null_values = [value for value in values if value is not None]

        unique_values: list[Any] = []
        for value in non_null_values:
            if value not in unique_values:
                unique_values.append(value)

        numeric_values = [
            float(value)
            for value in non_null_values
            if isinstance(value, (int, float, Decimal)) and not isinstance(value, bool)
        ]

        null_count = len(sample_rows) - len(non_null_values)
        unique_count = len(unique_values)
        cardinality = unique_count / len(non_null_values) if non_null_values else 0.0
        sample_values = non_null_values[:5]

        if numeric_values:
            mean_value = sum(numeric_values) / len(numeric_values)
            variance = sum((value - mean_value) ** 2 for value in numeric_values) / len(numeric_values)
            max_value = max(abs(value) for value in numeric_values)
        else:
            variance = 0.0
            max_value = 0.0

        numeric_distribution = "sparse"
        if numeric_values and len(numeric_values) > 1:
            numeric_distribution = "dense" if unique_count / len(numeric_values) > 0.3 else "sparse"

        return {
            "null_count": null_count,
            "non_null_count": len(non_null_values),
            "unique_count": unique_count,
            "cardinality": cardinality,
            "sample_values": sample_values,
            "numeric_values": numeric_values,
            "variance": variance,
            "max_value": max_value,
            "numeric_distribution": numeric_distribution,
        }

    def _rank_numeric_columns(
        self,
        columns: list[str],
        sample_rows: list[dict[str, Any]],
        column_metadata: list[dict[str, Any]],
    ) -> list[str]:
        metadata_by_name = {item["name"]: item for item in column_metadata}
        ranked: list[tuple[float, str]] = []

        for column in columns:
            metadata = metadata_by_name.get(column, {})
            stats = self._column_stats(column, sample_rows)

            if not stats["numeric_values"]:
                continue

            score = 0.0
            score += min(stats["non_null_count"] / max(1, len(sample_rows)), 1.0) * 0.35
            score += min(stats["cardinality"], 1.0) * 0.25
            score += min(stats["variance"] / max(1.0, stats["max_value"]), 1.0) * 0.25
            score += min(stats["unique_count"] / max(1, len(sample_rows)), 1.0) * 0.10

            if metadata.get("semantic") in {"count", "currency", "measure"}:
                score += 0.05

            if metadata.get("role") == "measure":
                score += 0.05

            ranked.append((score, column))

        ranked.sort(key=lambda item: item[0], reverse=True)
        return [column for _, column in ranked]

    def _rank_category_columns(
        self,
        columns: list[str],
        sample_rows: list[dict[str, Any]],
        column_metadata: list[dict[str, Any]],
    ) -> list[str]:
        metadata_by_name = {item["name"]: item for item in column_metadata}
        ranked: list[tuple[float, str]] = []

        for column in columns:
            metadata = metadata_by_name.get(column, {})
            stats = self._column_stats(column, sample_rows)

            if stats["numeric_values"] or stats["non_null_count"] == 0:
                continue

            null_ratio = stats["null_count"] / max(1, len(sample_rows))
            unique_ratio = stats["unique_count"] / max(1, stats["non_null_count"])
            cardinality_score = max(0.0, 1.0 - abs(unique_ratio - 0.2) / 0.8)

            score = 0.0
            score += (1.0 - null_ratio) * 0.35
            score += min(stats["unique_count"] / max(1, min(20, len(sample_rows))), 1.0) * 0.25
            score += cardinality_score * 0.25

            if metadata.get("role") == "category":
                score += 0.10

            if metadata.get("semantic") in {"entity", "identifier", "date"}:
                score += 0.05

            ranked.append((score, column))

        ranked.sort(key=lambda item: item[0], reverse=True)
        return [column for _, column in ranked]

    def _describe_columns(self, columns: list[str], sample_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        metadata: list[dict[str, Any]] = []

        for column in columns:
            values = [row.get(column) for row in sample_rows if row.get(column) is not None]
            column_name = column.lower()

            if not values:
                data_type = "unknown"
            elif all(isinstance(v, (int, float, Decimal)) for v in values):
                data_type = "number"
            else:
                data_type = "string"

            role = "category"
            semantic = "dimension"

            if data_type == "number":
                role = "measure"
                semantic = "measure"

                for semantic_name in ("currency", "count", "percentage"):
                    keywords = COLUMN_SEMANTICS.get(semantic_name, [])
                    if any(keyword in column_name for keyword in keywords):
                        semantic = semantic_name
                        break
            else:
                for semantic_name, keywords in COLUMN_SEMANTICS.items():
                    if semantic_name in ("currency", "count", "percentage"):
                        continue

                    if any(keyword in column_name for keyword in keywords):
                        semantic = semantic_name

                        if semantic_name == "time":
                            role = "time"
                        elif semantic_name == "entity":
                            role = "category"
                        elif semantic_name == "location":
                            role = "location"
                        elif semantic_name == "status":
                            role = "status"
                        elif semantic_name == "identifier":
                            role = "identifier"

                        break

            metadata.append(
                {
                    "name": column,
                    "type": data_type,
                    "role": role,
                    "semantic": semantic,
                }
            )

        return metadata
