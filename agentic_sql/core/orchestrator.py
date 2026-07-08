from agentic_sql.agents.intent_agent import IntentAgent
from agentic_sql.agents.schema_retriever import SchemaRetriever
from agentic_sql.agents.query_planner import QueryPlanner
from agentic_sql.agents.sql_generator import SQLGenerator
from agentic_sql.agents.sql_repair_agent import SQLRepairAgent
from agentic_sql.agents.result_validator import ResultValidator
from agentic_sql.agents.insight_agent import InsightAgent
from agentic_sql.agents.ui_planner import UIPlanner
from agentic_sql.db.sql_gateway import SQLGateway
from agentic_sql.models.schemas import QueryRequest, QueryResponse, SQLAttempt
from agentic_sql.core.metadata_cache import metadata_cache
from agentic_sql.utils.logging_utils import get_logger
from decimal import Decimal

logger = get_logger(__name__)

class AgenticSQLOrchestrator:
    def __init__(self):
        self.intent_agent = IntentAgent()
        self.schema_retriever = SchemaRetriever()
        self.query_planner = QueryPlanner()
        self.sql_generator = SQLGenerator()
        self.sql_repair = SQLRepairAgent()
        self.gateway = SQLGateway()
        self.result_validator = ResultValidator()
        self.insight_agent = InsightAgent()
        self.ui_planner = UIPlanner()

    def run(self, request: QueryRequest) -> QueryResponse:
        logger.info("Orchestration started: execute=%s max_rows=%s", request.execute, request.max_rows)
        warnings: list[str] = []
        intent = self.intent_agent.resolve(request.question)
        logger.info("Intent resolved: domain=%s object=%s depth=%s", intent.domain, intent.business_object, intent.query_depth)
        schema_context = self.schema_retriever.retrieve(request.question, intent)
        logger.info("Schema retrieved: selected_tables=%s relationships=%s", len(schema_context.selected_tables), len(schema_context.relationships))
        if metadata_cache.load_error:
            warnings.append(f"Using demo schema because database schema load failed: {metadata_cache.load_error}")
            logger.warning("Metadata cache is using demo schema: %s", metadata_cache.load_error)

        query_plan = self.query_planner.create_plan(request.question, intent, schema_context)
        query_plan.limit = min(request.max_rows, 500)
        logger.info("Query plan created: base_table=%s grain=%s limit=%s", query_plan.base_table, query_plan.grain, query_plan.limit)

        attempts: list[SQLAttempt] = []
        sql = ""
        max_attempts = 4
        valid = False
        for attempt in range(1, max_attempts + 1):
            if attempt == 1:
                sql = self.sql_generator.generate(query_plan)
                logger.info("Generated initial SQL attempt")
            validation = self.gateway.validate(sql)
            if validation.passed:
                attempts.append(SQLAttempt(attempt=attempt, sql=sql, status="validated"))
                valid = True
                logger.info("SQL validation passed on attempt %s", attempt)
                break
            attempts.append(SQLAttempt(attempt=attempt, sql=sql, status="failed", error=validation.error))
            logger.warning("SQL validation failed on attempt %s: %s", attempt, validation.error)
            sql = self.sql_repair.repair(sql, validation.error)
            logger.info("SQL repaired for next attempt")

        rows: list[dict] = []
        executed = False
        if request.execute and valid:
            logger.info("Execution requested; running EXPLAIN and query execution")
            explain_ok, explain_error = self.gateway.explain(sql)
            if not explain_ok:
                logger.warning("EXPLAIN failed: %s", explain_error)
                repaired = self.sql_repair.repair(sql, explain_error)
                if repaired != sql:
                    sql = repaired
                    attempts.append(SQLAttempt(attempt=len(attempts)+1, sql=sql, status="repaired_after_explain", error=explain_error))
                    logger.info("SQL repaired after EXPLAIN failure")
            rows = self.gateway.execute(sql, max_rows=request.max_rows)
            rows = [self._normalize_row(row) for row in rows]
            executed = True
            logger.info("SQL execution finished: row_count=%s", len(rows))
            result_ok, result_issue = self.result_validator.validate(rows, query_plan)
            if not result_ok:
                warnings.append(result_issue or "Result validation failed")
                logger.warning("Result validation issue: %s", result_issue)
        elif not valid:
            warnings.append("Could not generate a valid safe SQL statement after repair attempts.")
            logger.error("Failed to produce a valid SQL statement after %s attempts", max_attempts)
        else:
            logger.info("Execution skipped by request")

        # --------------------------------------------------
        # Insight Generation
        # --------------------------------------------------

        if executed:
            insight = self.insight_agent.generate(
                rows,
                intent,
                query_plan,
            )
        else:
            insight = (
                "SQL generated and validated. "
                "Execution was skipped because execute=false."
            )

        # --------------------------------------------------
        # UI Planning
        # --------------------------------------------------

        if executed:
            columns = list(rows[0].keys()) if rows else []
            sample_rows = rows[:5]
        else:
            columns = []
            sample_rows = []

        ui_plan = self.ui_planner.generate(
            question=request.question,
            sql=sql,
            columns=columns,
            sample_rows=sample_rows,
            insight=insight,
        )

        logger.info(
            "UI plan generated with %s components",
            len(ui_plan.get("components", [])),
        )

        logger.info(
            "Orchestration completed: executed=%s warnings=%s",
            executed,
            len(warnings),
        )

        return QueryResponse(
            question=request.question,
            intent=intent,
            schema_context=schema_context,
            query_plan=query_plan,
            sql=sql,
            attempts=attempts,
            executed=executed,
            rows=rows,
            insight=insight,
            ui_plan=ui_plan,
            warnings=warnings,
        )
    
    def _normalize_row(self, row: dict) -> dict:
        return {
            key: self._normalize_value(value)
            for key, value in row.items()
        }


    def _normalize_value(self, value):
        if isinstance(value, Decimal):
            return float(value)

        if isinstance(value, dict):
            return {
                k: self._normalize_value(v)
                for k, v in value.items()
            }

        if isinstance(value, list):
            return [
                self._normalize_value(v)
                for v in value
            ]

        return value
