BUSINESS_GLOSSARY = {
    "unpaid invoice": {
        "domain": "accounts_payable",
        "table": "tabPurchase Invoice",
        "condition": "outstanding_amount > 0 AND docstatus = 1",
    },
    "overdue invoice": {
        "domain": "accounts_payable",
        "table": "tabPurchase Invoice",
        "condition": "due_date < CURRENT_DATE AND outstanding_amount > 0",
    },
    "vendor exposure": {
        "domain": "accounts_payable",
        "metric": "SUM(outstanding_amount)",
        "group_by": "supplier",
    },
    "supplier outstanding": {
        "domain": "accounts_payable",
        "metric": "SUM(outstanding_amount)",
        "group_by": "supplier",
    },
    "customer outstanding": {
        "domain": "accounts_receivable",
        "metric": "SUM(outstanding_amount)",
        "group_by": "customer",
    },
    "working capital pressure": {
        "domain": "accounts_payable",
        "derived_metric": ["total_outstanding", "overdue_amount", "avg_days_overdue", "purchase_growth"],
    },
    "sales trend": {
        "domain": "sales",
        "metric": "SUM(grand_total)",
        "group_by": "posting_month",
    },
}

SYNONYMS = {
    "vendor": ["supplier", "party", "payable"],
    "supplier": ["vendor", "party", "payable"],
    "customer": ["client", "buyer", "receivable"],
    "invoice": ["bill", "voucher", "document"],
    "unpaid": ["outstanding", "open", "pending"],
    "overdue": ["delayed", "late", "past due"],
    "amount": ["value", "total", "balance"],
    "purchase": ["procurement", "buying", "vendor invoice"],
    "sales": ["revenue", "customer invoice"],
}
