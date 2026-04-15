#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2021/12/29
# @Author  : AngesZhu
# @File    : database_client.py
# @Desc    : 数据库连接封装 (支持 MySQL 和 PostgreSQL)
from typing import Generator, Optional, Literal
from contextlib import contextmanager
from sqlalchemy import create_engine, Engine, text
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from sqlalchemy.pool import NullPool

from setting.config.project_config import settings
from setting.logger_config import logger


class DatabaseClient:
    """数据库客户端封装 (支持 MySQL 和 PostgreSQL)"""
    
    def __init__(self):
        self._engine: Optional[Engine] = None
        self._session_factory = None
        self._base = None
        self._db_type: Optional[Literal["mysql", "postgresql"]] = None
    
    def init_database(self, db_type: Optional[Literal["mysql", "postgresql"]] = None) -> None:
        """初始化数据库连接
        
        Args:
            db_type: 数据库类型，默认为配置中的 DEFAULT_DB_TYPE
        """
        try:
            db_type = db_type or settings.DATABASE.DEFAULT_DB_TYPE
            self._db_type = db_type
            
            logger.info(f"Initializing {db_type} database connection")
            
            if db_type == "mysql":
                mysql_config = settings.DATABASE.MYSQL
                if not mysql_config.HOST:
                    raise ValueError("MySQL configuration not provided")
                
                # 构建 MySQL 数据库 URL
                database_url = (
                    f"mysql+pymysql://{mysql_config.USERNAME}:{mysql_config.PASSWORD}"
                    f"@{mysql_config.HOST}:{mysql_config.PORT}/{mysql_config.DATABASE}"
                    f"?charset=utf8mb4"
                )
                
                # 创建引擎
                self._engine = create_engine(
                    database_url,
                    pool_pre_ping=True,
                    pool_recycle=3600,
                    pool_size=50,
                    max_overflow=100,
                    echo=False
                )
                
            elif db_type == "postgresql":
                pg_config = settings.DATABASE.POSTGRESQL
                if not pg_config.HOST:
                    raise ValueError("PostgreSQL configuration not provided")
                
                # 构建 PostgreSQL 数据库 URL
                database_url = (
                    f"postgresql+psycopg://{pg_config.USERNAME}:{pg_config.PASSWORD}"
                    f"@{pg_config.HOST}:{pg_config.PORT}/{pg_config.DATABASE}"
                )
                
                # 创建引擎
                self._engine = create_engine(
                    database_url,
                    pool_pre_ping=True,
                    pool_recycle=3600,
                    pool_size=50,
                    max_overflow=100,
                    echo=False,
                    connect_args={"options": f"-c search_path={pg_config.SCHEMA}"}
                )
            
            else:
                raise ValueError(f"Unsupported database type: {db_type}")
            
            # 创建会话工厂
            self._session_factory = sessionmaker(
                bind=self._engine, 
                autocommit=False, 
                autoflush=False,
                expire_on_commit=False
            )
            
            # 创建基类
            self._base = declarative_base()
            
            logger.info(f"{db_type.capitalize()} database connection initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize {db_type} database: {e}")
            raise
    
    @property
    def engine(self) -> Engine:
        """获取数据库引擎"""
        if self._engine is None:
            raise RuntimeError("Database not initialized. Call init_database first.")
        return self._engine
    
    @property
    def session_factory(self):
        """获取会话工厂"""
        if self._session_factory is None:
            raise RuntimeError("Database not initialized. Call init_database first.")
        return self._session_factory
    
    @property
    def base(self):
        """获取 ORM 基类"""
        if self._base is None:
            raise RuntimeError("Database not initialized. Call init_database first.")
        return self._base
    
    @property
    def db_type(self) -> str:
        """获取当前数据库类型"""
        if self._db_type is None:
            raise RuntimeError("Database not initialized. Call init_database first.")
        return self._db_type
    
    @contextmanager
    def transaction_session(self):
        """提供带事务管理的会话上下文管理器
        
        Yields:
            Session: 数据库会话对象
            
        Example:
            with db_client.transaction_session() as session:
                # 执行数据库操作
                session.add(obj)
                # 自动 commit，异常时自动 rollback
        """
        session: Session = self.session_factory()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database transaction failed: {e}")
            raise
        finally:
            session.close()
    
    @contextmanager
    def nested_transaction(self, savepoint_name: str = "nested"):
        """提供嵌套事务（保存点）支持，用于多表操作的部分回退
        
        Args:
            savepoint_name: 保存点名称
            
        Yields:
            Session: 数据库会话对象
            
        Example:
            with db_client.transaction_session() as session:
                # 外层事务
                session.add(obj1)
                
                with db_client.nested_transaction(session, "savepoint1"):
                    # 内层事务 - 如果失败只回滚到这里
                    session.add(obj2)
                    # 如果这里抛出异常，obj2 的插入会回滚，但 obj1 不受影响
        """
        session: Session = self.session_factory()
        try:
            # 开始嵌套事务（保存点）
            nested_trans = session.begin_nested()
            yield session
            nested_trans.commit()
        except Exception as e:
            # 回滚到保存点
            logger.warning(f"Rolling back to savepoint {savepoint_name}: {e}")
            raise
        finally:
            session.close()
    
    def execute_in_transaction(self, operations: list, rollback_on_error: bool = True):
        """在事务中执行多个数据库操作
        
        Args:
            operations: 操作列表，每个操作是一个 callable，接收 session 作为参数
            rollback_on_error: 错误时是否回滚所有操作
            
        Returns:
            list: 每个操作的返回值
            
        Raises:
            Exception: 如果任何操作失败且 rollback_on_error=True
        """
        results = []
        with self.transaction_session() as session:
            for i, operation in enumerate(operations):
                try:
                    result = operation(session)
                    results.append(result)
                except Exception as e:
                    if rollback_on_error:
                        logger.error(f"Operation {i} failed, rolling back all: {e}")
                        raise
                    else:
                        logger.warning(f"Operation {i} failed but continuing: {e}")
                        results.append(None)
        return results


# 全局数据库客户端实例
db_client = DatabaseClient()


def get_db_session() -> Generator[Session, None, None]:
    """获取数据库会话（依赖注入用）
    
    Yields:
        Session: 数据库会话对象
    """
    db = db_client.session_factory()
    try:
        yield db
    finally:
        db.close()


# 兼容旧代码的导出
DatabaseModel = None  # 将在初始化后设置
SessionLocal = None   # 将在初始化后设置


def init_db(db_type: Optional[Literal["mysql", "postgresql"]] = None):
    """初始化数据库模块
    
    Args:
        db_type: 数据库类型，默认为配置中的 DEFAULT_DB_TYPE
    """
    global DatabaseModel, SessionLocal
    db_client.init_database(db_type=db_type)
    DatabaseModel = db_client.base
    SessionLocal = db_client.session_factory
    return db_client


__all__ = [
    "db_client", 
    "get_db_session", 
    "init_db", 
    "DatabaseModel", 
    "SessionLocal",
    "DatabaseClient"
]
