import argparse
import json
from agentic_sql.models.schemas import QueryRequest
from agentic_sql.core.orchestrator import AgenticSQLOrchestrator
from agentic_sql.utils.logging_utils import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)

parser = argparse.ArgumentParser(description="Agentic ERPx NL-to-SQL CLI")
parser.add_argument("question", help="Natural language business question")
parser.add_argument("--execute", action="store_true", help="Execute SQL against MariaDB")
parser.add_argument("--no-execute", action="store_true", help="Only generate SQL")
parser.add_argument("--max-rows", type=int, default=100)
args = parser.parse_args()

execute = args.execute and not args.no_execute
logger.info("CLI question received: execute=%s max_rows=%s", execute, args.max_rows)
request = QueryRequest(question=args.question, execute=execute, max_rows=args.max_rows)
response = AgenticSQLOrchestrator().run(request)
logger.info("CLI run completed: executed=%s attempts=%s warnings=%s", response.executed, len(response.attempts), len(response.warnings))
print(json.dumps(response.model_dump(), indent=2, default=str))
