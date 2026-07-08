from typing import Any

from agentic_sql.agents.planners.fallback_engine import FallbackEngine
from agentic_sql.utils.logging_utils import get_logger

logger = get_logger(__name__)


class FusionEngine:
    """Fuse rule-based and embedding-based recommendations with LLM as a tie-breaker."""

    HIGH_CONFIDENCE_THRESHOLD = 0.90
    IMPORTANT_ATTRIBUTES = ("chart", "measure", "dimension")

    def __init__(self) -> None:
        self.fallback_engine = FallbackEngine()

    def _normalize(self, recommendation: dict[str, Any] | None) -> dict[str, Any]:
        if not recommendation:
            return {
                "chart": None,
                "measure": None,
                "dimension": None,
                "confidence": 0.0,
                "reason": "No recommendation",
                "source": "none",
            }

        normalized = dict(recommendation)
        normalized["chart"] = normalized.get("chart")
        normalized["measure"] = normalized.get("measure")
        normalized["dimension"] = normalized.get("dimension")
        normalized["confidence"] = float(normalized.get("confidence", 0.0) or 0.0)
        normalized["reason"] = normalized.get("reason", "") or ""
        normalized["source"] = normalized.get("source", "unknown") or "unknown"

        for extra in ("layout", "secondary_chart", "kpis", "dashboard_type"):
            if extra in recommendation:
                normalized[extra] = recommendation[extra]

        return normalized

    def _agree(
        self,
        left: dict[str, Any],
        right: dict[str, Any],
    ) -> bool:
        """
        Return True when at least two important attributes match.

        Examples
        --------
        chart + measure match      -> True
        chart + dimension match    -> True
        measure + dimension match  -> True

        Only one match or none -> False.
        """

        if not left or not right:
            return False

        matches = 0

        for attribute in self.IMPORTANT_ATTRIBUTES:

            left_value = left.get(attribute)
            right_value = right.get(attribute)

            if (
                left_value is not None
                and right_value is not None
                and left_value == right_value
            ):
                matches += 1

        return matches >= 2
    
    def _has_high_confidence(self, recommendation: dict[str, Any]) -> bool:
        return float(recommendation.get("confidence", 0.0) or 0.0) >= self.HIGH_CONFIDENCE_THRESHOLD

    def _select_recommendation(self, rule: dict[str, Any], embedding: dict[str, Any]) -> dict[str, Any]:
        if self._agree(rule, embedding) or self._has_high_confidence(rule) or self._has_high_confidence(embedding):
            return rule if rule["confidence"] >= embedding["confidence"] else embedding

        return {
            "chart": None,
            "measure": None,
            "dimension": None,
            "confidence": 0.0,
            "reason": "Rule and embedding recommendations differ",
            "source": "none",
        }

    def requires_llm(
        self,
        rule_recommendation: dict[str, Any],
        embedding_recommendation: dict[str, Any],
    ) -> bool:
        rule = self._normalize(rule_recommendation)
        embedding = self._normalize(embedding_recommendation)

        if self._agree(rule, embedding):
            return False

        if self._has_high_confidence(rule) or self._has_high_confidence(embedding):
            return False

        return True

    def combine(
        self,
        question: str,
        columns: list[str],
        sample_rows: list[dict[str, Any]],
        insight: str,
        rule_recommendation: dict[str, Any],
        embedding_recommendation: dict[str, Any],
        llm_recommendation: dict[str, Any] | None,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:

        # ----------------------------------------------------------
        # Normalize recommendations
        # ----------------------------------------------------------

        rule = self._normalize(rule_recommendation)
        embedding = self._normalize(embedding_recommendation)

        # ----------------------------------------------------------
        # Step 2: Rule and Embedding agree or partially agree
        # ----------------------------------------------------------

        if self._agree(rule, embedding):
            chosen = self._select_recommendation(rule, embedding)
            logger.info(
                "Fusion Engine | agreement_detected=true selected_source=%s reason=%s rule_confidence=%.2f embedding_confidence=%.2f",
                chosen["source"],
                chosen["reason"],
                rule["confidence"],
                embedding["confidence"],
            )
            return self.fallback_engine.build_plan(
                question=question,
                columns=columns,
                sample_rows=sample_rows,
                insight=insight,
                metadata=metadata,
                primary_chart=chosen["chart"] if chosen["chart"] != "auto" else None,
                measure=chosen.get("measure"),
                dimension=chosen.get("dimension"),
            )

        # ----------------------------------------------------------
        # Step 3: Disagree but high confidence from one recommender
        # ----------------------------------------------------------

        if self._has_high_confidence(rule) or self._has_high_confidence(embedding):
            chosen = self._select_recommendation(rule, embedding)
            logger.info(
                "Fusion Engine | confidence_based_winner=true selected_source=%s reason=%s rule_confidence=%.2f embedding_confidence=%.2f",
                chosen["source"],
                chosen["reason"],
                rule["confidence"],
                embedding["confidence"],
            )
            return self.fallback_engine.build_plan(
                question=question,
                columns=columns,
                sample_rows=sample_rows,
                insight=insight,
                metadata=metadata,
                primary_chart=chosen["chart"] if chosen["chart"] != "auto" else None,
                measure=chosen.get("measure"),
                dimension=chosen.get("dimension"),
            )

        # ----------------------------------------------------------
        # Step 4: Use LLM as the tie-breaker when needed
        # ----------------------------------------------------------

        if (
            llm_recommendation
            and isinstance(llm_recommendation.get("plan"), dict)
            and llm_recommendation["plan"].get("components")
        ):
            logger.info("Fusion Engine | selected_source=llm reason=tie_breaker")
            return llm_recommendation["plan"]

        # ----------------------------------------------------------
        # Step 5: Final safety fallback
        # ----------------------------------------------------------

        logger.info("Fusion Engine | selected_source=fallback reason=using fallback planner")
        return self.fallback_engine.build_plan(
            question=question,
            columns=columns,
            sample_rows=sample_rows,
            insight=insight,
            metadata=metadata,
        )