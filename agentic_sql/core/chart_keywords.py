"""
Semantic keyword groups used by the UI Planner
to determine the most appropriate visualization.

These keywords are completely business-domain independent.
"""

CHART_KEYWORD_GROUPS = {

    # ==========================================================
    # Distribution / Composition
    # ==========================================================
    "distribution": [
        "distribution",
        "distributed",
        "distribute",
        "share",
        "shares",
        "percentage",
        "percent",
        "contribution",
        "contributions",
        "composition",
        "breakdown",
        "split",
        "ratio",
        "proportion",
        "allocation",
        "mix",
        "portion",
        "part",
        "segment",
        "segmentation",
        "market share",
        "relative share",
        "pie",
        "divide",
        "fraction",
    ],

    # ==========================================================
    # Trend
    # ==========================================================
    "trend": [
        "trend",
        "trends",
        "timeline",
        "history",
        "historical",
        "growth",
        "growth rate",
        "progress",
        "movement",
        "pattern",
        "patterns",
        "over time",
        "time series",
        "progression",
        "evolution",
        "forecast",
        "projection",
        "change",
        "changed",
        "changing",
    ],

    # ==========================================================
    # Time
    # ==========================================================
    "day": [
        "day",
        "days",
        "daily",
        "per day",
        "each day",
        "day wise",
        "day-wise",
        "date wise",
        "date-wise",
        "today",
        "yesterday",
    ],

    "week": [
        "week",
        "weeks",
        "weekly",
        "per week",
        "week wise",
        "week-wise",
        "this week",
        "last week",
        "previous week",
    ],

    "month": [
        "month",
        "months",
        "monthly",
        "per month",
        "month wise",
        "month-wise",
        "this month",
        "last month",
        "previous month",
        "last 30 days",
        "last 60 days",
        "last 90 days",
    ],

    "quarter": [
        "quarter",
        "quarters",
        "quarterly",
        "per quarter",
        "quarter wise",
        "quarter-wise",
        "q1",
        "q2",
        "q3",
        "q4",
    ],

    "year": [
        "year",
        "years",
        "yearly",
        "annual",
        "annually",
        "per year",
        "year wise",
        "year-wise",
        "financial year",
        "fiscal year",
        "fy",
        "this year",
        "last year",
        "previous year",
        "last 12 months",
    ],

    # ==========================================================
    # Ranking
    # ==========================================================
    "ranking": [
        "top",
        "bottom",
        "highest",
        "lowest",
        "largest",
        "smallest",
        "rank",
        "ranking",
        "leaderboard",
        "leading",
        "best",
        "worst",
        "most",
        "least",
        "maximum",
        "minimum",
        "max",
        "min",
        "top 5",
        "top 10",
        "top 20",
        "bottom 5",
        "bottom 10",
        "highest value",
        "highest revenue",
        "highest sales",
        "highest amount",
        "highest outstanding",
        "lowest revenue",
        "lowest sales",
        "largest customer",
        "largest supplier",
        "largest invoice",
        "best customer",
        "best supplier",
    ],

    # ==========================================================
    # Comparison
    # ==========================================================
    "comparison": [
        "compare",
        "comparison",
        "compared",
        "versus",
        "vs",
        "against",
        "across",
        "between",
        "group by",
        "grouped by",
        "by",
        "category",
        "categories",
        "classification",
        "classify",
        "compare across",
        "compare between",
        "side by side",
    ],

    # ==========================================================
    # Correlation
    # ==========================================================
    "correlation": [
        "correlation",
        "relationship",
        "relation",
        "association",
        "dependency",
        "impact",
        "effect",
        "influence",
        "related",
    ],

    # ==========================================================
    # Summary
    # ==========================================================
    "summary": [
        "summary",
        "overview",
        "overall",
        "aggregate",
        "aggregated",
        "total",
        "count",
        "sum",
        "average",
        "avg",
        "minimum",
        "maximum",
        "median",
        "mean",
        "statistics",
        "stats",
        
    ],
}


CHART_RULES = {
    "pie_chart": ["distribution",],
    "line_chart": ["trend","day","week","month","quarter","year",],
    "horizontal_bar_chart": ["ranking",],
    "bar_chart": ["comparison",],
    }

# ==========================================================
# Column Semantics
#
# Used by _describe_columns() to infer the business meaning
# of a column from its name.
# ==========================================================

COLUMN_SEMANTICS = {

    # ------------------------------------------------------
    # Time / Date Columns
    # ------------------------------------------------------
    "time": [
        "date",
        "datetime",
        "timestamp",
        "time",
        "day",
        "days",
        "daily",
        "week",
        "weeks",
        "weekly",
        "month",
        "months",
        "monthly",
        "quarter",
        "quarters",
        "quarterly",
        "year",
        "years",
        "yearly",
        "annual",
        "annually",
        "fy",
        "financial year",
        "fiscal year",
        "posting_date",
        "posting date",
        "invoice_date",
        "invoice date",
        "due_date",
        "due date",
        "created_at",
        "updated_at",
        "creation",
        "modified",
    ],

    # ------------------------------------------------------
    # Currency / Financial Measures
    # ------------------------------------------------------
    "currency": [
        "amount",
        "value",
        "total",
        "grand_total",
        "grand total",
        "subtotal",
        "sub total",
        "net_total",
        "net total",
        "price",
        "cost",
        "sales",
        "sale",
        "revenue",
        "income",
        "expense",
        "profit",
        "loss",
        "margin",
        "balance",
        "payment",
        "paid",
        "payable",
        "receivable",
        "invoice",
        "billing",
        "outstanding",
        "overdue",
        "tax",
        "gst",
        "vat",
        "discount",
        "credit",
        "debit",
        "fee",
        "charges",
        "charge",
        "earning",
        "earnings",
        "salary",
        "wage",
        "bonus",
    ],

    # ------------------------------------------------------
    # Count / Volume
    # ------------------------------------------------------
    "count": [
        "count",
        "counts",
        "quantity",
        "qty",
        "number",
        "no",
        "total_count",
        "invoice_count",
        "customer_count",
        "supplier_count",
        "items",
        "item",
        "orders",
        "order_count",
        "frequency",
        "volume",
    ],

    # ------------------------------------------------------
    # Percentage
    # ------------------------------------------------------
    "percentage": [
        "percent",
        "percentage",
        "%",
        "ratio",
        "share",
        "contribution",
        "composition",
        "fraction",
        "proportion",
        "allocation",
        "mix",
        "rate",
        "growth_rate",
        "success_rate",
    ],

    # ------------------------------------------------------
    # Status
    # ------------------------------------------------------
    "status": [
        "status",
        "state",
        "stage",
        "workflow",
        "approval",
        "approved",
        "pending",
        "cancelled",
        "completed",
        "draft",
        "submitted",
        "closed",
        "open",
    ],

    # ------------------------------------------------------
    # Business Entities
    # ------------------------------------------------------
    "entity": [
        "customer",
        "customer_name",
        "supplier",
        "supplier_name",
        "vendor",
        "employee",
        "company",
        "organization",
        "organisation",
        "department",
        "team",
        "manager",
        "product",
        "product_name",
        "item",
        "item_name",
        "brand",
        "category",
        "subcategory",
        "segment",
        "group",
        "division",
        "business_unit",
        "warehouse",
    ],

    # ------------------------------------------------------
    # Geography
    # ------------------------------------------------------
    "location": [
        "country",
        "state",
        "city",
        "district",
        "region",
        "territory",
        "zone",
        "location",
        "branch",
        "office",
        "plant",
        "site",
        "warehouse_location",
    ],

    # ------------------------------------------------------
    # Identifier Columns
    # ------------------------------------------------------
    "identifier": [
        "id",
        "uuid",
        "guid",
        "code",
        "number",
        "reference",
        "ref",
        "document",
        "document_no",
        "invoice_no",
        "invoice_number",
        "order_no",
        "order_number",
        "serial",
        "serial_no",
        "name",
    ],

}

# ==========================================================
# Measure Keywords
#
# Used to identify which numeric column best matches
# the user's intent.
# ==========================================================

MEASURE_KEYWORDS = {

    # ------------------------------------------------------
    # Revenue / Sales
    # ------------------------------------------------------
    "revenue": [
        "revenue",
        "sales",
        "sale",
        "selling",
        "turnover",
        "income",
        "earning",
        "earnings",
        "gross sales",
        "net sales",
        "business",
    ],

    # ------------------------------------------------------
    # Invoice Value
    # ------------------------------------------------------
    "invoice": [
        "invoice",
        "billing",
        "bill",
        "invoice value",
        "invoice amount",
        "grand total",
        "net total",
        "total invoice",
    ],

    # ------------------------------------------------------
    # Outstanding
    # ------------------------------------------------------
    "outstanding": [
        "outstanding",
        "pending",
        "pending amount",
        "balance",
        "remaining",
        "receivable",
        "open amount",
        "unpaid",
    ],

    # ------------------------------------------------------
    # Overdue
    # ------------------------------------------------------
    "overdue": [
        "overdue",
        "late",
        "delayed",
        "expired",
        "past due",
        "due amount",
        "days overdue",
        "aging",
    ],

    # ------------------------------------------------------
    # Payments
    # ------------------------------------------------------
    "payment": [
        "payment",
        "payments",
        "paid",
        "received",
        "receipt",
        "collection",
        "collections",
        "cash received",
        "cash paid",
    ],

    # ------------------------------------------------------
    # Purchase
    # ------------------------------------------------------
    "purchase": [
        "purchase",
        "purchases",
        "buy",
        "buying",
        "procurement",
        "vendor purchase",
    ],

    # ------------------------------------------------------
    # Expense
    # ------------------------------------------------------
    "expense": [
        "expense",
        "expenses",
        "cost",
        "costs",
        "spending",
        "expenditure",
    ],

    # ------------------------------------------------------
    # Profit
    # ------------------------------------------------------
    "profit": [
        "profit",
        "profits",
        "margin",
        "gross profit",
        "net profit",
        "gain",
    ],

    # ------------------------------------------------------
    # Loss
    # ------------------------------------------------------
    "loss": [
        "loss",
        "losses",
        "deficit",
    ],

    # ------------------------------------------------------
    # Tax
    # ------------------------------------------------------
    "tax": [
        "tax",
        "gst",
        "vat",
        "cgst",
        "sgst",
        "igst",
        "tds",
        "withholding",
    ],

    # ------------------------------------------------------
    # Discount
    # ------------------------------------------------------
    "discount": [
        "discount",
        "rebate",
        "offer",
        "markdown",
    ],

    # ------------------------------------------------------
    # Quantity
    # ------------------------------------------------------
    "quantity": [
        "quantity",
        "qty",
        "units",
        "volume",
        "stock",
        "inventory",
        "items",
    ],

    # ------------------------------------------------------
    # Count
    # ------------------------------------------------------
    "count": [
        "count",
        "counts",
        "number",
        "how many",
        "total number",
        "invoice count",
        "customer count",
        "supplier count",
        "record count",
        "frequency",
    ],

    # ------------------------------------------------------
    # Average
    # ------------------------------------------------------
    "average": [
        "average",
        "avg",
        "mean",
        "average value",
        "average amount",
        "average days",
    ],

    # ------------------------------------------------------
    # Minimum
    # ------------------------------------------------------
    "minimum": [
        "minimum",
        "min",
        "lowest",
        "smallest",
        "least",
    ],

    # ------------------------------------------------------
    # Maximum
    # ------------------------------------------------------
    "maximum": [
        "maximum",
        "max",
        "highest",
        "largest",
        "greatest",
        "most",
    ],

    # ------------------------------------------------------
    # Percentage
    # ------------------------------------------------------
    "percentage": [
        "percentage",
        "percent",
        "ratio",
        "share",
        "contribution",
        "composition",
        "allocation",
        "fraction",
    ],

    # ------------------------------------------------------
    # Time / Duration
    # ------------------------------------------------------
    "duration": [
        "days",
        "day",
        "duration",
        "time",
        "hours",
        "weeks",
        "months",
        "years",
        "age",
        "aging",
    ],

}


#------------------------------------------------------------------------------------------------------------------

BUSINESS_SYNONYMS = {
    "customer": [
        "customer", "customers", "client", "clients", "buyer", "buyers",
        "consumer", "consumers", "account", "accounts"
    ],

    "supplier": [
        "supplier", "suppliers", "vendor", "vendors",
        "seller", "sellers", "provider", "providers"
    ],

    "branch": [
        "branch", "branches", "office", "offices",
        "location", "locations", "unit", "units"
    ],

    "warehouse": [
        "warehouse", "warehouses", "store", "stores",
        "storage", "depot", "inventory location"
    ],

    "territory": [
        "territory", "territories", "region", "regions",
        "zone", "zones", "area", "areas"
    ],

    "sales_person": [
        "salesperson", "salespersons",
        "sales person", "sales rep",
        "sales representative", "representative",
        "executive", "sales executive"
    ],

    "item_group": [
        "item group", "item groups",
        "product category", "product categories",
        "category", "categories",
        "product group", "segment", "segments"
    ],

    "company": [
        "company", "companies",
        "organization", "organizations",
        "business", "enterprise"
    ],

    "status": [
        "status", "state",
        "condition", "stage"
    ],

    "payment_method": [
        "payment method",
        "payment mode",
        "mode of payment",
        "payment type"
    ],

    "cost_center": [
        "cost center",
        "cost centre",
        "department",
        "division"
    ],

    "posting_month": [
        "month",
        "monthly",
        "calendar month"
    ],

    "posting_year": [
        "year",
        "yearly",
        "annual",
        "calendar year"
    ]
}


TIME_KEYWORDS = {
    "today",
    "yesterday",
    "tomorrow",

    "date",
    "time",

    "day",
    "daily",

    "week",
    "weekly",

    "month",
    "monthly",

    "quarter",
    "quarterly",

    "year",
    "yearly",
    "annual",

    "trend",
    "growth",
    "history",
    "timeline",

    "over time",
    "month over month",
    "quarter over quarter",
    "year over year",

    "mom",
    "qoq",
    "yoy",

    "current",
    "previous",
    "last",
    "this month",
    "this year"
}


INTENT_KEYWORDS = {

    "comparison": {
        "compare",
        "comparison",
        "versus",
        "vs",
        "against",
        "across",
        "by"
    },

    "ranking": {
        "top",
        "bottom",
        "highest",
        "lowest",
        "best",
        "worst",
        "rank",
        "ranking",
        "leading",
        "largest",
        "smallest"
    },

    "trend": {
        "trend",
        "growth",
        "history",
        "timeline",
        "over time",
        "progress",
        "movement",
        "monthly",
        "quarterly",
        "yearly"
    },

    "composition": {
        "composition",
        "share",
        "contribution",
        "percentage",
        "percent",
        "portion",
        "split",
        "breakdown",
        "distribution of"
    },

    "distribution": {
        "distribution",
        "spread",
        "frequency",
        "histogram",
        "occurrence",
        "range"
    },

    "correlation": {
        "correlation",
        "relationship",
        "impact",
        "association",
        "dependency"
    },

    "kpi": {
        "kpi",
        "summary",
        "overall",
        "total",
        "count",
        "average",
        "sum",
        "minimum",
        "maximum",
        "mean",
        "median"
    },

    "table": {
        "table",
        "list",
        "show",
        "display",
        "view",
        "details",
        "records",
        "rows",
        "entries"
    }
}