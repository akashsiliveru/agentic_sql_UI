from typing import Any

from agentic_sql.core.chart_keywords import CHART_KEYWORD_GROUPS, CHART_RULES
from agentic_sql.utils.logging_utils import get_logger
from agentic_sql.agents.metadata.measure_selector import MeasureSelector
from agentic_sql.agents.metadata.category_selector import CategorySelector

logger = get_logger(__name__)


class RuleEngine:
    """Choose the chart type from a question using lightweight rule-based heuristics."""

    def __init__(self) -> None:
        self.measure_selector = MeasureSelector()
        self.category_selector = CategorySelector()

    def predict(self, question: str, metadata: dict[str, Any] | None = None) -> dict[str, Any]:
        column_metadata = (metadata or {}).get("column_metadata", [])
        chart = self._detect_primary_chart(question)
        confidence = self._confidence_for(question, chart)
        reason = self._reason_for(question, chart)

        measure_selection = self.measure_selector.select(question, column_metadata)
        category_selection = self.category_selector.select(question, column_metadata)

        logger.info(
            "Rule Engine | chart=%s confidence=%.2f measure=%s dimension=%s reason=%s",
            chart,
            confidence,
            measure_selection.get("primary_measure"),
            category_selection.get("primary_dimension"),
            reason,
        )

        return {
            "chart": chart,
            "measure": measure_selection.get("primary_measure"),
            "dimension": category_selection.get("primary_dimension"),
            "confidence": confidence,
            "reason": reason,
            "source": "rule",
        }

    def _detect_primary_chart(self, question: str) -> str:
        normalized_question = question.lower()
        matched_groups = {
            group
            for group, keywords in CHART_KEYWORD_GROUPS.items()
            if any(keyword in normalized_question for keyword in keywords)
        }

        scores = {chart: 0 for chart in CHART_RULES}
        for chart, groups in CHART_RULES.items():
            for group in groups:
                if group in matched_groups:
                    scores[chart] += 1

        if max(scores.values(), default=0) == 0:
            return "auto"
        return max(scores, key=scores.get)

    def _confidence_for(self, question: str, chart: str) -> float:
        if chart == "auto":
            return 0.0

        normalized_question = question.lower()
        matched_groups = {
            group
            for group, keywords in CHART_KEYWORD_GROUPS.items()
            if any(keyword in normalized_question for keyword in keywords)
        }

        chart_keywords = [
            keyword
            for group in CHART_RULES.get(chart, [])
            for keyword in CHART_KEYWORD_GROUPS.get(group, [])
        ]
        direct_hits = sum(1 for keyword in set(chart_keywords) if keyword in normalized_question)
        score = sum(1 for group in CHART_RULES.get(chart, []) if group in matched_groups)
        strength = 0.25 + (0.15 * score) + (0.2 * min(direct_hits, 2))

        if chart == "line_chart" and any(keyword in normalized_question for keyword in ["trend", "over time", "growth", "history", "timeline", "month", "week", "quarter", "year", "day"]):
            strength = max(strength, 0.75)
        elif chart == "bar_chart" and any(keyword in normalized_question for keyword in ["by", "compare", "comparison", "vs", "versus", "across", "between"]):
            strength = max(strength, 0.8)
        elif chart == "horizontal_bar_chart" and any(keyword in normalized_question for keyword in ["top", "bottom", "highest", "lowest", "largest", "smallest", "rank", "leaderboard"]):
            strength = max(strength, 0.8)
        elif chart == "pie_chart" and any(keyword in normalized_question for keyword in ["distribution", "share", "percentage", "contribution", "composition", "portion", "breakdown"]):
            strength = max(strength, 0.8)

        return round(min(strength, 1.0), 2)

    def _reason_for(self, question: str, chart: str) -> str:
        if chart == "auto":
            return "No strong chart intent detected from the question."
        return f"Detected chart intent '{chart}' from the question."
