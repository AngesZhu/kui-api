#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2021/12/29
# @Author  : AngesZhu
# @File    : setting_entity.py
# @Desc    : 系统配置对象
import os
from typing import Optional, Literal
from pydantic import BaseModel, Field


class MysqlModel(BaseModel):
    USERNAME: str = ""
    PASSWORD: str = ""
    HOST: str = ""
    PORT: int = 3306
    DATABASE: str = ""
    ENABLED: bool = False


class PostgresqlModel(BaseModel):
    USERNAME: str = ""
    PASSWORD: str = ""
    HOST: str = ""
    PORT: int = 5432
    DATABASE: str = ""
    SCHEMA: str = "public"
    ENABLED: bool = False


class RedisModel(BaseModel):
    HOST: str = ""
    PASSWORD: str = ""
    DB: int = 0
    PORT: int = 6379
    TIMEOUT: int = 5


class ProjectModel(BaseModel):
    PORT: int = 8080
    BASE_PATH: str = ""


class SwaggerModel(BaseModel):
    SHOW: bool = True
    TITLE: str = "Kui API 应用接口文档"
    VERSION: str = "0.0.1"
    DESCRIPTION: str = "Kui API 后端服务应用"
    DOCS_URL: str = "/api/docs"
    REDOC_URL: str = "/api/redoc"


class AccessModel(BaseModel):
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 21600
    ALGORITHM: str = "HS256"
    SECRET_KEY: str = ""


class RPCModel(BaseModel):
    TITLE: str = "Kui RPC 应用接口文档"
    VERSION: str = "0.0.1"
    DESCRIPTION: str = "Kui RPC 后端服务应用"


class DatabaseModel(BaseModel):
    MYSQL: MysqlModel = MysqlModel()
    POSTGRESQL: PostgresqlModel = PostgresqlModel()
    REDIS: RedisModel = RedisModel()
    # 默认数据库类型：mysql 或 postgresql
    DEFAULT_DB_TYPE: Literal["mysql", "postgresql"] = "mysql"


class SettingModel(BaseModel):
    PROJECT: ProjectModel = ProjectModel()
    SWAGGER: SwaggerModel = SwaggerModel()
    ACCESS: AccessModel = AccessModel()
    DATABASE: DatabaseModel = DatabaseModel()
    RPC: RPCModel = RPCModel()
    BASE_PATH: str = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
