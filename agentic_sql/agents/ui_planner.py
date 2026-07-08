import json
from typing import Any
from decimal import Decimal

from agentic_sql.utils.logging_utils import get_logger
from agentic_sql.agents.metadata.metadata_analyzer import MetadataAnalyzer
from agentic_sql.agents.metadata.measure_selector import MeasureSelector
from agentic_sql.agents.planners.rule_engine import RuleEngine
from agentic_sql.agents.planners.embedding_engine import EmbeddingEngine
from agentic_sql.agents.planners.llm_engine import LLMEngine
from agentic_sql.agents.planners.fusion_engine import FusionEngine
from agentic_sql.agents.planners.fallback_engine import FallbackEngine

logger = get_logger(__name__)

ALLOWED_COMPONENT_TYPES = {
    "metric_card",
    "kpi_card",
    "data_table",
    "table",
    "bar_chart",
    "horizontal_bar_chart",
    "line_chart",
    "pie_chart",
    "insight",
    "insight_panel",
}


class UIPlanner:
    """
    Hybrid Intelligent UI Planner.

    This orchestrator preserves the existing public API while delegating
    metadata analysis, rule selection, embedding retrieval, LLM validation,
    fusion and fallback planning to specialist modules.
    """

    def __init__(self) -> None:
        self.metadata_analyzer = MetadataAnalyzer()
        self.measure_selector = MeasureSelector()
        self.rule_engine = RuleEngine()
        self.embedding_engine = EmbeddingEngine()
        self.llm_engine = LLMEngine()
        self.fusion_engine = FusionEngine()
        self.fallback_engine = FallbackEngine()

    def generate(
        self,
        question: str,
        sql: str,
        columns: list[str],
        sample_rows: list[dict[str, Any]],
        insight: str,
    ) -> dict[str, Any]:
        logger.info("========================================")
        logger.info("HYBRID UI PLANNER")
        logger.info("========================================")

        metadata = self.metadata_analyzer.analyze(columns, sample_rows)
        rule_recommendation = self.rule_engine.predict(question, metadata=metadata)
        embedding_recommendation = self.embedding_engine.retrieve_dashboard_pattern(
            question,
            metadata=metadata,
            context={"sql": sql, "insight": insight},
        )

        llm_recommendation = None
        if self.fusion_engine.requires_llm(rule_recommendation, embedding_recommendation):
            llm_recommendation = self.llm_engine.plan(
                question=question,
                sql=sql,
                metadata=metadata,
                rule_recommendation=rule_recommendation,
                embedding_recommendation=embedding_recommendation,
                columns=columns,
                sample_rows=sample_rows,
                insight=insight,
            )

        plan = self.fusion_engine.combine(
            question=question,
            columns=columns,
            sample_rows=sample_rows,
            insight=insight,
            rule_recommendation=rule_recommendation,
            embedding_recommendation=embedding_recommendation,
            llm_recommendation=llm_recommendation,
            metadata=metadata,
        )

        normalized = self._normalize_plan(plan, question, columns, sample_rows)

        logger.info("Generated Hybrid Plan:")
        logger.info(json.dumps(normalized, indent=2))

        return {
            **normalized,
            "debug": {
                "metadata": metadata,
                "rule_engine": rule_recommendation,
                "embedding_engine": embedding_recommendation,
                "llm_engine": llm_recommendation,
            },
        }

    ####################################################################
    # Compatibility wrappers for specialist modules
    ####################################################################

    def _generate_with_llm(
        self,
        question: str,
        sql: str,
        columns: list[str],
        sample_rows: list[dict[str, Any]],
        insight: str,
    ) -> dict[str, Any] | None:
        metadata = self._get_metadata(columns, sample_rows)
        rule_recommendation = self.rule_engine.predict(question, metadata=metadata)
        embedding_recommendation = self.embedding_engine.retrieve_dashboard_pattern(
            question,
            metadata=metadata,
            context={"sql": sql, "insight": insight},
        )
        recommendation = self.llm_engine.plan(
            question=question,
            sql=sql,
            metadata=metadata,
            rule_recommendation=rule_recommendation,
            embedding_recommendation=embedding_recommendation,
            columns=columns,
            sample_rows=sample_rows,
            insight=insight,
        )
        if not recommendation:
            return None
        return recommendation.get("plan")

    def _build_prompt(
        self,
        question: str,
        sql: str,
        columns: list[str],
        sample_rows: list[dict[str, Any]],
        insight: str,
    ) -> str:
        metadata = self._get_metadata(columns, sample_rows)
        rule_recommendation = self.rule_engine.predict(question, metadata=metadata)
        embedding_recommendation = self.embedding_engine.retrieve_dashboard_pattern(
            question,
            metadata=metadata,
            context={"sql": sql, "insight": insight},
        )
        return self.llm_engine._build_prompt(
            question,
            sql,
            metadata,
            rule_recommendation,
            embedding_recommendation,
            columns,
            sample_rows,
            insight,
        )

    def _detect_primary_chart(self, question: str) -> str:
        return self.rule_engine.predict(question)["chart"]

    ####################################################################
    # Normalization
    ####################################################################

    def _normalize_plan(
        self,
        plan: dict[str, Any],
        question: str,
        columns: list[str],
        sample_rows: list[dict[str, Any]],
    ) -> dict[str, Any]:
        if not isinstance(plan, dict):
            logger.warning("Planner returned an invalid plan payload. Using fallback.")
            return self._fallback_plan(question, columns, sample_rows, "")

        layout = plan.get("layout") if isinstance(plan.get("layout"), str) else "dashboard"
        title = plan.get("title") if isinstance(plan.get("title"), str) else self._title_from_question(question)
        raw_components = plan.get("components") if isinstance(plan.get("components"), list) else []

        normalized: list[dict[str, Any]] = []

        for component in raw_components:
            if not isinstance(component, dict):
                continue

            component_type = component.get("type")
            if component_type not in ALLOWED_COMPONENT_TYPES:
                logger.warning("Ignoring unsupported component %s", component_type)
                continue

            validated = self._normalize_component(component, columns, sample_rows)
            if validated:
                normalized.append(validated)

        if not normalized:
            logger.warning("Planner produced no valid components. Using fallback.")
            return self._fallback_plan(question, columns, sample_rows, "")

        expected_chart = self._detect_primary_chart(question)
        if expected_chart != "auto":
            chart_components = [
                c for c in normalized if c.get("type") in {"bar_chart", "horizontal_bar_chart", "line_chart", "pie_chart"}
            ]
            if chart_components:
                actual_chart = chart_components[0]["type"]
                if actual_chart != expected_chart:
                    logger.warning("Planner selected %s but expected %s", actual_chart, expected_chart)

        normalized = self._order_components(normalized)
        return {"layout": layout, "title": title, "components": normalized}

    ####################################################################
    # Component Validation
    ####################################################################

    def _normalize_component(
        self,
        component: dict[str, Any],
        columns: list[str],
        sample_rows: list[dict[str, Any]],
    ) -> dict[str, Any] | None:

        component_type = component.get("type")

        if not isinstance(component_type, str):
            logger.warning("Dropped component: missing or invalid type.")
            return None

        normalized = dict(component)

        # ---------------------------------------------------------
        # Normalize semantic aliases from all planners
        # (Rule Engine, Embedding Engine, LLM Engine)
        # ---------------------------------------------------------

        if "dimension" in normalized and "x" not in normalized:
            normalized["x"] = normalized["dimension"]

        if "primary_dimension" in normalized and "x" not in normalized:
            normalized["x"] = normalized["primary_dimension"]

        if "category" in normalized and "x" not in normalized:
            normalized["x"] = normalized["category"]

        if "measure" in normalized and "y" not in normalized:
            normalized["y"] = normalized["measure"]

        if "primary_measure" in normalized and "y" not in normalized:
            normalized["y"] = normalized["primary_measure"]

        if "value" in normalized and "y" not in normalized:
            normalized["y"] = normalized["value"]

        logger.debug(
            "Normalized component | type=%s | x=%s | y=%s",
            component_type,
            normalized.get("x"),
            normalized.get("y"),
        )

        # ---------------------------------------------------------
        # KPI / Metric Cards
        # ---------------------------------------------------------

        if component_type in {"metric_card", "kpi_card","kpi"}:

            field = normalized.get("field")

            if field not in columns:
                logger.warning(
                    "Dropped %s | field '%s' not found.",
                    component_type,
                    field,
                )
                return None

            normalized.setdefault("aggregation", "sum")

            logger.info(
                "Accepted %s | field=%s",
                component_type,
                field,
            )

            return normalized

        # ---------------------------------------------------------
        # Pie Chart
        # ---------------------------------------------------------

        if component_type == "pie_chart":

            if "name" not in normalized and "x" in normalized:
                normalized["name"] = normalized["x"]

            if "value" not in normalized and "y" in normalized:
                normalized["value"] = normalized["y"]

            if (
                normalized.get("name") in columns
                and normalized.get("value") in columns
            ):
                logger.info(
                    "Accepted pie_chart | name=%s | value=%s",
                    normalized["name"],
                    normalized["value"],
                )
                return normalized

            logger.warning(
                "Dropped pie_chart | name=%s | value=%s | available=%s",
                normalized.get("name"),
                normalized.get("value"),
                columns,
            )

            return None

        # ---------------------------------------------------------
        # Charts
        # ---------------------------------------------------------

        if component_type in {
            "bar_chart",
            "horizontal_bar_chart",
            "line_chart",
        }:

            x = normalized.get("x")
            y = normalized.get("y")

            if x in columns and y in columns:
                logger.info(
                    "Accepted %s | x=%s | y=%s",
                    component_type,
                    x,
                    y,
                )
                return normalized

            logger.warning(
                "Dropped %s | x=%s | y=%s | available_columns=%s",
                component_type,
                x,
                y,
                columns,
            )

            return None

        # ---------------------------------------------------------
        # Other Components
        # ---------------------------------------------------------

        logger.info(
            "Accepted component | type=%s",
            component_type,
        )

        return normalized

    ####################################################################
    # Helpers
    ####################################################################

    def _field_looks_numeric(self, field: str, sample_rows: list[dict[str, Any]]) -> bool:
        for row in sample_rows:
            value = row.get(field)
            if value is None:
                continue
            return isinstance(value, (int, float, Decimal)) and not isinstance(value, bool)
        return False

    def _column_stats(self, column: str, sample_rows: list[dict[str, Any]]) -> dict[str, Any]:
        return self.metadata_analyzer._column_stats(column, sample_rows)

    def _rank_numeric_columns(
        self,
        columns: list[str],
        sample_rows: list[dict[str, Any]],
        column_metadata: list[dict[str, Any]],
    ) -> list[str]:
        return self.metadata_analyzer._rank_numeric_columns(columns, sample_rows, column_metadata)

    def _rank_category_columns(
        self,
        columns: list[str],
        sample_rows: list[dict[str, Any]],
        column_metadata: list[dict[str, Any]],
    ) -> list[str]:
        return self.metadata_analyzer._rank_category_columns(columns, sample_rows, column_metadata)

    def _describe_columns(self, columns: list[str], sample_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return self.metadata_analyzer._describe_columns(columns, sample_rows)

    def _select_measure(self, question: str, column_metadata: list[dict[str, Any]]) -> str | None:
        return self.measure_selector.select(question, column_metadata)

    def _find_numeric_columns(self, columns: list[str], sample_rows: list[dict[str, Any]]) -> list[str]:
        if not self.metadata_analyzer._columns or self.metadata_analyzer._columns != columns or self.metadata_analyzer._sample_rows != sample_rows:
            self.metadata_analyzer.analyze(columns, sample_rows)
        return self.metadata_analyzer.get_numeric_columns()

    def _find_category_columns(self, columns: list[str], sample_rows: list[dict[str, Any]]) -> list[str]:
        if not self.metadata_analyzer._columns or self.metadata_analyzer._columns != columns or self.metadata_analyzer._sample_rows != sample_rows:
            self.metadata_analyzer.analyze(columns, sample_rows)
        return self.metadata_analyzer.get_category_columns()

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
        return sorted(components, key=lambda component: priority.get(component["type"], 99))

    def _fallback_plan(
        self,
        question: str,
        columns: list[str],
        sample_rows: list[dict[str, Any]],
        insight: str,
    ) -> dict[str, Any]:
        metadata = self._get_metadata(columns, sample_rows)
        return self.fallback_engine.build_plan(question, columns, sample_rows, insight, metadata=metadata)

    def _numeric_fields(self, rows: list[dict[str, Any]]) -> list[str]:
        if not rows:
            return []

        fields: list[str] = []
        for column in rows[0]:
            for row in rows:
                value = row.get(column)
                if value is None:
                    continue
                if isinstance(value, (int, float)) and not isinstance(value, bool):
                    fields.append(column)
                break
        return fields

    def _category_fields(self, rows: list[dict[str, Any]]) -> list[str]:
        if not rows:
            return []

        fields: list[str] = []
        for column in rows[0]:
            for row in rows:
                value = row.get(column)
                if value is None:
                    continue
                if isinstance(value, str):
                    fields.append(column)
                break
        return fields

    def _get_metadata(self, columns: list[str], sample_rows: list[dict[str, Any]]) -> dict[str, Any]:
        if not self.metadata_analyzer._columns or self.metadata_analyzer._columns != columns or self.metadata_analyzer._sample_rows != sample_rows:
            return self.metadata_analyzer.analyze(columns, sample_rows)
        return {
            "columns": self.metadata_analyzer._columns,
            "sample_rows": self.metadata_analyzer._sample_rows,
            "column_metadata": self.metadata_analyzer.get_column_metadata(),
            "numeric_columns": self.metadata_analyzer.get_numeric_columns(),
            "category_columns": self.metadata_analyzer.get_category_columns(),
        }

    def _pretty_name(self, field: str) -> str:
        return field.replace("_", " ").replace("-", " ").title()

    def _title_from_question(self, question: str) -> str:
        cleaned = question.strip().rstrip("?")
        if not cleaned:
            return "ERP Analytics Dashboard"
        if len(cleaned) > 80:
            cleaned = cleaned[:80]
        return cleaned.title()