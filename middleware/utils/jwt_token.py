from typing import Optional, Tuple, Dict, Any

from setting.database.redis_utils import redis_client
from utils.jwt_utils import JwtUtils


def check_token(token: Optional[str]) -> Tuple[bool, Any]:
    """验证 token 有效性
    
    Args:
        token: JWT token 字符串
        
    Returns:
        Tuple[bool, Any]: (是否有效，用户信息或错误消息)
    """
    if not token:
        return False, "Please provide your user token"
    
    # 验证 JWT token
    is_valid, result = JwtUtils.verify_token(token)
    
    if not is_valid:
        return False, result.get("error", "Token verification failed")
    
    user_info = result
    
    # 检查 Redis 中的 token 是否有效
    redis_key = f"user_token:{user_info['userId']}"
    try:
        redis_token = redis_client.get(redis_key)
        
        if redis_token != token:
            return False, "The token has expired or been invalidated"
        
        return True, user_info
        
    except Exception as e:
        # Redis 连接失败时，仅验证 JWT 有效性
        return True, user_info
