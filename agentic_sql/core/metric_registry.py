METRIC_REGISTRY = {
    "supplier_working_capital_pressure_score": {
        "domain": "accounts_payable",
        "description": "Ranks suppliers by payable pressure and overdue risk",
        "inputs": ["total_outstanding", "overdue_amount", "avg_days_overdue", "purchase_growth"],
        "weights": {
            "total_outstanding": 0.40,
            "overdue_amount": 0.35,
            "avg_days_overdue": 0.15,
            "purchase_growth": 0.10,
        },
        "default_time_window": "last_6_months",
        "required_tables": ["tabSupplier", "tabPurchase Invoice"],
    },
    "customer_payment_delay_risk": {
        "domain": "accounts_receivable",
        "description": "Ranks customers by delayed payment and receivable risk",
        "inputs": ["total_outstanding", "overdue_amount", "avg_days_overdue", "invoice_count"],
        "default_time_window": "last_12_months",
        "required_tables": ["tabCustomer", "tabSales Invoice"],
    },
}
