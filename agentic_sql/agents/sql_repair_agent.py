import re
from agentic_sql.core.metadata_cache import metadata_cache
from agentic_sql.utils.logging_utils import get_logger

logger = get_logger(__name__)

class SQLRepairAgent:
    def repair(self, sql: str, error: str | None) -> str:
        if not error:
            logger.info("Repair skipped: no validation error")
            return sql
        repaired = sql
        logger.info("Repairing SQL for error: %s", error)
        if "limit is required" in error.lower():
            repaired = repaired.rstrip(";") + "\nLIMIT 100;"
        # Repair common ERP due date drift.
        if "unknown column" in error.lower() or "due_date" in error.lower():
            # Keep COALESCE, but if both are missing actual DB dry run will surface it.
            repaired = re.sub(r"\bpi\.payment_due_date\b", "pi.due_date", repaired)
            repaired = re.sub(r"\bsi\.payment_due_date\b", "si.due_date", repaired)
            repaired = re.sub(r"COALESCE\((pi|si)\.due_date,\s*\1\.due_date,\s*\1\.posting_date\)", r"COALESCE(\1.due_date, \1.posting_date)", repaired)
        if repaired == sql:
            logger.info("Repair produced no SQL changes")
        else:
            logger.info("Repair produced updated SQL")
        return repaired
