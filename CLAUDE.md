# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 仓库结构

本仓库包含两个互不相关的部分:

- **`api/`** —— 真正的项目:一个可私有化部署的通用 AI Agent("通用智能体")FastAPI 后端。**绝大多数工作都在这里。** 下文所有命令均假设已先 `cd api`。
- **`learn/`** —— 独立的教学脚本(编号 `3_x_*.py`、`4_x_*.py`),用于练习 LLM API、ReAct Agent、FastAPI 基础。每个文件可单独运行,与后端无关。

代码、注释、文档字符串均使用中文,编辑时请保持一致。

## 常用命令(在 `api/` 目录下执行)

项目使用 **uv**(而非 pip/poetry)管理,Python 版本为 **3.14**。

```bash
uv sync                          # 安装全部依赖(含 dev 组)
uv run pytest                    # 运行测试套件(配置在 pyproject.toml)
uv run pytest tests/test_env_config.py::TestEnvConfig::test_env_variable  # 运行单个测试
uv run uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload           # 启动开发服务器
uv run alembic revision --autogenerate -m "msg"   # 生成迁移
uv run alembic upgrade head                        # 应用迁移
```

注意:`dev.sh`/`run.sh` 里写的是 `uvicorn main:app`,但 ASGI 应用实际位于 **`app.main:app`**,请使用该模块路径。

## 架构

`api/app/` 下采用 DDD 分层架构,依赖方向向内(interfaces → application → domain ← infrastructure):

- **`interfaces/`** —— HTTP 边界层。`endpoints/` 存放各路由;`routes.py` 通过 `create_api_routes()` 聚合所有路由,`main.py` 将其挂载到 `/api` 前缀下。`errors/exception_handlers.py` 把异常统一转换为响应结构。`schemas/base.py` 定义统一响应体 `Response[T]`(含 `code`/`msg`/`data` 及 `.success()`/`.fail()` 辅助方法)。
- **`application/`** —— 用例 / 服务层。`errors/exceptions.py` 定义 `AppException` 异常体系(`BadRequestError`、`NotFoundError`、`ValidateError` 等),每个异常携带 HTTP `code`/`status_code` 与消息,由异常处理器转换成 JSON。
- **`domain/`** —— 纯抽象层。`domain/external/storage.py` 中的 `ObjectStorage` 是所有存储后端必须实现的抽象端口(Port)。
- **`infrastructure/`** —— 具体适配器:`storage/`(postgres、redis、cos、rustfs)、`models/`(SQLAlchemy ORM)、`logging/`。

### 横切关注点(贯穿全局的约定)

- **基于 `@lru_cache` 的单例**:`get_settings()`、`get_postgres()`、`get_redis()`、`get_storage()` 各返回一个被缓存的单例。这是项目的依赖注入机制 —— 请调用这些工厂方法,而不要自行构造实例。
- **生命周期托管资源**:`app/main.py` 的 `lifespan()` 在启动时对 redis、postgres、storage 调用 `.init()`,在关闭时调用 `.shutdown()`。新增外部资源应遵循同样的 `init()/shutdown()` 约定,并接入 `lifespan`。
- **可插拔对象存储**:`infrastructure/storage/__init__.py` 中的 `_STORAGE_PROVIDERS` 注册表将配置项 `STORAGE_PROVIDER`(`cos` | `rustfs`)映射到实现类,`get_storage()` 在运行时按配置选取。新增 S3 兼容后端时,实现 `ObjectStorage` 并在此登记即可。
- **异步数据库会话**:应用使用 `postgresql+asyncpg`。`storage/postgres.py` 中的 `get_db_session()` 是 FastAPI 依赖,产出带"出错回滚"的 `AsyncSession`。Postgres 的 `init()` 还会安装 `uuid-ossp` 扩展。

### 配置

`core/config.py` 中的 `Settings`(pydantic-settings)从 `api/.env` 或环境变量加载。`.env` 保存密钥(API key、数据库 / redis / 存储凭证),已被 gitignore。关键配置项:`SQLALCHEMY_DATABASE_URI`、`STORAGE_PROVIDER`,以及 `COS_*` / `RUSTFS_*` 配置块。

### 数据库迁移(Alembic 注意事项)

Alembic 配置(`alembic.ini` + `alembic/env.py`)**与应用运行时的数据库配置相互独立**:`alembic.ini` 中硬编码了自己的 `sqlalchemy.url`,使用**同步的 `psycopg2`** 驱动(而非 asyncpg);而运行中的应用从 `.env` 读取 `SQLALCHEMY_DATABASE_URI`,使用 asyncpg。需保证两者指向同一个数据库。`env.py` 基于 `app.infrastructure.models.Base.metadata` 做自动生成,因此**任何新增的 ORM 模型都必须在 `infrastructure/models/__init__.py` 中导入**,才能被迁移识别。
