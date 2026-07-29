# 智益康 - 部署文档

## 架构总览

```
┌──────────────┐     ┌────────────────────────────────────────────┐
│  本地开发机    │     │          ECS 服务器 (121.40.80.98)          │
│              │     │                                            │
│  frontend/   │rsync│  Nginx (:8080)                             │
│  backend/    │────→│    ├─ /          → 前端 H5 静态文件          │
│              │     │    ├─ /api/      → 后端 FastAPI (:8000)     │
│              │     │    ├─ /api/chat/ → SSE 流式（禁缓冲）        │
│              │     │    └─ /uploads/  → 用户上传文件              │
│              │     │                                            │
│              │     │  Supervisor                                │
│              │     │    └─ wenzheng-backend (gunicorn+uvicorn)   │
│              │     │                                            │
│              │     │  MySQL 8.0 (wenzheng)                      │
│              │     └────────────────────────────────────────────┘
└──────────────┘
```

## 服务器信息

| 项目 | 值 |
|------|-----|
| 服务器 IP | 121.40.80.98 |
| SSH 端口 | 22 |
| 用户 | root |
| 应用目录 | `/opt/app/wenzheng-app/` |
| Python 虚拟环境 | `/opt/app/wenzheng-app/venv/` |
| Nginx 端口 | 8080（对外） |
| 后端端口 | 8000（内部，Supervisor 管理） |
| 数据库 | MySQL 8.0，库名 `wenzheng` |
| 日志目录 | `/var/log/wenzheng/` |
| 备份目录 | `/opt/app/dev/backups/` |

## 目录结构（服务器）

```
/opt/app/wenzheng-app/
├── backend/                 # FastAPI 后端代码
│   ├── app/                 # 应用主目录
│   │   ├── main.py          # 入口文件
│   │   ├── api/             # API 路由
│   │   ├── models/          # ORM 模型
│   │   ├── schemas/         # Pydantic 数据模型
│   │   ├── services/        # 业务逻辑
│   │   └── core/            # 配置、数据库、安全
│   ├── alembic/             # 数据库迁移
│   ├── .env                 # 环境变量（服务器专有，不随代码同步）
│   └── requirements.txt     # Python 依赖
├── frontend/
│   ├── dist/build/h5/       # H5 构建产物（Nginx 直接服务）
│   └── src/                 # 前端源码
├── deploy/                  # 部署脚本与配置
│   ├── deploy-remote.sh     # 远程部署脚本（本地执行）
│   ├── deploy.sh            # 服务器端部署脚本（需 git pull，已弃用）
│   ├── setup-ecs.sh         # 服务器初始化脚本（仅执行一次）
│   ├── nginx.conf           # Nginx 配置
│   └── supervisor.conf      # Supervisor 配置
├── uploads/                 # 用户上传文件（持久化，不随部署覆盖）
└── venv/                    # Python 虚拟环境（不随部署覆盖）
```

---

## 首次部署（服务器初始化）

> 仅在新服务器上执行一次。

### 1. 上传代码到服务器

```bash
# 本地执行
rsync -avz --exclude='node_modules' --exclude='.git' \
  ./ root@121.40.80.98:/opt/app/wenzheng-app/
```

### 2. SSH 登录服务器执行初始化

```bash
ssh root@121.40.80.98
cd /opt/app/wenzheng-app
bash deploy/setup-ecs.sh
```

初始化脚本会完成：
- 安装系统依赖（Python 3.11、Nginx、Supervisor、MySQL）
- 创建 Python 虚拟环境并安装依赖
- 创建 MySQL 数据库
- 部署 Nginx / Supervisor 配置
- 执行数据库迁移
- 创建管理员账号

### 3. 配置后端环境变量

```bash
vi /opt/app/wenzheng-app/backend/.env
```

关键配置项：
```env
DATABASE_URL=mysql+aiomysql://root:wenzheng123@localhost:3306/wenzheng
JWT_SECRET_KEY=<自定义密钥>
WECHAT_APP_ID=<微信小程序 AppID>
WECHAT_APP_SECRET=<微信小程序 AppSecret>
LLM_API_KEY=<大模型 API Key>
UPLOAD_DIR=/opt/app/wenzheng-app/uploads
```

---

## 日常部署

> 服务器无法访问 GitHub，采用本地构建 + rsync 同步方式。

### 方式一：使用部署脚本（推荐）

```bash
# 全量部署（构建前端 + 同步 + 迁移 + 重启）
bash deploy/deploy-remote.sh

# 跳过前端构建（前端无改动）
bash deploy/deploy-remote.sh --skip-build

# 仅部署后端（前端无改动）
bash deploy/deploy-remote.sh --backend-only

# 仅部署前端（后端无改动）
bash deploy/deploy-remote.sh --frontend-only
```

### 方式二：手动部署

```bash
# 1. 构建前端（如有前端改动）
cd frontend && npm run build:h5

# 2. 同步文件到服务器
rsync -az --delete \
  --exclude={node_modules,.git,__pycache__,'*.pyc',frontend/dist/dev,frontend/dist/build/mp-weixin,backend/.env,uploads,venv} \
  ./ root@121.40.80.98:/opt/app/wenzheng-app/

# 3. SSH 到服务器执行迁移和重启
ssh root@121.40.80.98 << 'EOF'
cd /opt/app/wenzheng-app/backend
source ../venv/bin/activate
PYTHONPATH=/opt/app/wenzheng-app/backend alembic upgrade head
supervisorctl restart wenzheng-backend
nginx -t && nginx -s reload
sleep 3
curl -sf http://127.0.0.1:8080/api/health
EOF
```

---

## 部署流程详解

```
本地构建前端 H5
       │
       ▼
rsync 同步到服务器（排除 node_modules/.git/.env/uploads/venv）
       │
       ▼
Alembic 数据库迁移（PYTHONPATH 需设置为 backend 目录）
       │
       ▼
Supervisor 重启后端（supervisorctl restart wenzheng-backend）
       │
       ▼
Nginx 重载配置（nginx -t && nginx -s reload）
       │
       ▼
健康检查（curl http://127.0.0.1:8080/api/health → {"status":"ok"}）
```

### rsync 排除项说明

| 排除项 | 原因 |
|--------|------|
| `node_modules` | 仅本地构建使用，服务器不需要 |
| `.git` | 版本控制目录，服务器不需要 |
| `__pycache__` / `*.pyc` | Python 编译缓存 |
| `frontend/dist/dev` | 开发构建产物 |
| `frontend/dist/build/mp-weixin` | 微信小程序产物（通过微信开发者工具上传） |
| `backend/.env` | 服务器环境变量文件，避免被覆盖 |
| `uploads` | 用户上传文件，持久化数据 |
| `venv` | Python 虚拟环境，服务器独立管理 |

---

## 数据库迁移

### 创建新迁移

```bash
cd backend
PYTHONPATH=. alembic revision -m "描述信息"
```

### 注意事项

- `down_revision` 必须与上一个迁移的 `revision` 值**完全匹配**
- 例如上一个 revision 是 `"004_three_portal"`，则 `down_revision = "004_three_portal"`，而非 `"004"`
- 迁移运行需设置 `PYTHONPATH=/opt/app/wenzheng-app/backend`

### 查看迁移状态

```bash
ssh root@121.40.80.98 \
  "cd /opt/app/wenzheng-app/backend && source ../venv/bin/activate && PYTHONPATH=. alembic current"
```

---

## 服务管理

### 后端服务

```bash
# 查看状态
supervisorctl status wenzheng-backend

# 重启
supervisorctl restart wenzheng-backend

# 查看日志
tail -f /var/log/wenzheng/backend-error.log     # 错误日志
tail -f /var/log/wenzheng/backend-access.log    # 访问日志
```

### Nginx

```bash
# 测试配置
nginx -t

# 重载
nginx -s reload

# 配置文件位置
/etc/nginx/sites-available/wenzheng
```

### 健康检查

```bash
curl http://127.0.0.1:8080/api/health
# 预期返回: {"status":"ok"}
```

---

## Nginx 配置要点

| 路径 | 处理方式 | 说明 |
|------|---------|------|
| `/` | 静态文件 | 前端 H5，SPA fallback 到 index.html |
| `/api/` | 反代 → :8000 | 通用 API，超时 300s |
| `/api/chat/` | 反代 → :8000 | SSE 流式接口，禁用缓冲，超时 600s |
| `/uploads/` | 静态文件 | 用户上传，缓存 30 天 |
| `/health` | 反代 → :8000 | 健康检查 |

---

## Supervisor 配置要点

```ini
[program:wenzheng-backend]
command=gunicorn app.main:app -w 2 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000 --timeout 300
directory=/opt/app/wenzheng-app/backend
environment=PATH="/opt/app/wenzheng-app/venv/bin",PYTHONPATH="/opt/app/wenzheng-app/backend"
autostart=true
autorestart=true
```

---

## 微信小程序发布

微信小程序不通过服务器部署，流程如下：

```bash
# 1. 本地构建
cd frontend && npm run build:mp-weixin

# 2. 用微信开发者工具打开 frontend/dist/build/mp-weixin/
# 3. 点击"上传"提交到微信后台
# 4. 登录微信公众平台提交审核
```

**注意**：小程序包体积限制 2MB，静态图片需提前压缩。

---

## 故障排查

### 后端启动失败

```bash
# 查看详细错误
tail -50 /var/log/wenzheng/backend-error.log

# 手动启动测试
cd /opt/app/wenzheng-app/backend
source ../venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 迁移失败

```bash
# 查看当前迁移版本
PYTHONPATH=. alembic current

# 查看迁移历史
PYTHONPATH=. alembic history

# 常见错误：KeyError → down_revision 与上一个 revision ID 不匹配
```

### Nginx 502

```bash
# 检查后端是否在运行
supervisorctl status wenzheng-backend

# 检查 8000 端口
ss -tuln | grep 8000
```

### 数据库连接失败

```bash
# 检查 MySQL 状态
systemctl status mysql

# 检查 .env 中 DATABASE_URL 配置
cat /opt/app/wenzheng-app/backend/.env | grep DATABASE_URL
```
