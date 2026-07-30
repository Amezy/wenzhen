# 智益康 - 智能健康问诊平台

> 基于 AI 大模型（通义千问）的智能健康问诊平台，采用**三端架构**，同时服务患者、医生、管理员。
>
> 版本：v3.10 ｜ 详细产品文档见 [`docs/PROJECT.md`](docs/PROJECT.md)（权威文档）

---

## 一、产品概览

| 端 | 载体 | 登录方式 | 布局 |
|----|------|----------|------|
| **患者端** | 微信小程序 | 微信授权一键登录 | 自定义 TabBar 底部导航 |
| **医生端** | 微信小程序（与患者端同一个小程序） | 微信登录 + 手机号/姓名绑定（需管理员授权） | 自定义 TabBar 角色切换 |
| **管理端** | H5 Web | 用户名 + 密码 | 左侧栏 Sidebar |

**核心能力**：AI 智能问诊（SSE 流式）、医生图文问诊、健康档案、看报告 / 查用药（AI 辅助）、科普文章、推荐问题、问题反馈、语音问诊（小程序端）、关怀模式、多小程序配置化的 LLM 管理与用量统计。

完整功能清单见 [`docs/PROJECT.md`](docs/PROJECT.md) 与 [`docs/REQUIREMENTS.md`](docs/REQUIREMENTS.md)。

---

## 二、技术栈

### 后端
- **框架**：FastAPI + Uvicorn / Gunicorn(UvicornWorker)
- **ORM**：SQLAlchemy 2.0（async）+ aiomysql / pymysql
- **迁移**：Alembic
- **校验**：Pydantic v2 + pydantic-settings
- **鉴权**：JWT（python-jose）+ bcrypt
- **大模型**：通义千问（DashScope OpenAI 兼容接口），可插拔 Provider
- **文件**：python-multipart（上传）、PyMuPDF（PDF 报告解析）
- **HTTP**：httpx（调用微信 / LLM）

### 前端
- **框架**：uni-app 3（Vue 3 + TypeScript + Vite 5）
- **状态**：Pinia
- **样式**：Sass（含关怀模式主题）
- **图标**：lucide-vue-next + 自定义 SvgIcon
- **编译目标**：`mp-weixin`（患者端 + 医生端）、`h5`（管理端）

### 部署
- 阿里云 ECS + Nginx（反向代理 + 静态托管）+ Supervisor（进程守护）+ MySQL 8.0

---

## 三、目录结构

```
wenzhen/
├── backend/                    # 后端（FastAPI）
│   ├── app/
│   │   ├── main.py             # 应用入口：中间件、路由挂载、/uploads 静态目录、/api/health
│   │   ├── core/               # 核心：config(配置) / database / security(JWT/密码) / exceptions
│   │   ├── api/                # 路由层（10 个 router，见下表）
│   │   ├── services/           # 业务逻辑层（与 api 一一对应 + llm/ 子包）
│   │   ├── models/             # SQLAlchemy 数据模型（11 张表）
│   │   ├── schemas/            # Pydantic 请求/响应模型
│   │   └── middleware/         # 日志中间件
│   ├── alembic/versions/       # 数据库迁移（001 → 016）
│   ├── scripts/                # 运维脚本（create_doctor.py 创建医生账号）
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/                   # 前端（uni-app）
│   └── src/
│       ├── main.ts             # 入口
│       ├── App.vue             # 根组件
│       ├── manifest.json       # uni-app 配置（含 mp-weixin AppID、微信同传插件）
│       ├── pages.json          # 页面路由 + TabBar 配置（36 个页面）
│       ├── pages/              # 页面（按端/功能分目录，见下表）
│       ├── components/         # 公共组件（消息气泡、输入栏、语音浮层、布局等）
│       ├── api/                # 接口封装（按业务域拆分 + request.ts 统一请求）
│       ├── stores/             # Pinia 状态（user / chat / session / health-profile）
│       ├── utils/              # 工具（constants / voice / storage / format / 文章内容）
│       ├── styles/             # 全局样式（含 _care-mode.scss 关怀模式）
│       ├── static/             # 静态资源
│       └── types/              # TS 类型
│
├── deploy/                     # 部署脚本与配置
│   ├── deploy-remote.sh        # 【本地执行】远程部署：构建→rsync→迁移→重启→健康检查
│   ├── deploy.sh               # 【服务器执行】git pull 版部署
│   ├── setup-ecs.sh            # ECS 初始化脚本
│   ├── nginx.conf              # Nginx 配置（监听 8080，反代 /api → 8000）
│   └── supervisor.conf         # Supervisor 进程守护配置
│
├── docs/                       # 项目文档
│   ├── PROJECT.md              # ⭐ 权威项目文档（产品+技术全景）
│   ├── ARCHITECTURE.md         # 架构说明
│   ├── REQUIREMENTS.md         # 需求清单
│   ├── DEPLOY.md               # 部署文档
│   ├── USER_MANUAL.md          # 操作手册
│   ├── QUOTATION.md            # 功能报价
│   └── *.pdf                   # 需求/报价/操作手册 PDF
│
├── docker-compose.yml          # 本地开发环境（MySQL + 后端热重载）
└── README.md                   # 本文件
```

---

## 四、后端模块速查

### 路由 ↔ 服务 ↔ 说明

| Router (`api/`) | Service (`services/`) | 职责 |
|-----------------|-----------------------|------|
| `auth` | `auth_service` / `wechat_service` | 微信登录（code2session）、管理员登录、JWT |
| `sessions` | `session_service` | AI 对话会话的增删改查 |
| `chat` | `chat_service` | AI 问诊多轮对话、SSE 流式输出 |
| `health_profile` | `health_profile_service` | 患者健康档案 |
| `article` | `article_service` | 科普文章浏览、点赞、编辑 |
| `admin` | `admin_service` | 管理端：患者/医生/管理员/文章/问题/反馈管理 |
| `doctor_portal` | `doctor_portal_service` / `doctor_service` | 医生端：问诊列表、回复、文章、资料 |
| `consultation` | `consultation_service` | 医生问诊会话（患者↔医生图文） |
| `suggested_question` | `suggested_question_service` | 推荐问题库（含 AI 批量生成） |
| `feedback` | `feedback_service` | 问题反馈提交与管理 |
| — | `llm_config_service` / `llm_usage_service` | **LLM 多配置管理 + 用量统计**（管理端配置模型/密钥，记录调用日志） |
| — | `llm/base.py` `llm/qwen.py` | LLM Provider 抽象 + 通义千问实现 |

`api/deps.py`：依赖注入（当前用户、DB Session、权限校验）。

### 数据模型（`models/`，11 张表）

`User`（用户，患者/医生底层同表，role=patient）、`Session`（AI 会话）、`Message`（消息）、`HealthProfile`（健康档案）、`DoctorProfile`（医生资料，身份识别用）、`Article` / `ArticleLike`（文章/点赞）、`SuggestedQuestion`（推荐问题）、`Feedback`（反馈）、`LLMConfig`（LLM 配置）、`LLMUsageLog`（LLM 用量日志）。

> ⚠️ 医生身份模型：`User.role` 始终为 `patient`，医生身份通过 `doctor_profiles` 表识别，不靠 role 字段。

### 数据库迁移

迁移文件位于 `backend/alembic/versions/`，当前最新为 `016_create_llm_tables`。执行：

```bash
cd backend && alembic upgrade head
```

---

## 五、前端页面地图（按端）

### 患者端（微信小程序）
`index`（启动/分发）、`login`（登录）、`patient-home`（患者主页）、`ai-clinic`（AI 门诊/助理主页）、`chat`（对话）、`sessions`（会话列表）、`history`（历史）、`health-profile`（健康档案 ×2）、`report`（看报告）、`medication`（查用药）、`articles`（科普文章 ×2）、`consultation`（医生问诊 ×4）、`feedback`（反馈 ×2）、`profile`（个人中心）

### 医生端（微信小程序）
`doctor/*`（医生主页/资料等 ×5）、`doctor-portal/*`（问诊列表、问诊详情、文章列表、文章编辑、资料 ×5）

### 管理端（H5 Web，13 个页面）
`admin/index`（首页）、`dashboard`（数据仪表盘）、`patients`（患者管理）、`patient-detail`、`patient-sessions`、`session-messages`、`doctors`（医生管理）、`admins`（管理员管理）、`articles`（文章管理）、`questions`（推荐问题管理）、`feedback`（反馈管理）、`llm-config`（**LLM 配置**）、`profile`（个人资料）

---

## 六、本地开发

### 1. 后端 + 数据库（Docker Compose）

```bash
# 启动 MySQL(:3306) + 后端(:8000，热重载)
docker compose up -d

# 首次需在 backend/.env 配置 LLM_API_KEY、WECHAT_APP_ID/SECRET 等
# 迁移会随容器启动执行；也可手动：
docker compose exec backend alembic upgrade head
```

不使用 Docker 时（本机 Python 环境）：

```bash
cd backend
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- 健康检查：`GET http://localhost:8000/api/health` → `{"status":"ok"}`
- API 文档：`http://localhost:8000/docs`

### 2. 前端

```bash
cd frontend
npm install

npm run dev:h5          # 管理端 / H5 调试
npm run dev:mp-weixin   # 患者端+医生端，用微信开发者工具打开 dist/dev/mp-weixin
```

前端接口地址在 `frontend/src/utils/constants.ts` 的 `API_BASE_URL` 配置。

---

## 七、环境变量（`backend/.env`）

| 变量 | 说明 | 默认 |
|------|------|------|
| `DATABASE_URL` | MySQL 连接串（async） | `mysql+aiomysql://root:wenzheng123@localhost:3306/wenzheng` |
| `JWT_SECRET_KEY` | JWT 密钥（生产必须改） | — |
| `JWT_EXPIRE_MINUTES` | Token 有效期（分钟） | 10080（7 天） |
| `WECHAT_APP_ID` / `WECHAT_APP_SECRET` | 微信小程序凭据 | — |
| `LLM_PROVIDER` | 大模型提供方 | `qwen` |
| `LLM_API_KEY` | 大模型密钥 | — |
| `LLM_API_BASE` | 大模型接口地址 | DashScope 兼容地址 |
| `LLM_MODEL` / `LLM_VISION_MODEL` | 文本/多模态模型 | `qwen-plus` / `qwen-vl-plus` |
| `UPLOAD_DIR` | 上传文件目录 | `/opt/app/wenzheng-app/uploads` |

> `.env` 已加入 `.gitignore`，不会入库。

---

## 八、构建与部署

### 生产环境（阿里云 ECS）

| 项 | 值 |
|----|----|
| 服务器 | `121.40.80.98` |
| 部署目录 | `/opt/app/wenzheng-app` |
| 前端访问 | `http://121.40.80.98:8080/` |
| Nginx | 监听 `:8080`，`/api` 反代到 `127.0.0.1:8000` |
| 后端 | Gunicorn（2 worker，UvicornWorker）:8000，Supervisor 守护 `wenzheng-backend` |
| 数据库 | MySQL 8.0（本地 :3306） |

### 一键远程部署（本地执行）

```bash
# 完整部署（构建前端 H5 → rsync 全量 → 迁移 → 重启后端 → 同步 nginx → 健康检查）
bash deploy/deploy-remote.sh

# 常用选项
bash deploy/deploy-remote.sh --frontend-only   # 仅前端
bash deploy/deploy-remote.sh --backend-only    # 仅后端
bash deploy/deploy-remote.sh --skip-build       # 跳过前端构建
```

rsync 会保护 `.env`、`venv`、`uploads`、`.git`（已在脚本 exclude 中）。

> 注意事项：
> - 微信小程序**正式发布**要求 `https` + 已备案域名 + 443 端口，当前 `constants.ts` 的 `http://IP:8080` 仅供开发/体验。
> - 前端小程序包需在本地构建后，用微信开发者工具上传到对应小程序账号。

详细部署说明见 [`docs/DEPLOY.md`](docs/DEPLOY.md)。

---

## 九、文档索引

| 文档 | 内容 |
|------|------|
| [`docs/PROJECT.md`](docs/PROJECT.md) | ⭐ 权威项目文档（产品 + 技术全景） |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | 系统架构说明 |
| [`docs/REQUIREMENTS.md`](docs/REQUIREMENTS.md) | 功能需求清单 |
| [`docs/DEPLOY.md`](docs/DEPLOY.md) | 部署运维文档 |
| [`docs/USER_MANUAL.md`](docs/USER_MANUAL.md) | 用户操作手册 |
| [`docs/QUOTATION.md`](docs/QUOTATION.md) | 功能报价 |
