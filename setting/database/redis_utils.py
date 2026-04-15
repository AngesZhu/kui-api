#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2021/12/29
# @Author  : AngesZhu
# @File    : redis_utils.py
# @Desc    : Redis 客户端封装
from typing import Optional
from redis import Redis, AuthenticationError, ConnectionPool
import sys

from setting import settings
from setting.logger_config import logger


class RedisClient:
    """Redis 客户端封装类"""
    
    _instance: Optional[Redis] = None
    _pool: Optional[ConnectionPool] = None
    
    def __init__(self):
        self._redis_client: Optional[Redis] = None
    
    def init_redis_connect(self) -> None:
        """初始化 Redis 连接"""
        try:
            logger.info("Initializing Redis connection")
            
            redis_config = settings.DATABASE.REDIS
            
            # 创建连接池
            self._pool = ConnectionPool(
                host=redis_config.HOST,
                port=redis_config.PORT,
                password=redis_config.PASSWORD or None,
                db=redis_config.DB,
                socket_timeout=redis_config.TIMEOUT,
                decode_responses=True,
                max_connections=50
            )
            
            self._redis_client = Redis(connection_pool=self._pool)
            
            # 测试连接
            if not self._redis_client.ping():
                logger.error("Redis connection timeout")
                sys.exit(1)
                
            logger.info("Redis connection initialized successfully")
            
        except AuthenticationError as e:
            logger.error(f"Redis authentication failed: {e}")
            sys.exit(1)
        except Exception as e:
            logger.error(f"Redis connection failed: {e}")
            sys.exit(1)
    
    @property
    def client(self) -> Redis:
        """获取 Redis 客户端实例"""
        if self._redis_client is None:
            raise RuntimeError("Redis client not initialized. Call init_redis_connect first.")
        return self._redis_client
    
    def __getattr__(self, name):
        """代理所有 Redis 客户端方法"""
        return getattr(self.client, name)
    
    def __getitem__(self, key):
        return self.client[key]
    
    def __setitem__(self, key, value):
        self.client[key] = value
    
    def __delitem__(self, key):
        del self.client[key]


# 全局 Redis 客户端实例
redis_client = RedisClient()

__all__ = ["redis_client"]
