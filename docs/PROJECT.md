# 智慢康 - 智能慢性病康复问诊平台

> 项目文档 v2.1.0 | 更新时间: 2026-03-12

---

## 一、项目概述

### 1.1 项目简介

**智慢康** 是一款基于 AI 大模型的智能慢性病康复问诊微信小程序。系统采用**双角色架构**，同时服务于患者和医生：

- **患者端**：微信登录 → 建立健康档案 → AI 智能问诊 → 历史记录查看
- **医生端**：账号密码登录 → 查看患者列表 → 查看患者健康档案和问诊记录

单小程序通过自定义 TabBar 实现角色切换导航，患者端 4 个 Tab，医生端 2 个 Tab。

### 1.2 核心功能

| 功能 | 角色 | 说明 |
|------|------|------|
| 微信登录 | 患者 | 微信授权一键登录，无需注册 |
| 医生登录 | 医生 | 登录页点击 Logo 5次触发隐藏入口，账号+密码登录 |
| 智能问诊 | 患者 | 基于通义千问大模型的多轮对话问诊 |
| 流式回答 | 患者 | SSE 实时流式输出，打字机效果 |
| 会话管理 | 患者 | 支持创建、删除、切换多个对话 |
| 历史记录 | 患者 | 完整保存对话历史，独立入口随时回看 |
| 健康档案 | 患者 | 填写体型数据、健康数据、就医资料、生活信息 |
| 患者管理 | 医生 | 查看所有患者列表、健康档案、问诊记录 |
| Markdown 渲染 | 患者 | AI 回答支持 Markdown 格式化显示 |

### 1.3 技术栈

| 层级 | 技术 | 版本 |
|------|------|------|
| 前端框架 | Vue 3 + TypeScript + uni-app | Vue 3.4 / uni-app 3.0 |
| 状态管理 | Pinia | 2.1 |
| 构建工具 | Vite | 5.0 |
| 样式 | SCSS | - |
| 后端框架 | FastAPI (Python, async) | 0.104+ |
| ORM | SQLAlchemy (async) | 2.0+ |
| 数据库 | MySQL | 8.0 |
| 数据库迁移 | Alembic | 1.12+ |
| 认证 | JWT (python-jose) + bcrypt 密码哈希 | - |
| HTTP 客户端 | httpx (async) | 0.25+ |
| LLM | 阿里通义千问 (DashScope API) | qwen-plus |
| Web 服务器 | Nginx | - |
| 进程管理 | Supervisor | - |
| 容器化 | Docker + Docker Compose | - |

### 1.4 角色与权限

| 角色 | 登录方式 | 功能范围 | TabBar |
|------|----------|----------|--------|
| 患者 (patient) | 微信一键登录 | 问诊、健康档案、历史记录、个人中心 | 首页 \| 问诊 \| 档案 \| 我的 |
| 医生 (doctor) | 账号密码（隐藏入口） | 患者列表、患者档案查看、问诊记录查看 | 患者管理 \| 我的 |

---

## 二、系统架构

### 2.1 整体架构图

```
┌──────────────────────────────────────────────────────┐
│                    用户终端                            │
│  ┌─────────────────┐    ┌─────────────────────────┐  │
│  │  微信小程序       │    │  H5 浏览器 (开发调试)     │  │
│  │  (正式使用)       │    │  http://IP:5173          │  │
│  └────────┬────────┘    └────────────┬────────────┘  │
└───────────┼──────────────────────────┼───────────────┘
            │                          │
            │     HTTP / SSE 请求       │
            ▼                          ▼
┌──────────────────────────────────────────────────────┐
│              阿里云 ECS (121.40.80.98)                │
│                                                      │
│  ┌────────────────────────────────────────────────┐  │
│  │  Nginx (端口 8080)                              │  │
│  │  ├── /api/*        → 反向代理到后端 :8000        │  │
│  │  ├── /api/chat/*   → SSE 特殊配置（关闭缓冲）    │  │
│  │  └── /health       → 健康检查                    │  │
│  └──────────────────────┬─────────────────────────┘  │
│                         │                            │
│  ┌──────────────────────▼─────────────────────────┐  │
│  │  FastAPI 后端 (端口 8000)                        │  │
│  │  ├── 认证模块 (WeChat OAuth + JWT + bcrypt)      │  │
│  │  ├── 会话管理 (CRUD)                             │  │
│  │  ├── 聊天服务 (SSE 流式)                         │  │
│  │  ├── 健康档案 (CRUD)                             │  │
│  │  ├── 医生端 API (患者管理)                        │  │
│  │  └── LLM 集成 (通义千问)                         │  │
│  └──────────────────────┬─────────────────────────┘  │
│                         │                            │
│  ┌──────────────────────▼─────────────────────────┐  │
│  │  MySQL 8.0 (端口 3306)                          │  │
│  │  ├── users            用户表（含角色、密码字段）   │  │
│  │  ├── sessions         会话表                     │  │
│  │  ├── messages          消息表                     │  │
│  │  └── health_profiles  健康档案表                  │  │
│  └────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────┘
            │
            │  HTTPS 请求
            ▼
┌──────────────────────────────────────────────────────┐
│  阿里 DashScope API                                  │
│  通义千问 (qwen-plus) 大语言模型                       │
│  流式输出 (SSE)                                       │
└──────────────────────────────────────────────────────┘
```

### 2.2 前端架构

```
frontend/src/
├── main.ts                    # 应用入口，创建 Vue 实例 + Pinia
├── App.vue                    # 根组件，初始化用户状态，全局样式
├── pages.json                 # 页面路由配置（无原生 TabBar）
├── manifest.json              # 小程序配置（AppID、平台参数）
├── uni.scss                   # 全局 SCSS 变量（颜色、字号、间距）
│
├── pages/                     # 页面
│   ├── login/login.vue        # 登录页 - 微信授权 + 医生隐藏登录入口
│   ├── index/index.vue        # 旧首页（重定向到 patient-home）
│   ├── patient-home/          # [新] 患者首页
│   │   └── patient-home.vue   #   健康概览、快捷入口、最近问诊
│   ├── sessions/              # [新] 问诊记录
│   │   └── sessions.vue       #   独立会话列表入口
│   ├── health-profile/        # [新] 健康档案
│   │   ├── index.vue          #   档案查看（分区展示）
│   │   └── edit.vue           #   档案编辑（表单页）
│   ├── chat/chat.vue          # 对话页 - 核心聊天界面
│   ├── profile/profile.vue    # 我的 - 个人信息设置
│   └── doctor/                # [新] 医生端
│       ├── index/index.vue    #   路由中转页
│       ├── patients/          #   患者列表
│       │   └── patients.vue   #     分页列表、搜索
│       ├── patient-detail/    #   患者详情
│       │   └── patient-detail.vue  # 健康档案 + 问诊记录 Tab
│       └── profile/           #   医生个人页
│           └── profile.vue    #     医生信息、退出登录
│
├── components/                # 组件
│   ├── CustomTabBar.vue       # [新] 自定义 TabBar（角色感知）
│   ├── MessageBubble.vue      # 消息气泡（用户/AI 不同样式）
│   ├── InputBar.vue           # 输入框 + 发送按钮
│   ├── SessionCard.vue        # 会话卡片（支持滑动删除）
│   ├── StreamingText.vue      # 流式文本动画（打字机效果）
│   ├── LoadingDots.vue        # 加载动画（三个跳动圆点）
│   ├── MarkdownRender.vue     # Markdown 渲染（标题/粗体/代码块/列表）
│   └── EmptyState.vue         # 空状态提示
│
├── stores/                    # Pinia 状态管理
│   ├── user.ts                # 用户状态（含角色、医生登录）
│   ├── session.ts             # 会话状态（CRUD、分页）
│   ├── chat.ts                # 聊天状态（消息列表、流式收发）
│   └── health-profile.ts     # [新] 健康档案状态
│
├── api/                       # API 调用层
│   ├── request.ts             # HTTP 封装（Bearer token 注入、401 拦截）
│   ├── auth.ts                # 认证接口
│   ├── session.ts             # 会话接口
│   ├── chat.ts                # 聊天接口（SSE 流式）
│   ├── doctor.ts              # [新] 医生端接口
│   └── health-profile.ts     # [新] 健康档案接口
│
├── types/                     # TypeScript 类型定义
│   ├── user.d.ts              # 含 role 字段
│   ├── session.d.ts
│   ├── message.d.ts
│   ├── api.d.ts
│   └── health-profile.d.ts   # [新] 健康档案类型
│
├── utils/                     # 工具函数
│   ├── constants.ts           # 常量（API 地址、APP 名称）
│   ├── storage.ts             # 本地存储封装
│   └── format.ts              # 日期/文本格式化
│
└── static/                    # 静态资源
    ├── logo.png               # 应用 Logo（200x200px, ~56KB）
    ├── mascot.png             # 吉祥物图片（400x383px, ~158KB）
    ├── 999.jpg                # 药品示例图（medication 页面）
    ├── tab-home.png            # TabBar 首页图标
    ├── tab-home-active.png
    ├── tab-user.png            # TabBar 我的图标
    └── tab-user-active.png
```

### 2.3 后端架构

```
backend/
├── app/
│   ├── main.py                    # FastAPI 应用入口，中间件注册，路由挂载
│   │
│   ├── core/                      # 核心模块
│   │   ├── config.py              # 配置管理（从 .env 加载）
│   │   ├── database.py            # 数据库连接（SQLAlchemy async engine）
│   │   ├── security.py            # JWT + 密码哈希（bcrypt）
│   │   └── exceptions.py          # 自定义异常 + 全局异常处理器
│   │
│   ├── api/                       # API 路由层
│   │   ├── deps.py                # 依赖注入（JWT 认证 + 角色检查）
│   │   ├── auth.py                # /api/auth/*  认证接口（含医生登录）
│   │   ├── sessions.py            # /api/sessions/*  会话接口
│   │   ├── chat.py                # /api/chat/*  聊天接口
│   │   ├── health_profile.py     # [新] /api/health-profile  健康档案
│   │   └── doctor.py             # [新] /api/doctor/*  医生端接口
│   │
│   ├── models/                    # ORM 数据模型
│   │   ├── __init__.py            # 模型导出
│   │   ├── user.py                # User 模型（含角色、密码字段）
│   │   ├── session.py             # Session 模型
│   │   ├── message.py             # Message 模型
│   │   └── health_profile.py     # [新] HealthProfile 模型
│   │
│   ├── schemas/                   # Pydantic 数据校验
│   │   ├── auth.py                # 认证请求/响应（含 DoctorLoginRequest）
│   │   ├── session.py             # 会话请求/响应
│   │   ├── message.py             # 消息请求/响应
│   │   ├── chat.py                # 聊天请求/响应
│   │   └── health_profile.py     # [新] 健康档案请求/响应
│   │
│   ├── services/                  # 业务逻辑层
│   │   ├── auth_service.py        # 微信登录 + 医生登录 + JWT 签发
│   │   ├── session_service.py     # 会话增删查
│   │   ├── chat_service.py        # 对话流式处理（核心）
│   │   ├── health_profile_service.py  # [新] 健康档案 CRUD
│   │   ├── doctor_service.py     # [新] 医生端患者查询
│   │   └── llm/                   # LLM 大模型集成
│   │       ├── base.py            # 抽象基类
│   │       └── qwen.py            # 通义千问实现
│   │
│   └── middleware/
│       └── logging.py             # 请求日志中间件
│
├── alembic/                       # 数据库迁移
│   ├── env.py
│   └── versions/
│       ├── 001_initial.py
│       └── 002_add_doctor_fields_and_health_profiles.py  # [新]
│
├── scripts/                       # [新] 管理脚本
│   └── create_doctor.py           # 创建医生账号 CLI
│
├── Dockerfile
├── requirements.txt
├── alembic.ini
└── .env.example
```

---

## 三、数据库设计

### 3.1 ER 图

```
┌──────────────────────┐       ┌──────────────────────┐
│       users           │       │   health_profiles     │
├──────────────────────┤       ├──────────────────────┤
│ id (PK)              │──┐    │ id (PK)              │
│ openid (UNIQUE,NULL) │  │    │ user_id (FK,UNIQUE)  │
│ union_id             │  ├───▶│ height, weight, bmi  │
│ nickname             │  │    │ blood_type           │
│ avatar_url           │  │    │ chronic_diseases     │
│ role                 │  │    │ allergies            │
│ username (UNIQUE)    │  │    │ current_medications  │
│ password_hash        │  │    │ medical_history      │
│ phone                │  │    │ recent_reports       │
│ created_at           │  │    │ diet_habits          │
│ updated_at           │  │    │ exercise_frequency   │
└──────────┬───────────┘  │    │ sleep_quality        │
           │              │    │ smoking, drinking    │
           │              │    │ notes                │
┌──────────▼───────────┐  │    │ created_at           │
│      sessions         │  │    │ updated_at           │
├──────────────────────┤  │    └──────────────────────┘
│ id (PK)              │──┤
│ session_uid (UNIQUE)  │  │
│ user_id (FK)          │  │
│ title                 │  │    ┌──────────────────────┐
│ message_count         │  │    │      messages         │
│ last_message_at       │  │    ├──────────────────────┤
│ is_deleted            │──┼───▶│ id (PK)              │
│ created_at            │  │    │ message_uid (UNIQUE)  │
│ updated_at            │  │    │ session_id (FK)       │
└──────────────────────┘  │    │ user_id (FK)          │
                          │    │ role                  │
                          │    │ content               │
                          └───▶│ tokens_used           │
                               │ created_at            │
                               └──────────────────────┘
```

### 3.2 表结构

#### users 表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| openid | VARCHAR(64) | UNIQUE, NULLABLE, INDEX | 微信 openid（医生无此字段） |
| union_id | VARCHAR(64) | NULLABLE | 微信 union_id |
| nickname | VARCHAR(128) | DEFAULT '微信用户' | 昵称 |
| avatar_url | VARCHAR(512) | NULLABLE | 头像 URL |
| **role** | VARCHAR(16) | DEFAULT 'patient' | **角色：patient \| doctor** |
| **username** | VARCHAR(64) | UNIQUE, NULLABLE | **医生登录用户名** |
| **password_hash** | VARCHAR(256) | NULLABLE | **密码哈希（bcrypt）** |
| **phone** | VARCHAR(20) | NULLABLE | **手机号** |
| created_at | DATETIME | INDEX | 创建时间 |
| updated_at | DATETIME | | 更新时间 |

#### health_profiles 表（新增）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| user_id | BIGINT | FK → users.id, UNIQUE | 一个用户一份档案 |
| height | FLOAT | NULLABLE | 身高 (cm) |
| weight | FLOAT | NULLABLE | 体重 (kg) |
| bmi | FLOAT | NULLABLE | BMI（后端自动计算） |
| blood_type | VARCHAR(8) | NULLABLE | 血型 |
| chronic_diseases | TEXT | NULLABLE | 慢性病列表（JSON 数组字符串） |
| allergies | TEXT | NULLABLE | 过敏史 |
| current_medications | TEXT | NULLABLE | 当前用药 |
| medical_history | TEXT | NULLABLE | 就医历史 |
| recent_reports | TEXT | NULLABLE | 近期检查报告（文字描述） |
| diet_habits | TEXT | NULLABLE | 饮食习惯 |
| exercise_frequency | VARCHAR(32) | NULLABLE | 运动频率 |
| sleep_quality | VARCHAR(32) | NULLABLE | 睡眠质量 |
| smoking | BOOLEAN | NULLABLE | 是否吸烟 |
| drinking | BOOLEAN | NULLABLE | 是否饮酒 |
| notes | TEXT | NULLABLE | 其他备注 |
| created_at | DATETIME | | 创建时间 |
| updated_at | DATETIME | | 更新时间 |

> **`chronic_diseases` 存储格式**：JSON 数组字符串，如 `'["高血压","糖尿病","冠心病"]'`。前端负责序列化/反序列化。

#### sessions 表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| session_uid | VARCHAR(36) | UNIQUE, INDEX | UUID 标识 |
| user_id | BIGINT | FK → users.id | 所属用户 |
| title | VARCHAR(256) | DEFAULT '新对话' | 会话标题（首条消息自动设置） |
| message_count | INT | DEFAULT 0 | 消息数量 |
| last_message_at | DATETIME | NULLABLE | 最后消息时间 |
| is_deleted | BOOLEAN | DEFAULT FALSE | 软删除标记 |
| created_at | DATETIME | | 创建时间 |
| updated_at | DATETIME | | 更新时间 |

#### messages 表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| message_uid | VARCHAR(36) | UNIQUE, INDEX | UUID 标识 |
| session_id | BIGINT | FK → sessions.id, INDEX | 所属会话 |
| user_id | BIGINT | FK → users.id | 所属用户 |
| role | VARCHAR(16) | | 角色：user / assistant |
| content | TEXT | | 消息内容 |
| tokens_used | INT | NULLABLE | 消耗 token 数 |
| created_at | DATETIME | | 创建时间 |

---

## 四、API 接口文档

### 4.1 认证接口

#### POST /api/auth/login

微信登录，获取 JWT token。

**请求体：**
```json
{
  "code": "微信登录 code"
}
```

**响应：**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIs...",
  "user": {
    "id": 1,
    "openid": "oXxx...",
    "nickname": "微信用户",
    "avatar_url": null,
    "role": "patient",
    "phone": null,
    "created_at": "2026-03-11T10:00:00"
  }
}
```

> 开发模式：code 传 `dev_test_code` 可跳过微信验证，返回测试用户。

#### POST /api/auth/doctor-login（新增）

医生账号密码登录。

**请求体：**
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**响应：** 同 login 格式，user.role 为 `"doctor"`。

**错误：**
- 401: 用户名或密码错误

#### GET /api/auth/profile

获取当前用户信息。

**请求头：** `Authorization: Bearer {token}`

**响应：** 同 login 中的 user 对象。

---

### 4.2 会话接口

#### GET /api/sessions

获取会话列表（分页）。

**请求头：** `Authorization: Bearer {token}`

**查询参数：**
| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| page | int | 1 | 页码 |
| page_size | int | 20 | 每页条数 |

**响应：**
```json
{
  "total": 5,
  "page": 1,
  "page_size": 20,
  "items": [
    {
      "id": 1,
      "session_uid": "uuid-xxx",
      "title": "高血压用药咨询",
      "message_count": 4,
      "last_message_at": "2026-03-11T10:30:00",
      "created_at": "2026-03-11T10:00:00"
    }
  ]
}
```

#### POST /api/sessions

创建新会话。

**请求体：**
```json
{
  "title": "新对话"
}
```

#### DELETE /api/sessions/{session_uid}

删除会话（软删除）。

#### GET /api/sessions/{session_uid}/messages

获取会话消息列表（分页，按时间正序）。

---

### 4.3 聊天接口

#### POST /api/chat/completions

发送消息并获取 AI 流式回复（SSE）。

**请求体：**
```json
{
  "session_id": "session-uuid",
  "content": "糖尿病患者饮食有什么注意事项？"
}
```

**响应：** `Content-Type: text/event-stream`

```
data: {"content": "糖尿病", "done": false}

data: {"content": "患者在饮食方面", "done": false}

data: {"content": "", "done": true, "message_id": "uuid-zzz"}
```

#### GET /api/health

健康检查。返回 `{"status": "ok"}`

---

### 4.4 健康档案接口（新增）

#### GET /api/health-profile

获取当前用户的健康档案。

**请求头：** `Authorization: Bearer {token}`

**响应：**
```json
{
  "id": 1,
  "user_id": 1,
  "height": 170.0,
  "weight": 65.0,
  "bmi": 22.5,
  "blood_type": "A",
  "chronic_diseases": "[\"高血压\",\"糖尿病\"]",
  "allergies": "青霉素",
  "current_medications": "二甲双胍",
  "medical_history": "2023年住院治疗",
  "recent_reports": "血常规正常",
  "diet_habits": "低盐低脂",
  "exercise_frequency": "每周3-5次",
  "sleep_quality": "良好",
  "smoking": false,
  "drinking": false,
  "notes": null,
  "created_at": "2026-03-11T10:00:00",
  "updated_at": "2026-03-11T10:30:00"
}
```

> 如果用户尚未创建档案，返回 `null`。

#### PUT /api/health-profile

创建或更新健康档案（upsert）。BMI 由后端根据身高体重自动计算。

**请求体：** 所有字段均可选，仅更新传入的字段。
```json
{
  "height": 170.0,
  "weight": 65.0,
  "blood_type": "A",
  "chronic_diseases": "[\"高血压\",\"糖尿病\"]",
  "allergies": "青霉素",
  "current_medications": "二甲双胍",
  "exercise_frequency": "每周3-5次",
  "smoking": false
}
```

**响应：** 完整的健康档案对象。

---

### 4.5 医生端接口（新增）

> 以下接口均需 `Authorization: Bearer {token}`，且 token 对应的用户 role 必须为 `"doctor"`，否则返回 **403 Forbidden**。

#### GET /api/doctor/patients

获取所有患者列表（分页）。

**查询参数：** page, page_size

**响应：**
```json
{
  "total": 50,
  "page": 1,
  "page_size": 20,
  "items": [
    {
      "id": 1,
      "openid": "oXxx...",
      "nickname": "微信用户",
      "avatar_url": null,
      "role": "patient",
      "phone": null,
      "created_at": "2026-03-11T10:00:00"
    }
  ]
}
```

#### GET /api/doctor/patients/{user_id}/profile

查看指定患者的健康档案。

**响应：** 同 `GET /api/health-profile` 格式，或 `null`（未填写）。

#### GET /api/doctor/patients/{user_id}/sessions

查看指定患者的会话列表。

**查询参数：** page, page_size

#### GET /api/doctor/patients/{user_id}/sessions/{session_uid}/messages

查看指定患者指定会话的聊天记录。

**查询参数：** page, page_size

---

## 五、核心业务流程

### 5.1 患者登录流程

```
用户                    小程序前端                    后端                      微信服务器
 │                        │                          │                          │
 │  点击"微信一键登录"     │                          │                          │
 │──────────────────────▶│                          │                          │
 │                        │  uni.login()             │                          │
 │                        │─────────────────────────────────────────────────────▶│
 │                        │                          │               返回 code  │
 │                        │◀─────────────────────────────────────────────────────│
 │                        │                          │                          │
 │                        │  POST /api/auth/login    │                          │
 │                        │  { code: "xxx" }         │                          │
 │                        │─────────────────────────▶│                          │
 │                        │                          │  jscode2session(code)    │
 │                        │                          │─────────────────────────▶│
 │                        │                          │              openid      │
 │                        │                          │◀─────────────────────────│
 │                        │                          │  查找/创建用户(patient)   │
 │                        │                          │  生成 JWT Token(含role)  │
 │                        │  { token, user }         │                          │
 │                        │◀─────────────────────────│                          │
 │                        │  存储 token + userInfo   │                          │
 │                        │  跳转到 patient-home     │                          │
 │  显示患者首页（4 Tab） │                          │                          │
 │◀──────────────────────│                          │                          │
```

### 5.2 医生登录流程

```
医生                    小程序前端                    后端
 │                        │                          │
 │  点击 Logo 5 次         │                          │
 │──────────────────────▶│                          │
 │                        │  显示医生登录表单          │
 │  输入用户名 + 密码      │                          │
 │──────────────────────▶│                          │
 │                        │  POST /api/auth/doctor-login
 │                        │  { username, password }  │
 │                        │─────────────────────────▶│
 │                        │                          │  查找 username
 │                        │                          │  bcrypt 验证密码
 │                        │                          │  生成 JWT(role=doctor)
 │                        │  { token, user }         │
 │                        │◀─────────────────────────│
 │                        │  存储 token + userInfo   │
 │                        │  跳转到 doctor 首页       │
 │  显示医生端（2 Tab）    │                          │
 │◀──────────────────────│                          │
```

### 5.3 健康档案流程

```
患者                    小程序前端                    后端
 │                        │                          │
 │  进入"健康档案"页面     │                          │
 │──────────────────────▶│                          │
 │                        │  GET /api/health-profile │
 │                        │─────────────────────────▶│
 │                        │                          │  查询 health_profiles
 │                        │  返回档案或 null          │
 │                        │◀─────────────────────────│
 │                        │                          │
 │  (如未填写) 点击编辑   │                          │
 │──────────────────────▶│                          │
 │                        │  跳转编辑页面             │
 │  填写各项信息并保存     │                          │
 │──────────────────────▶│                          │
 │                        │  PUT /api/health-profile │
 │                        │  { height, weight, ... } │
 │                        │─────────────────────────▶│
 │                        │                          │  upsert 档案
 │                        │                          │  自动计算 BMI
 │                        │  返回更新后的档案          │
 │                        │◀─────────────────────────│
 │  显示保存成功            │                          │
 │◀──────────────────────│                          │
```

### 5.4 对话流程

```
用户                    小程序前端                    后端                      通义千问 API
 │                        │                          │                          │
 │  输入问题并发送         │                          │                          │
 │──────────────────────▶│                          │                          │
 │                        │  POST /api/chat/completions                        │
 │                        │  { session_id, content } │                          │
 │                        │─────────────────────────▶│                          │
 │                        │                          │  保存用户消息到 DB        │
 │                        │                          │  获取最近 20 条上下文     │
 │                        │                          │  构建 LLM 请求           │
 │                        │                          │  stream=true 请求        │
 │                        │                          │─────────────────────────▶│
 │  显示加载动画           │                          │                          │
 │◀──────────────────────│                          │                          │
 │                        │                          │  SSE chunk: "糖尿病..."  │
 │                        │  data: {content, done:F} │◀─────────────────────────│
 │                        │◀─────────────────────────│                          │
 │  实时显示文字           │                          │                          │
 │◀──────────────────────│                          │                          │
 │                        │                          │  流式结束                │
 │                        │                          │◀─────────────────────────│
 │                        │                          │  保存 AI 回复到 DB       │
 │                        │                          │  更新会话标题            │
 │                        │  data: {done: true}      │                          │
 │                        │◀─────────────────────────│                          │
 │  显示完整回答           │                          │                          │
 │◀──────────────────────│                          │                          │
```

---

## 六、项目配置说明

### 6.1 环境变量 (.env)

```bash
# 数据库连接
DATABASE_URL=mysql+aiomysql://root:wenzheng123@localhost:3306/wenzheng

# JWT 配置
JWT_SECRET_KEY=your-jwt-secret-key-change-in-production   # 生产环境必须更换
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=10080                                  # 7 天过期

# 微信小程序配置
WECHAT_APP_ID=wxfd5d836dd5d85602
WECHAT_APP_SECRET=your-app-secret

# LLM 大模型配置
LLM_PROVIDER=qwen
LLM_API_KEY=your-dashscope-api-key
LLM_API_BASE=https://dashscope.aliyuncs.com/compatible-mode/v1
LLM_MODEL=qwen-plus
```

### 6.2 前端配置

**API 地址** (`frontend/src/utils/constants.ts`)：
```typescript
// 生产环境
export const API_BASE_URL = 'http://121.40.80.98:8080'

// 本地开发
// export const API_BASE_URL = 'http://localhost:8000'
```

**微信 AppID** (`frontend/src/manifest.json`)：
```json
{
  "mp-weixin": {
    "appid": "wxfd5d836dd5d85602"
  }
}
```

---

## 七、部署文档

### 7.1 服务器信息

| 项目 | 值 |
|------|------|
| 云服务商 | 阿里云 ECS |
| 服务器 IP | 121.40.80.98 |
| 操作系统 | Linux (Ubuntu) |
| 对外端口 | 8080 (Nginx) |
| 后端端口 | 8000 (内部) |
| 数据库端口 | 3306 (内部) |
| 部署路径 | /opt/app/wenzheng-app |
| Python 虚拟环境 | /opt/app/wenzheng-app/venv |
| 日志路径 | /var/log/wenzheng/ |
| 备份路径 | /opt/app/dev/backups/ |

### 7.2 首次部署流程

#### 步骤 1：服务器初始化

```bash
#!/bin/bash
# deploy/setup-ecs.sh - ECS 服务器一次性初始化

# 1. 安装系统依赖
apt update && apt install -y python3 python3-venv python3-pip \
    nginx mysql-server supervisor git sshpass

# 2. 创建项目目录
mkdir -p /opt/app /var/log/wenzheng

# 3. 克隆代码
cd /opt/app
git clone <repo-url> wenzheng-app

# 4. 创建 Python 虚拟环境（位于项目根目录下）
cd wenzheng-app
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt gunicorn

# 5. 初始化数据库
mysql -u root -e "CREATE DATABASE IF NOT EXISTS wenzheng CHARACTER SET utf8mb4;"

# 6. 复制配置并执行迁移
cp backend/.env.example backend/.env   # 编辑 .env 填入实际配置
cd backend
alembic upgrade head

# 7. 创建医生账号
python -m scripts.create_doctor --username admin --password <你的密码>
cd ..

# 8. 部署 Nginx 和 Supervisor 配置
cp deploy/nginx.conf /etc/nginx/sites-available/wenzheng
ln -sf /etc/nginx/sites-available/wenzheng /etc/nginx/sites-enabled/wenzheng
rm -f /etc/nginx/sites-enabled/default
cp deploy/supervisor.conf /etc/supervisor/conf.d/wenzheng.conf

# 9. 启动服务
supervisorctl reread && supervisorctl update
nginx -t && systemctl reload nginx
```

#### 步骤 2：创建医生账号

```bash
cd /opt/app/wenzheng-app/backend
source /opt/app/wenzheng-app/venv/bin/activate

# 创建医生账号（可多次执行创建多个医生）
python -m scripts.create_doctor --username admin --password admin123

# 脚本说明：
# - 如果 username 已存在会提示错误
# - 密码使用 bcrypt 加密存储
# - 创建的用户 role="doctor"，无 openid
```

#### 步骤 3：前端构建与发布

```bash
cd frontend  # 在本地开发机执行，非服务器
npm install

# 构建微信小程序
npm run build:mp-weixin

# 输出目录：dist/build/mp-weixin/
# 使用微信开发者工具上传此目录即可发布
```

### 7.3 Nginx 配置

```nginx
server {
    listen 8080;
    server_name _;

    # 标准 API 代理
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # SSE 流式接口 - 特殊配置
    location /api/chat/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header Connection '';
        proxy_http_version 1.1;
        chunked_transfer_encoding on;

        # 关闭缓冲 - SSE 必须
        proxy_buffering off;
        proxy_cache off;
        gzip off;

        # 长超时 - 流式响应需要
        proxy_read_timeout 600s;
        proxy_send_timeout 600s;
    }

    # 健康检查（/health 代理到后端 /api/health）
    location /health {
        proxy_pass http://127.0.0.1:8000/api/health;
    }
}
```

### 7.4 Supervisor 配置

```ini
[program:wenzheng-backend]
command=/opt/app/wenzheng-app/venv/bin/gunicorn app.main:app
    -w 2
    -k uvicorn.workers.UvicornWorker
    --bind 0.0.0.0:8000
    --timeout 300
    --graceful-timeout 30
directory=/opt/app/wenzheng-app/backend
user=root
autostart=true
autorestart=true
startretries=3
stopasgroup=true
killasgroup=true
stderr_logfile=/var/log/wenzheng/backend-error.log
stdout_logfile=/var/log/wenzheng/backend-access.log
logfile_maxbytes=50MB
logfile_backups=10
environment=PATH="/opt/app/wenzheng-app/venv/bin:%(ENV_PATH)s",PYTHONPATH="/opt/app/wenzheng-app/backend"
```

### 7.5 日常部署脚本

代码更新后的部署流程：

```bash
#!/bin/bash
# deploy/deploy.sh - 日常部署脚本
set -e

APP_DIR="/opt/app/wenzheng-app"
VENV_DIR="/opt/app/wenzheng-app/venv"
BACKUP_DIR="/opt/app/dev/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

echo "=== 开始部署 ==="

# 1. 备份当前版本
echo "[1/6] 备份当前版本..."
mkdir -p $BACKUP_DIR
cp -r "$APP_DIR" "$BACKUP_DIR/wenzheng-app_$TIMESTAMP"
# 只保留最近 3 个备份
ls -dt "$BACKUP_DIR"/wenzheng-app_* | tail -n +4 | xargs rm -rf 2>/dev/null || true

# 2. 拉取最新代码
echo "[2/6] 拉取最新代码..."
cd $APP_DIR
git pull origin main

# 3. 安装依赖
echo "[3/6] 安装 Python 依赖..."
source "$VENV_DIR/bin/activate"
pip install -r backend/requirements.txt -q

# 4. 数据库迁移
echo "[4/6] 执行数据库迁移..."
cd backend
alembic upgrade head
cd ..

# 5. 重启服务
echo "[5/6] 重启后端服务..."
supervisorctl restart wenzheng-backend
sleep 3

# 6. 健康检查
echo "[6/6] 健康检查..."
if curl -sf http://localhost:8080/api/health > /dev/null 2>&1; then
    echo "部署成功! 服务正常运行"
else
    echo "警告: 健康检查失败，正在回滚..."
    rm -rf "$APP_DIR"
    cp -r "$BACKUP_DIR/wenzheng-app_$TIMESTAMP" "$APP_DIR"
    source "$VENV_DIR/bin/activate"
    cd "$APP_DIR/backend"
    alembic upgrade head
    cd ..
    supervisorctl restart wenzheng-backend
    echo "已回滚到上一版本"
    exit 1
fi
```

### 7.6 部署检查清单

- [ ] `.env` 文件已正确配置（JWT 密钥、微信密钥、LLM API Key）
- [ ] MySQL 服务正常运行，数据库已创建
- [ ] 数据库迁移已执行 (`alembic upgrade head`)
- [ ] **医生账号已创建** (`python -m scripts.create_doctor`)
- [ ] Nginx 配置正确并已 reload
- [ ] Supervisor 已启动后端进程
- [ ] 健康检查 `curl http://121.40.80.98:8080/api/health` 返回 `{"status":"ok"}`
- [ ] 微信小程序 AppID 和 AppSecret 正确
- [ ] 通义千问 API Key 有效
- [ ] **前端已构建并上传到微信开发者工具**

---

## 八、本地开发指南

### 8.1 环境要求

- Node.js >= 18
- Python >= 3.11
- MySQL 8.0（或通过 Docker 运行）
- 微信开发者工具（小程序调试用）

### 8.2 启动步骤

#### 方式一：Docker Compose（推荐）

```bash
# 启动 MySQL + 后端
cd wenzheng-app
docker compose up -d

# 启动前端 H5 预览
cd frontend
npm install
npx uni --host 0.0.0.0    # 浏览器访问 http://localhost:5173
```

#### 方式二：手动启动

```bash
# 1. 启动 MySQL（确保已安装）
mysql -u root -e "CREATE DATABASE IF NOT EXISTS wenzheng;"

# 2. 启动后端
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # 编辑配置
alembic upgrade head    # 数据库迁移

# 创建医生测试账号
python -m scripts.create_doctor --username admin --password admin123

# 启动服务
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 3. 启动前端
cd frontend
npm install
npm run dev:h5          # H5 浏览器预览
# 或
npm run dev:mp-weixin   # 微信小程序编译
```

### 8.3 微信小程序调试

```bash
# 编译小程序
cd frontend
npm run dev:mp-weixin

# 用微信开发者工具打开：
# 1. 导入目录：dist/dev/mp-weixin/
# 2. AppID：wxfd5d836dd5d85602
# 3. 勾选 "不校验合法域名"（开发阶段）
# 4. 即可在模拟器中运行
```

### 8.4 开发模式登录

**患者登录**（微信端调试）：
- 后端支持开发模式：登录接口传入 `code: "dev_test_code"` 可获取测试用户 token
- 无需真实微信环境即可调试

**医生登录**（任何平台）：
- 在登录页连续点击 Logo 5 次（5秒内），弹出医生登录表单
- 输入通过 `create_doctor.py` 脚本创建的账号密码即可登录

---

## 九、页面导航结构

### 9.1 患者端导航

```
登录页 ──微信登录──▶ 患者首页（Tab: 首页）
                        │
                        ├── Tab: 首页 (/pages/patient-home/patient-home)
                        │   ├── 健康概览卡片（BMI、血型、运动频率）
                        │   ├── 慢性病标签
                        │   ├── 快捷入口 → 开始问诊 / 健康档案
                        │   └── 最近问诊列表 → 点击进入对话
                        │
                        ├── Tab: 问诊 (/pages/sessions/sessions)
                        │   ├── 会话列表（滑动删除、下拉刷新）
                        │   ├── 创建新会话 → 对话页
                        │   └── 点击会话 → 对话页
                        │
                        ├── Tab: 档案 (/pages/health-profile/index)
                        │   ├── 分区展示健康档案
                        │   └── 编辑 → /pages/health-profile/edit
                        │
                        └── Tab: 我的 (/pages/profile/profile)
                            ├── 用户信息
                            └── 退出登录
```

### 9.2 医生端导航

```
登录页 ──Logo 5次──▶ 医生登录表单 ──登录成功──▶ 患者管理（Tab: 患者管理）
                                                    │
                                                    ├── Tab: 患者管理 (/pages/doctor/patients/patients)
                                                    │   ├── 患者卡片列表（下拉刷新、上拉加载）
                                                    │   └── 点击患者 → 患者详情
                                                    │       ├── 健康档案 Tab
                                                    │       └── 问诊记录 Tab
                                                    │
                                                    └── Tab: 我的 (/pages/doctor/profile/profile)
                                                        ├── 医生信息
                                                        └── 退出登录
```

### 9.3 自定义 TabBar 说明

由于 uni-app 原生 tabBar 无法根据用户角色动态切换，本项目采用**自定义 TabBar 组件** (`CustomTabBar.vue`)：

- 以 `<CustomTabBar active="home" />` 方式嵌入每个 Tab 页面底部
- 根据 `userStore.role` 渲染不同的 Tab 列表
- 导航使用 `uni.reLaunch()` 实现 Tab 切换
- `pages.json` 中不配置原生 tabBar

---

## 十、AI 系统提示词

后端 `chat_service.py` 中配置的 LLM 系统提示词：

```
你是智慢康的智能问诊助手，专注于慢性病康复领域。
你可以解答关于高血压、糖尿病、心脑血管疾病、慢性呼吸系统疾病等慢性病的
康复指导、用药咨询、饮食建议、运动方案等问题。
请用专业、准确、通俗易懂的语言回答用户的问题。
重要提示：你的回答仅供参考，不能替代专业医生的诊断和治疗建议，如有严重症状请及时就医。
```

每次对话会携带最近 **20 条消息**作为上下文发送给 LLM，实现连续多轮对话。

---

## 十一、安全说明

| 项目 | 措施 |
|------|------|
| 患者认证 | 微信 OAuth + JWT Token（7天有效期） |
| 医生认证 | 用户名 + bcrypt 密码哈希 + JWT Token |
| JWT Payload | 包含 `sub` (user_id) + `role` (patient/doctor) |
| 接口鉴权 | 所有业务接口均需 Bearer Token |
| 角色控制 | 医生端 API 通过 `require_doctor` 依赖强制校验 role |
| 数据隔离 | 患者只能访问自己的会话、消息和档案 |
| 密码存储 | bcrypt 哈希，不可逆 |
| 医生入口 | 登录页隐藏入口（连续点击 5 次 Logo） |
| 敏感配置 | .env 文件不入库（.gitignore 已排除） |
| 数据删除 | 会话软删除（保留数据，标记 is_deleted） |
| CORS | 当前允许所有来源（生产环境建议限制） |
| 医疗免责 | AI 回复附带"仅供参考，不能替代医生诊断"声明 |

---

## 十二、常用运维命令

```bash
# === 服务管理 ===

# 查看后端日志
tail -f /var/log/wenzheng/backend-stdout.log

# 重启后端
supervisorctl restart wenzheng-backend

# 查看后端状态
supervisorctl status wenzheng-backend

# 重载 Nginx
nginx -t && systemctl reload nginx

# === 数据库 ===

# 执行数据库迁移
cd /opt/app/wenzheng-app/backend
source /opt/app/wenzheng-app/venv/bin/activate
alembic upgrade head

# 创建新的医生账号
python -m scripts.create_doctor --username <用户名> --password <密码>

# 进入 MySQL
mysql -u root -p wenzheng

# 查看所有医生账号
mysql -u root -p wenzheng -e "SELECT id, username, nickname, role FROM users WHERE role='doctor';"

# 查看患者数量
mysql -u root -p wenzheng -e "SELECT COUNT(*) as patient_count FROM users WHERE role='patient';"

# === 健康检查 ===

# API 健康检查
curl http://121.40.80.98:8080/api/health

# 测试医生登录
curl -X POST http://121.40.80.98:8080/api/auth/doctor-login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# 查看进程
ps aux | grep uvicorn
ps aux | grep gunicorn

# === 部署 ===

# 执行日常部署
bash /opt/app/wenzheng-app/deploy/deploy.sh
```

---

## 十三、版本历史

### v2.0.2 (2026-03-12)

**包体积优化：**
- 修复微信小程序上传失败（错误码 80051：包体积 2520KB 超过 2MB 限制）
- 压缩 `logo.png`：908x928px / 1008KB → 200x200px / 56KB（减少 94%）
- 压缩 `mascot.png`：861x823px / 916KB → 400x383px / 158KB（减少 83%）
- 使用 Python Pillow 缩放并优化 PNG 压缩，保留 RGBA 透明通道
- 构建产物从 2520KB 降至 908KB

### v2.0.1 (2026-03-11)

**Bug 修复与部署完善：**
- 修复患者端"我的"页面缺少底部导航栏（CustomTabBar）的问题
- 修复 Nginx 健康检查路径不匹配（`/health` → 代理到 `/api/health`）
- 修正 deploy.sh、setup-ecs.sh 中健康检查 URL
- 更新 supervisor.conf 路径与实际部署一致（`/opt/app/wenzheng-app/`）
- 完善项目文档，修正部署路径、运维命令等与实际环境的不一致

### v2.0.0 (2026-03-11)

**新增双角色系统：**
- 新增医生角色，支持账号密码登录（隐藏入口）
- 新增健康档案模块（体型、健康、就医、生活信息）
- 新增医生端页面（患者列表、患者详情、医生个人页）
- 新增自定义 TabBar，按角色动态切换导航
- 患者端新增独立首页（健康概览 + 快捷入口）
- 患者端新增独立问诊记录页面
- 后端新增 bcrypt 密码哈希、角色权限控制
- 后端新增 health_profiles 表和迁移脚本
- 后端新增医生端 API（患者查询、档案查看、记录查看）

### v1.0.0 (2026-03-11)

**初始版本：**
- 微信一键登录
- AI 智能问诊（通义千问大模型，SSE 流式）
- 多会话管理（创建、删除、切换）
- 对话历史记录
- Markdown 渲染

---

## 十四、后续扩展建议

1. **域名 + HTTPS**：配置域名和 SSL 证书，微信小程序正式发布要求 HTTPS
2. **CORS 限制**：生产环境将 `allow_origins=["*"]` 改为指定域名
3. **限流防刷**：对聊天接口增加频率限制
4. **用户头像/昵称**：接入微信获取用户信息接口
5. **消息搜索**：支持全文搜索历史对话
6. **知识库增强**：接入 RAG 检索增强，提供更精准的慢性病康复信息
7. **多模型支持**：LLM 基类已设计好扩展点，可接入其他大模型
8. **监控告警**：接入 Prometheus + Grafana 监控 API 性能
9. **医生端增强**：支持医生对患者问诊记录添加批注
10. **健康档案增强**：支持上传检查报告图片、体检报告 PDF
11. **数据统计**：医生端增加患者数据统计仪表盘
12. **消息通知**：接入微信模板消息，通知患者重要信息
