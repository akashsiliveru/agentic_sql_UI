from contextlib import contextmanager
import pymysql
from agentic_sql.config import settings
from agentic_sql.utils.logging_utils import get_logger

logger = get_logger(__name__)


@contextmanager
def get_connection():
    logger.debug("Opening DB connection to host=%s port=%s db=%s", settings.db_host, settings.db_port, settings.db_name)
    conn = pymysql.connect(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_password,
        database=settings.db_name,
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
        connect_timeout=10,
        read_timeout=settings.sql_timeout_seconds,
        write_timeout=settings.sql_timeout_seconds,
    )
    try:
        yield conn
    finally:
        conn.close()
        logger.debug("DB connection closed")
