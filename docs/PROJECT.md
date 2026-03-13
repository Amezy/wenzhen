# 智慢康 - 智能慢性病康复问诊平台

> 项目文档 v3.0.0 | 更新时间: 2026-03-13

---

## 一、项目概述

### 1.1 项目简介

**智慢康** 是一款基于 AI 大模型的智能慢性病康复问诊平台。系统采用**三端架构**，同时服务于患者、医生和管理员：

- **患者端**（微信小程序）：微信登录 → 建立健康档案 → AI 智能问诊 / 医生问诊
- **医生端**（微信小程序）：微信登录（需管理员授权）→ 查看/回复患者问诊
- **管理端**（H5 Web）：用户名密码登录 → 管理患者、医生、管理员

患者端和医生端共用一个微信小程序，通过自定义 TabBar 实现角色导航切换；管理端为独立的 H5 页面，使用左侧栏（Sidebar）布局。

### 1.2 核心功能

| 功能 | 角色 | 说明 |
|------|------|------|
| 微信登录 | 患者/医生 | 微信授权一键登录 |
| 管理员登录 | 管理员 | 登录页切换到管理员表单，用户名+密码登录 |
| AI 智能问诊 | 患者 | 基于通义千问大模型的多轮对话问诊 |
| 流式回答 | 患者 | SSE 实时流式输出，打字机效果 |
| 医生问诊 | 患者 | 选择医生 → 创建问诊会话 → 发送消息 |
| 问诊回复 | 医生 | 查看问诊列表 → 查看消息 → 回复患者 |
| 会话管理 | 患者 | 支持创建、删除、切换多个 AI 对话 |
| 健康档案 | 患者 | 体型数据、健康数据、就医资料、生活信息 |
| 看报告 | 患者 | AI 辅助解读检查报告 |
| 查用药 | 患者 | AI 辅助查询药品信息 |
| 患者管理 | 管理员 | 查看患者列表和基本信息 |
| 医生管理 | 管理员 | 授权/撤销医生、上传医生照片 |
| 管理员管理 | 超级管理员 | 创建/删除管理员账号 |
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

| 角色 | 登录方式 | 功能范围 | 导航方式 |
|------|----------|----------|----------|
| 患者 (patient) | 微信一键登录 | AI 问诊、医生问诊、健康档案、看报告、查用药 | 底部 CustomTabBar（首页/咨询/我的） |
| 医生 (doctor) | 微信登录（需管理员授权） | 查看问诊列表、回复患者消息 | 底部 CustomTabBar（问诊列表/我的） |
| 管理员 (admin) | 用户名+密码 (H5) | 患者管理、医生管理 | 左侧栏 AdminLayout Sidebar |
| 超级管理员 | 用户名+密码 (H5) | 所有管理员权限 + 管理员管理 | 左侧栏 AdminLayout Sidebar |

---

## 二、系统架构

### 2.1 整体架构图

```
┌──────────────────────────────────────────────────────────────┐
│                         用户终端                              │
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────────┐ │
│  │ 微信小程序     │   │ H5 浏览器     │   │ 微信开发者工具    │ │
│  │ (患者端/医生端) │   │ (管理端)      │   │ (开发调试)       │ │
│  └──────┬───────┘   └──────┬───────┘   └────────┬─────────┘ │
└─────────┼──────────────────┼────────────────────┼───────────┘
          │                  │                    │
          │      HTTP / SSE 请求                  │
          ▼                  ▼                    ▼
┌──────────────────────────────────────────────────────────────┐
│                阿里云 ECS (121.40.80.98)                      │
│                                                              │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  Nginx (端口 8080)                                      │  │
│  │  ├── /api/*         → 反向代理到后端 :8000               │  │
│  │  ├── /api/chat/*    → SSE 特殊配置（关闭缓冲）           │  │
│  │  ├── /uploads/*     → 静态文件服务                       │  │
│  │  └── /health        → 健康检查                           │  │
│  └──────────────────────────┬─────────────────────────────┘  │
│                              │                               │
│  ┌──────────────────────────▼─────────────────────────────┐  │
│  │  FastAPI 后端 (端口 8000)                                │  │
│  │  ├── 认证模块 (WeChat OAuth + Admin Login + JWT)        │  │
│  │  ├── AI 聊天服务 (SSE 流式)                              │  │
│  │  ├── 问诊服务 (患者发起 + 医生回复)                       │  │
│  │  ├── 管理端 API (患者/医生/管理员管理)                    │  │
│  │  ├── 医生端 API (问诊列表/回复)                          │  │
│  │  ├── 健康档案 (CRUD)                                     │  │
│  │  ├── 文件上传 (/uploads 目录)                            │  │
│  │  └── LLM 集成 (通义千问)                                 │  │
│  └──────────────────────────┬─────────────────────────────┘  │
│                              │                               │
│  ┌──────────────────────────▼─────────────────────────────┐  │
│  │  MySQL 8.0 (端口 3306)                                  │  │
│  │  ├── users              用户表（patient/doctor/admin）    │  │
│  │  ├── doctor_profiles    医生资料表                        │  │
│  │  ├── sessions           会话表（AI/医生问诊）             │  │
│  │  ├── messages           消息表                            │  │
│  │  └── health_profiles    健康档案表                        │  │
│  └────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
          │
          │  HTTPS 请求
          ▼
┌──────────────────────────────────────────────────────────────┐
│  阿里 DashScope API                                          │
│  通义千问 (qwen-plus) 大语言模型                               │
│  流式输出 (SSE)                                               │
└──────────────────────────────────────────────────────────────┘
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
├── pages/                     # ── 页面 ──
│   ├── login/login.vue        # 登录页 - 微信授权 + 管理员登录表单
│   ├── index/index.vue        # 旧首页（重定向到 patient-home）
│   │
│   ├── patient-home/          # ── 患者端 ──
│   │   └── patient-home.vue   # 患者首页（健康概览、快捷入口、最近问诊）
│   ├── sessions/
│   │   └── sessions.vue       # AI 咨询列表
│   ├── chat/chat.vue          # AI 对话页
│   ├── profile/profile.vue    # 个人中心
│   ├── health-profile/
│   │   ├── index.vue          # 健康档案查看
│   │   └── edit.vue           # 健康档案编辑
│   ├── ai-clinic/
│   │   └── ai-clinic.vue      # AI 诊室
│   ├── report/report.vue      # 报告解读
│   ├── medication/
│   │   └── medication.vue     # 用药查询
│   ├── history/history.vue    # 历史咨询
│   │
│   ├── consultation/          # ── 患者问诊（找医生） ──
│   │   ├── doctors/
│   │   │   └── doctors.vue    # 选择医生列表
│   │   ├── sessions/
│   │   │   └── sessions.vue   # 我的问诊列表
│   │   └── chat/
│   │       └── chat.vue       # 医生问诊对话
│   │
│   ├── doctor-portal/         # ── 医生端 ──
│   │   ├── consultations/
│   │   │   └── consultations.vue  # 问诊列表（统计+会话列表）
│   │   ├── consultation-detail/
│   │   │   └── consultation-detail.vue  # 问诊详情（消息+回复）
│   │   └── profile/
│   │       └── profile.vue    # 医生个人页
│   │
│   └── admin/                 # ── 管理端 ──
│       ├── patients/
│       │   └── patients.vue   # 患者管理（统计卡片+列表）
│       ├── patient-detail/
│       │   └── patient-detail.vue  # 患者详情
│       ├── doctors/
│       │   └── doctors.vue    # 医生管理（列表+授权+照片上传）
│       └── admins/
│           └── admins.vue     # 管理员管理（超管专属）
│
├── components/                # ── 组件 ──
│   ├── AdminLayout.vue        # 管理端布局（Sidebar + Header + Content slot）
│   ├── CustomTabBar.vue       # 自定义底部导航（患者端 + 医生端）
│   ├── MessageBubble.vue      # 消息气泡
│   ├── InputBar.vue           # 输入框 + 发送按钮
│   ├── SessionCard.vue        # 会话卡片（支持滑动删除）
│   ├── StreamingText.vue      # 流式文本动画
│   ├── LoadingDots.vue        # 加载动画
│   ├── MarkdownRender.vue     # Markdown 渲染
│   └── EmptyState.vue         # 空状态提示
│
├── stores/                    # ── Pinia 状态管理 ──
│   ├── user.ts                # 用户状态（角色判断、登录/登出）
│   ├── session.ts             # 会话状态（CRUD、分页）
│   ├── chat.ts                # 聊天状态（消息列表、流式收发）
│   └── health-profile.ts     # 健康档案状态
│
├── api/                       # ── API 调用层 ──
│   ├── request.ts             # HTTP 封装（Bearer token 注入、401 拦截）
│   ├── auth.ts                # 认证接口（微信登录 + 管理员登录）
│   ├── session.ts             # AI 会话接口
│   ├── chat.ts                # AI 聊天接口（SSE 流式）
│   ├── health-profile.ts     # 健康档案接口
│   ├── doctor.ts              # 医生信息查询（患者侧）
│   ├── consultation.ts        # 患者问诊接口（找医生）
│   ├── doctor-portal.ts       # 医生端接口
│   ├── admin.ts               # 管理端接口
│   └── report.ts              # 报告接口
│
├── types/                     # ── TypeScript 类型定义 ──
│   ├── user.d.ts
│   ├── session.d.ts
│   ├── message.d.ts
│   ├── api.d.ts
│   └── health-profile.d.ts
│
├── utils/                     # ── 工具函数 ──
│   ├── constants.ts           # 常量（API 地址、APP 名称、版本号）
│   ├── storage.ts             # 本地存储封装
│   └── format.ts              # 日期/文本格式化
│
└── static/                    # ── 静态资源 ──
    ├── logo.png               # 应用 Logo
    ├── mascot.png             # 吉祥物图片
    ├── 999.jpg                # 药品示例图（medication 页面使用）
    ├── icon-chat.png          # 聊天图标
    ├── icon-send.png          # 发送图标
    ├── tab-home.png / tab-home-active.png     # TabBar 首页图标
    └── tab-user.png / tab-user-active.png     # TabBar 我的图标
```

### 2.3 后端架构

```
backend/
├── app/
│   ├── main.py                    # FastAPI 入口，中间件注册，路由挂载，静态文件
│   │
│   ├── core/                      # 核心模块
│   │   ├── config.py              # 配置管理（从 .env 加载）
│   │   ├── database.py            # 数据库连接（SQLAlchemy async engine）
│   │   ├── security.py            # JWT + 密码哈希（bcrypt）
│   │   └── exceptions.py          # 自定义异常 + 全局异常处理器
│   │
│   ├── api/                       # API 路由层
│   │   ├── deps.py                # 依赖注入（JWT 认证 + 角色检查）
│   │   │                          #   get_current_user / require_doctor
│   │   │                          #   require_admin / require_super_admin
│   │   ├── auth.py                # /api/auth/*          认证接口
│   │   ├── sessions.py            # /api/sessions/*      AI 会话接口
│   │   ├── chat.py                # /api/chat/*          AI 聊天接口 (SSE)
│   │   ├── health_profile.py     # /api/health-profile  健康档案
│   │   ├── consultation.py        # /api/consultation/*  患者问诊接口
│   │   ├── doctor_portal.py       # /api/doctor-portal/* 医生端接口
│   │   └── admin.py               # /api/admin/*         管理端接口
│   │
│   ├── models/                    # ORM 数据模型
│   │   ├── __init__.py
│   │   ├── user.py                # User（role: patient/doctor/admin, is_super_admin）
│   │   ├── doctor_profile.py      # DoctorProfile（specialty, hospital, is_active...）
│   │   ├── session.py             # Session（session_type: ai/doctor, doctor_id）
│   │   ├── message.py             # Message（role: user/assistant/system）
│   │   └── health_profile.py     # HealthProfile（身高体重、慢性病、用药...）
│   │
│   ├── schemas/                   # Pydantic 数据校验
│   │   ├── auth.py                # 认证请求/响应
│   │   ├── session.py             # 会话请求/响应
│   │   ├── message.py             # 消息请求/响应
│   │   ├── chat.py                # 聊天请求/响应
│   │   ├── doctor_profile.py      # 医生资料请求/响应
│   │   └── health_profile.py     # 健康档案请求/响应
│   │
│   ├── services/                  # 业务逻辑层
│   │   ├── auth_service.py        # 微信登录 + 管理员登录 + JWT 签发
│   │   ├── session_service.py     # AI 会话增删查
│   │   ├── chat_service.py        # AI 对话流式处理（核心）
│   │   ├── health_profile_service.py  # 健康档案 CRUD
│   │   ├── consultation_service.py    # 患者问诊（创建会话、发送消息）
│   │   ├── doctor_portal_service.py   # 医生端（问诊列表、回复）
│   │   ├── admin_service.py       # 管理端（患者/医生/管理员管理）
│   │   ├── doctor_service.py      # 医生信息查询
│   │   └── llm/                   # LLM 大模型集成
│   │       ├── base.py            # 抽象基类
│   │       └── qwen.py            # 通义千问实现（DashScope API）
│   │
│   └── middleware/
│       └── logging.py             # 请求日志中间件
│
├── alembic/                       # 数据库迁移
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       ├── 001_initial.py                              # 初始表结构
│       ├── 002_add_doctor_fields_and_health_profiles.py # 医生字段+健康档案
│       ├── 003_add_gender_to_health_profiles.py        # 性别字段
│       └── 004_three_portal_refactoring.py             # 三端重构（核心迁移）
│
├── scripts/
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
│ nickname             │  │    │ blood_type, gender    │
│ avatar_url           │  │    │ chronic_diseases     │
│ role (patient/       │  │    │ allergies            │
│   doctor/admin)      │  │    │ current_medications  │
│ username (UNIQUE)    │  │    │ ...                  │
│ password_hash        │  │    └──────────────────────┘
│ is_super_admin       │  │
│ phone                │  │    ┌──────────────────────┐
│ created_at           │  │    │  doctor_profiles      │
│ updated_at           │  │    ├──────────────────────┤
└──────────┬───────────┘  ├───▶│ id (PK)              │
           │              │    │ user_id (FK,UNIQUE)  │
           │              │    │ title, specialty     │
┌──────────▼───────────┐  │    │ hospital, department │
│      sessions         │  │    │ introduction         │
├──────────────────────┤  │    │ avatar_url           │
│ id (PK)              │  │    │ is_active            │
│ session_uid (UNIQUE)  │  │    │ created_at           │
│ user_id (FK)          │──┤    └──────────────────────┘
│ session_type          │  │
│   (ai / doctor)      │  │
│ doctor_id (FK,NULL)   │──┤    ┌──────────────────────┐
│ title                 │  │    │      messages         │
│ message_count         │  │    ├──────────────────────┤
│ last_message_at       │  │    │ id (PK)              │
│ is_deleted            │──┼───▶│ message_uid (UNIQUE)  │
│ created_at            │  │    │ session_id (FK)       │
│ updated_at            │  │    │ user_id (FK)          │
└──────────────────────┘  │    │ role (user/assistant) │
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
| openid | VARCHAR(64) | UNIQUE, NULLABLE, INDEX | 微信 openid（管理员无此字段） |
| union_id | VARCHAR(64) | NULLABLE | 微信 union_id |
| nickname | VARCHAR(128) | DEFAULT '微信用户' | 昵称 |
| avatar_url | VARCHAR(512) | NULLABLE | 头像 URL |
| **role** | VARCHAR(16) | DEFAULT 'patient' | **角色：patient / doctor / admin** |
| **username** | VARCHAR(64) | UNIQUE, NULLABLE | **管理员登录用户名** |
| **password_hash** | VARCHAR(256) | NULLABLE | **密码哈希（bcrypt）** |
| **is_super_admin** | BOOLEAN | DEFAULT FALSE | **超级管理员标识** |
| phone | VARCHAR(20) | NULLABLE | 手机号 |
| created_at | DATETIME | INDEX | 创建时间 |
| updated_at | DATETIME | | 更新时间 |

#### doctor_profiles 表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| user_id | BIGINT | FK → users.id, UNIQUE | 关联用户（1:1） |
| title | VARCHAR(64) | NULLABLE | 职称 |
| specialty | VARCHAR(256) | NULLABLE | 专业方向 |
| hospital | VARCHAR(128) | NULLABLE | 所属医院 |
| department | VARCHAR(128) | NULLABLE | 所属科室 |
| introduction | TEXT | NULLABLE | 个人简介 |
| avatar_url | VARCHAR(512) | NULLABLE | 医生照片 URL |
| is_active | BOOLEAN | DEFAULT TRUE | 是否启用 |
| created_at | DATETIME | | 创建时间 |
| updated_at | DATETIME | | 更新时间 |

#### sessions 表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| session_uid | VARCHAR(36) | UNIQUE, INDEX | UUID 标识 |
| user_id | BIGINT | FK → users.id | 所属用户（患者） |
| **session_type** | VARCHAR(16) | DEFAULT 'ai' | **会话类型：ai / doctor** |
| **doctor_id** | BIGINT | FK → users.id, NULLABLE | **关联医生（医生问诊时）** |
| title | VARCHAR(256) | DEFAULT '新对话' | 会话标题 |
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
| role | VARCHAR(16) | | user / assistant / system |
| content | TEXT | | 消息内容 |
| tokens_used | INT | NULLABLE | 消耗 token 数 |
| created_at | DATETIME | | 创建时间 |

#### health_profiles 表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| user_id | BIGINT | FK → users.id, UNIQUE | 一个用户一份档案 |
| height | FLOAT | NULLABLE | 身高 (cm) |
| weight | FLOAT | NULLABLE | 体重 (kg) |
| bmi | FLOAT | NULLABLE | BMI（后端自动计算） |
| blood_type | VARCHAR(8) | NULLABLE | 血型 |
| gender | VARCHAR(8) | NULLABLE | 性别 |
| chronic_diseases | TEXT | NULLABLE | 慢性病列表（JSON 数组字符串） |
| allergies | TEXT | NULLABLE | 过敏史 |
| current_medications | TEXT | NULLABLE | 当前用药 |
| medical_history | TEXT | NULLABLE | 就医历史 |
| recent_reports | TEXT | NULLABLE | 近期检查报告 |
| diet_habits | TEXT | NULLABLE | 饮食习惯 |
| exercise_frequency | VARCHAR(32) | NULLABLE | 运动频率 |
| sleep_quality | VARCHAR(32) | NULLABLE | 睡眠质量 |
| smoking | BOOLEAN | NULLABLE | 是否吸烟 |
| drinking | BOOLEAN | NULLABLE | 是否饮酒 |
| notes | TEXT | NULLABLE | 其他备注 |
| created_at | DATETIME | | 创建时间 |
| updated_at | DATETIME | | 更新时间 |

> **`chronic_diseases` 存储格式**：JSON 数组字符串，如 `'["高血压","糖尿病","冠心病"]'`。前端负责序列化/反序列化。

---

## 四、API 接口文档

### 4.1 认证接口 (`/api/auth`)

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

#### POST /api/auth/doctor-login

管理员用户名密码登录（也用于历史兼容的医生登录）。

**请求体：**
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**响应：** 同 login 格式，user.role 为 `"admin"`。

#### GET /api/auth/profile

获取当前用户信息。**请求头：** `Authorization: Bearer {token}`

---

### 4.2 AI 会话接口 (`/api/sessions`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/sessions | 获取会话列表（分页） |
| POST | /api/sessions | 创建新会话 |
| DELETE | /api/sessions/{session_uid} | 删除会话（软删除） |
| GET | /api/sessions/{session_uid}/messages | 获取会话消息列表 |

### 4.3 AI 聊天接口 (`/api/chat`)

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

### 4.4 健康档案接口 (`/api/health-profile`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/health-profile | 获取当前用户健康档案（null 表示未填写） |
| PUT | /api/health-profile | 创建或更新健康档案（upsert，BMI 自动计算） |

---

### 4.5 患者问诊接口 (`/api/consultation`)

患者发起的医生问诊流程。

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/consultation/doctors | 浏览医生列表（支持搜索） |
| GET | /api/consultation/doctors/{id} | 查看医生详情 |
| POST | /api/consultation/sessions | 创建/获取问诊会话（传 doctor_id） |
| GET | /api/consultation/sessions | 我的问诊列表 |
| GET | /api/consultation/sessions/{uid}/messages | 问诊消息列表 |
| POST | /api/consultation/sessions/{uid}/send | 患者发送消息 |

### 4.6 医生端接口 (`/api/doctor-portal`)

需要医生角色（`require_doctor`）。

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/doctor-portal/stats | 医生统计（问诊数、患者数、消息数） |
| GET | /api/doctor-portal/consultations | 问诊会话列表 |
| GET | /api/doctor-portal/consultations/{uid}/messages | 会话消息 |
| POST | /api/doctor-portal/consultations/{uid}/reply | 医生回复消息 |

### 4.7 管理端接口 (`/api/admin`)

需要管理员角色（`require_admin`），部分接口需要超级管理员（`require_super_admin`）。

| 方法 | 路径 | 权限 | 说明 |
|------|------|------|------|
| GET | /api/admin/stats | admin | 统计数据（患者数 + 医生数） |
| GET | /api/admin/patients | admin | 患者列表（分页、搜索） |
| GET | /api/admin/patients/{id} | admin | 患者详情 |
| GET | /api/admin/patients/{id}/profile | admin | 患者健康档案 |
| GET | /api/admin/patients/{id}/sessions | admin | 患者会话列表 |
| GET | /api/admin/doctors | admin | 医生列表 |
| POST | /api/admin/doctors/authorize | admin | 授权医生（openid + 信息） |
| PUT | /api/admin/doctors/{id}/revoke | admin | 撤销医生授权 |
| POST | /api/admin/doctors/{id}/photo | admin | 上传医生头像 |
| GET | /api/admin/admins | super_admin | 管理员列表 |
| POST | /api/admin/admins | super_admin | 创建管理员 |
| DELETE | /api/admin/admins/{id} | super_admin | 删除管理员 |

#### 医生授权流程

```
管理员在管理端填写医生信息（微信 openid、昵称、专业）
→ POST /api/admin/doctors/authorize
→ 后端创建 user (role=doctor) + doctor_profiles 记录
→ 医生用微信登录小程序时，通过 openid 匹配到 doctor 角色
→ 自动进入医生端
```

### 4.8 健康检查

#### GET /api/health

返回 `{"status": "ok"}`

---

## 五、核心业务流程

### 5.1 患者微信登录

```
用户 → 小程序 → 后端 → 微信服务器
1. uni.login() 获取 code
2. POST /api/auth/login { code }
3. 后端调微信 jscode2session 获取 openid
4. 查找/创建 patient 用户，签发 JWT
5. 前端存储 token，跳转到 patient-home
```

### 5.2 管理员登录

```
管理员 → H5 浏览器 → 后端
1. 在登录页切换到管理员登录表单
2. POST /api/auth/doctor-login { username, password }
3. 后端 bcrypt 验证密码，签发 JWT (role=admin)
4. 前端存储 token，跳转到 admin/patients
```

### 5.3 医生微信登录

```
医生 → 小程序 → 后端
1. uni.login() 获取 code（与患者相同入口）
2. POST /api/auth/login { code }
3. 后端通过 openid 查到 role=doctor 的用户
4. 签发 JWT (role=doctor)
5. 前端根据 role 跳转到 doctor-portal/consultations
```

> 前提：管理员已在管理端通过"授权医生"功能创建了该医生的 openid 记录。

### 5.4 患者发起医生问诊

```
1. 患者进入"找医生"页面，浏览医生列表
2. 选择医生 → POST /api/consultation/sessions { doctor_id }
3. 进入问诊对话页面
4. POST /api/consultation/sessions/{uid}/send 发送消息
5. 医生在医生端看到该问诊会话，回复消息
6. 患者拉取最新消息查看回复
```

### 5.5 AI 对话流程

```
1. 患者发送问题 → POST /api/chat/completions { session_id, content }
2. 后端保存用户消息到 DB
3. 获取最近 20 条上下文构建 LLM 请求
4. 调用通义千问 API (stream=true)
5. SSE 逐块返回给前端，实时显示
6. 流结束后保存 AI 回复到 DB，更新会话标题
```

---

## 六、页面导航结构

### 6.1 患者端导航

```
登录页 ──微信登录──▶ 患者首页
                      │
                      ├── Tab: 首页 (/pages/patient-home/patient-home)
                      │   ├── 健康概览卡片
                      │   ├── 快捷入口（AI 诊室 / 找医生 / 查用药 / 看报告）
                      │   └── 最近问诊列表
                      │
                      ├── Tab: 咨询 (/pages/sessions/sessions)
                      │   ├── AI 会话列表
                      │   ├── 创建新会话 → /pages/chat/chat
                      │   └── 点击会话 → /pages/chat/chat
                      │
                      └── Tab: 我的 (/pages/profile/profile)
                          ├── 用户信息、健康档案入口
                          └── 退出登录

  独立页面:
  ├── /pages/ai-clinic/ai-clinic        AI 诊室
  ├── /pages/report/report              看报告
  ├── /pages/medication/medication      查用药
  ├── /pages/health-profile/index       健康档案查看
  ├── /pages/health-profile/edit        健康档案编辑
  ├── /pages/consultation/doctors       选择医生
  ├── /pages/consultation/sessions      我的问诊
  └── /pages/consultation/chat          问诊对话
```

### 6.2 医生端导航

```
登录页 ──微信登录(授权医生)──▶ 问诊列表
                                │
                                ├── Tab: 问诊列表 (/pages/doctor-portal/consultations/consultations)
                                │   ├── 统计卡片（问诊数、患者数、消息数）
                                │   ├── 会话列表
                                │   └── 点击 → 问诊详情
                                │       └── /pages/doctor-portal/consultation-detail/consultation-detail
                                │           ├── 消息列表
                                │           └── 输入框回复
                                │
                                └── Tab: 我的 (/pages/doctor-portal/profile/profile)
                                    ├── 医生信息
                                    └── 退出登录
```

### 6.3 管理端导航

```
登录页 ──用户名密码──▶ 患者管理
                        │
                        │  ┌──────────────────────────────────────────┐
                        │  │  AdminLayout                             │
                        │  │  ┌─────────┐  ┌─────────────────────┐   │
                        │  │  │ Sidebar  │  │  Header + Content   │   │
                        │  │  │          │  │                     │   │
                        │  │  │ 患者管理  │  │  (各功能页面)        │   │
                        │  │  │ 医生管理  │  │                     │   │
                        │  │  │ 管理员*  │  │                     │   │
                        │  │  │          │  │                     │   │
                        │  │  │ 退出登录  │  │                     │   │
                        │  │  └─────────┘  └─────────────────────┘   │
                        │  └──────────────────────────────────────────┘
                        │
                        ├── 患者管理 (/pages/admin/patients/patients)
                        │   ├── 统计卡片（患者数 + 医生数）
                        │   ├── 搜索 + 患者列表
                        │   └── 点击 → 患者详情 (/pages/admin/patient-detail/patient-detail)
                        │
                        ├── 医生管理 (/pages/admin/doctors/doctors)
                        │   ├── 医生列表（头像、姓名、专业、状态）
                        │   ├── 授权医生（填写 openid + 信息）
                        │   ├── 撤销医生授权
                        │   └── 点击头像上传/更换照片
                        │
                        └── 管理员管理 (/pages/admin/admins/admins) ★超管专属
                            ├── 管理员列表
                            ├── 添加管理员
                            └── 删除管理员

  * "管理员管理"仅超级管理员可见
```

### 6.4 自定义导航说明

#### CustomTabBar（患者端 + 医生端）

- 以 `<CustomTabBar active="home" />` 方式嵌入 Tab 页面底部
- 根据 `userStore.role` 渲染不同的 Tab 列表
  - 患者：首页 / 咨询 / 我的
  - 医生：问诊列表 / 我的
- 导航使用 `uni.reLaunch()` 实现 Tab 切换
- `pages.json` 中不配置原生 tabBar

#### AdminLayout（管理端）

- 统一布局组件，包含固定左侧栏 (220px) + 顶栏 (56px) + 内容区
- 以 `<AdminLayout active="patients" title="患者管理">` 包裹管理端页面
- 左侧栏：深色背景 (#1e293b)，导航项 + 退出登录按钮
- 所有管理端页面使用 `navigationStyle: "custom"`

---

## 七、项目配置说明

### 7.1 环境变量 (.env)

```bash
# 数据库连接
DATABASE_URL=mysql+aiomysql://root:wenzheng123@localhost:3306/wenzheng

# JWT 配置
JWT_SECRET_KEY=your-jwt-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=10080    # 7 天过期

# 微信小程序配置
WECHAT_APP_ID=wxfd5d836dd5d85602
WECHAT_APP_SECRET=your-app-secret

# LLM 大模型配置
LLM_PROVIDER=qwen
LLM_API_KEY=your-dashscope-api-key
LLM_API_BASE=https://dashscope.aliyuncs.com/compatible-mode/v1
LLM_MODEL=qwen-plus

# 文件上传目录
UPLOAD_DIR=uploads
```

### 7.2 前端配置

**API 地址** (`frontend/src/utils/constants.ts`)：
```typescript
export const API_BASE_URL = 'http://121.40.80.98:8080'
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

## 八、部署文档

### 8.1 服务器信息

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

### 8.2 首次部署流程

```bash
# 1. 安装系统依赖
apt update && apt install -y python3 python3-venv python3-pip \
    nginx mysql-server supervisor git sshpass

# 2. 创建项目目录 & 克隆代码
mkdir -p /opt/app /var/log/wenzheng
cd /opt/app && git clone <repo-url> wenzheng-app

# 3. Python 环境
cd wenzheng-app
python3 -m venv venv && source venv/bin/activate
pip install -r backend/requirements.txt gunicorn

# 4. 数据库
mysql -u root -e "CREATE DATABASE IF NOT EXISTS wenzheng CHARACTER SET utf8mb4;"
cp backend/.env.example backend/.env   # 编辑 .env
cd backend && alembic upgrade head     # 执行迁移（包含默认 admin 账号）
cd ..

# 5. Nginx + Supervisor 配置
cp deploy/nginx.conf /etc/nginx/sites-available/wenzheng
ln -sf /etc/nginx/sites-available/wenzheng /etc/nginx/sites-enabled/wenzheng
rm -f /etc/nginx/sites-enabled/default
cp deploy/supervisor.conf /etc/supervisor/conf.d/wenzheng.conf

# 6. 启动
supervisorctl reread && supervisorctl update
nginx -t && systemctl reload nginx
```

> 数据库迁移 004 会自动创建默认超级管理员：admin/admin123

### 8.3 前端构建与发布

```bash
cd frontend
npm install
npm run build:mp-weixin    # 构建微信小程序
# 输出：dist/build/mp-weixin/
# 用微信开发者工具导入此目录并上传

# 注意：静态图片会打包进主包，需控制总大小 < 2MB
```

### 8.4 Nginx 配置

```nginx
server {
    listen 8080;
    server_name _;

    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    # SSE 流式接口特殊配置
    location /api/chat/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header Connection '';
        proxy_http_version 1.1;
        chunked_transfer_encoding on;
        proxy_buffering off;
        proxy_cache off;
        gzip off;
        proxy_read_timeout 600s;
        proxy_send_timeout 600s;
    }

    # 静态文件（医生头像等）
    location /uploads/ {
        proxy_pass http://127.0.0.1:8000;
    }

    location /health {
        proxy_pass http://127.0.0.1:8000/api/health;
    }
}
```

### 8.5 Supervisor 配置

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

### 8.6 日常部署

```bash
bash /opt/app/wenzheng-app/deploy/deploy.sh
```

脚本执行：备份 → git pull → pip install → alembic upgrade → 重启 → 健康检查（失败自动回滚）。

### 8.7 部署检查清单

- [ ] `.env` 配置正确（JWT 密钥、微信密钥、LLM API Key）
- [ ] MySQL 正常运行，数据库已创建
- [ ] `alembic upgrade head` 已执行
- [ ] 默认管理员账号可登录（admin/admin123）
- [ ] Nginx 配置正确并已 reload
- [ ] Supervisor 已启动后端进程
- [ ] `curl http://121.40.80.98:8080/api/health` 返回 `{"status":"ok"}`
- [ ] 前端已构建并上传微信开发者工具
- [ ] 通义千问 API Key 有效

---

## 九、本地开发指南

### 9.1 环境要求

- Node.js >= 18
- Python >= 3.11
- MySQL 8.0（或 Docker）
- 微信开发者工具（小程序调试）

### 9.2 启动步骤

#### Docker Compose（推荐）

```bash
cd wenzheng-app
docker compose up -d         # 启动 MySQL + 后端

cd frontend
npm install
npx uni --host 0.0.0.0      # H5 预览 http://localhost:5173
```

#### 手动启动

```bash
# 后端
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env         # 编辑配置
alembic upgrade head         # 数据库迁移（自动创建 admin 账号）
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 前端
cd frontend
npm install
npm run dev:h5               # H5 浏览器预览
npm run dev:mp-weixin        # 微信小程序编译
```

### 9.3 开发模式登录

- **患者**：传 `code: "dev_test_code"` 可跳过微信验证
- **管理员**：登录页切换到管理员表单，输入 admin/admin123
- **医生**：需先在管理端授权一个医生 openid，然后用对应微信号登录

---

## 十、AI 系统提示词

```
你是智慢康的智能问诊助手，专注于慢性病康复领域。
你可以解答关于高血压、糖尿病、心脑血管疾病、慢性呼吸系统疾病等慢性病的
康复指导、用药咨询、饮食建议、运动方案等问题。
请用专业、准确、通俗易懂的语言回答用户的问题。
重要提示：你的回答仅供参考，不能替代专业医生的诊断和治疗建议，如有严重症状请及时就医。
```

每次对话携带最近 **20 条消息**作为上下文。

---

## 十一、安全说明

| 项目 | 措施 |
|------|------|
| 患者/医生认证 | 微信 OAuth + JWT Token（7天有效期） |
| 管理员认证 | 用户名 + bcrypt 密码哈希 + JWT Token |
| JWT Payload | 包含 `sub` (user_id) + `role` (patient/doctor/admin) |
| 接口鉴权 | 所有业务接口均需 Bearer Token |
| 角色控制 | `require_doctor` / `require_admin` / `require_super_admin` |
| 数据隔离 | 患者只能访问自己的会话、消息和档案 |
| 医生隔离 | 医生只能查看分配给自己的问诊会话 |
| 密码存储 | bcrypt 哈希，不可逆 |
| 文件上传 | 限制 5MB，仅 jpg/png，存储在 uploads/ 目录 |
| 敏感配置 | .env 文件不入库（.gitignore 已排除） |
| 数据删除 | 会话软删除（保留数据，标记 is_deleted） |
| CORS | 当前允许所有来源（生产环境建议限制） |
| 医疗免责 | AI 回复附带"仅供参考"声明 |

---

## 十二、常用运维命令

```bash
# === 服务管理 ===
tail -f /var/log/wenzheng/backend-stdout.log     # 查看日志
supervisorctl restart wenzheng-backend            # 重启后端
supervisorctl status wenzheng-backend             # 查看状态
nginx -t && systemctl reload nginx                # 重载 Nginx

# === 数据库 ===
cd /opt/app/wenzheng-app/backend
source /opt/app/wenzheng-app/venv/bin/activate
alembic upgrade head                              # 执行迁移

# 查看各角色用户
mysql -u root -p wenzheng -e "SELECT id, nickname, role, username, is_super_admin FROM users;"

# 查看医生列表
mysql -u root -p wenzheng -e "SELECT dp.id, u.nickname, dp.specialty, dp.is_active FROM doctor_profiles dp JOIN users u ON dp.user_id = u.id;"

# === 健康检查 ===
curl http://121.40.80.98:8080/api/health

# === 部署 ===
bash /opt/app/wenzheng-app/deploy/deploy.sh
```

---

## 十三、数据库迁移历史

| 版本 | 文件 | 说明 |
|------|------|------|
| 001 | 001_initial.py | 初始表结构（users, sessions, messages） |
| 002 | 002_add_doctor_fields_and_health_profiles.py | 医生字段 + health_profiles 表 |
| 003 | 003_add_gender_to_health_profiles.py | health_profiles 增加 gender 字段 |
| 004 | 004_three_portal_refactoring.py | 三端重构：doctor_profiles 表、session_type/doctor_id、is_super_admin、默认 admin 账号 |

---

## 十四、版本历史

### v3.0.0 (2026-03-13)

**三端架构重构（当前版本）：**

*架构变更*
- 从双角色（患者/医生）升级为三端架构（患者端/医生端/管理端）
- 原"医生"角色重定义为"管理员"，新"医生"角色通过微信登录+授权机制
- 新增超级管理员概念（is_super_admin），拥有管理员管理权限

*管理端*
- 新增 AdminLayout 左侧栏布局（替代 TabBar）
- 新增患者管理、医生管理（授权/撤销/照片上传）、管理员管理页面
- 默认超级管理员账号：admin/admin123

*医生端*
- 新增 doctor_profiles 表（专业、医院、科室、简介等）
- 医生通过微信登录（需管理员预先授权 openid）
- 问诊列表、问诊详情、消息回复功能

*患者端*
- 新增"找医生"问诊功能（选择医生→创建会话→对话）
- 新增 AI 诊室、看报告、查用药功能入口
- sessions 表新增 session_type (ai/doctor) 和 doctor_id 字段

*管理端 UI 重构 (v3.0.1)*
- 管理端导航从 TabBar 改为 Sidebar 布局
- 新增 AdminLayout.vue 统一布局组件
- 精简管理端页面（移除 admin/index、session-messages、profile）
- 新增医生头像上传接口 POST /api/admin/doctors/{id}/photo
- Stats 简化为 patient_count + doctor_count

### v2.0.2 (2026-03-12)

**包体积优化：**
- 修复微信小程序上传失败（80051：2520KB > 2MB 限制）
- 压缩 logo.png (94%) 和 mascot.png (83%)，产物从 2520KB 降至 908KB

### v2.0.0 (2026-03-11)

**双角色系统：**
- 新增医生角色、健康档案模块、自定义 TabBar
- 新增患者首页、独立问诊记录页

### v1.0.0 (2026-03-11)

**初始版本：**
- 微信登录、AI 问诊（SSE 流式）、会话管理、Markdown 渲染

---

## 十五、后续扩展建议

1. **域名 + HTTPS**：微信小程序正式发布要求 HTTPS
2. **CORS 限制**：生产环境限制 `allow_origins`
3. **限流防刷**：聊天接口增加频率限制
4. **知识库 RAG**：接入检索增强，提供更精准的慢病康复信息
5. **消息推送**：微信模板消息通知患者（医生回复时）
6. **医生端增强**：医生个人资料编辑、问诊统计仪表盘
7. **健康档案增强**：支持上传检查报告图片/PDF
8. **多模型支持**：LLM 基类已设计好扩展点
9. **监控告警**：Prometheus + Grafana 监控
10. **消息实时推送**：WebSocket 替代轮询获取新消息
