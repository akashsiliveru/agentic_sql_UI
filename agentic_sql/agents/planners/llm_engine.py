import json
from typing import Any

from agentic_sql.config import settings
from agentic_sql.utils.logging_utils import get_logger
from agentic_sql.agents.planners.fallback_engine import FallbackEngine

logger = get_logger(__name__)


class LLMEngine:
    """LLM validation layer for hybrid dashboard planning."""

    def __init__(self) -> None:
        self.fallback_engine = FallbackEngine()

    def plan(
        self,
        question: str,
        sql: str,
        metadata: dict[str, Any],
        rule_recommendation: dict[str, Any],
        embedding_recommendation: dict[str, Any],
        columns: list[str],
        sample_rows: list[dict[str, Any]],
        insight: str,
    ) -> dict[str, Any] | None:
        try:
            from openai import OpenAI
        except Exception:
            logger.exception("OpenAI SDK unavailable")
            return None

        prompt = self._build_prompt(
            question,
            sql,
            metadata,
            rule_recommendation,
            embedding_recommendation,
            columns,
            sample_rows,
            insight,
        )

        try:
            client = OpenAI(api_key=settings.openai_api_key)
            response = client.chat.completions.create(
                model=settings.openai_model,
                temperature=0,
                response_format={"type": "json_object"},
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an expert Business Intelligence dashboard designer.\n"
                            "Return ONLY valid JSON.\n"
                            "Never wrap JSON in markdown.\n"
                            "Never explain your reasoning.\n"
                            "Never invent field names.\n"
                            "Use ONLY the supplied columns.\n"
                            "Validate or improve the proposed dashboard."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
            )

            content = response.choices[0].message.content or "{}"
            parsed = json.loads(content)
            plan = parsed if isinstance(parsed, dict) else {"layout": "dashboard", "title": "Dashboard", "components": []}
            plan.setdefault("layout", "dashboard")
            plan.setdefault("title", "Dashboard")
            plan.setdefault("components", [])

            logger.info("LLM Engine | invoked=true confidence=0.80")
            return {
                "plan": plan,
                "chart": rule_recommendation.get("chart"),
                "measure": rule_recommendation.get("measure"),
                "dimension": rule_recommendation.get("dimension"),
                "confidence": 0.80,
                "reason": "LLM validation completed",
                "source": "llm",
            }
        except Exception:
            logger.exception("LLM UI planner failed")
            return None

    def _build_prompt(
        self,
        question: str,
        sql: str,
        metadata: dict[str, Any],
        rule_recommendation: dict[str, Any],
        embedding_recommendation: dict[str, Any],
        columns: list[str],
        sample_rows: list[dict[str, Any]],
        insight: str,
    ) -> str:
        return f"""
You are validating a proposed OpenUI dashboard plan.

Question:
{question}

SQL:
{sql}

Available columns:
{json.dumps(columns, indent=2)}

Sample rows:
{json.dumps(sample_rows, default=str, indent=2)}

Insight:
{insight}

Metadata:
{json.dumps(metadata, indent=2, default=str)}

Rule recommendation:
{json.dumps(rule_recommendation, indent=2, default=str)}

Embedding recommendation:
{json.dumps(embedding_recommendation, indent=2, default=str)}

Return ONLY a JSON object describing the final dashboard plan with a layout, title and components.
"""
