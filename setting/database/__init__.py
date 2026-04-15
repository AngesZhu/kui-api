"""数据库模块初始化

提供 MySQL 和 PostgreSQL 数据库连接管理，支持事务和嵌套事务（保存点）
"""
__version__ = "3.0.0"

from setting.database.mysql_database import (
    db_client,
    init_db,
    DatabaseModel,
    SessionLocal,
    DatabaseClient,
)
from setting.database.db_session import get_db
from setting.database.middlewares import (
    db_affair_alone,
    db_affair_multiple,
    transaction_middleware,
    TransactionContext,
)
from setting.database.redis_utils import redis_client

__all__ = [
    # MySQL/PostgreSQL
    "db_client",
    "init_db",
    "DatabaseModel",
    "SessionLocal",
    "get_db",
    "DatabaseClient",
    # Middlewares
    "db_affair_alone",
    "db_affair_multiple",
    "transaction_middleware",
    "TransactionContext",
    # Redis
    "redis_client",
]
