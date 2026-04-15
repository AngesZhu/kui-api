from typing import Any, Optional
from kui.wsgi import Header, Depends

from middleware.utils.jwt_token import check_token
from setting.register import response_code


def check_jwt_token(
    token: Optional[str] = Header(None, alias="X-Token", description="登录 token")
) -> Any:
    """验证 JWT token
    
    从请求头中获取并验证 token，默认从 X-Token 头部获取
    
    Args:
        token: 从请求头中自动注入的 token
        
    Returns:
        Any: 验证成功返回用户信息，失败返回错误响应
        
    Example:
        ```python
        @router.get("/user/info")
        def get_user_info(user_info: dict = Depends(check_jwt_token)):
            return {"user": user_info}
        ```
    """
    is_valid, result = check_token(token)
    
    if is_valid:
        return result
    else:
        return response_code.error_400(message=str(result))


def admin_middleware(endpoint):
    """管理员权限中间件
    
    验证用户是否为管理员且为活跃用户
    
    Usage:
        @router.post("/admin/action")
        @admin_middleware
        def admin_action():
            return {"message": "Admin action executed"}
    """
    def wrapper(user_info: Optional[dict] = Depends(check_jwt_token)):
        if not isinstance(user_info, dict):
            return user_info  # 返回错误响应
            
        if user_info.get("admin") and user_info.get("active"):
            return endpoint()
        
        return response_code.error_400(message="No operation permission")
    
    return wrapper


def mark_middleware(endpoint):
    """请求标记验证中间件
    
    验证请求是否来自合法的客户端（web 或 ops）
    
    Usage:
        @router.post("/secure/action")
        @mark_middleware
        def secure_action():
            return {"message": "Secure action executed"}
    """
    def wrapper(mark: Optional[str] = Header(None, alias="X-Mark")):
        if mark in ("web", "ops"):
            return endpoint()
        
        return response_code.error_400(message="Illegal Request")
    
    return wrapper
