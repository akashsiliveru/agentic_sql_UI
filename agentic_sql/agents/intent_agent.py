import json
import re
from typing import Any

from agentic_sql.config import settings
from agentic_sql.core.business_glossary import BUSINESS_GLOSSARY, SYNONYMS
from agentic_sql.core.metadata_cache import metadata_cache
from agentic_sql.models.schemas import Intent
from agentic_sql.utils.logging_utils import get_logger

logger = get_logger(__name__)

ALLOWED_DOMAINS = {"accounts_payable", "accounts_receivable", "sales", "general_ledger"}
ALLOWED_DEPTH = {"lookup", "trend", "diagnostic", "predictive"}

class IntentAgent:
    def resolve(self, question: str) -> Intent:
        logger.info("Resolving intent for question length=%s", len(question))
        heuristic = self._resolve_heuristic(question)
        context = self._build_intent_context(question, heuristic)

        llm_intent = self._resolve_with_llm(question, context, heuristic)
        if llm_intent:
            logger.info("Intent resolved with LLM + context: domain=%s object=%s", llm_intent.domain, llm_intent.business_object)
            return llm_intent

        logger.info("Intent resolved with heuristic fallback: domain=%s object=%s", heuristic.domain, heuristic.business_object)
        return heuristic

    def _resolve_heuristic(self, question: str) -> Intent:
        q = question.lower()
        domain = "unknown"
        business_object = "unknown"
        metrics: list[str] = []
        filters: dict[str, Any] = {}
        query_depth = "lookup"

        if any(w in q for w in ["supplier", "vendor", "purchase", "payable"]):
            domain = "accounts_payable"
            business_object = "supplier" if any(w in q for w in ["supplier", "vendor"]) else "purchase_invoice"
        if any(w in q for w in ["customer", "client", "sales", "receivable"]):
            domain = "accounts_receivable" if any(w in q for w in ["customer", "client", "receivable"]) else "sales"
            business_object = "customer" if any(w in q for w in ["customer", "client"]) else "sales_invoice"
        if any(w in q for w in ["gl", "ledger", "account", "trial balance"]):
            domain = "general_ledger"
            business_object = "gl_entry"

        if any(w in q for w in ["outstanding", "unpaid", "open", "pending"]):
            metrics.append("outstanding_amount")
            filters["outstanding_amount"] = "> 0"
        if any(w in q for w in ["overdue", "late", "delayed"]):
            metrics.append("overdue_amount")
        if any(w in q for w in ["trend", "increase", "decrease", "month", "monthly"]):
            query_depth = "trend"
        if any(w in q for w in ["why", "reason", "driver", "pressure", "risk", "insight"]):
            query_depth = "diagnostic"
        if any(w in q for w in ["predict", "likely", "forecast", "next month"]):
            query_depth = "predictive"

        amount_match = re.search(r"(?:above|greater than|over|>)\s*([0-9,]+(?:\.\d+)?)", q)
        if amount_match:
            filters["amount_gt"] = float(amount_match.group(1).replace(",", ""))

        if "this month" in q or "current month" in q:
            filters["period"] = "current_month"
        elif "last month" in q:
            filters["period"] = "last_month"
        elif "last 6 month" in q or "six month" in q:
            filters["period"] = "last_6_months"
        elif "last 12 month" in q or "last year" in q:
            filters["period"] = "last_12_months"

        if not metrics:
            if domain == "accounts_payable":
                metrics = ["grand_total", "outstanding_amount"]
            elif domain == "accounts_receivable":
                metrics = ["grand_total", "outstanding_amount"]

        confidence = 0.85 if domain != "unknown" else 0.45
        return Intent(
            domain=domain,
            business_object=business_object,
            query_depth=query_depth,
            metrics=metrics,
            filters=filters,
            confidence=confidence,
        )

    def _build_intent_context(self, question: str, heuristic: Intent) -> dict[str, Any]:
        q = question.lower()
        tokens = set(re.findall(r"[a-z0-9_]+", q))

        glossary_hits = [
            {"phrase": key, "data": value}
            for key, value in BUSINESS_GLOSSARY.items()
            if key in q
        ]

        synonym_hits: dict[str, list[str]] = {}
        for key, vals in SYNONYMS.items():
            if key in tokens or any(v in q for v in vals):
                synonym_hits[key] = vals

        metadata_cache.load()
        table_context: list[dict[str, Any]] = []
        for table in metadata_cache.tables[:20]:
            table_context.append(
                {
                    "table": table.table_name,
                    "columns": table.columns[:20],
                }
            )

        return {
            "question": question,
            "heuristic": heuristic.model_dump(),
            "glossary_hits": glossary_hits,
            "synonym_hits": synonym_hits,
            "available_domains": sorted(ALLOWED_DOMAINS),
            "available_query_depth": sorted(ALLOWED_DEPTH),
            "table_context": table_context,
        }

    def _resolve_with_llm(self, question: str, context: dict[str, Any], heuristic: Intent) -> Intent | None:
        if settings.llm_provider.lower() != "openai":
            return None
        if not settings.openai_api_key:
            logger.warning("LLM provider is openai but OPENAI_API_KEY is not set; using heuristic intent")
            return None

        try:
            from openai import OpenAI
        except Exception :
            logger.exception("OpenAI SDK is not installed; using heuristic intent")
            return None

        system_prompt = (
            "You are an ERP analytics intent classifier. "
            "Use only the provided context. "
            "Return strict JSON with keys: domain, business_object, query_depth, metrics, filters, confidence. "
            "Use domain from: accounts_payable, accounts_receivable, sales, general_ledger, unknown. "
            "Use query_depth from: lookup, trend, diagnostic, predictive. "
            "metrics must be a JSON array of strings, filters must be a JSON object, confidence must be a number in [0,1]."
        )
        user_prompt = (
            "Classify the question intent using context first, then question phrasing.\n\n"
            f"Question:\n{question}\n\n"
            f"Context JSON:\n{json.dumps(context, ensure_ascii=True)}"
        )

        try:
            client = OpenAI(api_key=settings.openai_api_key)
            response = client.chat.completions.create(
                model=settings.openai_model,
                temperature=0,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content or "{}"
            parsed = json.loads(content)
        except Exception:
            logger.exception("LLM intent resolution failed; using heuristic intent")
            return None

        return self._merge_intents(heuristic, parsed)

    def _merge_intents(self, heuristic: Intent, llm_payload: dict[str, Any]) -> Intent:
        domain = str(llm_payload.get("domain") or heuristic.domain)
        if domain not in ALLOWED_DOMAINS:
            domain = heuristic.domain

        query_depth = str(llm_payload.get("query_depth") or heuristic.query_depth)
        if query_depth not in ALLOWED_DEPTH:
            query_depth = heuristic.query_depth

        business_object = str(llm_payload.get("business_object") or heuristic.business_object)

        metrics = llm_payload.get("metrics")
        if not isinstance(metrics, list) or not all(isinstance(m, str) for m in metrics):
            metrics = heuristic.metrics
        metrics = list(dict.fromkeys(metrics))

        filters = llm_payload.get("filters")
        if not isinstance(filters, dict):
            filters = heuristic.filters

        try:
            confidence = float(llm_payload.get("confidence", heuristic.confidence))
        except (TypeError, ValueError):
            confidence = heuristic.confidence
        confidence = max(0.0, min(1.0, confidence))

        if domain == "unknown" and heuristic.domain != "unknown":
            domain = heuristic.domain
            business_object = heuristic.business_object
            if not metrics:
                metrics = heuristic.metrics
            if confidence < heuristic.confidence:
                confidence = heuristic.confidence

        return Intent(
            domain=domain,
            business_object=business_object,
            query_depth=query_depth,
            metrics=metrics,
            filters=filters,
            confidence=confidence,
        )

if __name__ == "__main__":
    agent = IntentAgent()
    test_questions = [
        "Show me the top 10 suppliers with the highest outstanding invoices this month.",
        "What are the overdue sales invoices for customer ABC Corp?",
        "Provide a trend of accounts payable over the last 6 months.",
        "Why is our outstanding amount increasing for supplier XYZ?",
        "Predict the next month's cash flow based on current receivables.",
    ]
    for q in test_questions:
        intent = agent.resolve(q)
        print(f"Question: {q}\nResolved Intent: {intent}\n")
