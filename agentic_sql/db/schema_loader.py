from agentic_sql.config import settings
from agentic_sql.db.connection import get_connection
from agentic_sql.models.schemas import TableMeta, ColumnMeta, Relationship
from agentic_sql.utils.logging_utils import get_logger

logger = get_logger(__name__)


class SchemaLoader:
    def load_tables(self) -> list[TableMeta]:
        logger.info("Loading tables from information_schema")
        sql = """
        SELECT TABLE_NAME, COALESCE(TABLE_COMMENT, '') AS TABLE_COMMENT
        FROM information_schema.TABLES
        WHERE TABLE_SCHEMA = %s
        ORDER BY TABLE_NAME
        """
        columns = self.load_columns_grouped()
        primary_keys = self.load_primary_keys_grouped()
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (settings.db_name,))
                rows = cur.fetchall()
        logger.info("Loaded table metadata rows=%s", len(rows))
        return [
            TableMeta(
                table_name=r["TABLE_NAME"],
                table_comment=r.get("TABLE_COMMENT", ""),
                columns=columns.get(r["TABLE_NAME"], []),
                primary_keys=primary_keys.get(r["TABLE_NAME"], []),
            )
            for r in rows
        ]

    def load_columns(self) -> list[ColumnMeta]:
        logger.info("Loading columns from information_schema")
        sql = """
        SELECT TABLE_NAME, COLUMN_NAME, DATA_TYPE, IS_NULLABLE, COALESCE(COLUMN_COMMENT, '') AS COLUMN_COMMENT
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = %s
        ORDER BY TABLE_NAME, ORDINAL_POSITION
        """
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (settings.db_name,))
                rows = cur.fetchall()
        logger.info("Loaded column metadata rows=%s", len(rows))
        return [
            ColumnMeta(
                table_name=r["TABLE_NAME"],
                column_name=r["COLUMN_NAME"],
                data_type=r["DATA_TYPE"],
                column_comment=r.get("COLUMN_COMMENT", ""),
                is_nullable=r["IS_NULLABLE"] == "YES",
            )
            for r in rows
        ]

    def load_columns_grouped(self) -> dict[str, list[str]]:
        grouped: dict[str, list[str]] = {}
        for col in self.load_columns():
            grouped.setdefault(col.table_name, []).append(col.column_name)
        return grouped

    def load_primary_keys_grouped(self) -> dict[str, list[str]]:
        logger.info("Loading primary keys from information_schema")
        sql = """
        SELECT TABLE_NAME, COLUMN_NAME
        FROM information_schema.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA = %s AND CONSTRAINT_NAME = 'PRIMARY'
        ORDER BY TABLE_NAME, ORDINAL_POSITION
        """
        grouped: dict[str, list[str]] = {}
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (settings.db_name,))
                rows = cur.fetchall()
                for r in rows:
                    grouped.setdefault(r["TABLE_NAME"], []).append(r["COLUMN_NAME"])
        logger.info("Loaded primary key rows=%s", len(rows))
        return grouped

    def load_relationships(self) -> list[Relationship]:
        logger.info("Loading relationships from information_schema")
        sql = """
        SELECT TABLE_NAME, COLUMN_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME
        FROM information_schema.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA = %s
          AND REFERENCED_TABLE_NAME IS NOT NULL
        """
        rels: list[Relationship] = []
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (settings.db_name,))
                rows = cur.fetchall()
        for r in rows:
            rels.append(Relationship(
                left_table=r["TABLE_NAME"],
                left_column=r["COLUMN_NAME"],
                right_table=r["REFERENCED_TABLE_NAME"],
                right_column=r["REFERENCED_COLUMN_NAME"],
                confidence=1.0,
                source="fk"
            ))
        manual = self.manual_erpx_relationships()
        rels.extend(manual)
        logger.info("Loaded relationships: fk=%s manual=%s total=%s", len(rows), len(manual), len(rels))
        return rels

    def manual_erpx_relationships(self) -> list[Relationship]:
        return [
            Relationship(left_table="tabPurchase Invoice", left_column="supplier", right_table="tabSupplier", right_column="name", confidence=0.95, source="manual"),
            Relationship(left_table="tabSales Invoice", left_column="customer", right_table="tabCustomer", right_column="name", confidence=0.95, source="manual"),
            Relationship(left_table="tabPurchase Invoice Item", left_column="parent", right_table="tabPurchase Invoice", right_column="name", confidence=0.95, source="manual"),
            Relationship(left_table="tabSales Invoice Item", left_column="parent", right_table="tabSales Invoice", right_column="name", confidence=0.95, source="manual"),
            Relationship(left_table="tabGL Entry", left_column="voucher_no", right_table="tabPurchase Invoice", right_column="name", confidence=0.80, source="manual"),
            Relationship(left_table="tabGL Entry", left_column="voucher_no", right_table="tabSales Invoice", right_column="name", confidence=0.80, source="manual"),
            Relationship(left_table="tabPayment Entry Reference", left_column="reference_name", right_table="tabPurchase Invoice", right_column="name", confidence=0.80, source="manual"),
            Relationship(left_table="tabPayment Entry Reference", left_column="reference_name", right_table="tabSales Invoice", right_column="name", confidence=0.80, source="manual"),
            Relationship(left_table="tabPayment Entry Reference", left_column="parent", right_table="tabPayment Entry", right_column="name", confidence=0.80, source="manual"),
        ]
