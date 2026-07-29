# 三端架构详解

项目名：智益康（智能健康问诊平台），基于 uni-app (Vue3+TS) + FastAPI (Python) 架构。

## 三端概览

| 端 | 用户 | 登录方式 | 导航 | 前缀 |
|---|------|---------|------|------|
| 患者端 | 患者 | 微信登录 | 底部 CustomTabBar（首页/咨询/我的） | `pages/patient-home`, `pages/sessions`, `pages/profile` |
| 医生端 | 授权医生 | 微信登录 | 底部 CustomTabBar（问诊列表/我的） | `pages/doctor-portal/*` |
| 管理端 | 管理员 | 用户名密码(H5) | 左侧 AdminLayout Sidebar | `pages/admin/*` |

## 患者端

### 页面
- `pages/patient-home/patient-home` - 首页（AI 诊室入口、找医生、查用药、看报告、语音咨询）
- `pages/sessions/sessions` - AI 咨询列表
- `pages/chat/chat` - AI 对话
- `pages/profile/profile` - 个人中心（含关怀模式开关）
- `pages/health-profile/index` + `edit` - 健康档案查看/编辑
- `pages/ai-clinic/ai-clinic` - AI 诊室
- `pages/report/report` - 报告解读
- `pages/medication/medication` - 用药查询
- `pages/consultation/doctors/doctors` - 选择医生（发起问诊）
- `pages/consultation/doctor-detail/doctor-detail` - 医生详情页
- `pages/consultation/sessions/sessions` - 我的问诊列表
- `pages/consultation/chat/chat` - 医生问诊对话
- `pages/articles/list/list` - 科普文章列表（分类筛选、搜索、封面图）
- `pages/articles/detail/detail` - 文章详情（图文混排、点赞、大图预览）
- `pages/feedback/list/list` - 我的反馈列表
- `pages/feedback/submit/submit` - 提交反馈（类型+详情+截图）

### 关怀模式

患者端支持"关怀模式"，开启后全局字体增大约 30%、图标放大、间距增加，方便老年用户操作。

**实现方式：**
- 状态管理: `stores/user.ts` 中 `careMode` 响应式变量，持久化到 Storage
- 开关入口: `pages/profile/profile.vue` 中的 Switch 组件
- 样式覆盖: `styles/_care-mode.scss` 导出 `@mixin mode`，各页面通过 `@use` + `@include` 引入
- 图标放大: 关键页面定义 `careIcon()` 函数，动态计算 SvgIcon 的 size（x1.35）
- TabBar 适配: `CustomTabBar.vue` 中 `isPatientCare` 控制文字和图标放大

**字号映射（rpx）：**

| 级别 | 默认 | 关怀模式 | 增幅 |
|------|------|---------|------|
| xs | 22 | 30 | +36% |
| sm | 24 | 32 | +33% |
| base | 28 | 38 | +36% |
| md | 30 | 40 | +33% |
| lg | 32 | 42 | +31% |
| xl | 36 | 48 | +33% |

**覆盖范围：**
- 17 个患者端页面全部接入
- 覆盖元素：标题、正文、标签、卡片(含入口卡片)、按钮、输入框、图标容器、空状态等
- SvgIcon 动态放大页面：patient-home、sessions、profile、consultation/doctors、health-profile/index

**文件结构：**
```
styles/_care-mode.scss     # @mixin mode { &.care-mode { ... } }
stores/user.ts             # careMode state + toggleCareMode()
utils/storage.ts           # getCareMode() / setCareMode()
```

**页面接入模式：**
```vue
<template>
  <view class="page" :class="{ 'care-mode': userStore.careMode }">...</view>
</template>

<style scoped lang="scss">
@use '../../styles/care-mode' as care;
.page {
  @include care.mode;
  /* other styles */
}
</style>
```

### 后端 API
- `/api/auth/*` - 认证（微信登录 + 管理员登录 + 医生绑定）
- `/api/chat/*` - AI 聊天（流式/qwen）
- `/api/sessions/*` - AI 会话管理
- `/api/health-profile/*` - 健康档案
- `/api/doctor/*` - 医生信息查询（患者侧）
- `/api/feedback/*` - 问题反馈（提交、列表、图片上传）
- `/api/consultation/*` - 患者发起的医生问诊
  - `GET /doctors` - 浏览医生列表
  - `GET /doctors/{id}` - 医生详情
  - `POST /sessions` - 创建/获取问诊会话（传 doctor_profile_id）
  - `GET /sessions` - 我的问诊列表
  - `GET /sessions/{uid}/messages` - 问诊消息
  - `POST /sessions/{uid}/send` - 发送消息

## 医生端

### 页面
- `pages/doctor-portal/consultations/consultations` - 问诊列表（统计卡片 + 会话列表）
- `pages/doctor-portal/consultation-detail/consultation-detail` - 问诊详情（消息列表 + 回复）
- `pages/doctor-portal/articles/articles` - 我的文章列表
- `pages/doctor-portal/article-edit/article-edit` - 文章编辑（插入图片、封面上传）
- `pages/doctor-portal/profile/profile` - 个人中心

### 导航
使用 `CustomTabBar`，tabs: `doctor-consultations`(问诊列表) + `doctor-articles`(文章) + `doctor-profile`(我的)

### 后端 API (`/api/doctor-portal/*`)
- `GET /stats` - 医生统计（consultation_count, patient_count, message_count）
- `GET /consultations` - 问诊会话列表
- `GET /consultations/{uid}/messages` - 会话消息
- `POST /consultations/{uid}/reply` - 医生回复
- `GET /articles` - 我的文章列表
- `POST /articles` - 创建文章
- `PUT /articles/{id}` - 编辑文章
- `DELETE /articles/{id}` - 删除文章
- `POST /articles/{id}/cover` - 上传封面图
- `POST /articles/{id}/images` - 上传内容图片（图文混排）

### 医生回复机制
- 医生回复的 message.role = `"assistant"` (注意不是 "doctor")
- 通过 `doctor_portal_service.reply_to_consultation` 处理

## 管理端

### 布局
使用 `AdminLayout.vue` 组件（非 TabBar），包含：
- 固定左侧栏 (220px, #1e293b 深色)：Logo + 导航项 + 退出登录
- 顶栏 (56px, 白色)：页面标题 + 管理员头像/昵称
- 导航项：数据概览 / 患者管理 / 医生管理 / 文章管理 / 推荐问题 / 问题反馈 / 模型配置（超管）/ 管理员管理（超管）
- 所有页面 `navigationStyle: "custom"`

### 页面
- `pages/admin/dashboard/dashboard` - 数据概览大屏（核心指标+问答用量+趋势图表）
- `pages/admin/patients/patients` - 患者列表（搜索、分页）
- `pages/admin/patient-detail/patient-detail` - 患者详情（简化版，仅基本信息）
- `pages/admin/patient-sessions/patient-sessions` - 患者会话列表
- `pages/admin/doctors/doctors` - 医生管理（列表+新增+编辑+解绑+撤销+照片上传）
- `pages/admin/articles/articles` - 文章管理（审核、编辑、插入图片）
- `pages/admin/questions/questions` - 推荐问题管理（CRUD + AI 生成）
- `pages/admin/feedback/feedback` - 反馈管理（列表+筛选+回复+状态切换+删除）
- `pages/admin/llm-config/llm-config` - 大模型配置管理（超管专属）
- `pages/admin/admins/admins` - 管理员管理（超管专属）

### 后端 API (`/api/admin/*`)
- `GET /dashboard` - 数据大屏（核心指标 + 问答用量 + 趋势图表）
- `GET /stats` - 简要统计（patient_count + doctor_count）
- `GET /patients` - 患者列表（分页、搜索）
- `GET /patients/{id}/profile` - 患者健康档案
- `GET /patients/{id}/sessions` - 患者会话列表
- `GET /patients/{id}/sessions/{uid}/messages` - 患者会话消息
- `GET /doctors` - 医生列表（含绑定状态）
- `POST /doctors` - 新增医生（预录入手机号+姓名）
- `PUT /doctors/{id}` - 编辑医生资料
- `POST /doctors/{id}/unbind` - 解除医生微信绑定
- `DELETE /doctors/{id}` - 撤销授权（删除记录）
- `POST /doctors/{id}/photo` - 上传医生头像
- `GET /articles` - 全部文章列表
- `POST /articles` - 创建文章
- `PUT /articles/{id}` - 编辑文章
- `DELETE /articles/{id}` - 删除文章
- `POST /articles/{id}/approve` - 审核通过
- `POST /articles/{id}/reject` - 审核拒绝
- `POST /articles/{id}/publish` - 直接发布
- `POST /articles/{id}/unpublish` - 下架
- `POST /articles/{id}/images` - 上传内容图片
- `POST /articles/{id}/cover` - 上传封面图
- `GET /questions` - 推荐问题列表
- `POST /questions` - 创建推荐问题
- `PUT /questions/{id}` - 编辑推荐问题
- `DELETE /questions/{id}` - 删除推荐问题
- `POST /questions/ai-generate` - AI 批量生成
- `POST /questions/batch-delete` - 批量删除
- `POST /questions/clear-all` - 清空全部
- `GET /feedback` - 全部反馈列表（分页、状态/类型筛选）
- `PUT /feedback/{id}` - 处理反馈（改状态 + 回复）
- `DELETE /feedback/{id}` - 删除反馈
- `GET /admins` - 管理员列表（超管）
- `POST /admins` - 创建管理员（超管）
- `DELETE /admins/{id}` - 删除管理员（超管）
- `GET /llm-configs` - LLM 模型列表（超管）
- `POST /llm-configs` - 创建 LLM 配置（超管）
- `PUT /llm-configs/{id}` - 编辑 LLM 配置（超管）
- `DELETE /llm-configs/{id}` - 删除 LLM 配置（超管）
- `POST /llm-configs/{id}/activate` - 激活模型（超管）
- `POST /llm-configs/test` - 连接测试（超管）
- `GET /llm-usage/stats` - 用量统计（超管）
- `GET /llm-usage/logs` - 调用日志（超管）

### 公开 API (`/api/articles/*`)
- `GET /articles` - 文章列表（分页、分类筛选、搜索）
- `GET /articles/categories` - 分类列表
- `GET /articles/{id}` - 文章详情
- `POST /articles/{id}/like` - 点赞/取消点赞（需登录）

### 公开 API (`/api/suggested-questions`)
- `GET /suggested-questions` - 随机获取 3 条启用的推荐问题（无需认证）

### 权限模型
- `role: "admin"` - 普通管理员
- `is_super_admin: true` - 超级管理员（额外拥有管理员管理 + 模型配置权限）
- 默认账号：`admin/admin123`（超级管理员）

## 数据库模型

- `User` - 用户（role: patient/doctor/admin, is_super_admin）
- `DoctorProfile` - 医生资料（user_id nullable, phone, nickname, gender, birth_date, id_card, specialty, introduction, is_active）
- `SuggestedQuestion` - 推荐问题（content, is_active, sort_order）
- `Session` - 会话（session_type: ai/doctor, doctor_id, doctor_profile_id, user_id）
- `Message` - 消息（role: user/assistant/system, session_id）
- `HealthProfile` - 健康档案（含 birth_date, surgery_history）
- `Article` - 科普文章（title, content, category, cover_image_url, author_id, status, view_count, like_count）
- `ArticleLike` - 文章点赞（article_id, user_id, UNIQUE 约束）
- `Feedback` - 问题反馈（user_id, category, content, images, status, admin_reply）
- `LLMConfig` - 大模型配置（provider, model_name, api_key, base_url, temperature, max_tokens, is_active）
- `LLMUsageLog` - 用量日志（config_id, user_id, session_id, model_name, prompt/completion/total_tokens, request_type）

## 前端关键组件

- `CustomTabBar.vue` - 患者端 + 医生端底部导航（admin tabs 已移除），关怀模式下文字 28rpx + 图标 28px
- `AdminLayout.vue` - 管理端布局（Sidebar + Header + Content slot）
- `MessageBubble.vue` - 消息气泡
- `InputBar.vue` - 输入栏
- `SessionCard.vue` - 会话卡片
- `EmptyState.vue` - 空状态
- `VoiceOverlay.vue` - 语音问诊全屏浮层（ASR + TTS 断句播报 + 静音/打断，仅小程序端）
- `SvgIcon.vue` - 统一 SVG 图标组件（35+ Lucide 图标，纯 data URI）
- `MarkdownRender.vue` / `StreamingText.vue` - AI 输出渲染

## 前端样式体系

### 全局变量 (`uni.scss`)
```scss
$font-size-xs: 22rpx;   $font-size-sm: 24rpx;   $font-size-base: 28rpx;
$font-size-md: 30rpx;   $font-size-lg: 32rpx;   $font-size-xl: 36rpx;
```

### 关怀模式 (`styles/_care-mode.scss`)
- 导出 `@mixin mode`，内含 `&.care-mode { ... }` 选择器
- 各页面通过 `@use ... as care` + `@include care.mode` 引入（Sass 模块化，无弃用警告）
- 覆盖 150+ 个 class 选择器，涵盖标题/正文/标签/卡片/按钮/输入框/图标/空状态

## 前端 API 模块

- `api/auth.ts` - 登录/注册/医生绑定
- `api/admin.ts` - 管理端 API
- `api/chat.ts` - AI 聊天
- `api/consultation.ts` - 患者问诊
- `api/doctor-portal.ts` - 医生端 API
- `api/doctor.ts` - 医生信息查询
- `api/health-profile.ts` - 健康档案
- `api/session.ts` - AI 会话
- `api/article.ts` - 科普文章（列表、详情、点赞、图片上传）
- `api/suggested-question.ts` - 推荐问题（患者端+管理端）
- `api/feedback.ts` - 问题反馈（患者端+管理端）
- `api/llm-config.ts` - LLM 模型配置（管理端）
- `api/report.ts` - 报告
- `api/request.ts` - 请求封装（统一 token、错误处理）

## 文件上传

- 医生头像：`POST /api/admin/doctors/{id}/photo`，存储 `uploads/doctors/`
- 文章封面：`POST /api/doctor-portal/articles/{id}/cover`，存储 `uploads/articles/`
- 文章内容图片：`POST /api/doctor-portal/articles/{id}/images`，存储 `uploads/articles/article_{id}_{uuid}.{ext}`
- 问诊图片：存储 `uploads/consultation/`
- 反馈截图：`POST /api/feedback/upload-image`，存储 `uploads/feedback/`
- 前端使用 `uni.uploadFile`（非 request 封装），手动带 Authorization header

## 工具函数

- `utils/voice.ts`:
  - 语音问诊核心服务（仅小程序端，依赖微信同声传译插件 WechatSI）
  - `useVoiceService()` — composable，返回 ASR/TTS/断句/队列/状态机
  - 状态机: `idle → listening → thinking → speaking → idle`（自动循环）
  - ASR: `startListening()` → 3 秒静默自动停止 → 返回识别文本
  - TTS: `feedChunk(chunk)` 断句（`。！？；\n`），`speak(sentence)` 通过 `InnerAudioContext` 播放
  - 控制: `interrupt()` 打断播报 / `reset()` 重置状态
- `utils/article-content.ts`:
  - `parseArticleContent(content)` -> `[{type:'text',value}, {type:'image',value}]`
  - `extractFirstImage(content)` -> 首图 URL 或 null
  - 图片标记正则: `^!\[image\]\((.+?)\)$`（按行匹配）
- `utils/storage.ts`:
  - `getCareMode()` / `setCareMode(val)` - 关怀模式持久化
