<div align="center">
<h1>Kui API</h1>

<p>
<img src="https://img.shields.io/pypi/pyversions/index.py" alt="PyPI - Python Version" />
<img src="https://img.shields.io/badge/python-3.11+-blue.svg" alt="Python Version" />
<img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License" />
</p>

基于 Kui 与 PyRpc 框架的企业级 API 模版项目
</div>

---

## 📖 项目简介

**Kui API** 是一个基于 [Kui](https://github.com/abersheeran/kui) 与 [PyRpc](https://github.com/abersheeran/rpc.py) 框架搭建的后端服务项目，实现了 HTTP 与 RPC 协议的整合。采用模块化设计，支持多应用插拔模式，适合构建微服务架构。

### ✨ 特性

- 🚀 **快速开发**: 基于 Kui 框架，简洁高效的路由系统
- 🔐 **认证授权**: JWT Token 认证，支持 Redis 黑名单
- 📊 **数据库支持**: MySQL (SQLAlchemy ORM) + Redis
- 📝 **日志系统**: 基于 Loguru 的结构化日志
- 📅 **定时任务**: APScheduler 调度器
- 📚 **API 文档**: 自动生成 Swagger/OpenAPI 文档
- 🔧 **配置管理**: YAML 配置文件 + 环境变量支持
- 🎯 **类型安全**: 全面使用 Python Type Hints

## 🏗️ 项目结构

```
kui-api/
├── main.py                 # 应用入口
├── application.yaml        # 应用配置文件
├── setting/                # 核心配置模块
│   ├── __init__.py
│   ├── config/            # 配置管理
│   │   ├── project_config.py
│   │   ├── setting_default.py
│   │   ├── setting_entity.py
│   │   └── merge_config.py
│   ├── database/          # 数据库封装
│   │   ├── mysql_database.py
│   │   ├── redis_utils.py
│   │   └── db_session.py
│   ├── register/          # 响应封装
│   ├── schedule/          # 定时任务
│   ├── router.py          # 路由加载
│   ├── server.py          # 应用初始化
│   └── logger_config.py   # 日志配置
├── middleware/            # 中间件
│   ├── operation_middleware.py
│   ├── token_check.py
│   └── utils/
├── utils/                 # 工具函数
│   ├── jwt_utils.py
│   ├── md5_utils.py
│   └── ...
└── logs/                  # 日志目录
```

## 🚀 快速开始

### 环境要求

- Python 3.11+
- Poetry (依赖管理)

### 安装步骤

1. **安装 Poetry**
```bash
pip install poetry
```

2. **克隆项目并安装依赖**
```bash
cd kui-api
poetry install
```

3. **配置应用**

编辑 `application.yaml` 文件，配置数据库等信息：
```yaml
PROJECT:
  PORT: 8080

DATABASE:
  MYSQL:
    USERNAME: root
    PASSWORD: your_password
    HOST: localhost
    PORT: 3306
    DATABASE: kui_api
  
  REDIS:
    HOST: localhost
    PORT: 6379
    PASSWORD: ""
    DB: 0
```

4. **启动应用**

方式一：直接运行
```bash
python main.py
```

方式二：使用 Gunicorn
```bash
gunicorn main:app
```

方式三：使用 runweb（支持热重载）
```bash
./start.sh
```

## 📋 配置说明

### 环境变量

支持通过环境变量覆盖配置文件中的值：

```bash
export SECRET_KEY=your-secret-key
export MYSQL_HOST=localhost
export REDIS_HOST=localhost
```

### 配置文件

`application.yaml` 支持以下配置项：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| PROJECT.PORT | 服务端口 | 8080 |
| DATABASE.MYSQL.* | MySQL 配置 | - |
| DATABASE.REDIS.* | Redis 配置 | - |
| SWAGGER.SHOW | 是否显示文档 | true |
| ACCESS.SECRET_KEY | JWT 密钥 | 随机生成 |

## 🔌 中间件

### 操作日志中间件
自动记录每个请求的详细信息。

### Token 认证中间件
```python
from middleware import check_jwt_token, admin_middleware
from kui.wsgi import Depends

@router.get("/user/info")
def get_user_info(user_info: dict = Depends(check_jwt_token)):
    return {"user": user_info}

@router.post("/admin/action")
@admin_middleware
def admin_action():
    return {"message": "Admin action executed"}
```

## 📊 数据库使用

### SQLAlchemy ORM
```python
from setting.database import DatabaseModel, SessionLocal, get_db
from sqlalchemy import Column, Integer, String
from typing import Generator

# 定义模型
class User(DatabaseModel):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50))

# 使用会话
def get_user(db_session = Depends(get_db)):
    return db_session.query(User).first()
```

## 📅 定时任务

```python
from setting.schedule import schedule, JobInfo, execute_add

# 添加定时任务
job_info = JobInfo(
    method="GET",
    path="/api/task",
    id="daily_task",
    type="cron",
    corn="0 0 * * *"  # 每天午夜执行
)

execute_add(job_info, your_task_function)
```

## 🛡️ 安全建议

生产环境部署时，请务必：

1. 修改 `SECRET_KEY` 为强随机字符串
2. 配置数据库密码等敏感信息使用环境变量
3. 关闭 Swagger 文档或添加访问限制
4. 启用 HTTPS

## 📄 License

MIT License

## 👥 作者

AngesZhu <ju_limeng@126.com>

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
