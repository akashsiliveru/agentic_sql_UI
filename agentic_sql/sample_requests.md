# Sample Requests

```bash
python cli.py "Show unpaid vendor invoices above 10000 this month" --no-execute
python cli.py "Show supplier outstanding by vendor for last 6 months" --no-execute
python cli.py "Which suppliers are creating working capital pressure" --no-execute
python cli.py "Show customer outstanding above 50000 this month" --no-execute
python cli.py "Which customers are risky due to overdue payments" --no-execute
```

API:

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question":"Which suppliers are creating working capital pressure", "execute": false, "max_rows": 50}'
```
