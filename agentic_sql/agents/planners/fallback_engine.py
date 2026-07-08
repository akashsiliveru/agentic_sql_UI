from typing import Any

from agentic_sql.utils.logging_utils import get_logger
from agentic_sql.agents.metadata.measure_selector import MeasureSelector
from agentic_sql.agents.metadata.category_selector import CategorySelector

logger = get_logger(__name__)


class FallbackEngine:
    """Backward-compatible fallback planner."""

    def __init__(self) -> None:
        self.measure_selector = MeasureSelector()
        self.category_selector = CategorySelector()

    def build_plan(
        self,
        question: str,
        columns: list[str],
        sample_rows: list[dict[str, Any]],
        insight: str,
        metadata: dict[str, Any] | None = None,
        primary_chart: str | None = None,
        measure: str | None = None,
        dimension: str | None = None,
    ) -> dict[str, Any]:
        metadata = metadata or {}
        column_metadata = metadata.get("column_metadata", [])
        numeric_fields = metadata.get("numeric_columns", [])
        category_fields = metadata.get("category_columns", [])

        components: list[dict[str, Any]] = []

        for field in numeric_fields[:3]:
            components.append(
                {
                    "type": "metric_card",
                    "title": self._pretty_name(field),
                    "field": field,
                    "aggregation": "sum",
                }
            )

        selected_chart = primary_chart or "bar_chart"

        if category_fields and numeric_fields:
            category_selection = self.category_selector.select(question, column_metadata)
            category_value = (
                category_selection.get("primary_dimension")
                if isinstance(category_selection, dict)
                else category_selection
            )
            category = dimension or category_value or (category_fields[0] if category_fields else None)
            
            measure_selection = self.measure_selector.select(
                question,
                column_metadata,)

            measure_value = (
                measure_selection.get("primary_measure")
                if isinstance(measure_selection, dict)
                else measure_selection)

            numeric = (
                measure
                or measure_value
                or (numeric_fields[0] if numeric_fields else None))

            if category and numeric:
                if selected_chart == "horizontal_bar_chart":
                    components.append(
                        {
                            "type": "horizontal_bar_chart",
                            "title": f"{self._pretty_name(numeric)} by {self._pretty_name(category)}",
                            "x": category,
                            "y": numeric,
                        }
                    )
                elif selected_chart == "line_chart":
                    components.append(
                        {
                            "type": "line_chart",
                            "title": f"{self._pretty_name(numeric)} Trend",
                            "x": category,
                            "y": numeric,
                        }
                    )
                elif selected_chart == "pie_chart":
                    components.append(
                        {
                            "type": "pie_chart",
                            "title": f"{self._pretty_name(numeric)} Distribution",
                            "name": category,
                            "value": numeric,
                        }
                    )
                else:
                    components.append(
                        {
                            "type": "bar_chart",
                            "title": f"{self._pretty_name(numeric)} by {self._pretty_name(category)}",
                            "x": category,
                            "y": numeric,
                        }
                    )

        components.append({"type": "table", "title": "Results"})

        if insight:
            components.append({"type": "insight", "title": "AI Insight"})

        return {
            "layout": "dashboard",
            "title": self._title_from_question(question),
            "components": self._order_components(components),
        }

    def _order_components(self, components: list[dict[str, Any]]) -> list[dict[str, Any]]:
        priority = {
            "metric_card": 1,
            "kpi_card": 1,
            "bar_chart": 2,
            "horizontal_bar_chart": 2,
            "line_chart": 2,
            "pie_chart": 2,
            "table": 3,
            "data_table": 3,
            "insight": 4,
            "insight_panel": 4,
        }

        return sorted(
            components,
            key=lambda component: priority.get(component["type"], 99),
        )

    def _pretty_name(self, field: str) -> str:
        return field.replace("_", " ").replace("-", " ").title()

    def _title_from_question(self, question: str) -> str:
        cleaned = question.strip().rstrip("?")

        if not cleaned:
            return "ERP Analytics Dashboard"

        if len(cleaned) > 80:
            cleaned = cleaned[:80]

        return cleaned.title()
