#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2022/01/04
# @Author  : AngesZhu
# @File    : operation_middleware.py
# @Desc    : 操作记录中间件
import time
from typing import Any

from kui.wsgi import request
from setting.logger_config import logger


def operation_middleware(endpoint):
    """请求日志记录中间件
    
    记录每个请求的详细信息，包括：
    - 请求方法、URL、客户端 IP
    - 请求参数
    - 处理时间
    - 响应状态码
    
    Usage:
        router = Routes(http_middlewares=[operation_middleware])
    """
    def wrapper() -> Any:
        # 记录请求开始
        logger.info(f"Request started: {request.method} {request.url}")
        
        # 构建请求数据
        client_info = request.client
        if client_info:
            ip_address = f"{client_info.host}:{client_info.port}"
        else:
            ip_address = "unknown"
        
        request_data = {
            "ip": ip_address,
            "method": request.method,
            "path": request.url.path,
        }
        
        # 获取请求参数
        if request.method == "GET":
            request_data["params"] = dict(request.query_params)
        else:
            try:
                request_data["body"] = request.json
            except Exception:
                request_data["body"] = "Unable to parse request body"
        
        logger.info(f"Request data: {request_data}")
        
        # 执行请求并记录处理时间
        start_time = time.perf_counter()
        response = endpoint()
        end_time = time.perf_counter()
        
        process_time_ms = (end_time - start_time) * 1000
        
        logger.info(
            f"Request completed: "
            f"Processing time: {process_time_ms:.2f} ms, "
            f"Status code: {response.status_code}"
        )
        
        return response
    
    return wrapper
