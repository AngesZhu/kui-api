# 数据库模块重构说明

## 概述

本次重构对数据库模块进行了全面升级，主要改进包括：

1. **支持多数据库类型**：同时支持 MySQL 和 PostgreSQL
2. **嵌套事务支持**：通过保存点（Savepoint）实现多表操作时的部分回退
3. **类型注解完善**：使用 Python 3.10+ 的类型提示特性
4. **事务管理增强**：提供多种事务管理方式

## 主要变更

### 1. 配置实体 (`setting/config/setting_entity.py`)

#### 新增 PostgreSQL 配置模型
```python
class PostgresqlModel(BaseModel):
    USERNAME: str = ""
    PASSWORD: str = ""
    HOST: str = ""
    PORT: int = 5432
    DATABASE: str = ""
    SCHEMA: str = "public"
    ENABLED: bool = False
```

#### 更新 MySQL 配置模型
```python
class MysqlModel(BaseModel):
    USERNAME: str = ""
    PASSWORD: str = ""
    HOST: str = ""
    PORT: int = 3306
    DATABASE: str = ""
    ENABLED: bool = False  # 新增
```

#### 更新数据库总配置
```python
class DatabaseModel(BaseModel):
    MYSQL: MysqlModel = MysqlModel()
    POSTGRESQL: PostgresqlModel = PostgresqlModel()
    REDIS: RedisModel = RedisModel()
    DEFAULT_DB_TYPE: Literal["mysql", "postgresql"] = "mysql"  # 新增
```

### 2. 数据库客户端 (`setting/database/mysql_database.py`)

#### 核心功能

1. **多数据库类型支持**
   - 自动根据配置选择 MySQL 或 PostgreSQL
   - 支持运行时指定数据库类型

2. **事务管理方法**
   - `transaction_session()`: 带自动提交/回滚的会话上下文管理器
   - `nested_transaction()`: 嵌套事务（保存点）支持
   - `execute_in_transaction()`: 批量操作执行

#### 使用示例

```python
from setting.database import db_client

# 初始化数据库
db_client.init_database(db_type="mysql")  # 或 "postgresql"

# 使用事务会话
with db_client.transaction_session() as session:
    session.add(obj1)
    session.add(obj2)
    # 自动 commit，异常时自动 rollback

# 使用嵌套事务（多表操作部分回退）
with db_client.transaction_session() as session:
    # 外层操作
    session.add(table1_obj)
    
    with db_client.nested_transaction(session, "step2"):
        # 内层操作 - 失败时只回滚到这里
        session.add(table2_obj)
        # 如果这里抛出异常，table2_obj 的插入会回滚，但 table1_obj 不受影响
```

### 3. 中间件增强 (`setting/database/middlewares.py`)

#### 新增功能

1. **`transaction_middleware`**: 通用事务中间件，支持自定义保存点名称
2. **`TransactionContext`**: 灵活的事务上下文管理器类

#### 装饰器使用

```python
from setting.database import db_affair_multiple

@db_affair_multiple
def create_user_and_order(db: Session, user_data, order_data):
    # 多表操作，失败时自动回滚到保存点
    user = User(**user_data)
    db.add(user)
    db.flush()
    
    order = Order(user_id=user.id, **order_data)
    db.add(order)
    
    return {"user": user, "order": order}
```

#### 上下文管理器使用

```python
from setting.database import TransactionContext

with TransactionContext() as ctx:
    # 外层事务
    session.add(obj1)
    
    with ctx.nested("step2"):
        # 内层事务 - 失败时只回滚到这里
        session.add(obj2)
```

### 4. 应用启动 (`setting/server.py`)

#### 更新数据库初始化逻辑

```python
def init_database() -> None:
    """初始化数据库连接"""
    db_type = settings.DATABASE.DEFAULT_DB_TYPE
    
    if db_type == "mysql" and settings.DATABASE.MYSQL.HOST:
        init_db(db_type="mysql")
    elif db_type == "postgresql" and settings.DATABASE.POSTGRESQL.HOST:
        init_db(db_type="postgresql")
```

## 配置示例

### MySQL 配置 (`application.yaml`)

```yaml
DATABASE:
  DEFAULT_DB_TYPE: "mysql"
  MYSQL:
    ENABLED: true
    USERNAME: "root"
    PASSWORD: "password"
    HOST: "localhost"
    PORT: 3306
    DATABASE: "mydb"
  POSTGRESQL:
    ENABLED: false
  REDIS:
    HOST: "localhost"
    PORT: 6379
```

### PostgreSQL 配置 (`application.yaml`)

```yaml
DATABASE:
  DEFAULT_DB_TYPE: "postgresql"
  MYSQL:
    ENABLED: false
  POSTGRESQL:
    ENABLED: true
    USERNAME: "postgres"
    PASSWORD: "password"
    HOST: "localhost"
    PORT: 5432
    DATABASE: "mydb"
    SCHEMA: "public"
  REDIS:
    HOST: "localhost"
    PORT: 6379
```

## 依赖要求

- Python >= 3.10
- SQLAlchemy >= 2.0.16
- PyMySQL >= 1.1.0 (MySQL)
- psycopg2 或 psycopg (PostgreSQL，需额外安装)

### 安装 PostgreSQL 驱动

```bash
pip install psycopg2-binary
# 或
pip install psycopg[binary]
```

## 向后兼容性

所有原有 API 保持兼容：
- `get_db()` 依赖注入函数
- `db_affair_alone` 和 `db_affair_multiple` 装饰器
- `init_db()` 初始化函数

## 最佳实践

### 1. 多表操作使用嵌套事务

```python
@db_affair_multiple
def complex_operation(db: Session, data):
    # 第一步：创建用户
    user = User(**data['user'])
    db.add(user)
    db.flush()
    
    # 第二步：创建订单（可能失败）
    try:
        with db.begin_nested():  # 保存点
            order = Order(user_id=user.id, **data['order'])
            db.add(order)
            # 如果这里失败，只回滚订单创建，用户创建仍然有效
    except Exception:
        # 处理错误或继续其他操作
        pass
    
    # 第三步：创建日志（总是执行）
    log = OperationLog(user_id=user.id, action="create")
    db.add(log)
```

### 2. 批量操作使用 execute_in_transaction

```python
from setting.database import db_client

def batch_insert(items):
    operations = [
        lambda session, item=item: session.add(Item(**item))
        for item in items
    ]
    
    try:
        db_client.execute_in_transaction(operations, rollback_on_error=True)
        return {"status": "success"}
    except Exception as e:
        return {"status": "failed", "error": str(e)}
```

### 3. 选择合适的数据库类型

- 需要复杂事务和 ACID 保证：选择 PostgreSQL
- 简单 CRUD 和读多写少：选择 MySQL
- 需要地理空间数据：选择 PostgreSQL + PostGIS

## 版本历史

- **v3.0.0**: 支持 PostgreSQL，添加嵌套事务，完善类型注解
- **v2.0.0**: 仅支持 MySQL，基础事务管理
