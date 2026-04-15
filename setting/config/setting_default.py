import os
import secrets
from typing import Any, Dict

# 项目基础配置
PROJECT: Dict[str, Any] = {
    "BASE_PATH": os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "PORT": 8080,
}

# Swagger/OpenAPI 配置
SWAGGER: Dict[str, Any] = {
    "SHOW": True,
    "TITLE": "Kui API 应用接口文档",
    "VERSION": "0.0.1",
    "DESCRIPTION": "Kui API 后端服务应用",
    "DOCS_URL": "/api/docs",
    "REDOC_URL": "/api/redoc",
}

# JWT 认证配置
ACCESS: Dict[str, Any] = {
    "ACCESS_TOKEN_EXPIRE_MINUTES": 21600,  # 15 天 = 15 * 24 * 60
    "ALGORITHM": "HS256",
    "SECRET_KEY": os.getenv("SECRET_KEY", secrets.token_urlsafe(32)),
}

# RPC 配置
RPC: Dict[str, Any] = {
    "TITLE": "Kui RPC 应用接口文档",
    "VERSION": "0.0.1",
    "DESCRIPTION": "Kui RPC 后端服务应用",
}

# 数据库配置占位符
DATABASE: Dict[str, Any] = {
    "MYSQL": {
        "USERNAME": "",
        "PASSWORD": "",
        "HOST": "",
        "PORT": 3306,
        "DATABASE": "",
    },
    "REDIS": {
        "HOST": "",
        "PASSWORD": "",
        "DB": 0,
        "PORT": 6379,
        "TIMEOUT": 5,
    },
}

# 全局配置（用于兼容旧代码）
CONFIG: Dict[str, Any] = {
    "PROJECT": PROJECT,
    "SWAGGER": SWAGGER,
    "ACCESS": ACCESS,
    "RPC": RPC,
    "DATABASE": DATABASE,
}
