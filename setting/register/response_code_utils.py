#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2021-12-25
# @Author  : AngesZhu
# @File    : response_code_utils.py
# @Desc    : 统一响应对象封装
from typing import Union, Optional, Any
from dataclasses import dataclass

from kui import status
from kui.wsgi.responses import JSONResponse
from setting.common.jsonable_encoder import jsonable_encoder


@dataclass
class ResponseBase:
    """响应基类"""
    http_status: int
    data: Optional[Union[list, dict, str]] = None
    code: int = 200
    message: str = "Success"
    ignore: Optional[list] = None
    
    def to_response(self) -> JSONResponse:
        """转换为 JSON 响应"""
        return JSONResponse(
            status_code=self.http_status,
            content=jsonable_encoder({
                'code': self.code,
                'message': self.message,
                'data': self.data
            }, ignore=self.ignore)
        )


def success_200(
    data: Optional[Union[list, dict, str]] = None,
    code: int = 200,
    message: str = "Success",
    ignore: Optional[list] = None
) -> JSONResponse:
    """成功响应 (HTTP 200)
    
    Args:
        data: 响应数据
        code: 业务状态码
        message: 响应消息
        ignore: 需要忽略的字段列表
        
    Returns:
        JSONResponse: JSON 响应对象
    """
    return ResponseBase(
        http_status=status.HTTP_200_OK,
        data=data,
        code=code,
        message=message,
        ignore=ignore
    ).to_response()


def error_400(
    data: Optional[Union[list, dict, str]] = None,
    code: int = 400,
    message: str = "请求失败"
) -> JSONResponse:
    """客户端错误响应 (HTTP 400)
    
    Args:
        data: 响应数据
        code: 业务状态码
        message: 错误消息
        
    Returns:
        JSONResponse: JSON 响应对象
    """
    return ResponseBase(
        http_status=status.HTTP_400_BAD_REQUEST,
        data=data,
        code=code,
        message=message
    ).to_response()


def error_403(
    data: Optional[Union[list, dict, str]] = None,
    code: int = 403,
    message: str = "Token 认证失败"
) -> JSONResponse:
    """禁止访问响应 (HTTP 403)
    
    Args:
        data: 响应数据
        code: 业务状态码
        message: 错误消息
        
    Returns:
        JSONResponse: JSON 响应对象
    """
    return ResponseBase(
        http_status=status.HTTP_403_FORBIDDEN,
        data=data,
        code=code,
        message=message
    ).to_response()


def error_500(
    data: Optional[Union[list, dict, str]] = None,
    code: int = 500,
    message: str = "Internal Server Error"
) -> JSONResponse:
    """服务器错误响应 (HTTP 500)
    
    Args:
        data: 响应数据
        code: 业务状态码
        message: 错误消息
        
    Returns:
        JSONResponse: JSON 响应对象
    """
    return ResponseBase(
        http_status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        data=data,
        code=code,
        message=message
    ).to_response()
