import time
import jwt
from typing import Dict, Tuple, Any

from setting.config import settings


class JwtUtils:
    """JWT 工具类
    
    使用 PyJwt 实现 JWT token 的生成和验证
    文档：https://pyjwt.readthedocs.io/en/stable/
    """

    @staticmethod
    def create_token(user_info: Dict[str, Any]) -> str:
        """生成 JWT token
        
        Args:
            user_info: 用户信息字典，需包含 userId, userName, active, admin 字段
            
        Returns:
            str: JWT token 字符串
        """
        current_time = int(time.time())
        
        payload = {
            "iat": current_time,
            "exp": current_time + settings.ACCESS.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "userId": int(user_info["userId"]),
            "userName": user_info["userName"],
            "active": user_info["active"],
            "admin": user_info["admin"],
        }
        
        headers = {
            "alg": settings.ACCESS.ALGORITHM,
            "typ": "JWT",
        }
        
        token = jwt.encode(
            payload,
            settings.ACCESS.SECRET_KEY,
            algorithm=settings.ACCESS.ALGORITHM,
            headers=headers
        )
        
        return token

    @staticmethod
    def verify_token(token: str) -> Tuple[bool, Dict[str, Any]]:
        """验证 JWT token
        
        Args:
            token: JWT token 字符串
            
        Returns:
            Tuple[bool, Dict]: (是否有效，解析的数据或错误信息)
        """
        try:
            payload = jwt.decode(
                token,
                settings.ACCESS.SECRET_KEY,
                algorithms=[settings.ACCESS.ALGORITHM]
            )
            return True, payload
        except jwt.ExpiredSignatureError:
            return False, {"error": "Token has expired"}
        except jwt.InvalidTokenError as e:
            return False, {"error": f"Invalid token: {str(e)}"}
        except Exception as e:
            return False, {"error": f"Token verification failed: {str(e)}"}
