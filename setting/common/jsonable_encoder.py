#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2021/12/29
# @Author  : AngesZhu
# @File    : jsonable_encoder.py
# @Desc    : JSON 对象转换封装
import dataclasses
from collections import defaultdict
from datetime import datetime, date
from decimal import Decimal
from enum import Enum
from pathlib import PurePath
from types import GeneratorType
from typing import Any, Callable, Dict, List, Optional, Set, Tuple, Union

from pydantic import BaseModel
from pydantic.version import VERSION as PYDANTIC_VERSION

# Pydantic v2 兼容性处理
if PYDANTIC_VERSION.startswith("2"):
    from pydantic_core import to_jsonable_python
    
    def get_encoders_by_type():
        return {}
else:
    from pydantic.json import ENCODERS_BY_TYPE
    
    def get_encoders_by_type():
        return ENCODERS_BY_TYPE


SetIntStr = Set[Union[int, str]]
DictIntStrAny = Dict[Union[int, str], Any]


def jsonable_encoder(
    obj: Any,
    ignore: Optional[List[str]] = None,
    include: Optional[Union[SetIntStr, DictIntStrAny]] = None,
    exclude: Optional[Union[SetIntStr, DictIntStrAny]] = None,
    by_alias: bool = True,
    exclude_unset: bool = False,
    exclude_defaults: bool = False,
    exclude_none: bool = False,
    custom_encoder: Optional[Dict[Any, Callable[[Any], Any]]] = None,
    sqlalchemy_safe: bool = True,
) -> Any:
    """将 Python 对象转换为 JSON 兼容格式
    
    Args:
        obj: 要编码的对象
        ignore: 忽略的字段列表
        include: 包含的字段
        exclude: 排除的字段
        by_alias: 是否使用别名
        exclude_unset: 是否排除未设置的字段
        exclude_defaults: 是否排除默认值
        exclude_none: 是否排除 None 值
        custom_encoder: 自定义编码器
        sqlalchemy_safe: 是否安全处理 SQLAlchemy 对象
        
    Returns:
        JSON 兼容的数据结构
    """
    if custom_encoder is None:
        custom_encoder = {}
    
    if include is not None and not isinstance(include, (set, dict)):
        include = set(include)
    if exclude is not None and not isinstance(exclude, (set, dict)):
        exclude = set(exclude)
    
    # 处理 Pydantic 模型
    if isinstance(obj, BaseModel):
        obj_dict = obj.model_dump(
            mode='json',
            by_alias=by_alias,
            exclude_unset=exclude_unset,
            exclude_none=exclude_none,
            exclude_defaults=exclude_defaults,
        ) if PYDANTIC_VERSION.startswith("2") else obj.dict(
            include=include,
            exclude=exclude,
            by_alias=by_alias,
            exclude_unset=exclude_unset,
            exclude_none=exclude_none,
            exclude_defaults=exclude_defaults,
        )
        
        if "__root__" in obj_dict:
            obj_dict = obj_dict["__root__"]
        
        return jsonable_encoder(
            obj_dict,
            ignore=ignore,
            exclude_none=exclude_none,
            exclude_defaults=exclude_defaults,
            custom_encoder=custom_encoder,
            sqlalchemy_safe=sqlalchemy_safe,
        )
    
    # 处理 dataclass
    if dataclasses.is_dataclass(obj):
        return dataclasses.asdict(obj)
    
    # 处理枚举
    if isinstance(obj, Enum):
        return obj.value
    
    # 处理路径
    if isinstance(obj, PurePath):
        return str(obj)
    
    # 处理基本类型
    if isinstance(obj, (str, int, float, type(None))):
        return obj
    
    # 处理日期时间
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    
    # 处理 Decimal
    if isinstance(obj, Decimal):
        return float(obj)
    
    # 处理字典
    if isinstance(obj, dict):
        encoded_dict = {}
        for key, value in obj.items():
            if (
                (
                    not sqlalchemy_safe
                    or (not isinstance(key, str))
                    or (not key.startswith("_sa"))
                )
                and (value is not None or not exclude_none)
                and ((include and key in include) or not exclude or key not in exclude)
            ):
                encoded_key = jsonable_encoder(
                    key,
                    by_alias=by_alias,
                    exclude_unset=exclude_unset,
                    exclude_none=exclude_none,
                    custom_encoder=custom_encoder,
                    sqlalchemy_safe=sqlalchemy_safe,
                    ignore=ignore
                )
                if ignore and encoded_key in ignore:
                    continue
                
                # 特殊处理 datetime
                if isinstance(value, datetime):
                    encoded_dict[encoded_key] = value.strftime("%Y-%m-%d %H:%M:%S")
                    continue
                    
                encoded_value = jsonable_encoder(
                    value,
                    by_alias=by_alias,
                    exclude_unset=exclude_unset,
                    exclude_none=exclude_none,
                    custom_encoder=custom_encoder,
                    sqlalchemy_safe=sqlalchemy_safe,
                    ignore=ignore
                )
                encoded_dict[encoded_key] = encoded_value
        return encoded_dict
    
    # 处理列表、集合等
    if isinstance(obj, (list, set, frozenset, GeneratorType, tuple)):
        encoded_list = []
        for item in obj:
            encoded_list.append(
                jsonable_encoder(
                    item,
                    ignore=ignore,
                    include=include,
                    exclude=exclude,
                    by_alias=by_alias,
                    exclude_unset=exclude_unset,
                    exclude_defaults=exclude_defaults,
                    exclude_none=exclude_none,
                    custom_encoder=custom_encoder,
                    sqlalchemy_safe=sqlalchemy_safe,
                )
            )
        return encoded_list
    
    # 使用自定义编码器
    if custom_encoder:
        if type(obj) in custom_encoder:
            return custom_encoder[type(obj)](obj)
        else:
            for encoder_type, encoder in custom_encoder.items():
                if isinstance(obj, encoder_type):
                    return encoder(obj)
    
    # 尝试转换为字典
    errors: List[Exception] = []
    try:
        data = dict(obj)
    except Exception as e:
        errors.append(e)
        try:
            data = vars(obj)
        except Exception as e:
            errors.append(e)
            raise ValueError(errors)
    
    return jsonable_encoder(
        data,
        ignore=ignore,
        by_alias=by_alias,
        exclude_unset=exclude_unset,
        exclude_defaults=exclude_defaults,
        exclude_none=exclude_none,
        custom_encoder=custom_encoder,
        sqlalchemy_safe=sqlalchemy_safe,
    )
