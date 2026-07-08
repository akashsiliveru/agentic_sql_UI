from __future__ import annotations

import re
from typing import Any

from agentic_sql.utils.logging_utils import get_logger
from agentic_sql.core.chart_keywords import BUSINESS_SYNONYMS, INTENT_KEYWORDS, TIME_KEYWORDS

logger = get_logger(__name__)


class CategorySelector:
    """Identify candidate business dimensions from a question and available metadata."""

    ROLE_PRIORITY = {
        "time": 4,
        "category": 3,
        "location": 2,
        "status": 1,
    }

    def __init__(self) -> None:
        logger.info("CategorySelector initialized.")
        self.business_synonyms = BUSINESS_SYNONYMS
        self.intent_keywords = INTENT_KEYWORDS
        self.time_keywords = TIME_KEYWORDS

    def _normalize_question(self, question: str) -> str:
        if not question:
            return ""
        normalized = re.sub(r"[^a-z0-9]+", " ", question.lower()).strip()
        return re.sub(r"\s+", " ", normalized)

    def _detect_intent(self, question: str) -> str:
        normalized_question = self._normalize_question(question)
        intent_priority = ["trend", "ranking", "composition", "comparison", "distribution", "correlation", "kpi", "table"]

        for intent in intent_priority:
            keywords = self.intent_keywords.get(intent, set())
            if any(keyword in normalized_question for keyword in keywords):
                logger.debug("Detected intent '%s'", intent)
                return intent

        return "unknown"

    def _extract_business_entities(self, question: str) -> list[str]:
        normalized_question = self._normalize_question(question)
        matches: list[tuple[int, str]] = []

        for entity, synonyms in self.business_synonyms.items():
            matched_synonyms = [synonym for synonym in synonyms if synonym in normalized_question]
            if matched_synonyms:
                score = len(matched_synonyms) + (1 if entity in normalized_question else 0)
                matches.append((score, entity))

        matches.sort(key=lambda item: (-item[0], item[1]))
        entities = [entity for _, entity in matches]

        temporal_entities = {"posting_month", "posting_year"}
        non_temporal_entities = [entity for entity in entities if entity not in temporal_entities]
        if non_temporal_entities:
            return non_temporal_entities

        return entities

    def _get_candidate_columns(self, column_metadata: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return [column for column in column_metadata if column.get("role") in self.ROLE_PRIORITY]

    def _is_temporal_context(self, question: str) -> bool:
        normalized_question = self._normalize_question(question)
        return any(keyword in normalized_question for keyword in self.time_keywords)

    def _find_matching_columns(self, entities: list[str], candidates: list[dict[str, Any]]) -> list[dict[str, Any]]:
        matches: list[dict[str, Any]] = []

        for column in candidates:
            column_name = self._normalize_question(str(column.get("name", "")))
            if not column_name:
                continue

            for entity in entities:
                entity_name = self._normalize_question(entity)
                if not entity_name:
                    continue

                if entity_name == column_name:
                    matches.append(
                        {
                            "name": column.get("name"),
                            "role": column.get("role"),
                            "confidence": 0.98,
                            "reason": "Matched business entity",
                        }
                    )
                    break

                if entity_name in column_name or column_name in entity_name:
                    matches.append(
                        {
                            "name": column.get("name"),
                            "role": column.get("role"),
                            "confidence": 0.95,
                            "reason": "Matched business entity",
                        }
                    )
                    break

        return matches

    def _rank_candidates(self, question: str, column_metadata: list[dict[str, Any]]) -> list[dict[str, Any]]:
        candidates = self._get_candidate_columns(column_metadata)
        if not candidates:
            return []

        entities = self._extract_business_entities(question)
        temporal_context = self._is_temporal_context(question)
        ranked_candidates: list[dict[str, Any]] = []

        matched_columns = self._find_matching_columns(entities, candidates)
        matched_names = {candidate["name"] for candidate in matched_columns if candidate.get("name")}

        for column in candidates:
            column_name = str(column.get("name", ""))
            role = column.get("role")
            candidate_name = column_name

            if candidate_name in matched_names:
                matched_candidate = next(
                    candidate for candidate in matched_columns if candidate.get("name") == candidate_name
                )
                ranked_candidates.append(
                    {
                        "name": candidate_name,
                        "role": role,
                        "confidence": matched_candidate["confidence"],
                        "reason": matched_candidate["reason"],
                    }
                )
                continue

            confidence = 0.55
            reason = "General category column"

            if temporal_context and role == "time":
                confidence = 0.82
                reason = "Detected temporal context"
            elif role in {"category", "location", "status"}:
                confidence = 0.64
                reason = "Category column available"
            elif role == "time":
                confidence = 0.71
                reason = "Temporal column available"

            ranked_candidates.append(
                {
                    "name": candidate_name,
                    "role": role,
                    "confidence": confidence,
                    "reason": reason,
                }
            )

        ranked_candidates.sort(
            key=lambda candidate: (
                -(candidate["confidence"] + (0.05 if candidate["reason"] == "Matched business entity" else 0.0)),
                -self.ROLE_PRIORITY.get(candidate.get("role"), 0),
                str(candidate.get("name", "")),
            )
        )
        return ranked_candidates

    def select(self, question: str, column_metadata: list[dict[str, Any]]) -> dict[str, Any]:
        candidates = self._rank_candidates(question, column_metadata)
        if not candidates:
            logger.warning("No candidate dimension columns found.")
            return {
                "primary_dimension": None,
                "secondary_dimension": None,
                "candidates": [],
                "intent": "unknown",
                "method": "rule_based",
            }

        intent = self._detect_intent(question)
        is_temporal_only = self._is_temporal_context(question) and not self._extract_business_entities(question)

        primary_candidate = None
        if not is_temporal_only:
            primary_candidate = next(
                (candidate for candidate in candidates if candidate["reason"] == "Matched business entity"),
                None,
            )

        if primary_candidate is None and self._is_temporal_context(question):
            primary_candidate = next(
                (candidate for candidate in candidates if candidate.get("role") == "time"),
                candidates[0],
            )

        if primary_candidate is None:
            primary_candidate = candidates[0]

        secondary_candidate = None
        for candidate in candidates:
            if candidate.get("name") == primary_candidate.get("name"):
                continue
            if candidate.get("role") == "time" and candidate["confidence"] >= 0.75:
                secondary_candidate = candidate
                break
            if candidate["confidence"] >= 0.6:
                secondary_candidate = candidate
                break

        logger.info(
            "Category Selector | primary=%s | secondary=%s | intent=%s",
            primary_candidate.get("name") if primary_candidate else None,
            secondary_candidate.get("name") if secondary_candidate else None,
            intent,
        )

        return {
            "primary_dimension": primary_candidate.get("name") if primary_candidate else None,
            "secondary_dimension": secondary_candidate.get("name") if secondary_candidate else None,
            "candidates": candidates,
            "intent": intent,
            "method": "rule_based",
        }