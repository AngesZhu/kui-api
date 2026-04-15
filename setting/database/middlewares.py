#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2021/12/26
# @Author  : AngesZhu
# @File    : middlewares.py
# @Desc    : 数据库相关中间件封装
import functools
from typing import Callable, Any
from kui.wsgi import Depends
from sqlalchemy.orm import Session

from setting.logger_config import logger
from setting.register import response_code
from setting.database import get_db, db_client

__all__ = ["db_affair_alone", "db_affair_multiple", "transaction_middleware"]


@logger.catch()
def db_affair_alone(endpoint: Callable) -> Callable:
    """单表操作事务装饰器
    
    Args:
        endpoint: 被装饰的视图函数
        
    Returns:
        Callable: 包装后的视图函数
    """
    @functools.wraps(endpoint)
    def wrapper(db: Session = Depends(get_db), *args, **kwargs) -> Any:
        # 使用保存点，支持部分回滚
        with db.begin_nested():
            try:
                __data_temp = endpoint(db=db, *args, **kwargs)
                db.commit()
                db.flush()
                db.refresh(__data_temp)
                return response_code.success_200(data=__data_temp)
            except Exception as ex:
                # 回滚到保存点
                db.rollback()
                logger.error(f"Database execution error, rolling back: {ex}")
                return response_code.error_400(
                    message="数据库异常，请稍后再试", 
                    data="数据库异常，请稍后再试"
                )

    return wrapper


def db_affair_multiple(endpoint: Callable) -> Callable:
    """多表操作事务装饰器（支持嵌套事务回退）
    
    Args:
        endpoint: 被装饰的视图函数
        
    Returns:
        Callable: 包装后的视图函数
    """
    @functools.wraps(endpoint)
    def wrapper(db: Session = Depends(get_db), *args, **kwargs) -> Any:
        # 使用保存点，支持多表操作时的部分回滚
        with db.begin_nested():
            try:
                res = endpoint(db=db, *args, **kwargs)
                db.commit()
                return response_code.success_200(data=res)
            except Exception as ex:
                # 回滚到保存点
                db.rollback()
                logger.error(f"Database execution error, rolling back: {ex}")
                return response_code.error_400(
                    message="数据库异常，请稍后再试", 
                    data="数据库异常，请稍后再试"
                )
    return wrapper


def transaction_middleware(endpoint: Callable, savepoint_name: str = "main") -> Callable:
    """通用事务中间件，支持指定保存点名称
    
    Args:
        endpoint: 被装饰的视图函数
        savepoint_name: 保存点名称，用于日志记录
        
    Returns:
        Callable: 包装后的视图函数
    """
    @functools.wraps(endpoint)
    def wrapper(db: Session = Depends(get_db), *args, **kwargs) -> Any:
        with db.begin_nested():
            try:
                result = endpoint(db=db, *args, **kwargs)
                db.commit()
                return result
            except Exception as ex:
                db.rollback()
                logger.error(f"Transaction failed at savepoint '{savepoint_name}': {ex}")
                raise
    
    return wrapper


class TransactionContext:
    """事务上下文管理器类，用于更灵活的事务控制
    
    Example:
        with TransactionContext() as ctx:
            # 外层事务
            session.add(obj1)
            
            with ctx.nested("step2"):
                # 内层事务 - 失败时只回滚到这里
                session.add(obj2)
    """
    
    def __init__(self, session: Session = None):
        self.session = session
        self._outer_session = None
    
    def __enter__(self) -> 'TransactionContext':
        if self.session is None:
            self._outer_session = db_client.session_factory()
            self.session = self._outer_session
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.session.rollback()
            logger.error(f"Transaction failed: {exc_val}")
        else:
            self.session.commit()
        
        if self._outer_session:
            self._outer_session.close()
        
        return False
    
    def nested(self, savepoint_name: str = "nested"):
        """创建嵌套事务上下文
        
        Args:
            savepoint_name: 保存点名称
            
        Returns:
            Session: 数据库会话对象 (作为上下文管理器的 yield 值)
        """
        class NestedContext:
            def __enter__(self):
                self.nested_trans = self.session.begin_nested()
                return self.session
            
            def __exit__(self, exc_type, exc_val, exc_tb):
                if exc_type is not None:
                    logger.warning(f"Rolling back to savepoint '{savepoint_name}': {exc_val}")
                    raise
                self.nested_trans.commit()
                return False
        
        # Bind session to the class
        NestedContext.session = self.session
        return NestedContext()
