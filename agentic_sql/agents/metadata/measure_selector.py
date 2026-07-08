from typing import Any

from agentic_sql.core.chart_keywords import MEASURE_KEYWORDS


class MeasureSelector:
    """Identify the most relevant measure column from metadata and question context."""

    def select(self, question: str, column_metadata: list[dict[str, Any]]) -> dict[str, Any]:
        normalized_question = self._normalize_question(question)
        measure_columns = [column for column in column_metadata if column.get("role") == "measure"]
        if not measure_columns:
            return {
                "primary_measure": None,
                "aggregation": "sum",
                "confidence": 0.0,
                "reason": "No measure columns available.",
                "method": "rule_based",
            }

        candidates = [self._build_candidate(normalized_question, column) for column in measure_columns]
        candidates.sort(key=lambda candidate: (-candidate["confidence"], candidate["primary_measure"] or ""))
        best_candidate = candidates[0]

        return {
            "primary_measure": best_candidate["primary_measure"],
            "aggregation": best_candidate["aggregation"],
            "confidence": best_candidate["confidence"],
            "reason": best_candidate["reason"],
            "method": "rule_based",
        }

    def _normalize_question(self, question: str) -> str:
        return " ".join(question.lower().split()) if question else ""

    def _build_candidate(self, question: str, column: dict[str, Any]) -> dict[str, Any]:
        name = str(column.get("name", ""))
        lower_name = name.lower()
        semantic = str(column.get("semantic", ""))
        confidence = 0.0
        reason = "No strong measure match."

        if self._has_exact_match(question, name):
            confidence = 0.98
            reason = "Exact measure name match."
        else:
            matched_intent = self._match_semantic_intent(question, semantic)
            if matched_intent:
                confidence = 0.92
                reason = f"Matched semantic intent '{matched_intent}'."
            elif self._has_name_hint(lower_name):
                confidence = 0.78
                reason = "Matched measure naming pattern."
            elif self._has_business_synonym(question, lower_name):
                confidence = 0.74
                reason = "Matched business synonym."

        if self._looks_like_percentage(lower_name):
            confidence = max(confidence, 0.8)
        if self._looks_like_count(lower_name):
            confidence = max(confidence, 0.75)

        aggregation = self._infer_aggregation(name, semantic)
        return {
            "primary_measure": name,
            "aggregation": aggregation,
            "confidence": round(confidence, 2),
            "reason": reason,
            "method": "rule_based",
        }

    def _has_exact_match(self, question: str, name: str) -> bool:
        return name.lower() in question

    def _match_semantic_intent(self, question: str, semantic: str) -> str | None:
        for intent, keywords in MEASURE_KEYWORDS.items():
            if semantic == intent and any(keyword in question for keyword in keywords):
                return intent
        return None

    def _has_name_hint(self, name: str) -> bool:
        return any(token in name for token in ("amount", "value", "total", "sum", "avg", "average", "count", "revenue", "sales"))

    def _has_business_synonym(self, question: str, name: str) -> bool:
        for intent, keywords in MEASURE_KEYWORDS.items():
            if any(keyword in question for keyword in keywords) and any(keyword in name for keyword in keywords):
                return True
        return False

    def _looks_like_percentage(self, name: str) -> bool:
        return any(token in name for token in ("percent", "percentage", "ratio", "rate"))

    def _looks_like_count(self, name: str) -> bool:
        return any(token in name for token in ("count", "qty", "quantity"))

    def _infer_aggregation(self, name: str, semantic: str) -> str:
        if semantic == "percentage":
            return "sum"
        if semantic == "count":
            return "count"
        if any(token in name.lower() for token in ("avg", "average")):
            return "avg"
        return "sum"
