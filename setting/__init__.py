"""Setting 模块初始化

提供应用配置、日志、数据库等核心功能
"""
from setting.config.project_config import settings
from setting.database import get_db, init_db, DatabaseModel, SessionLocal
from setting.logger_config import logger
from setting.schedule import schedule, JobInfo, execute_add, scheduleAdd
from setting.server import start_app
from setting.register import response_code

__all__ = [
    # 配置
    "settings",
    # 日志
    "logger",
    # 应用启动
    "start_app",
    # 响应封装
    "response_code",
    # 数据库
    "get_db",
    "init_db",
    "DatabaseModel",
    "SessionLocal",
    # 定时任务
    "schedule",
    "JobInfo",
    "execute_add",
    "scheduleAdd",
]
