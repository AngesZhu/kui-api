#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2021/12/26
# @Author  : AngesZhu
# @File    : db_session.py
# @Desc    : 数据库会话对象
from typing import Generator
from sqlalchemy.orm import Session

from setting.database.mysql_database import get_db_session, init_db, DatabaseModel, SessionLocal

__all__ = ["get_db", "init_db", "DatabaseModel", "SessionLocal"]


def get_db() -> Generator[Session, None, None]:
    """获取 SQLAlchemy 会话对象（依赖注入用）
    
    Yields:
        Session: 数据库会话对象
    """
    yield from get_db_session()
