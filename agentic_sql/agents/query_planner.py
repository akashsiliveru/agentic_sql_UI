from agentic_sql.models.schemas import Intent, QueryPlan, SchemaContext
from agentic_sql.agents.graph_resolver import GraphResolver
from agentic_sql.utils.logging_utils import get_logger

logger = get_logger(__name__)

class QueryPlanner:
    def create_plan(self, question: str, intent: Intent, schema: SchemaContext) -> QueryPlan:
        logger.info("Creating query plan: domain=%s selected_tables=%s", intent.domain, len(schema.selected_tables))
        q = question.lower()
        if intent.domain == "accounts_payable":
            base = "tabPurchase Invoice" if "tabPurchase Invoice" in schema.selected_tables else schema.selected_tables[0]
            required = [base]
            if "supplier" in q or "vendor" in q or intent.business_object == "supplier":
                required.append("tabSupplier")
            joins = GraphResolver().resolve_join_path(schema, required)
            logger.info("Payable plan joins resolved: %s", len(joins))
            return self._payable_plan(question, intent, base, joins)

        if intent.domain in ["accounts_receivable", "sales"]:
            base = "tabSales Invoice" if "tabSales Invoice" in schema.selected_tables else schema.selected_tables[0]
            required = [base]
            if "customer" in q or "client" in q or intent.business_object == "customer":
                required.append("tabCustomer")
            joins = GraphResolver().resolve_join_path(schema, required)
            logger.info("Receivable plan joins resolved: %s", len(joins))
            return self._receivable_plan(question, intent, base, joins)

        base = schema.selected_tables[0] if schema.selected_tables else "unknown_table"
        logger.warning("Falling back to generic query plan: base_table=%s", base)
        return QueryPlan(goal=question, base_table=base, metrics=intent.metrics, limit=100)

    def _payable_plan(self, question: str, intent: Intent, base: str, joins) -> QueryPlan:
        filters = ["pi.docstatus = 1"]
        group_by = []
        order_by = None
        grain = "invoice"

        if intent.filters.get("outstanding_amount") or "unpaid" in question.lower() or "outstanding" in question.lower():
            filters.append("pi.outstanding_amount > 0")
        if amount := intent.filters.get("amount_gt"):
            filters.append(f"pi.outstanding_amount > {amount}")
        period = intent.filters.get("period")
        if period == "current_month":
            filters.append("pi.posting_date >= DATE_FORMAT(CURRENT_DATE, '%Y-%m-01')")
            filters.append("pi.posting_date <= CURRENT_DATE")
        elif period == "last_month":
            filters.append("pi.posting_date >= DATE_FORMAT(DATE_SUB(CURRENT_DATE, INTERVAL 1 MONTH), '%Y-%m-01')")
            filters.append("pi.posting_date < DATE_FORMAT(CURRENT_DATE, '%Y-%m-01')")
        elif period == "last_6_months" or intent.query_depth in ["diagnostic", "trend"]:
            filters.append("pi.posting_date >= DATE_SUB(CURRENT_DATE, INTERVAL 6 MONTH)")

        if any(w in question.lower() for w in ["supplier", "vendor", "by supplier", "pressure", "risk"]):
            grain = "supplier"
            group_by = ["pi.supplier"]
            order_by = "total_outstanding DESC"

        plan = QueryPlan(
            goal=question,
            grain=grain,
            base_table=base,
            joins=joins,
            metrics=intent.metrics,
            filters=filters,
            group_by=group_by,
            order_by=order_by,
            limit=100,
        )
        logger.info("Built payable plan: grain=%s filters=%s", plan.grain, len(plan.filters))
        return plan

    def _receivable_plan(self, question: str, intent: Intent, base: str, joins) -> QueryPlan:
        filters = ["si.docstatus = 1"]
        group_by = []
        order_by = None
        grain = "invoice"
        if intent.filters.get("outstanding_amount") or "unpaid" in question.lower() or "outstanding" in question.lower():
            filters.append("si.outstanding_amount > 0")
        if amount := intent.filters.get("amount_gt"):
            filters.append(f"si.outstanding_amount > {amount}")
        if intent.filters.get("period") == "current_month":
            filters.append("si.posting_date >= DATE_FORMAT(CURRENT_DATE, '%Y-%m-01')")
            filters.append("si.posting_date <= CURRENT_DATE")
        if any(w in question.lower() for w in ["customer", "client", "by customer", "risk"]):
            grain = "customer"
            group_by = ["si.customer"]
            order_by = "total_outstanding DESC"
        plan = QueryPlan(goal=question, grain=grain, base_table=base, joins=joins, metrics=intent.metrics, filters=filters, group_by=group_by, order_by=order_by, limit=100)
        logger.info("Built receivable plan: grain=%s filters=%s", plan.grain, len(plan.filters))
        return plan
