from rapidfuzz import fuzz
from agentic_sql.core.business_glossary import SYNONYMS
from agentic_sql.core.metadata_cache import metadata_cache
from agentic_sql.models.schemas import Intent, SchemaContext
from agentic_sql.utils.logging_utils import get_logger

logger = get_logger(__name__)

DOMAIN_TABLE_HINTS = {
    "accounts_payable": ["tabPurchase Invoice", "tabSupplier", "tabPayment Entry", "tabPayment Entry Reference", "tabGL Entry"],
    "accounts_receivable": ["tabSales Invoice", "tabCustomer", "tabPayment Entry", "tabPayment Entry Reference", "tabGL Entry"],
    "sales": ["tabSales Invoice", "tabSales Invoice Item", "tabCustomer", "tabItem"],
    "general_ledger": ["tabGL Entry", "tabAccount", "tabFiscal Year", "tabCost Center"],
}

class SchemaRetriever:
    def retrieve(self, question: str, intent: Intent, max_tables: int = 12) -> SchemaContext:
        logger.info("Retrieving schema context: domain=%s max_tables=%s", intent.domain, max_tables)
        metadata_cache.load()
        q_terms = self._expand_terms(question.lower().split())
        scores: list[tuple[float, str]] = []
        hints = set(DOMAIN_TABLE_HINTS.get(intent.domain, []))

        for table in metadata_cache.tables:
            text = " ".join([table.table_name, table.table_comment or "", " ".join(table.columns)]).lower()
            fuzzy = max(fuzz.partial_ratio(term, text) for term in q_terms) if q_terms else 0
            hint_boost = 35 if table.table_name in hints else 0
            domain_boost = 15 if intent.domain.replace("_", " ") in text else 0
            scores.append((fuzzy + hint_boost + domain_boost, table.table_name))

        selected_tables = [t for _, t in sorted(scores, reverse=True)[:max_tables]]
        for h in hints:
            if h not in selected_tables and h in metadata_cache.table_names():
                selected_tables.append(h)
        logger.info("Selected tables count=%s", len(selected_tables))

        selected_columns: dict[str, list[str]] = {}
        for table in selected_tables:
            cols = metadata_cache.columns_for(table)
            ranked_cols = self._rank_columns(cols, question, intent)
            selected_columns[table] = ranked_cols[:80]

        relationships = [
            r for r in metadata_cache.relationships
            if r.left_table in selected_tables and r.right_table in selected_tables
        ]
        logger.info("Relevant relationships count=%s", len(relationships))
        return SchemaContext(
            candidate_tables=selected_tables,
            selected_tables=selected_tables,
            selected_columns=selected_columns,
            relationships=relationships,
        )

    def _expand_terms(self, terms: list[str]) -> list[str]:
        expanded = set(terms)
        for term in terms:
            for k, vals in SYNONYMS.items():
                if term == k or term in vals:
                    expanded.add(k)
                    expanded.update(vals)
        return list(expanded)

    def _rank_columns(self, columns: list[str], question: str, intent: Intent) -> list[str]:
        essential = ["name", "posting_date", "transaction_date", "supplier", "customer", "grand_total", "outstanding_amount", "status", "docstatus", "due_date"]
        scored = []
        q = question.lower()
        for c in columns:
            cl = c.lower()
            score = fuzz.partial_ratio(cl, q)
            if c in essential or cl in essential:
                score += 40
            if any(m.lower() in cl for m in intent.metrics):
                score += 35
            scored.append((score, c))
        return [c for _, c in sorted(scored, reverse=True)]
