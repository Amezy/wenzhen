# 智益康前端 - Monorepo

前端采用 **npm workspaces monorepo**：一份共享代码 + 多个小程序 app，避免复制粘贴导致的多端漂移。

## 目录结构

```
frontend/
├── package.json              # workspace 根（workspaces: packages/*, apps/*）
├── packages/
│   └── shared/               # @wenzhen/shared —— 两个小程序共享的一切
│       └── src/
│           ├── components/    # 公共组件
│           ├── api/           # 接口封装（request.ts 等）
│           ├── stores/        # Pinia 状态
│           ├── utils/         # 工具（含 voice.ts）
│           ├── styles/        # 全局样式（_care-mode.scss）
│           └── types/         # TS 类型
└── apps/
    └── clinic-a/             # @wenzhen/clinic-a —— 小程序A（可复制为 clinic-b）
        ├── src/
        │   ├── pages/         # 本 app 页面（患者/医生/管理三端）
        │   ├── static/        # 本 app 品牌资源
        │   ├── pages.json  manifest.json(AppID)  App.vue  main.ts  uni.scss
        ├── vite.config.ts
        ├── tsconfig.json
        └── package.json
```

## 引用约定

- app 内的页面引用共享代码，统一用 **`@shared/*`** 别名，例如：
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
npm install                 # 一次性安装（建立 workspace 依赖与 @wenzhen/shared 软链）

# 小程序A
npm run build:a:h5          # 管理端 H5：产物 apps/clinic-a/dist/build/h5
npm run build:a:mp          # 患者端+医生端 小程序：产物 apps/clinic-a/dist/build/mp-weixin
npm run dev:a:h5            # H5 调试
npm run dev:a:mp            # 小程序调试（微信开发者工具导入 dist/dev/mp-weixin）
```

## 新增第二个小程序（clinic-b）

1. 复制 `apps/clinic-a` → `apps/clinic-b`
2. 改 `package.json` name 为 `@wenzhen/clinic-b`
3. 改 `src/manifest.json` 的 mp-weixin `appid` 为 B 的 AppID
4. 替换 `src/static` 品牌资源、按需覆盖/新增 `src/pages` 差异页面
5. 在根 `package.json` 加对应 `build:b:*` 脚本
6. `npm install` 后即可 `npm run build:b:h5` / `build:b:mp`

> 公共能力全部在 `packages/shared`，改一次两个小程序同时生效。

## 已知构建注意点

`apps/clinic-a/vite.config.ts` 中显式将 `vue` 按平台别名到 uni 自带兼容运行时
（h5→`@dcloudio/uni-h5-vue`，mp→`@dcloudio/uni-mp-vue`）。原因：monorepo 子目录布局下
uni 插件未自动注入该别名，否则会解析到原始 vue 3.5（缺 `isInSSRComponentSetup`、
`@vue/shared` 版本不匹配）导致构建失败。新增 app 时请保留该配置。
