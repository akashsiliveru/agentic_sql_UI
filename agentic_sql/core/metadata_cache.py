from agentic_sql.db.schema_loader import SchemaLoader
from agentic_sql.models.schemas import TableMeta, ColumnMeta, Relationship
from agentic_sql.utils.logging_utils import get_logger

logger = get_logger(__name__)


class MetadataCache:
    def __init__(self):
        self.tables: list[TableMeta] = []
        self.columns: list[ColumnMeta] = []
        self.relationships: list[Relationship] = []
        self.loaded = False
        self.load_error: str | None = None

    def load(self, force: bool = False):
        if self.loaded and not force:
            logger.debug("Metadata cache already loaded; skipping refresh")
            return
        logger.info("Loading metadata cache (force=%s)", force)
        try:
            loader = SchemaLoader()
            self.tables = loader.load_tables()
            self.columns = loader.load_columns()
            self.relationships = loader.load_relationships()
            self.load_error = None
            logger.info("Metadata cache loaded from DB: tables=%s columns=%s relationships=%s", len(self.tables), len(self.columns), len(self.relationships))
        except Exception as exc:
            self.load_error = str(exc)
            logger.exception("Failed to load schema metadata from DB; falling back to demo schema")
            self._load_demo_erpx_schema()
        self.loaded = True

    def table_names(self) -> list[str]:
        return [t.table_name for t in self.tables]

    def columns_for(self, table: str) -> list[str]:
        for t in self.tables:
            if t.table_name == table:
                return t.columns
        return []

    def _load_demo_erpx_schema(self):
        demo = {
            "tabPurchase Invoice": ["name", "supplier", "posting_date", "due_date", "grand_total", "outstanding_amount", "status", "docstatus"],
            "tabSupplier": ["name", "supplier_name", "supplier_group", "disabled"],
            "tabSales Invoice": ["name", "customer", "posting_date", "due_date", "grand_total", "outstanding_amount", "status", "docstatus"],
            "tabCustomer": ["name", "customer_name", "customer_group", "disabled"],
            "tabPayment Entry": ["name", "posting_date", "party_type", "party", "paid_amount", "received_amount", "docstatus"],
            "tabPayment Entry Reference": ["name", "parent", "reference_doctype", "reference_name", "allocated_amount"],
            "tabGL Entry": ["name", "posting_date", "account", "party_type", "party", "voucher_type", "voucher_no", "debit", "credit", "company"],
        }
        self.tables = [TableMeta(table_name=t, columns=cols, primary_keys=["name"]) for t, cols in demo.items()]
        self.columns = [ColumnMeta(table_name=t, column_name=c, data_type="varchar") for t, cols in demo.items() for c in cols]
        self.relationships = [
            Relationship(left_table="tabPurchase Invoice", left_column="supplier", right_table="tabSupplier", right_column="name", confidence=0.95, source="demo"),
            Relationship(left_table="tabSales Invoice", left_column="customer", right_table="tabCustomer", right_column="name", confidence=0.95, source="demo"),
            Relationship(left_table="tabPayment Entry Reference", left_column="reference_name", right_table="tabPurchase Invoice", right_column="name", confidence=0.80, source="demo"),
            Relationship(left_table="tabPayment Entry Reference", left_column="reference_name", right_table="tabSales Invoice", right_column="name", confidence=0.80, source="demo"),
            Relationship(left_table="tabPayment Entry Reference", left_column="parent", right_table="tabPayment Entry", right_column="name", confidence=0.80, source="demo"),
        ]
        logger.info("Demo metadata schema loaded: tables=%s", len(self.tables))


metadata_cache = MetadataCache()
