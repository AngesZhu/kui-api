#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2021/12/29
# @Author  : AngesZhu
# @File    : server.py
# @Desc    : 应用启动初始化
from typing import Any

from baize.wsgi import Subpaths
from kui.wsgi import Kui
import httpx
from rpcpy import RPC
from rpcpy.client import Client

from setting.common.ip_utils import get_host_ip
from setting.logger_config import logger
from setting.router import router
from setting.config.project_config import settings
from setting.database import redis_client, init_db
from setting.schedule import schedule


__all__ = ["start_app"]


def init_database() -> None:
    """初始化数据库连接"""
    logger.info("Initializing database connections")
    
    # 根据配置初始化默认数据库
    db_type = settings.DATABASE.DEFAULT_DB_TYPE
    
    if db_type == "mysql" and settings.DATABASE.MYSQL.HOST:
        init_db(db_type="mysql")
        logger.info("MySQL connection initialized")
    elif db_type == "postgresql" and settings.DATABASE.POSTGRESQL.HOST:
        init_db(db_type="postgresql")
        logger.info("PostgreSQL connection initialized")
    else:
        logger.warning(f"No database configuration provided for {db_type}, skipping initialization")
    
    # 初始化 Redis
    if settings.DATABASE.REDIS.HOST:
        redis_client.init_redis_connect()
        logger.info("Redis connection initialized")
    else:
        logger.warning("Redis configuration not provided, skipping initialization")


def create_kui_app() -> Kui:
    """创建 Kui 应用实例
    
    Returns:
        Kui: Kui 应用对象
    """
    logger.info("Creating Kui application")
    
    app = Kui(routes=router)
    
    host_ip = get_host_ip()
    port = settings.PROJECT.PORT
    
    logger.info(f"Kui application created successfully")
    logger.info(f"Server address: http://{host_ip}:{port}")
    
    if settings.SWAGGER.SHOW:
        logger.info(f"API docs: http://{host_ip}:{port}{settings.SWAGGER.DOCS_URL}")
        logger.info(f"API redoc: http://{host_ip}:{port}{settings.SWAGGER.REDOC_URL}")
    
    return app


def create_rpc_app() -> RPC:
    """创建 RPC 应用实例
    
    Returns:
        RPC: RPC 应用对象
    """
    logger.info("Creating RPC application")
    
    server = RPC(
        prefix="/rpc/",
        openapi={
            "title": settings.RPC.TITLE,
            "description": settings.RPC.DESCRIPTION,
            "version": settings.RPC.VERSION
        }
    )
    
    host_ip = get_host_ip()
    port = settings.PROJECT.PORT
    
    client = Client(
        httpx.Client(),
        base_url=f"http://{host_ip}:{port}/"
    )
    
    # 注册示例 RPC 方法
    @client.remote_call
    @server.register
    def sayhi(name: str) -> str:
        """简单的问候方法"""
        return f"Hi, {name}!"
    
    logger.info("RPC application created successfully")
    logger.info(f"RPC OpenAPI docs: http://{host_ip}:{port}/rpc/openapi-docs")
    
    return server


def start_app() -> Any:
    """启动应用
    
    Returns:
        Any: 组合应用对象
    """
    logger.info("=" * 60)
    logger.info("Starting Kui API Application")
    logger.info("=" * 60)
    
    # 初始化配置
    logger.info("Loading application configuration")
    
    # 初始化数据库连接
    init_database()
    
    # 初始化定时任务调度器
    logger.info("Initializing APScheduler")
    schedule.init_scheduler()
    
    # 创建应用实例
    http_app = create_kui_app()
    rpc_app = create_rpc_app()
    
    # 组合应用
    app = Subpaths(
        ("/rpc", rpc_app),
        ("", http_app),
    )
    
    # 打印启动信息
    logger.info("""
 __         .__                 .__ 
|  | ____ __|__|  _____  ______ |__|
|  |/ /  |  \  |  \__  \ \____ \|  |
|    <|  |  /  |   / __ \|  |_> >  |
|__|_ \____/|__|  (____  /   __/|__|
     \/                \/|__|       
    """)
    logger.info("Application started successfully")
    logger.info("=" * 60)
    
    return app
