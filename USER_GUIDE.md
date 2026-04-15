# Kui API 使用手册

> 版本：3.0.0  
> Python 版本要求：3.10+  
> 最后更新：2024 年

本手册提供 Kui API 项目的详细使用指南，包括安装配置、核心功能使用、最佳实践等内容。与 README 不同，本手册侧重于实际操作和深度使用场景。

---

## 目录

1. [快速开始](#1-快速开始)
2. [配置管理](#2-配置管理)
3. [数据库操作](#3-数据库操作)
4. [认证与授权](#4-认证与授权)
5. [中间件使用](#5-中间件使用)
6. [定时任务](#6-定时任务)
7. [响应封装](#7-响应封装)
8. [日志系统](#8-日志系统)
9. [RPC 服务](#9-rpc-服务)
10. [安全部署](#10-安全部署)
11. [常见问题](#11-常见问题)

---

## 1. 快速开始

### 1.1 环境准备

**系统要求：**
- Python 3.10 或更高版本（推荐 3.11+）
- Poetry 依赖管理工具
- MySQL 8.0+ 或 PostgreSQL 14+（可选）
- Redis 6.0+（可选）

**安装 Poetry：**
```bash
curl -sSL https://install.python-poetry.org | python3 -
# 或者
pip install poetry
```

### 1.2 项目安装

```bash
# 克隆项目
git clone <repository-url>
cd kui-api

# 安装依赖
poetry install

# 激活虚拟环境
poetry shell
```

### 1.3 基础配置

编辑 `application.yaml` 文件：

```yaml
PROJECT:
  PORT: 8080

DATABASE:
  DEFAULT_DB_TYPE: mysql  # 或 postgresql
  
  MYSQL:
    ENABLED: true
    USERNAME: root
    PASSWORD: your_password
    HOST: localhost
    PORT: 3306
    DATABASE: kui_api

  REDIS:
    HOST: localhost
    PORT: 6379
    PASSWORD: ""

ACCESS:
  SECRET_KEY: "your-super-secret-key-change-in-production"
  ACCESS_TOKEN_EXPIRE_MINUTES: 21600  # 15 天
```

### 1.4 启动服务

```bash
# 方式一：使用启动脚本
./start.sh

# 方式二：直接使用 Uvicorn
python main.py

# 方式三：开发模式（自动重载）
uvicorn main:start_app --reload --host 0.0.0.0 --port 8080
```

启动成功后访问：
- API 文档：http://localhost:8080/api/docs
- ReDoc 文档：http://localhost:8080/api/redoc
- RPC 文档：http://localhost:8080/rpc/openapi-docs

---

## 2. 配置管理

### 2.1 配置文件结构

项目使用 YAML 配置文件 `application.yaml`，支持以下配置模块：

| 模块 | 说明 | 必需 |
|------|------|------|
| PROJECT | 项目基础配置（端口等） | 是 |
| DATABASE | 数据库配置（MySQL/PostgreSQL/Redis） | 否 |
| SWAGGER | API 文档配置 | 否 |
| ACCESS | JWT 认证配置 | 是 |
| RPC | RPC 服务配置 | 否 |

### 2.2 环境变量覆盖

支持通过环境变量覆盖配置文件中的值，使用 `${VAR:default}` 语法：

```yaml
DATABASE:
  MYSQL:
    USERNAME: ${MYSQL_USERNAME:root}
    PASSWORD: ${MYSQL_PASSWORD:password}
    HOST: ${MYSQL_HOST:localhost}
```

**设置环境变量：**
```bash
export MYSQL_HOST=production-db.example.com
export MYSQL_PASSWORD=secure_password
export SECRET_KEY=$(openssl rand -hex 32)
```

### 2.3 配置实体类

配置通过 Pydantic 模型进行类型验证，定义在 `setting/config/setting_entity.py`：

```python
from setting.config.project_config import settings

# 访问配置
port = settings.PROJECT.PORT
db_host = settings.DATABASE.MYSQL.HOST
secret_key = settings.ACCESS.SECRET_KEY
```

### 2.4 多环境配置

建议为不同环境创建不同的配置文件：

```bash
# 开发环境
cp application.yaml application.dev.yaml

# 生产环境
cp application.yaml application.prod.yaml
```

启动时指定配置文件：
```bash
export CONFIG_FILE=application.prod.yaml
python main.py
```

---

## 3. 数据库操作

### 3.1 数据库支持

项目支持两种数据库类型：

| 数据库 | 版本要求 | 驱动 | 特点 |
|--------|----------|------|------|
| MySQL | 8.0+ | PyMySQL | 简单易用，适合读多写少 |
| PostgreSQL | 14+ | psycopg2 | 功能强大，支持复杂事务 |

**切换数据库类型：**
```yaml
DATABASE:
  DEFAULT_DB_TYPE: postgresql  # 或 mysql
  
  POSTGRESQL:
    ENABLED: true
    USERNAME: postgres
    PASSWORD: password
    HOST: localhost
    PORT: 5432
    DATABASE: kui_api
    SCHEMA: public
```

### 3.2 定义 ORM 模型

```python
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from setting.database import DatabaseModel

class User(DatabaseModel):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系定义
    orders = relationship("Order", back_populates="user")


class Order(DatabaseModel):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    total_amount = Column(Integer, default=0)
    status = Column(String(20), default="pending")
    
    user = relationship("User", back_populates="orders")
```

### 3.3 数据库会话使用

#### 方式一：依赖注入（推荐）

```python
from typing import List
from sqlalchemy.orm import Session
from kui.wsgi import Depends
from setting.database import get_db

@router.get("/users")
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return {"users": users}

@router.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"error": "User not found"}
    return {"user": user}
```

#### 方式二：上下文管理器

```python
from setting.database import db_client

def create_user(username: str, email: str, password: str):
    with db_client.transaction_session() as session:
        user = User(
            username=username,
            email=email,
            password_hash=password
        )
        session.add(user)
        session.flush()  # 获取自增 ID
        return user.id
```

### 3.4 事务管理

#### 单表操作事务

```python
from setting.database import db_affair_alone

@db_affair_alone
def update_user_status(db: Session, user_id: int, status: bool):
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.is_active = status
        db.flush()
        return {"status": "updated"}
    return {"status": "not_found"}
```

#### 多表操作事务（支持部分回滚）

```python
from setting.database import db_affair_multiple

@db_affair_multiple
def create_user_with_order(db: Session, user_data: dict, order_data: dict):
    """创建用户和订单，失败时自动回滚"""
    # 第一步：创建用户
    user = User(**user_data)
    db.add(user)
    db.flush()  # 获取 user.id
    
    # 第二步：创建订单
    order = Order(user_id=user.id, **order_data)
    db.add(order)
    
    # 第三步：创建操作日志
    log = OperationLog(user_id=user.id, action="create_user_order")
    db.add(log)
    
    return {
        "user_id": user.id,
        "order_id": order.id
    }
```

#### 嵌套事务（保存点）

```python
from setting.database import db_client

def complex_operation():
    with db_client.transaction_session() as session:
        # 外层操作
        user = User(username="test", email="test@example.com")
        session.add(user)
        session.flush()
        
        # 内层操作 1 - 使用保存点
        try:
            with session.begin_nested():
                order1 = Order(user_id=user.id, amount=100)
                session.add(order1)
                # 如果这里失败，只回滚 order1，不影响 user
        except Exception as e:
            print(f"Order 1 failed: {e}")
        
        # 内层操作 2
        try:
            with session.begin_nested():
                order2 = Order(user_id=user.id, amount=200)
                session.add(order2)
        except Exception as e:
            print(f"Order 2 failed: {e}")
        
        # 最终 user 仍然会被提交
        return user.id
```

#### 批量操作事务

```python
from setting.database import db_client

def batch_insert_users(users_data: list):
    operations = [
        lambda session, data=data: session.add(User(**data))
        for data in users_data
    ]
    
    try:
        db_client.execute_in_transaction(operations, rollback_on_error=True)
        return {"status": "success", "count": len(users_data)}
    except Exception as e:
        return {"status": "failed", "error": str(e)}
```

### 3.5 高级查询

```python
from sqlalchemy import and_, or_, func

# 条件查询
users = db.query(User).filter(
    and_(
        User.is_active == True,
        User.created_at > datetime(2024, 1, 1)
    )
).all()

# 模糊查询
users = db.query(User).filter(
    User.username.like("%admin%")
).all()

# 聚合查询
count = db.query(func.count(User.id)).scalar()

# 关联查询
orders = db.query(Order).join(User).filter(
    User.username == "admin"
).all()

# 分页查询
page = 1
page_size = 20
users = db.query(User)\
    .offset((page - 1) * page_size)\
    .limit(page_size)\
    .all()
```

---

## 4. 认证与授权

### 4.1 JWT Token 生成

```python
from utils.jwt_utils import JwtUtils

# 生成 Token
user_info = {
    "userId": 1,
    "userName": "admin",
    "active": True,
    "admin": True
}

token = JwtUtils.create_token(user_info)
print(f"Token: {token}")
```

### 4.2 Token 验证

```python
from utils.jwt_utils import JwtUtils

is_valid, result = JwtUtils.verify_token(token)

if is_valid:
    print(f"User info: {result}")
else:
    print(f"Error: {result}")
```

### 4.3 路由认证

#### 基础认证

```python
from middleware.token_check import check_jwt_token
from kui.wsgi import Depends

@router.get("/user/profile")
def get_profile(user_info: dict = Depends(check_jwt_token)):
    """需要登录才能访问"""
    return {"user": user_info}
```

#### 管理员权限

```python
from middleware.token_check import admin_middleware

@router.post("/admin/delete-user")
@admin_middleware
def delete_user(user_id: int):
    """仅管理员可访问"""
    # 执行删除操作
    return {"status": "deleted"}
```

#### 自定义权限检查

```python
from middleware.token_check import check_jwt_token
from kui.wsgi import Depends

@router.get("/user/orders")
def get_user_orders(user_info: dict = Depends(check_jwt_token)):
    """用户只能查看自己的订单"""
    user_id = user_info.get("userId")
    # 查询该用户的订单
    orders = db.query(Order).filter(Order.user_id == user_id).all()
    return {"orders": orders}
```

### 4.4 Token 刷新

```python
from utils.jwt_utils import JwtUtils
from datetime import datetime

@router.post("/auth/refresh")
def refresh_token(user_info: dict = Depends(check_jwt_token)):
    """刷新 Token"""
    # 生成新 Token
    new_token = JwtUtils.create_token(user_info)
    return {"token": new_token}
```

---

## 5. 中间件使用

### 5.1 内置中间件

#### 操作日志中间件

自动记录每个请求的详细信息（IP、方法、路径、耗时等）。

```python
from middleware.operation_middleware import operation_logging

app = Kui(
    routes=router,
    middlewares=[operation_logging]
)
```

#### Token 认证中间件

```python
from middleware.token_middleware import token_middleware

@router.get("/protected")
@token_middleware
def protected_route():
    return {"message": "Access granted"}
```

### 5.2 自定义中间件

```python
from kui.wsgi import Request, Response
from typing import Callable

async def custom_middleware(request: Request, call_next: Callable) -> Response:
    """自定义中间件示例"""
    # 请求前处理
    start_time = time.time()
    request.state.custom_data = "some_value"
    
    # 执行后续处理
    response = await call_next(request)
    
    # 响应后处理
    duration = time.time() - start_time
    response.headers["X-Request-Duration"] = str(duration)
    
    return response

# 注册中间件
app = Kui(routes=router, middlewares=[custom_middleware])
```

### 5.3 数据库事务中间件

```python
from setting.database.middlewares import transaction_middleware

@transaction_middleware
@router.post("/complex-operation")
def complex_operation(db: Session = Depends(get_db)):
    """使用事务中间件包装的复杂操作"""
    # 所有数据库操作在一个事务中
    # 异常时自动回滚
    pass
```

---

## 6. 定时任务

### 6.1 任务定义

```python
from setting.schedule import JobInfo, execute_add
from apscheduler.triggers.cron import CronTrigger

# 定义任务信息
job_info = JobInfo(
    method="GET",
    path="/api/status",
    id="daily_report",
    type="cron",
    param=None,
    headers=None
)

# 任务执行函数
def daily_report_task(job_info: dict):
    """每日报告任务"""
    print(f"Executing task: {job_info['id']}")
    # 执行具体逻辑
    return {"status": "completed"}

# 添加任务
execute_add(job_info, daily_report_task)
```

### 6.2 任务触发器类型

#### Cron 触发器（定时执行）

```python
from setting.schedule import schedule

# 每天凌晨 2 点执行
schedule.add_job(
    func=daily_task,
    trigger='cron',
    hour=2,
    minute=0,
    id='daily_task'
)

# 每周一上午 9 点执行
schedule.add_job(
    func=weekly_task,
    trigger='cron',
    day_of_week='mon',
    hour=9,
    id='weekly_task'
)
```

#### Interval 触发器（间隔执行）

```python
# 每 30 秒执行一次
schedule.add_job(
    func=frequent_task,
    trigger='interval',
    seconds=30,
    id='frequent_task'
)

# 每小时执行一次
schedule.add_job(
    func=hourly_task,
    trigger='interval',
    hours=1,
    id='hourly_task'
)
```

#### Date 触发器（一次性执行）

```python
from datetime import datetime

# 在指定时间执行一次
schedule.add_job(
    func=one_time_task,
    trigger='date',
    run_date=datetime(2024, 12, 31, 23, 59, 59),
    id='new_year_task'
)
```

### 6.3 任务管理

```python
from setting.schedule import schedule

# 获取任务
job = schedule.get_job('daily_task')
if job:
    print(f"Next run: {job.next_run_time}")

# 暂停任务
schedule.pause_job('daily_task')

# 恢复任务
schedule.resume_job('daily_task')

# 删除任务
schedule.remove_job('daily_task')

# 获取所有任务
jobs = schedule.get_jobs()
for job in jobs:
    print(f"Job: {job.id}, Next run: {job.next_run_time}")
```

---

## 7. 响应封装

### 7.1 标准响应格式

所有 API 响应遵循统一格式：

```json
{
    "code": 200,
    "message": "Success",
    "data": {...}
}
```

### 7.2 响应辅助函数

```python
from setting.register import response_code

# 成功响应
return response_code.success_200(data={"user": user_info})

# 带自定义消息的成功响应
return response_code.success_200(
    data={"id": 1},
    message="创建成功"
)

# 客户端错误
return response_code.error_400(message="参数错误")

# 认证失败
return response_code.error_403(message="Token 已过期")

# 服务器错误
return response_code.error_500(message="系统异常")
```

### 7.3 忽略字段

```python
# 响应时忽略敏感字段
return response_code.success_200(
    data=user_data,
    ignore=["password_hash", "internal_id"]
)
```

### 7.4 自定义响应

```python
from setting.register.response_code_utils import ResponseBase
from kui import status

custom_response = ResponseBase(
    http_status=status.HTTP_201_CREATED,
    code=201,
    message="资源已创建",
    data={"id": 123}
).to_response()

return custom_response
```

---

## 8. 日志系统

### 8.1 日志配置

日志配置在 `setting/logger_config.py`，基于 Loguru 实现：

```python
from setting.logger_config import logger

# 不同级别日志
logger.debug("调试信息")
logger.info("普通信息")
logger.warning("警告信息")
logger.error("错误信息")
logger.critical("严重错误")
```

### 8.2 异常捕获

```python
@logger.catch()
def risky_operation():
    """自动捕获并记录异常"""
    result = 1 / 0  # 会抛出异常
    return result
```

### 8.3 日志格式化

```python
# 带上下文的日志
logger.bind(user_id=123, action="login").info("用户登录")

# 性能日志
import time
start = time.time()
# ... 执行操作
duration = time.time() - start
logger.info(f"Operation completed in {duration:.3f}s")
```

### 8.4 日志文件

日志文件存储在 `logs/` 目录，按日期轮转：

```
logs/
├── app_2024-01-15.log
├── app_2024-01-16.log
└── error_2024-01-16.log  # 错误日志单独存储
```

---

## 9. RPC 服务

### 9.1 RPC 服务定义

```python
from rpcpy import RPC
from setting.server import create_rpc_app

rpc_server = create_rpc_app()

# 注册 RPC 方法
@rpc_server.register
def add(a: int, b: int) -> int:
    """加法运算"""
    return a + b

@rpc_server.register
def get_user_info(user_id: int) -> dict:
    """获取用户信息"""
    return {"id": user_id, "name": "John"}
```

### 9.2 RPC 客户端调用

```python
from rpcpy.client import Client
import httpx

client = Client(
    httpx.Client(),
    base_url="http://localhost:8080/"
)

# 远程调用
@client.remote_call
@rpc_server.register
def sayhi(name: str) -> str:
    return f"Hi, {name}!"

# 调用远程方法
result = sayhi("World")
print(result)  # 输出：Hi, World!
```

### 9.3 RPC 文档

访问 `http://localhost:8080/rpc/openapi-docs` 查看 RPC 接口文档。

---

## 10. 安全部署

### 10.1 生产环境配置

**必须修改的配置：**

```yaml
ACCESS:
  SECRET_KEY: "使用 openssl rand -hex 32 生成强随机密钥"
  ACCESS_TOKEN_EXPIRE_MINUTES: 1440  # 生产环境建议缩短 token 有效期

SWAGGER:
  SHOW: false  # 生产环境关闭文档

DATABASE:
  MYSQL:
    PASSWORD: "使用环境变量"
```

### 10.2 环境变量管理

```bash
# .env 文件（不要提交到 Git）
SECRET_KEY=your-production-secret-key
MYSQL_PASSWORD=secure-database-password
REDIS_PASSWORD=redis-password
```

加载环境变量：
```bash
set -a
source .env
set +a
python main.py
```

### 10.3 HTTPS 配置

使用 Nginx 反向代理：

```nginx
server {
    listen 443 ssl;
    server_name api.example.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 10.4 安全建议

1. **定期更新依赖**
   ```bash
   poetry update
   ```

2. **启用安全扫描**
   ```bash
   bandit -r . -f json -o bandit_report.json
   ```

3. **限制 API 访问频率**
   ```python
   from slowapi import Limiter
   limiter = Limiter(key_func=get_remote_address)
   
   @router.get("/api/resource")
   @limiter.limit("10/minute")
   def get_resource():
       pass
   ```

4. **输入验证**
   ```python
   from pydantic import BaseModel, EmailStr, constr
   
   class UserCreate(BaseModel):
       username: constr(min_length=3, max_length=50)
       email: EmailStr
       password: constr(min_length=8)
   ```

---

## 11. 常见问题

### 11.1 数据库连接失败

**问题：** `Failed to initialize database`

**解决方案：**
1. 检查数据库服务是否运行
2. 验证配置中的用户名、密码、主机、端口
3. 确认数据库已创建
4. 检查防火墙设置

```bash
# 测试 MySQL 连接
mysql -h localhost -u root -p

# 测试 PostgreSQL 连接
psql -h localhost -U postgres -d kui_api
```

### 11.2 Redis 连接失败

**问题：** `Redis connection failed`

**解决方案：**
```bash
# 检查 Redis 服务
redis-cli ping  # 应返回 PONG

# 检查配置
redis-cli -h localhost -p 6379
```

### 11.3 Token 验证失败

**问题：** `Token has expired` 或 `Invalid token`

**解决方案：**
1. 检查 `SECRET_KEY` 配置是否一致
2. 确认 Token 未过期
3. 重新生成 Token

### 11.4 定时任务不执行

**问题：** 任务添加成功但不执行

**解决方案：**
1. 检查调度器是否初始化：`schedule.init_scheduler()`
2. 验证任务触发器配置
3. 查看日志确认任务状态

```python
from setting.schedule import schedule
jobs = schedule.get_jobs()
print(jobs)
```

### 11.5 依赖冲突

**问题：** `Poetry` 安装依赖时报冲突

**解决方案：**
```bash
# 清除缓存
poetry cache clear pypi --all

# 重新安装
poetry install --no-cache
```

### 11.6 中文乱码

**问题：** 日志或响应中出现中文乱码

**解决方案：**
1. 确保文件编码为 UTF-8
2. MySQL 连接 URL 添加 `?charset=utf8mb4`
3. 设置环境变量：`export PYTHONIOENCODING=utf-8`

---

## 附录

### A. 项目结构

```
kui-api/
├── main.py                 # 应用入口
├── application.yaml        # 配置文件
├── start.sh               # 启动脚本
├── setting/               # 核心配置模块
│   ├── config/           # 配置管理
│   ├── database/         # 数据库封装
│   ├── register/         # 响应封装
│   ├── schedule/         # 定时任务
│   ├── common/           # 通用工具
│   ├── router.py         # 路由加载
│   ├── server.py         # 应用初始化
│   └── logger_config.py  # 日志配置
├── middleware/           # 中间件
├── utils/                # 工具函数
└── logs/                 # 日志目录
```

### B. 常用命令

```bash
# 开发
poetry run uvicorn main:start_app --reload

# 生产
poetry run uvicorn main:start_app --host 0.0.0.0 --port 8080 --workers 4

# 代码检查
poetry run flake8 .
poetry run mypy .

# 安全扫描
poetry run bandit -r .

# 依赖管理
poetry add package-name
poetry remove package-name
poetry update
```

### C. 相关资源

- [Kui 框架文档](https://github.com/abersheeran/kui)
- [PyRpc 文档](https://github.com/abersheeran/rpc.py)
- [SQLAlchemy 文档](https://docs.sqlalchemy.org/)
- [Loguru 文档](https://loguru.readthedocs.io/)
- [APScheduler 文档](https://apscheduler.readthedocs.io/)
- [PyJWT 文档](https://pyjwt.readthedocs.io/)

---

**技术支持：** AngesZhu <ju_limeng@126.com>

**License:** MIT License
