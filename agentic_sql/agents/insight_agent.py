from agentic_sql.models.schemas import Intent, QueryPlan
from agentic_sql.utils.logging_utils import get_logger

logger = get_logger(__name__)

class InsightAgent:
    def generate(self, rows: list[dict], intent: Intent, plan: QueryPlan) -> str:
        logger.info("Generating insight: row_count=%s grain=%s", len(rows), plan.grain)
        if not rows:
            return "No matching data was found for the requested conditions."
        if plan.grain in ["supplier", "customer"]:
            entity = plan.grain
            top = rows[0]
            name = top.get(f"{entity}_name") or top.get(entity)
            outstanding = top.get("total_outstanding")
            overdue = top.get("overdue_amount")
            count = top.get("invoice_count")
            return (
                f"Found {len(rows)} {entity}-level records. The highest exposure is {name} "
                f"with outstanding amount {outstanding}, overdue amount {overdue}, across {count} invoices."
            )
        return f"Found {len(rows)} matching records. The result is ordered by the most relevant amount or date based on the query plan."
