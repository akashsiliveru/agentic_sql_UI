from agentic_sql.models.schemas import QueryPlan
from agentic_sql.utils.logging_utils import get_logger

logger = get_logger(__name__)

class ResultValidator:
    def validate(self, rows: list[dict], plan: QueryPlan) -> tuple[bool, str | None]:
        logger.info("Validating result rows: row_count=%s grain=%s", 0 if rows is None else len(rows), plan.grain)
        if rows is None:
            return False, "No result returned"
        if len(rows) == 0:
            return True, "No matching records found"
        first = rows[0]
        if plan.grain == "supplier" and "supplier" not in first:
            logger.warning("Supplier grain expected but supplier column missing")
            return False, "Expected supplier-level result but supplier column missing"
        if plan.grain == "customer" and "customer" not in first:
            logger.warning("Customer grain expected but customer column missing")
            return False, "Expected customer-level result but customer column missing"
        logger.info("Result validation passed")
        return True, None
