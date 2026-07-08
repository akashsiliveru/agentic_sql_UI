from agentic_sql.models.schemas import QueryPlan
from agentic_sql.utils.logging_utils import get_logger

logger = get_logger(__name__)

class SQLGenerator:
    def generate(self, plan: QueryPlan) -> str:
        logger.info("Generating SQL for base_table=%s grain=%s", plan.base_table, plan.grain)
        if plan.base_table == "tabPurchase Invoice":
            return self._purchase_invoice_sql(plan)
        if plan.base_table == "tabSales Invoice":
            return self._sales_invoice_sql(plan)
        logger.warning("Using fallback SQL generation for base_table=%s", plan.base_table)
        return f"SELECT * FROM `{plan.base_table}` LIMIT {plan.limit}"

    def _purchase_invoice_sql(self, plan: QueryPlan) -> str:
        where = " AND\n    ".join(plan.filters) if plan.filters else "1=1"
        if plan.grain == "supplier":
            return f"""
SELECT
    pi.supplier,
    COALESCE(s.supplier_name, pi.supplier) AS supplier_name,
    COUNT(pi.name) AS invoice_count,
    SUM(pi.grand_total) AS total_invoice_value,
    SUM(pi.outstanding_amount) AS total_outstanding,
    SUM(CASE WHEN COALESCE(pi.due_date, pi.posting_date) < CURRENT_DATE THEN pi.outstanding_amount ELSE 0 END) AS overdue_amount,
    AVG(CASE WHEN COALESCE(pi.due_date, pi.posting_date) < CURRENT_DATE THEN DATEDIFF(CURRENT_DATE, COALESCE(pi.due_date, pi.posting_date)) ELSE 0 END) AS avg_days_overdue
FROM `tabPurchase Invoice` pi
LEFT JOIN `tabSupplier` s ON s.name = pi.supplier
WHERE
    {where}
GROUP BY pi.supplier, COALESCE(s.supplier_name, pi.supplier)
ORDER BY {plan.order_by or 'total_outstanding DESC'}
LIMIT {plan.limit};
""".strip()
        return f"""
SELECT
    pi.name AS invoice_no,
    pi.supplier,
    pi.posting_date,
    COALESCE(pi.due_date, pi.posting_date) AS due_date,
    pi.grand_total,
    pi.outstanding_amount,
    pi.status
FROM `tabPurchase Invoice` pi
WHERE
    {where}
ORDER BY pi.outstanding_amount DESC
LIMIT {plan.limit};
""".strip()

    def _sales_invoice_sql(self, plan: QueryPlan) -> str:
        where = " AND\n    ".join(plan.filters) if plan.filters else "1=1"
        if plan.grain == "customer":
            return f"""
SELECT
    si.customer,
    COALESCE(c.customer_name, si.customer) AS customer_name,
    COUNT(si.name) AS invoice_count,
    SUM(si.grand_total) AS total_invoice_value,
    SUM(si.outstanding_amount) AS total_outstanding,
    SUM(CASE WHEN COALESCE(si.due_date, si.posting_date) < CURRENT_DATE THEN si.outstanding_amount ELSE 0 END) AS overdue_amount,
    AVG(CASE WHEN COALESCE(si.due_date, si.posting_date) < CURRENT_DATE THEN DATEDIFF(CURRENT_DATE, COALESCE(si.due_date, si.posting_date)) ELSE 0 END) AS avg_days_overdue
FROM `tabSales Invoice` si
LEFT JOIN `tabCustomer` c ON c.name = si.customer
WHERE
    {where}
GROUP BY si.customer, COALESCE(c.customer_name, si.customer)
ORDER BY {plan.order_by or 'total_outstanding DESC'}
LIMIT {plan.limit};
""".strip()
        return f"""
SELECT
    si.name AS invoice_no,
    si.customer,
    si.posting_date,
    COALESCE(si.due_date, si.posting_date) AS due_date,
    si.grand_total,
    si.outstanding_amount,
    si.status
FROM `tabSales Invoice` si
WHERE
    {where}
ORDER BY si.outstanding_amount DESC
LIMIT {plan.limit};
""".strip()
