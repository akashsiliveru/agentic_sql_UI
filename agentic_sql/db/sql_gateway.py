from agentic_sql.config import settings
from agentic_sql.db.connection import get_connection
from agentic_sql.agents.sql_validator import SQLValidator, ValidationResult
from agentic_sql.utils.logging_utils import get_logger

logger = get_logger(__name__)


class SQLGateway:
    def __init__(self):
        self.validator = SQLValidator()

    def validate(self, sql: str) -> ValidationResult:
        return self.validator.validate(sql)

    def explain(self, sql: str) -> tuple[bool, str | None]:
        logger.info("Running EXPLAIN for SQL")
        validation = self.validate(sql)
        if not validation.passed:
            logger.warning("EXPLAIN blocked due to validation error: %s", validation.error)
            return False, validation.error
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("EXPLAIN " + sql.rstrip(";"))
                    cur.fetchall()
            logger.info("EXPLAIN completed successfully")
            return True, None
        except Exception as exc:
            logger.exception("EXPLAIN execution failed")
            return False, str(exc)

    def execute(self, sql: str, max_rows: int | None = None) -> list[dict]:
        logger.info("Executing SQL with max_rows=%s", max_rows)
        validation = self.validate(sql)
        if not validation.passed:
            logger.warning("Execution blocked due to validation error: %s", validation.error)
            raise ValueError(validation.error)
        max_rows = max_rows or settings.sql_max_rows
        safe_sql = sql.rstrip(";")
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(safe_sql)
                rows = cur.fetchmany(max_rows)
        logger.info("SQL execution complete: fetched_rows=%s", len(rows))
        return list(rows)
