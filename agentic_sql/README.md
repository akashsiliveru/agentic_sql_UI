# Agentic NL-to-SQL Application for ERPx / MariaDB

This is a Python-based, schema-aware, self-correcting Natural Language to SQL application.

It implements the discussed approach:

```text
Natural Language Ask
  -> Intent Resolver
  -> Metric Resolver
  -> Schema Retriever
  -> Schema Graph Resolver
  -> Query Planner
  -> SQL Generator
  -> SQL Validator
  -> SQL Repair Loop
  -> Safe SQL Gateway
  -> Result Validator
  -> Insight Generator
```

The application is designed for ERP-scale databases where there may be hundreds of tables and hundreds of columns per table.

## Setup

```bash
cd agentic_sql_app
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
```

Update `.env` with your MariaDB read-only/reporting database credentials.

## Run API

```bash
uvicorn main:app --reload --port 8000
```

Test:

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question":"Show unpaid vendor invoices above 10000 this month", "execute": false}'
```

## Run CLI

```bash
python cli.py "Show unpaid vendor invoices above 10000 this month" --no-execute
```

## Safety

The SQL gateway only allows read-only `SELECT` / `WITH` queries. It blocks destructive statements such as DELETE, UPDATE, INSERT, DROP, ALTER, TRUNCATE, GRANT, and REVOKE.

Recommended production setup:

```text
ERPx Production DB -> Read Replica / Reporting DB -> Secure SQL Gateway -> Agentic SQL Engine
```

## Notes

- This project includes deterministic template/rule-based SQL generation for common ERP/accounting questions.
- You can plug in an LLM later inside `agentic_sql/agents/sql_generator.py`.
- Schema metadata is introspected from MariaDB `information_schema`.
- Join paths are resolved using foreign-key metadata when available, and can be extended with manual relationship mappings.
