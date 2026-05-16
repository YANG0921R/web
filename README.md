# 收题本 - 智能题目收集系统

一个功能完整的智能题目收集与管理系统，支持 OCR 识别、刷题练习、数据统计和 PDF 导出。

## 技术栈

| 层次 | 技术 |
|------|------|
| 后端框架 | FastAPI (Python 3.11+) |
| 数据库 | SQLite + SQLAlchemy ORM |
| 数据库迁移 | Alembic |
| OCR | pytesseract (Tesseract OCR) |
| PDF 导出 | ReportLab |
| 前端 | React 18 + TypeScript + Vite 5 |
| UI 组件库 | Ant Design 5 |
| 路由 | React Router v6 |
| HTTP 客户端 | Axios |
| 容器化 | Docker + Docker Compose |

## 本地开发

### 前置要求

- Python 3.11+
- Node.js 18+
- Tesseract OCR（可选，用于 OCR 识别功能）

### 后端

```bash
# 1. 进入后端目录
cd backend

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置环境变量
cp .env.example .env

# 4. 运行数据库迁移
alembic upgrade head

# 5. 启动开发服务（热重载）
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端运行在 **http://localhost:8000**，API 文档位于 **http://localhost:8000/docs**。

### 前端

```bash
# 1. 进入前端目录
cd frontend

# 2. 安装依赖
npm install

# 3. 启动开发服务（热重载）
npm run dev
```

前端运行在 **http://localhost:5173**，已配置代理转发 `/api` 和 `/uploads` 请求到后端。

### 生产构建

```bash
cd frontend
npm run build
```

构建产物输出到 `frontend/dist/` 目录。

## Docker 部署

项目支持通过 Docker Compose 一键部署后端服务（含 Tesseract OCR）。

### 一键启动

```bash
# 启动所有服务
docker compose up -d

# 查看运行状态
docker compose ps

# 查看日志
docker compose logs -f
```

### 停止与清理

```bash
# 停止服务
docker compose down

# 停止服务并删除数据卷
docker compose down -v
```

### 重新构建

```bash
# 修改代码后重新构建镜像并启动
docker compose up -d --build
```

### 访问地址

| 服务 | 地址 |
|------|------|
| API 服务 | http://localhost:8000 |
| API 文档 (Swagger) | http://localhost:8000/docs |
| API 文档 (ReDoc) | http://localhost:8000/redoc |
| 前端应用 | 需要单独构建并部署前端静态文件 |

> 注意：Docker Compose 默认只部署后端服务。前端需要单独构建后部署到 Web 服务器，或通过 `npm run dev` 在本地开发时访问。

### 数据持久化

Docker Compose 配置了数据卷挂载，数据不会随容器删除而丢失：

| 挂载路径 | 说明 |
|----------|------|
| `./data` | SQLite 数据库文件 |
| `./uploads` | 用户上传的图片文件 |

## 项目结构

```
智能题目收集系统/
├── backend/                        # 后端 (FastAPI)
│   ├── app/
│   │   ├── api/                    # API 路由和依赖注入
│   │   │   ├── deps.py
│   │   │   └── routes.py
│   │   ├── models/                 # SQLAlchemy ORM 模型
│   │   │   └── question.py
│   │   ├── repositories/           # 数据访问层 (Repository 模式)
│   │   │   └── question_repository.py
│   │   ├── schemas/                # Pydantic 数据校验
│   │   │   ├── common.py
│   │   │   └── question.py
│   │   ├── services/               # 业务逻辑层 (Service 模式)
│   │   │   └── question_service.py
│   │   ├── utils/
│   │   │   └── ocr.py              # OCR 识别与文本解析
│   │   ├── config.py               # 环境变量配置
│   │   ├── database.py             # 数据库连接管理
│   │   ├── exceptions.py           # 自定义异常
│   │   ├── exception_handlers.py
│   │   ├── logging.py              # 日志配置
│   │   ├── middleware.py           # 请求日志中间件
│   │   └── main.py                 # FastAPI 应用入口
│   ├── alembic/                    # 数据库迁移
│   │   ├── versions/               # 迁移脚本
│   │   └── env.py
│   ├── data/                       # SQLite 数据库文件
│   │   └── questions.db
│   ├── scripts/
│   │   └── migrate_from_localstorage.py
│   ├── requirements.txt
│   ├── pyproject.toml
│   ├── Dockerfile
│   └── .env.example
├── frontend/                       # 前端 (React + Vite)
│   ├── src/
│   │   ├── components/
│   │   │   └── AppLayout.tsx       # 应用布局组件
│   │   ├── pages/
│   │   │   ├── BankPage.tsx        # 题库页面
│   │   │   ├── CollectPage.tsx     # 题目收集页面
│   │   │   ├── HomePage.tsx        # 首页
│   │   │   ├── PracticePage.tsx    # 练习页面
│   │   │   ├── ReviewPage.tsx      # 复习页面
│   │   │   └── StatsPage.tsx       # 统计页面
│   │   ├── services/
│   │   │   └── api.ts              # Axios API 封装
│   │   ├── types/
│   │   │   └── index.ts            # TypeScript 类型定义
│   │   ├── App.tsx                 # React 根组件
│   │   ├── main.tsx                # 入口文件
│   │   └── vite-env.d.ts
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## API 接口

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/health` | GET | 健康检查 |
| `/api/questions` | GET | 题目列表（支持分页/筛选/搜索） |
| `/api/questions` | POST | 创建题目 |
| `/api/questions/{id}` | GET | 获取题目详情 |
| `/api/questions/{id}` | PUT | 更新题目 |
| `/api/questions/{id}` | DELETE | 删除题目 |
| `/api/questions/{id}/wrong` | PATCH | 切换错题标记 |
| `/api/questions/{id}/mastery` | PATCH | 更新掌握度 |
| `/api/categories` | GET | 分类列表 |
| `/api/categories` | POST | 创建分类 |
| `/api/categories/{name}` | DELETE | 删除分类 |
| `/api/practice/generate` | POST | 生成组卷 |
| `/api/practice/submit` | POST | 提交答题结果 |
| `/api/stats/overview` | GET | 统计数据概览 |
| `/api/stats/distribution` | GET | 分布数据 |
| `/api/ocr/recognize` | POST | OCR 图片识别 |
| `/api/ocr/parse` | POST | 解析识别文本 |
| `/api/export/pdf` | GET | 导出 PDF |

## OCR 功能

系统使用 Tesseract OCR 进行图片文字识别，支持中英文混合识别。

```bash
# 安装 Tesseract OCR 引擎
# Ubuntu/Debian:
sudo apt install tesseract-ocr tesseract-ocr-chi-sim tesseract-ocr-eng

# macOS:
brew install tesseract tesseract-lang

# Windows:
# 从 https://github.com/UB-Mannheim/tesseract/wiki 下载安装包
# 安装时勾选 Chinese (Simplified) 语言包
```

环境变量 `OCR_LANGUAGE` 可配置识别语言（默认：`chi_sim+eng`）。

> 使用 Docker 部署时已包含 Tesseract OCR，无需额外安装。

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DATABASE_URL` | 数据库连接 URL | `sqlite:///./data/questions.db` |
| `OCR_LANGUAGE` | OCR 识别语言 | `chi_sim+eng` |
| `UPLOAD_DIR` | 上传文件目录 | `./uploads` |
| `SERVER_HOST` | 服务监听地址 | `0.0.0.0` |
| `SERVER_PORT` | 服务端口 | `8000` |
| `LOG_LEVEL` | 日志级别 | `INFO` |
| `CORS_ORIGINS` | 跨域白名单 | `http://localhost:5173,http://localhost:3000` |
| `MAX_UPLOAD_SIZE_MB` | 上传文件大小限制 (MB) | `10` |
| `ALLOWED_UPLOAD_TYPES` | 允许的上传 MIME 类型 | `image/jpeg,image/png,image/webp` |

## 数据迁移

从浏览器 localStorage 迁移数据到 SQLite：

```bash
cd backend
python scripts/migrate_from_localstorage.py [json_file_path]
```

## 测试

```bash
cd backend
pip install pytest pytest-cov httpx
pytest --cov=app
```
