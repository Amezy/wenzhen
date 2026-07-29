# 智益康 - 智能健康问诊平台

> 项目文档 v3.10.0 | 更新时间: 2026-04-02

---

## 一、项目概述

### 1.1 项目简介

**智益康** 是一款基于 AI 大模型的智能健康问诊平台。系统采用**三端架构**，同时服务于患者、医生和管理员：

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
| 医生问诊 | 患者 | 选择医生 → 创建问诊会话 → 发送消息（文字+图片） |
| 问诊回复 | 医生 | 查看问诊列表 → 查看消息 → 回复患者（文字+图片） |
| 会话管理 | 患者 | 支持创建、删除、切换多个 AI 对话 |
| 健康档案 | 患者 | 体型数据、健康数据、就医资料、生活信息 |
| 看报告 | 患者 | AI 辅助解读检查报告 |
| 查用药 | 患者 | AI 辅助查询药品信息 |
| 患者管理 | 管理员 | 查看患者列表和基本信息 |
| 医生管理 | 管理员 | 预录入医生手机号+姓名、编辑资料、上传照片、解绑/撤销授权 |
| 管理员管理 | 超级管理员 | 创建/删除管理员账号 |
| 科普文章 | 患者 | 浏览健康科普文章（分类筛选、点赞、图文混排） |
| 文章管理 | 医生/管理员 | 撰写/编辑文章、插入图片、管理端审核发布 |
| 推荐问题 | 患者 | AI 助理主页展示 3 个随机推荐问题，点击即可发送 |
| 推荐问题管理 | 管理员 | CRUD 管理推荐问题库，支持 AI 一键批量生成 |
| 问题反馈 | 患者 | 提交反馈（类型+详情+截图），查看反馈列表和管理员回复 |
| 反馈管理 | 管理员 | 查看全部反馈、筛选、回复、更新状态、删除 |
| 医生绑定 | 医生 | 微信登录后通过手机号+姓名双重验证绑定医生身份 |
| 语音问诊 | 患者 | 微信同声传译插件 ASR + TTS，语音交互式 AI 问诊（仅小程序端） |
| 关怀模式 | 患者 | 字体增大 30%、图标放大、间距增加，方便老年用户操作 |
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
| 患者 (patient) | 微信一键登录 | AI 问诊、医生问诊、健康档案、看报告、查用药、科普文章 | 底部 CustomTabBar（首页/AI助理/我的） |
| 医生 (doctor) | 微信登录 + 手机号姓名验证绑定 | 查看问诊列表、回复患者消息、撰写科普文章 | 底部 CustomTabBar（问诊列表/文章/我的） |
| 管理员 (admin) | 用户名+密码 (H5) | 患者管理、医生管理、文章管理、推荐问题管理、反馈管理 | 左侧栏 AdminLayout Sidebar |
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
│  │  ├── users              用户表（patient/admin）            │  │
│  │  ├── doctor_profiles    医生资料表                        │  │
│  │  ├── sessions           会话表（AI/医生问诊）             │  │
│  │  ├── messages           消息表                            │  │
│  │  ├── health_profiles    健康档案表                        │  │
│  │  ├── articles             科普文章表                        │  │
│  │  ├── article_likes        文章点赞表                        │  │
│  │  ├── suggested_questions  推荐问题表                        │  │
│  │  ├── feedbacks            问题反馈表                        │  │
│  │  ├── llm_configs          大模型配置表                      │  │
│  │  └── llm_usage_logs       用量日志表                        │  │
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
│   │   ├── doctor-detail/
│   │   │   └── doctor-detail.vue  # 医生详情页
│   │   ├── sessions/
│   │   │   └── sessions.vue   # 我的问诊列表
│   │   └── chat/
│   │       └── chat.vue       # 医生问诊对话
│   │
│   ├── articles/              # ── 科普文章（患者端） ──
│   │   ├── list/
│   │   │   └── list.vue       # 文章列表（分类筛选、搜索、封面图）
│   │   └── detail/
│   │       └── detail.vue     # 文章详情（图文混排、点赞、大图预览）
│   │
│   ├── feedback/              # ── 问题反馈（患者端） ──
│   │   ├── list/
│   │   │   └── list.vue       # 我的反馈列表
│   │   └── submit/
│   │       └── submit.vue     # 提交反馈（类型+详情+截图）
│   │
│   ├── doctor-portal/         # ── 医生端 ──
│   │   ├── consultations/
│   │   │   └── consultations.vue  # 问诊列表（统计+会话列表）
│   │   ├── consultation-detail/
│   │   │   └── consultation-detail.vue  # 问诊详情（消息+回复）
│   │   ├── articles/
│   │   │   └── articles.vue   # 我的文章列表
│   │   ├── article-edit/
│   │   │   └── article-edit.vue  # 文章编辑（插入图片、封面上传）
│   │   └── profile/
│   │       └── profile.vue    # 医生个人页
│   │
│   └── admin/                 # ── 管理端 ──
│       ├── dashboard/
│       │   └── dashboard.vue  # 数据概览大屏（指标卡片+用量+趋势图）
│       ├── patients/
│       │   └── patients.vue   # 患者管理（搜索+列表）
│       ├── patient-detail/
│       │   └── patient-detail.vue  # 患者详情
│       ├── patient-sessions/
│       │   └── patient-sessions.vue  # 患者会话列表
│       ├── doctors/
│       │   └── doctors.vue    # 医生管理（列表+授权+照片上传）
│       ├── articles/
│       │   └── articles.vue   # 文章管理（审核、编辑、插入图片）
│       ├── questions/
│       │   └── questions.vue  # 推荐问题管理（CRUD + AI 生成）
│       ├── feedback/
│       │   └── feedback.vue   # 反馈管理（列表+筛选+回复+状态切换）
│       ├── llm-config/
│       │   └── llm-config.vue # 大模型配置管理（超管专属）
│       └── admins/
│           └── admins.vue     # 管理员管理（超管专属）
│
├── components/                # ── 组件 ──
│   ├── AdminLayout.vue        # 管理端布局（Sidebar + Header + Content slot）
│   ├── CustomTabBar.vue       # 自定义底部导航（患者端 + 医生端）
│   ├── MessageBubble.vue      # 消息气泡（支持文字/图片/PDF，assistantLabel 可自定义左侧头像）
│   ├── InputBar.vue           # 输入框 + 发送按钮（showImage 启用图片选择）
│   ├── SessionCard.vue        # 会话卡片（支持滑动删除）
│   ├── StreamingText.vue      # 流式文本动画
│   ├── LoadingDots.vue        # 加载动画
│   ├── MarkdownRender.vue     # Markdown 渲染
│   ├── VoiceOverlay.vue        # 语音问诊全屏浮层（ASR + TTS 队列播报，仅小程序端）
│   ├── EmptyState.vue         # 空状态提示
│   └── SvgIcon.vue            # 统一 SVG 图标组件（纯 SVG data URI，无依赖）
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
│   ├── article.ts             # 科普文章接口（列表、详情、点赞、图片上传）
│   ├── suggested-question.ts  # 推荐问题接口（患者端+管理端）
│   ├── feedback.ts            # 问题反馈接口（患者端+管理端）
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
│   ├── format.ts              # 日期/文本格式化
│   ├── voice.ts               # 语音服务（ASR + TTS 队列 + 断句 + 状态机，仅小程序端）
│   └── article-content.ts     # 文章内容解析（图文混排标记解析）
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
│   │   ├── admin.py               # /api/admin/*         管理端接口
│   │   ├── article.py             # /api/articles/*      科普文章接口（公开）
│   │   ├── suggested_question.py  # /api/suggested-questions  推荐问题（公开）
│   │   └── feedback.py            # /api/feedback/*           问题反馈接口
│   │
│   ├── models/                    # ORM 数据模型
│   │   ├── __init__.py
│   │   ├── user.py                # User（role: patient/admin, is_super_admin）
│   │   ├── doctor_profile.py      # DoctorProfile（specialty, hospital, is_active...）
│   │   ├── session.py             # Session（session_type: ai/doctor, doctor_id）
│   │   ├── message.py             # Message（role: user/assistant/system）
│   │   ├── health_profile.py     # HealthProfile（身高体重、疾病史、用药...）
│   │   ├── article.py            # Article + ArticleLike（科普文章、点赞）
│   │   ├── suggested_question.py # SuggestedQuestion（推荐问题）
│   │   ├── feedback.py           # Feedback（问题反馈）
│   │   ├── llm_config.py         # LLMConfig（大模型配置）
│   │   └── llm_usage_log.py      # LLMUsageLog（用量日志）
│   │
│   ├── schemas/                   # Pydantic 数据校验
│   │   ├── auth.py                # 认证请求/响应
│   │   ├── session.py             # 会话请求/响应（含 ConsultationSession/DoctorConsultationSession）
│   │   ├── message.py             # 消息请求/响应
│   │   ├── chat.py                # 聊天请求/响应
│   │   ├── doctor_profile.py      # 医生资料请求/响应（DoctorProfileCreate 使用 phone）
│   │   ├── health_profile.py     # 健康档案请求/响应
│   │   ├── article.py            # 文章请求/响应
│   │   ├── suggested_question.py # 推荐问题请求/响应
│   │   ├── feedback.py           # 反馈请求/响应
│   │   └── llm_config.py         # LLM 配置/用量请求/响应
│   │
│   ├── services/                  # 业务逻辑层
│   │   ├── auth_service.py        # 微信登录 + 管理员登录 + 医生绑定 + JWT 签发
│   │   ├── session_service.py     # AI 会话增删查
│   │   ├── chat_service.py        # AI 对话流式处理（核心）
│   │   ├── health_profile_service.py  # 健康档案 CRUD
│   │   ├── consultation_service.py    # 患者问诊（创建会话、发送消息）
│   │   ├── doctor_portal_service.py   # 医生端（问诊列表、回复）
│   │   ├── admin_service.py       # 管理端（数据大屏/患者/医生/管理员管理）
│   │   ├── doctor_service.py      # 医生信息查询
│   │   ├── article_service.py     # 文章 CRUD、点赞、分类
│   │   ├── wechat_service.py      # 微信 access_token 获取与缓存
│   │   ├── suggested_question_service.py  # 推荐问题 CRUD + AI 生成
│   │   ├── feedback_service.py    # 问题反馈 CRUD
│   │   ├── llm_config_service.py  # LLM 模型配置 CRUD + 激活
│   │   ├── llm_usage_service.py   # LLM 用量统计 + 日志查询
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
│       ├── 004_three_portal_refactoring.py             # 三端重构（核心迁移）
│       ├── 005_add_birth_date_and_surgery.py           # health_profiles 增加 birth_date/surgery_history
│       ├── 006_add_nickname_to_doctor_profiles.py      # doctor_profiles 增加 nickname
│       ├── 007_create_articles_table.py                # articles 表（科普文章）
│       ├── 008_add_article_likes.py                    # article_likes 表（点赞）
│       ├── 009_separate_doctor_accounts.py             # doctor_profiles 增加 phone, user_id 改 nullable
│       ├── 010_revert_doctor_role.py                   # 回滚 doctor role 变更
│       ├── 011_add_doctor_gender_age.py                # doctor_profiles 增加 gender/age
│       ├── 012_doctor_birth_date_and_id_card.py        # doctor_profiles 增加 birth_date/id_card
│       ├── 013_create_suggested_questions.py           # suggested_questions 表（推荐问题）
│       ├── 014_add_doctor_profile_id_to_sessions.py    # sessions 增加 doctor_profile_id
│       ├── 015_create_feedbacks.py                     # feedbacks 表（问题反馈）
│       └── 016_create_llm_tables.py                    # llm_configs + llm_usage_logs 表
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
│ role (patient/admin) │  │    │ allergies            │
│                      │  │    │ current_medications  │
│ username (UNIQUE)    │  │    │ ...                  │
│ password_hash        │  │    └──────────────────────┘
│ is_super_admin       │  │
│ phone                │  │    ┌──────────────────────┐
│ created_at           │  │    │  doctor_profiles      │
│ updated_at           │  │    ├──────────────────────┤
└──────────┬───────────┘  ├───▶│ id (PK)              │
           │              │    │ user_id (FK,NULL)    │
           │              │    │ phone, nickname      │
┌──────────▼───────────┐  │    │ title, specialty     │
│      sessions         │  │    │ hospital, department │
├──────────────────────┤  │    │ introduction         │
│ id (PK)              │  │    │ avatar_url           │
│ session_uid (UNIQUE)  │  │    │ is_active            │
│ user_id (FK)          │──┤    └──────────────────────┘
│ session_type          │  │
│   (ai / doctor)      │  │
│ doctor_id (FK,NULL)   │──┤
│ doctor_profile_id     │  │    ┌──────────────────────┐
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

┌──────────────────────┐       ┌──────────────────────┐
│      articles         │       │   article_likes       │
├──────────────────────┤       ├──────────────────────┤
│ id (PK)              │──────▶│ id (PK)              │
│ title                │       │ article_id (FK)      │
│ content              │       │ user_id (FK)         │
│ summary              │       │ created_at           │
│ category             │       └──────────────────────┘
│ cover_image_url      │
│ author_id (FK→users) │
│ status (draft/       │
│   pending/published/ │
│   rejected)          │
│ view_count           │
│ like_count           │
│ created_at           │
│ updated_at           │
└──────────────────────┘

┌──────────────────────┐       ┌──────────────────────┐
│  suggested_questions  │       │      feedbacks        │
├──────────────────────┤       ├──────────────────────┤
│ id (PK)              │       │ id (PK)              │
│ content              │       │ user_id (FK→users)   │
│ is_active            │       │ category             │
│ sort_order           │       │ content              │
│ created_at           │       │ images (JSON)        │
│ updated_at           │       │ status               │
└──────────────────────┘       │ admin_reply          │
                               │ created_at           │
                               │ updated_at           │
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
| **role** | VARCHAR(16) | DEFAULT 'patient' | **角色：patient / admin**（医生通过 doctor_profiles 表识别，不修改 role） |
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
| user_id | BIGINT | FK → users.id, NULLABLE | 关联微信用户（绑定后填入，未绑定为 NULL） |
| phone | VARCHAR(20) | NULLABLE | 手机号（管理员预录入，用于绑定验证） |
| nickname | VARCHAR(128) | DEFAULT '医生' | 医生姓名 |
| gender | VARCHAR(8) | NULLABLE | 性别 |
| birth_date | VARCHAR(16) | NULLABLE | 出生日期 |
| id_card | VARCHAR(18) | NULLABLE | 身份证号 |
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
| **doctor_id** | BIGINT | FK → users.id, NULLABLE | **关联医生用户（绑定后回填）** |
| **doctor_profile_id** | BIGINT | NULLABLE, INDEX | **关联医生资料（创建时即设置）** |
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
| chronic_diseases | TEXT | NULLABLE | 疾病列表（JSON 数组字符串） |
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

> **`chronic_diseases` 存储格式**：JSON 数组字符串，如 `'["高血压","糖尿病","冠心病"]'`。前端负责序列化/反序列化。字段名保持不变以兼容现有数据库结构。

#### articles 表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| title | VARCHAR(256) | NOT NULL | 文章标题 |
| content | TEXT | NOT NULL | 正文（支持 `![image](url)` 图文混排标记） |
| summary | VARCHAR(512) | NULLABLE | 摘要 |
| category | VARCHAR(64) | DEFAULT '其他' | 分类（健康知识/养生保健/饮食营养/运动健康/心理健康/用药指南/其他） |
| cover_image_url | VARCHAR(512) | NULLABLE | 封面图 URL |
| author_id | BIGINT | FK → users.id | 作者（医生） |
| status | VARCHAR(16) | DEFAULT 'draft' | 状态：draft/pending/published/rejected |
| view_count | INT | DEFAULT 0 | 浏览次数 |
| like_count | INT | DEFAULT 0 | 点赞数 |
| created_at | DATETIME | | 创建时间 |
| updated_at | DATETIME | | 更新时间 |

> **图文混排方式**：在 content 中使用 `![image](/uploads/articles/xxx.jpg)` 标记（独占一行），前端解析为 text/image 段落交替渲染。

#### article_likes 表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| article_id | BIGINT | FK → articles.id | 文章 |
| user_id | BIGINT | FK → users.id | 用户 |
| created_at | DATETIME | | 点赞时间 |

> UNIQUE 约束：(article_id, user_id)，每人对每篇文章只能点赞一次。

#### suggested_questions 表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| content | VARCHAR(512) | NOT NULL | 问题内容 |
| is_active | BOOLEAN | DEFAULT TRUE | 是否启用 |
| sort_order | INT | DEFAULT 0 | 排序权重 |
| created_at | DATETIME | | 创建时间 |
| updated_at | DATETIME | | 更新时间 |

#### feedbacks 表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| user_id | BIGINT | FK → users.id, INDEX | 提交用户 |
| category | VARCHAR(32) | DEFAULT 'other' | 类型：bug / experience / suggestion / other |
| content | TEXT | NOT NULL | 详情描述 |
| images | TEXT | NULLABLE | 图片 URL JSON 数组，如 `["url1","url2"]` |
| status | VARCHAR(16) | DEFAULT 'pending', INDEX | 状态：pending / processing / resolved / closed |
| admin_reply | TEXT | NULLABLE | 管理员回复 |
| created_at | DATETIME | | 创建时间 |
| updated_at | DATETIME | | 更新时间 |

> 反馈类型：功能异常(bug) / 体验问题(experience) / 功能建议(suggestion) / 其他(other)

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
    "is_doctor": false,
    "doctor_nickname": null,
    "doctor_avatar_url": null,
    "is_super_admin": false,
    "username": null,
    "phone": null,
    "created_at": "2026-03-11T10:00:00"
  }
}
```

> `is_doctor` 基于 `doctor_profiles` 表查询（是否有活跃的医生记录），不依赖 `user.role`。

> 开发模式：code 传 `dev_test_code` 可跳过微信验证，返回测试用户。

#### POST /api/auth/admin-login

管理员用户名密码登录。

**请求体：**
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**响应：** 同 login 格式，user.role 为 `"admin"`。

#### POST /api/auth/bind-doctor

医生身份绑定（手机号+姓名双重验证）。需已登录（Bearer token）。

**请求体：**
```json
{
  "phone": "13612345678",
  "name": "张三"
}
```

**响应：** 同 login 格式，返回新 token 和更新后的用户信息（is_doctor=true）。

**错误码：**
- 404 — 未授权的手机号，请联系管理员
- 403 — 该账号已停用 / 姓名与手机号不匹配 / 该医生已被其他微信用户绑定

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
| POST | /api/consultation/sessions | 创建/获取问诊会话（传 doctor_profile_id） |
| GET | /api/consultation/sessions | 我的问诊列表（含医生昵称/头像/科室/最后消息） |
| GET | /api/consultation/sessions/{uid}/messages | 问诊消息列表 |
| POST | /api/consultation/sessions/{uid}/send | 患者发送消息 |
| POST | /api/consultation/sessions/{uid}/upload-image | 患者发送图片（JPG/PNG, 10MB） |

### 4.6 医生端接口 (`/api/doctor-portal`)

需要医生角色（`require_doctor`）。

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/doctor-portal/stats | 医生统计（问诊数、患者数、消息数） |
| GET | /api/doctor-portal/consultations | 问诊会话列表（含患者昵称/头像/最后消息） |
| GET | /api/doctor-portal/consultations/{uid}/messages | 会话消息 |
| POST | /api/doctor-portal/consultations/{uid}/reply | 医生回复消息 |
| POST | /api/doctor-portal/consultations/{uid}/upload-image | 医生发送图片（JPG/PNG, 10MB） |

### 4.7 管理端接口 (`/api/admin`)

需要管理员角色（`require_admin`），部分接口需要超级管理员（`require_super_admin`）。

| 方法 | 路径 | 权限 | 说明 |
|------|------|------|------|
| GET | /api/admin/stats | admin | 统计数据（患者数 + 医生数） |
| GET | /api/admin/patients | admin | 患者列表（分页、搜索） |
| GET | /api/admin/patients/{id} | admin | 患者详情 |
| GET | /api/admin/patients/{id}/profile | admin | 患者健康档案 |
| GET | /api/admin/patients/{id}/sessions | admin | 患者会话列表 |
| GET | /api/admin/doctors | admin | 医生列表（含绑定状态） |
| POST | /api/admin/doctors | admin | 创建医生（预录入手机号+姓名） |
| PUT | /api/admin/doctors/{id} | admin | 编辑医生资料 |
| POST | /api/admin/doctors/{id}/unbind | admin | 解除医生微信绑定 |
| DELETE | /api/admin/doctors/{id} | admin | 撤销医生授权（删除记录） |
| POST | /api/admin/doctors/{id}/photo | admin | 上传医生头像 |
| GET | /api/admin/questions | admin | 推荐问题列表 |
| POST | /api/admin/questions | admin | 创建推荐问题 |
| PUT | /api/admin/questions/{id} | admin | 编辑推荐问题 |
| DELETE | /api/admin/questions/{id} | admin | 删除推荐问题 |
| POST | /api/admin/questions/ai-generate | admin | AI 批量生成推荐问题 |
| POST | /api/admin/questions/batch-delete | admin | 批量删除推荐问题 |
| POST | /api/admin/questions/clear-all | admin | 清空所有推荐问题 |
| GET | /api/admin/feedback | admin | 全部反馈列表（分页、状态/类型筛选） |
| PUT | /api/admin/feedback/{id} | admin | 处理反馈（改状态 + 回复） |
| DELETE | /api/admin/feedback/{id} | admin | 删除反馈 |
| GET | /api/admin/admins | super_admin | 管理员列表 |
| POST | /api/admin/admins | super_admin | 创建管理员 |
| DELETE | /api/admin/admins/{id} | super_admin | 删除管理员 |

#### 医生授权与绑定流程

```
1. 管理员在管理端"新增医生"
   → 填写手机号（必填）、姓名、职称、科室、医院、简介、照片
   → POST /api/admin/doctors { phone, nickname, title, department, hospital, ... }
   → 后端创建 doctor_profiles 记录（user_id=NULL，待绑定）

2. 医生在小程序登录页（5次点击 Logo 进入医生入口）
   → 微信登录 → 首次登录弹出"医生身份验证"弹窗
   → 输入管理员预留的姓名 + 手机号
   → POST /api/auth/bind-doctor { phone, name }
   → 后端验证：手机号匹配 → 账号激活 → 姓名匹配 → 未被他人绑定
   → 绑定成功：doctor_profiles.user_id = 当前用户ID
   → 跳转到医生端工作台

3. 管理员可随时解除绑定
   → POST /api/admin/doctors/{id}/unbind
   → doctor_profiles.user_id 重置为 NULL
   → 医生需重新登录绑定
```

> 职称选项：主任医师、副主任医师、主治医师、住院医师、教授、副教授、硕士、博士、硕士生导师、博士生导师
> 科室选项：心内科、内分泌科、神经内科、呼吸内科、消化内科、肾内科、风湿免疫科、骨科、普外科、泌尿外科、妇产科、儿科、眼科、耳鼻喉科、口腔科、皮肤科、肿瘤科、康复医学科、中医科、全科医学、其他

### 4.8 科普文章公开接口 (`/api/articles`)

无需认证即可浏览已发布文章。

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/articles | 文章列表（分页、分类筛选、搜索，仅 published） |
| GET | /api/articles/categories | 获取所有分类列表 |
| GET | /api/articles/{id} | 文章详情（自动 +1 浏览量） |
| POST | /api/articles/{id}/like | 点赞/取消点赞（需登录） |

### 4.9 医生端文章接口 (`/api/doctor-portal/articles`)

需要医生角色（`require_doctor`）。

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/doctor-portal/articles | 我的文章列表（全状态） |
| POST | /api/doctor-portal/articles | 创建文章 |
| PUT | /api/doctor-portal/articles/{id} | 编辑文章（验证归属） |
| DELETE | /api/doctor-portal/articles/{id} | 删除文章（验证归属） |
| POST | /api/doctor-portal/articles/{id}/cover | 上传封面图 |
| POST | /api/doctor-portal/articles/{id}/images | 上传内容图片（用于图文混排） |

### 4.10 管理端文章接口 (`/api/admin/articles`)

需要管理员角色（`require_admin`）。

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/admin/articles | 全部文章列表（全状态、分类筛选） |
| POST | /api/admin/articles | 管理员创建文章 |
| PUT | /api/admin/articles/{id} | 编辑任意文章 |
| DELETE | /api/admin/articles/{id} | 删除任意文章 |
| POST | /api/admin/articles/{id}/approve | 审核通过（status → published） |
| POST | /api/admin/articles/{id}/reject | 审核拒绝（status → rejected） |
| POST | /api/admin/articles/{id}/publish | 直接发布 |
| POST | /api/admin/articles/{id}/unpublish | 下架（status → draft） |
| POST | /api/admin/articles/{id}/images | 上传内容图片 |
| POST | /api/admin/articles/{id}/cover | 上传封面图 |

### 4.12 问题反馈接口 (`/api/feedback`)

需要登录（`get_current_user`）。

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/feedback | 提交反馈（category + content + images） |
| GET | /api/feedback | 我的反馈列表（分页） |
| POST | /api/feedback/upload-image | 上传反馈截图（存储 `uploads/feedback/`） |

### 4.13 推荐问题公开接口 (`/api/suggested-questions`)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/suggested-questions | 随机获取 3 条启用的推荐问题（无需认证） |

### 4.14 健康检查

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
2. POST /api/auth/admin-login { username, password }
3. 后端 bcrypt 验证密码，签发 JWT (role=admin)
4. 前端存储 token，跳转到 admin/patients
```

### 5.3 医生微信登录与绑定

```
医生 → 小程序（5次点击Logo进入医生入口）→ 后端

首次绑定流程：
1. uni.login() 获取 code
2. POST /api/auth/login { code }
3. 后端返回用户信息（is_doctor=false，因尚未绑定）
4. 前端弹出"医生身份验证"弹窗
5. 医生输入管理员预留的姓名 + 手机号
6. POST /api/auth/bind-doctor { phone, name }
7. 后端多步验证：手机号存在 → 账号激活 → 姓名匹配 → 未被绑定
8. 绑定成功 → doctor_profiles.user_id = 当前用户
9. 返回新 token + 更新后的用户信息（is_doctor=true）
10. 跳转到 doctor-portal/consultations

再次登录流程（已绑定）：
1. uni.login() 获取 code
2. POST /api/auth/login { code }
3. 后端检测到已有绑定的 doctor_profile → is_doctor=true
4. 直接跳转到 doctor-portal/consultations
```

> **双身份模型**：医生的 `user.role` 始终为 `patient`，不会被修改为 `doctor`。医生身份通过 `doctor_profiles` 表记录识别，`is_doctor` 标志在登录响应中返回。
> 前提：管理员已在管理端预录入医生手机号和姓名。
> 医生端入口：登录页连续 5 次点击 Logo 触发"医生入口"页面。
> 解绑：管理员可在管理端点击"解绑"按钮清除绑定关系。

### 5.4 患者发起医生问诊

```
1. 患者进入"找医生"页面，浏览医生列表（含未绑定的医生）
2. 选择医生 → POST /api/consultation/sessions { doctor_profile_id }
3. 后端通过 doctor_profile_id 查找医生资料，创建问诊会话
   - doctor_profile_id 始终记录（即使医生未绑定微信）
   - doctor_id 记录绑定用户 ID（未绑定时为 NULL，绑定后自动回填）
4. 进入问诊对话页面
5. POST /api/consultation/sessions/{uid}/send 发送消息
6. 医生在医生端看到该问诊会话，回复消息
7. 患者拉取最新消息查看回复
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
                      ├── Tab: AI助理 (/pages/sessions/sessions)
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
  ├── /pages/consultation/doctor-detail 医生详情
  ├── /pages/consultation/sessions      我的问诊
  ├── /pages/consultation/chat          问诊对话
  ├── /pages/articles/list              科普文章列表
  └── /pages/articles/detail            文章详情（图文混排）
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
                                ├── Tab: 文章 (/pages/doctor-portal/articles/articles)
                                │   ├── 我的文章列表
                                │   └── 点击 → 编辑文章
                                │       └── /pages/doctor-portal/article-edit/article-edit
                                │           ├── 标题/分类/摘要/正文
                                │           ├── 封面图上传
                                │           └── 正文插入图片
                                │
                                └── Tab: 我的 (/pages/doctor-portal/profile/profile)
                                    ├── 医生信息
                                    └── 退出登录
```

### 6.3 管理端导航

```
登录页 ──用户名密码──▶ 数据概览
                        │
                        │  ┌──────────────────────────────────────────┐
                        │  │  AdminLayout                             │
                        │  │  ┌─────────┐  ┌─────────────────────┐   │
                        │  │  │ Sidebar  │  │  Header + Content   │   │
                        │  │  │          │  │                     │   │
                        │  │  │ 数据概览  │  │  (各功能页面)        │   │
                        │  │  │ 患者管理  │  │                     │   │
                        │  │  │ 医生管理  │  │                     │   │
                        │  │  │ 文章管理  │  │                     │   │
                        │  │  │ 推荐问题  │  │                     │   │
                        │  │  │ 问题反馈  │  │                     │   │
                        │  │  │ 模型配置* │  │                     │   │
                        │  │  │ 管理员*  │  │                     │   │
                        │  │  │ 退出登录  │  │                     │   │
                        │  │  └─────────┘  └─────────────────────┘   │
                        │  └──────────────────────────────────────────┘
                        │
                        ├── 数据概览 (/pages/admin/dashboard/dashboard)
                        │   ├── 核心指标卡片（患者/医生/文章/会话/消息/待处理反馈）
                        │   ├── 问答用量（今日/本月/本年，按功能类型分组）
                        │   ├── 近 30 天问答趋势（CSS 柱状图）
                        │   └── 近 7 天新增患者（柱状图）
                        │
                        ├── 患者管理 (/pages/admin/patients/patients)
                        │   ├── 搜索 + 患者列表
                        │   └── 点击 → 患者详情 (/pages/admin/patient-detail/patient-detail)
                        │
                        ├── 医生管理 (/pages/admin/doctors/doctors)
                        │   ├── 医生列表（头像、姓名、手机号、科室、绑定状态）
                        │   ├── 新增医生（手机号+姓名+职称/科室/医院/简介/照片）
                        │   ├── 编辑医生资料
                        │   ├── 解除绑定（已绑定的医生可解绑微信关联）
                        │   ├── 撤销医生授权（删除记录）
                        │   └── 点击头像上传/更换照片
                        │
                        ├── 文章管理 (/pages/admin/articles/articles)
                        │   ├── 文章列表（全状态、分类筛选）
                        │   ├── 创建/编辑文章（模态框 + 插入图片）
                        │   ├── 审核发布 / 驳回
                        │   └── 删除文章
                        │
                        ├── 推荐问题 (/pages/admin/questions/questions)
                        │   ├── 问题列表（内容、启用开关、操作）
                        │   ├── 添加/编辑推荐问题
                        │   ├── AI 一键批量生成
                        │   ├── 批量删除 / 清空全部
                        │   └── 启用/停用开关
                        │
                        ├── 问题反馈 (/pages/admin/feedback/feedback)
                        │   ├── 反馈列表（用户、类型、内容、状态、时间）
                        │   ├── 状态/类型筛选
                        │   ├── 详情弹窗（图片预览、状态切换、管理员回复）
                        │   └── 删除反馈
                        │
                        ├── 模型配置 (/pages/admin/llm-config/llm-config) ★超管专属
                        │   ├── LLM 模型列表（provider/model/API Key）
                        │   ├── 添加/编辑/删除模型配置
                        │   ├── 连接测试
                        │   ├── 激活/切换模型
                        │   └── 用量统计 + 调用日志
                        │
                        └── 管理员管理 (/pages/admin/admins/admins) ★超管专属
                            ├── 管理员列表
                            ├── 添加管理员
                            └── 删除管理员

  * "模型配置"和"管理员管理"仅超级管理员可见
```

### 6.4 自定义导航说明

#### CustomTabBar（患者端 + 医生端）

- 以 `<CustomTabBar active="home" />` 方式嵌入 Tab 页面底部
- 根据 `active` prop 前缀判断渲染哪套 Tab 列表：
  - `active` 以 `doctor-` 开头 → 医生端 Tab（问诊列表 / 我的）
  - 其他 → 患者端 Tab（首页 / AI助理 / 我的）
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
    server_name _;  # 体验版用IP访问，不需要域名

    # 前端 H5 静态文件
    root /opt/app/wenzheng-app/frontend/dist/build/h5;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    # 通用 API 反向代理
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }

    # SSE 流式接口 - 关键: 禁用缓冲以支持实时流式输出
    location /api/chat/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_buffering off;
        proxy_cache off;
        proxy_set_header Connection '';
        proxy_http_version 1.1;
        chunked_transfer_encoding off;
        gzip off;
        proxy_read_timeout 600s;
    }

    # 上传文件静态服务 - nginx 直接提供，不经过后端
    location /uploads/ {
        alias /opt/app/wenzheng-app/uploads/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # 健康检查接口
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
- **医生**：需先在管理端从已注册患者列表中授权一个用户为医生，然后用对应微信号登录

---

## 十、AI 系统提示词

```
你是智益康的智能问诊助手，专注于健康问诊领域。
你可以解答关于高血压、糖尿病、心脑血管疾病、呼吸系统疾病等各类健康问题的
用药咨询、饮食建议、运动方案、养生保健等问题。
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
| JWT Payload | 包含 `sub` (user_id) + `role` (patient/admin) |
| 接口鉴权 | 所有业务接口均需 Bearer Token |
| 角色控制 | `require_doctor`（检查 doctor_profiles） / `require_admin` / `require_super_admin` |
| 数据隔离 | 患者只能访问自己的会话、消息和档案 |
| 医生隔离 | 医生只能查看分配给自己的问诊会话 |
| 密码存储 | bcrypt 哈希，不可逆 |
| 文件上传 | 限制 10MB，仅 jpg/png，存储在 uploads/ 目录 |
| 敏感配置 | .env 文件不入库（.gitignore 已排除） |
| 数据删除 | 会话软删除（保留数据，标记 is_deleted） |
| CORS | 当前允许所有来源（生产环境建议限制） |
| 医疗免责 | AI 回复附带"仅供参考"声明 |
| 文章图片上传 | 限制 10MB，仅 jpg/png，归属验证（医生端验证文章 author_id） |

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
| 005 | 005_add_birth_date_and_surgery.py | health_profiles 增加 birth_date (Date) 和 surgery_history (Text) |
| 006 | 006_add_nickname_to_doctor_profiles.py | doctor_profiles 增加 nickname 字段（从 users 表复制） |
| 007 | 007_create_articles_table.py | 创建 articles 表（科普文章：标题/内容/分类/封面/作者/状态/浏览/点赞） |
| 008 | 008_add_article_likes.py | 创建 article_likes 表（用户点赞记录，UNIQUE(article_id, user_id)） |
| 009 | 009_separate_doctor_accounts.py | doctor_profiles 增加 phone, user_id 改 nullable |
| 010 | 010_revert_doctor_role.py | 回滚 doctor role 变更 |
| 011 | 011_add_doctor_gender_age.py | doctor_profiles 增加 gender/age |
| 012 | 012_doctor_birth_date_and_id_card.py | doctor_profiles 增加 birth_date/id_card |
| 013 | 013_create_suggested_questions.py | suggested_questions 表（推荐问题） |
| 014 | 014_add_doctor_profile_id_to_sessions.py | sessions 增加 doctor_profile_id |
| 015 | 015_create_feedbacks.py | feedbacks 表（问题反馈） |
| 016 | 016_create_llm_tables.py | llm_configs + llm_usage_logs 表（大模型配置与用量日志） |

---

## 十四、版本历史

### v3.10.0 (2026-04-02)

**管理端数据大屏 + 数据清理：**

- 新增管理端「数据概览」页面（`pages/admin/dashboard/dashboard.vue`）
  - 核心指标卡片（6 项）：患者/医生/文章/会话/消息/待处理反馈
  - 问答用量卡片（3 列）：今日/本月/本年，按功能类型（AI对话/报告分析/问题生成）分组
  - 近 30 天问答趋势（纯 CSS 柱状图）
  - 近 7 天新增患者（柱状图）
- 新增 `GET /api/admin/dashboard` 端点（`require_admin`，所有管理员可见）
- AdminLayout 侧栏首项改为「数据概览」，所有管理员可见
- 患者管理页移除顶部统计卡片（患者数+医生数），统一由数据概览展示
- 修复医生绑定时错误将医生手机号写入 users.phone 的问题
- 清理线上数据库中患者 phone 脏数据

### v3.9.0 (2026-04-01)

**语音问诊 + 大模型配置管理：**

- 微信同声传译插件 (WechatSI v0.0.7) ASR + TTS 语音交互
- `utils/voice.ts`: 状态机 (idle→listening→thinking→speaking)、断句队列、3 秒静默检测
- `VoiceOverlay.vue`: 全屏语音交互浮层（对话气泡+状态动画+打断/静音）
- 入口：首页语音咨询卡片 + AI 助理/AI 诊室 action tag（仅 MP-WEIXIN）
- `stores/chat.ts`: 新增 `onStreamChunk` 回调 + `abortStreaming()`
- SvgIcon 新增：mic, keyboard, phone-off, volume-2, volume-x
- 新增 llm_configs + llm_usage_logs 表（迁移 016）
- 管理端新增「模型配置」页面（超管专属）：LLM 模型 CRUD、连接测试、激活切换、用量统计

### v3.8.0 (2026-04-01)

**关怀模式增强：**

- 修复关怀模式效果不明显问题（原字体增幅仅 7%，用户几乎无感知）
- 字体增幅提升至 ~30%：xs 22→30, sm 24→32, base 28→38, md 30→40, xl 36→48 (rpx)
- 入口卡片全覆盖：action-card/feature-card 加入 padding 增大，action-text 30→40rpx
- SvgIcon 动态放大：6 个核心页面添加 `careIcon()` 函数（关怀模式下图标 x1.35）
- 涉及页面：patient-home, sessions, profile, consultation/doctors, health-profile/index
- 覆盖元素：标题/正文/标签/卡片/按钮/输入框/图标容器/空状态/标签栏等 150+ 选择器
- Sass 模块化：`@import` 迁移为 `@use` + `@mixin mode`，消除全部 Dart Sass 弃用警告
- 页面接入方式：`@use '...care-mode' as care;` + `.page { @include care.mode; }`
- 文档更新：ARCHITECTURE.md 重写（UTF-8）、新增 QUOTATION.md 报价清单

### v3.7.0 (2026-03-31)

**问题反馈功能：**

- 新增 feedbacks 表（迁移 015）：用户反馈（类型/内容/截图/状态/管理员回复）
- 患者端"我的"页面新增"问题反馈"入口（橙色 message-square 图标）
- 患者端反馈列表页（查看历史反馈、管理员回复、状态变化）
- 患者端反馈提交页（选择类型 + 详细描述 + 上传截图最多3张）
- 管理端新增"问题反馈"侧边栏导航项
- 管理端反馈管理页（列表+状态/类型筛选+详情弹窗+图片预览+回复+状态切换+删除）
- 反馈类型：功能异常(bug) / 体验问题(experience) / 功能建议(suggestion) / 其他(other)
- 反馈状态流转：待处理(pending) → 处理中(processing) → 已解决(resolved) / 已关闭(closed)
- 后端新增：`feedback.py`(API) + `feedback_service.py`(业务) + `feedback.py`(Model/Schema)
- 前端新增：`api/feedback.ts` + `feedback/list` + `feedback/submit` + `admin/feedback`

### v3.6.0 (2026-03-31)

**推荐问题 + 问诊优化 + 管理员解绑：**

- 新增 suggested_questions 表（迁移 013）：推荐问题库（content, is_active, sort_order）
- sessions 表增加 doctor_profile_id 列（迁移 014）：支持未绑定医生问诊
- AI 助理主页展示 3 个随机推荐问题，点击即可发送
- 管理端推荐问题管理（CRUD + AI 一键批量生成 + 批量删除 + 清空全部）
- 未绑定医生问诊：患者可向管理员预录入但尚未绑定微信的医生发起问诊
- 医生绑定时自动回填：bind_doctor 时 UPDATE sessions SET doctor_id WHERE doctor_profile_id
- 管理端医生解绑：POST /api/admin/doctors/{id}/unbind，清除 user_id 绑定
- 绑定安全：手机号+姓名双重验证，已绑定时提示"该医生已被其他微信用户绑定"
- 错误提示细化：未授权/已停用/姓名不匹配/已被绑定各有独立提示（404/403）
- 头像修复：MessageBubble 中 resolvedUserAvatar 自动拼接 API_BASE_URL
- 相机图标统一：InputBar 使用 SvgIcon camera 替代 CSS 绘制

### v3.5.0 (2026-03-30)

**医生独立账号体系：**

- 迁移 009-012：doctor_profiles 新增 phone 字段、user_id 改为 nullable、新增 gender/birth_date/id_card
- 新增 wechat_service.py：get_access_token（缓存 2h）+ get_phone_number（phone_code 换手机号）
- 医生绑定流程：管理员预录入手机号+姓名 → 医生微信登录 → 手机号+姓名双重验证 → 绑定
- 新增 API：POST /api/auth/bind-doctor（BindDoctorRequest: phone + name）
- admin_service 重构：authorize_doctor 改为 phone-based，get_doctors 用 outerjoin 查询
- 前端登录页：医生入口改为 5 次点击 Logo 触发，showPhoneVerify 弹窗（姓名+手机号验证）
- 管理端医生管理：从 OpenID 授权改为手机号+姓名创建，编辑时可修改手机号
- 权限检查：require_doctor 验证 active doctor_profile 绑定关系

### v3.4.0 (2026-03-30)

**科普文章系统 & 图标统一：**

*科普文章系统*
- 新增 articles 表和 article_likes 表（迁移 007-008）
- 文章完整生命周期：草稿 → 待审核 → 发布/驳回
- 7 个分类：健康知识、养生保健、饮食营养、运动健康、心理健康、用药指南、其他
- 患者端文章列表（分类筛选、搜索、封面图）+ 文章详情（图文混排、点赞、大图预览）
- 医生端文章编辑（创建/编辑/封面上传/提交审核）
- 管理端文章管理（全状态列表、创建/编辑/审核发布/驳回/删除）

*文章内容图片支持（图文混排）*
- 文章正文使用 `![image](/uploads/articles/xxx.jpg)` 标记嵌入图片
- 新增 `article-content.ts` 工具：`parseArticleContent()` 解析为 text/image 段落，`extractFirstImage()` 提取首图
- 医生端/管理端编辑器新增"插入图片"按钮（自动保存草稿 → 上传 → 追加标记）
- 文章详情页渲染为图文交替段落，点击图片全屏预览（`uni.previewImage`）
- 文章列表图片 fallback：封面图 → 正文首图
- 后端新增 `POST /articles/{id}/images` 内容图片上传（医生端 + 管理端）

*统一图标系统（SvgIcon）*
- 新增 `SvgIcon.vue` 组件：纯 SVG data URI 渲染，无外部依赖，支持 name/size/color/fill/strokeWidth
- 内置 30+ Lucide 风格图标（sparkles, clipboard-list, heart-pulse, stethoscope 等）
- 全项目 emoji/文字图标替换为 SvgIcon（profile 页、AI 助理页、健康档案页等）
- 修复小程序 `<image>` 元素垂直居中问题（`display: block; vertical-align: middle`）

### v3.3.0 (2026-03-14)

**医生身份解耦 & 头像修复 & 文档完善：**

*医生双身份模型*
- 医生 `user.role` 始终为 `patient`，不再修改为 `doctor`
- 医生身份通过 `doctor_profiles` 表活跃记录识别
- 登录响应新增 `is_doctor`、`doctor_nickname`、`doctor_avatar_url` 字段
- `_build_user_profile()` 集中查询 doctor_profiles 构建用户信息

*头像显示修复（全端）*
- 患者端 AI 聊天：MessageBubble 新增 `userAvatar`/`userLabel` props，显示真实头像
- 管理端患者详情：头像从纯占位字母改为真实头像图片
- 管理端咨询消息：头像通过导航链传递（patients → patient-detail → patient-sessions → session-messages）
- 后端 `update_doctor_profile` 修复 avatar_url 缺失回退（join User 表取头像）

*登录流程优化*
- 医生端入口改为登录页 5 次点击 Logo 触发（隐藏式入口）
- `App.vue` 启动时调用 `loadProfile()` 刷新用户信息，避免本地缓存过期
- 管理员登录 API 端点名称修正为 `/api/auth/admin-login`

*URL 编码修复*
- 修复管理端咨询历史标题乱码（双重 URL 编码）
- 移除 `title`/`nickname` 参数的手动 `encodeURIComponent`（uni-app 自动编码）

*首页 z-index 修复*
- 修复吉祥物遮挡健康档案描述区域（z-index 层级调整）

### v3.2.0 (2026-03-13)

**问诊图片消息 & UI 优化：**

*问诊图片发送*
- 医生端和患者端问诊聊天支持发送图片（JPG/PNG, 10MB 限制）
- 新增 `POST /api/doctor-portal/consultations/{uid}/upload-image` 医生端图片上传
- 新增 `POST /api/consultation/sessions/{uid}/upload-image` 患者端图片上传
- 复用 InputBar 组件（showImage）和 MessageBubble 组件（chat_image JSON 格式）
- 图片消息存储为 JSON：`{"type": "chat_image", "filename": "xxx.jpg"}`

*医生端消息气泡方向修复*
- 修复医生端消息显示反向问题：医生自己的消息显示在右侧，患者消息显示在左侧
- MessageBubble 新增 `assistantLabel` prop，支持自定义左侧头像文字（不再强制使用 logo）
- 患者端问诊对话：左侧显示医生名字首字，右侧显示患者首字

*UI 文案调整*
- 首页快速操作"开始咨询"改为"AI助理"
- 底部导航栏 Tab"咨询"改为"AI助理"
- 页面标题"咨询"改为"AI助理"

### v3.1.0 (2026-03-13)

**问诊体验优化 & 医生管理增强：**

*医生授权重构*
- 医生授权从 OpenID 手动输入改为从已注册患者下拉列表中选择（user_id）
- 授权表单新增职称（下拉选择）、科室（下拉选择）、医院、简介字段
- `DoctorProfileCreate` schema 从 `openid: str` 改为 `user_id: int`

*医生资料编辑*
- 新增医生资料编辑功能（照片、职称、科室、医院、简介）
- 新增 `PUT /api/admin/doctors/{id}` 接口
- 职称和科室使用 picker 下拉选择，减少输入错误

*问诊列表数据增强*
- 患者端问诊列表：后端 JOIN 返回医生昵称、头像、科室、最后一条消息
- 医生端问诊列表：后端 JOIN 返回患者昵称、头像、最后一条消息
- 新增 `ConsultationSessionResponse`、`DoctorConsultationSessionResponse` schema
- 解决了列表页"暂无消息"、患者/医生姓名不显示的问题

*头像显示修复*
- 统一使用 `API_BASE_URL + 相对路径` 处理所有头像 URL
- 修复患者端医生列表、问诊记录列表的医生头像不显示
- 修复医生端问诊列表的患者头像不显示
- 医生端"我的"页面显示医生真实头像（而非仅占位字母）

*登录流程修复*
- 修复未授权医生登录时 toast 提示消失过快的问题
- 修复医生登录后退出、再以患者登录仍进入医生端的问题
- CustomTabBar 从 `userStore.role` 判断改为 `active` prop 前缀判断
- 患者登录不再检查 doctor 角色，统一跳转患者首页

*问诊功能修复*
- 修复点击"问诊"提示"医生不存在"（DoctorProfile.id → User.id）
- 修复 `createSession` 传参错误，改用 `doctor.user_id`

### v3.0.0 (2026-03-13)

**三端架构重构：**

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
4. **知识库 RAG**：接入检索增强，提供更精准的健康问诊信息
5. **消息推送**：微信模板消息通知患者（医生回复时）
6. **患者端增强**：文章收藏、健康打卡（血压/血糖/体重趋势）、用药提醒、消息通知中心
7. **医生端增强**：快捷回复模板、我的患者列表、个人资料自助编辑、文章数据统计
8. **管理端增强**：系统公告、操作日志审计、数据导出 CSV
9. **健康档案增强**：支持上传检查报告图片/PDF
10. **文章增强**：评论功能、收藏功能、医生端文章数据统计
11. **监控告警**：Prometheus + Grafana 监控
12. **消息实时推送**：WebSocket 替代轮询获取新消息
