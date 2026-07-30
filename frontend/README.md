# 智益康 / 笑靥如初 前端 - Monorepo

前端采用 **npm workspaces monorepo**：一份共享代码 + 多个小程序 app（多租户），避免复制粘贴导致的多端漂移。

## 目录结构

```
frontend/
├── package.json              # workspace 根（workspaces: packages/*, apps/*）
├── packages/
│   └── shared/               # @wenzhen/shared —— 各小程序共享的一切
│       └── src/
│           ├── components/    # 公共组件
│           ├── api/           # 接口封装（request.ts 统一带 X-Tenant 头）
│           ├── stores/        # Pinia 状态
│           ├── utils/         # 工具（含 voice.ts）
│           ├── styles/        # 全局样式（_care-mode.scss）
│           └── types/         # TS 类型
└── apps/
    ├── zhiyikang/            # @wenzhen/zhiyikang —— 智益康（租户 zhiyikang）
    │   ├── src/
    │   │   ├── pages/         # 页面（患者/医生/管理三端）
    │   │   ├── static/        # 品牌资源
    │   │   ├── pages.json  manifest.json(AppID)  App.vue  main.ts  uni.scss
    │   ├── vite.config.ts     # define __TENANT__='zhiyikang' + 平台 vue 别名
    │   ├── tsconfig.json
    │   └── package.json
    └── xiaoyeruchu/          # @wenzhen/xiaoyeruchu —— 笑靥如初（租户 xiaoyeruchu）
        └── ...（结构同上，__TENANT__='xiaoyeruchu'，独立 AppID/品牌）
```

## 租户机制

- 每个 app 在 `vite.config.ts` 里通过 `define` 注入构建期常量 `__TENANT__`。
- 共享的 `packages/shared/src/api/request.ts` 每次请求自动带 `X-Tenant: <租户>` 头。
- 后端据此在登录时选择对应微信 AppID/Secret，并把 tenant 写入 JWT；后续请求以 JWT 中的 tenant 为准做数据隔离。

## 引用约定

- app 内页面引用共享代码，统一用 **`@shared/*`** 别名：
  ```ts
  import { useUserStore } from '@shared/stores/user'
  import SvgIcon from '@shared/components/SvgIcon.vue'
  ```
  ```scss
  @use 'care-mode' as care;   // 由 vite scss loadPaths 解析到 shared/styles
  ```
- 共享模块之间保持相对路径互引（`../utils/xxx`），无需改动。
- 本 app 内页面之间用相对路径。

## 安装 & 构建

```bash
cd frontend
npm install                       # 一次性安装（建立 workspace 依赖与 @wenzhen/shared 软链）

# 智益康
npm run build:zhiyikang:h5        # 管理端 H5：产物 apps/zhiyikang/dist/build/h5
npm run build:zhiyikang:mp        # 患者+医生 小程序：产物 apps/zhiyikang/dist/build/mp-weixin
npm run dev:zhiyikang:h5          # H5 调试
npm run dev:zhiyikang:mp          # 小程序调试（微信开发者工具导入 dist/dev/mp-weixin）

# 笑靥如初
npm run build:xiaoyeruchu:h5
npm run build:xiaoyeruchu:mp
npm run dev:xiaoyeruchu:h5
npm run dev:xiaoyeruchu:mp
```

## 再新增一个小程序（例如 clinic-c）

1. 复制 `apps/zhiyikang` → `apps/clinic-c`（先删掉里面的 `dist`）
2. 改 `package.json` name 为 `@wenzhen/clinic-c`
3. 改 `vite.config.ts` 里的 `TENANT` 常量为 `'clinic-c'`
4. 改 `src/manifest.json` 的 name / mp-weixin `appid` / h5 title
5. 替换 `src/static` 品牌资源、按需覆盖/新增 `src/pages` 差异页面
6. 在根 `package.json` 加对应 `build:clinic-c:*` 脚本
7. 后端 `tenants` 表加一条记录、`.env` 加该租户的微信凭据
8. `npm install` 后即可构建

> 公共能力全部在 `packages/shared`，改一次所有小程序同时生效。

## 已知构建注意点

各 app 的 `vite.config.ts` 显式将 `vue` 按平台别名到 uni 自带兼容运行时
（h5→`@dcloudio/uni-h5-vue`，mp→`@dcloudio/uni-mp-vue`）。原因：monorepo 子目录布局下
uni 插件未自动注入该别名，否则会解析到原始 vue 3.5（缺 `isInSSRComponentSetup`、
`@vue/shared` 版本不匹配）导致构建失败。新增 app 时请保留该配置。
