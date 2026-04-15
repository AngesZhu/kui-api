#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2021/12/29
# @Author  : AngesZhu
# @File    : logger_config.py
# @Desc    : 日志初始化配置
import os
import sys
from pathlib import Path
from loguru import logger

"""
loguru 日志模块配置
文档：https://loguru.readthedocs.io/en/stable/index.html
"""

# 日志目录
log_dir = Path(__file__).resolve().parent.parent / "logs"
log_dir.mkdir(exist_ok=True)

# 日志格式
FORMAT_STR = (
    "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
    "<cyan>{thread.name}:{thread.id}</cyan> | "
    "<cyan>{function}:{module}:{line}</cyan> | "
    "<level>{level}</level> | "
    "<level>{message}</level>"
)

# 移除默认处理器
logger.remove()

# 添加控制台输出
logger.add(
    sys.stdout,
    format=FORMAT_STR,
    level="INFO",
    colorize=True,
    enqueue=True
)

# 添加 INFO 级别日志文件
logger.add(
    log_dir / "{time:YYYY-MM-DD}_info.log",
    format=FORMAT_STR,
    level="INFO",
    rotation="00:00",
    retention="15 days",
    compression="zip",
    encoding="utf-8",
    enqueue=True
)

# 添加 WARNING 级别日志文件
logger.add(
    log_dir / "{time:YYYY-MM-DD}_warning.log",
    format=FORMAT_STR,
    level="WARNING",
    rotation="00:00",
    retention="15 days",
    compression="zip",
    encoding="utf-8",
    enqueue=True
)

# 添加 ERROR 级别日志文件
logger.add(
    log_dir / "{time:YYYY-MM-DD}_error.log",
    format=FORMAT_STR,
    level="ERROR",
    rotation="00:00",
    retention="15 days",
    compression="zip",
    encoding="utf-8",
    enqueue=True
)

__all__ = ["logger"]
