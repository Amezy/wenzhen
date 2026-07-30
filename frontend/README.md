# 智益康 / 笑靥如初 前端

**两个独立的 uni-app 小程序项目**，各自自包含（不共用包、不用 monorepo），后端共用一套多租户服务。

> 为什么不用 monorepo/共享包：uni-app 当前 alpha 版本在 npm workspace 子目录下无法正确编译小程序（mp-weixin）产物。改为两个独立标准 uni-app 项目后，`h5` 与 `mp-weixin` 均可正常打包。公共代码在两个项目里各存一份，改动时需两边同步。

## 目录结构

```
frontend/
├── zhiyikang/          # 智益康（租户 zhiyikang，蓝色主题）
│   ├── src/
│   │   ├── pages/       # 页面（患者/医生/管理三端）
│   │   ├── components/ api/ stores/ utils/ styles/ types/   # 原共享代码，已内联
│   │   ├── static/     # 品牌资源
│   │   ├── pages.json  manifest.json(AppID)  App.vue  main.ts  uni.scss
│   ├── vite.config.ts  # 注入 __TENANT__='zhiyikang'，alias @shared→./src
│   ├── tsconfig.json  package.json  index.html
│   └── node_modules/   # 独立安装
└── xiaoyeruchu/        # 笑靥如初（租户 xiaoyeruchu，绿色主题 + 自有 logo，无语音插件）
    └── ...（结构同上，__TENANT__='xiaoyeruchu'，AppID/品牌/主题不同）
```

## 租户机制

- 每个项目在 `vite.config.ts` 用 `define` 注入构建期常量 `__TENANT__`。
- `src/api/request.ts` 每次请求自动带 `X-Tenant: <租户>` 头。
- 后端据此在登录时选对应微信 AppID/Secret，并把 tenant 写入 JWT，做数据隔离。

## 引用约定

- 代码内引用统一用 **`@shared/*`** 别名（在各项目里 `@shared` → 本项目 `src/`）：
  ```ts
  import { useUserStore } from '@shared/stores/user'
  import SvgIcon from '@shared/components/SvgIcon.vue'
  ```
- scss 主题：`@use '../../styles/care-mode' as care;`（相对路径，深度按文件位置）。
- 主题色由各项目 `src/uni.scss` 的 `$primary-color` 决定（智益康蓝 `#1989fa`，笑靥如初绿 `#21a675`）。

## 安装 & 构建（每个项目独立）

```bash
# 智益康
cd frontend/zhiyikang
npm install
npm run build:h5           # 管理端 H5 → dist/build/h5
npm run build:mp-weixin    # 患者+医生 小程序 → dist/build/mp-weixin（微信开发者工具导入此目录）
npm run dev:mp-weixin      # 小程序调试（watch）

# 笑靥如初
cd frontend/xiaoyeruchu
npm install
npm run build:mp-weixin    # AppID wxabeab44da4527c55
```

## 依赖版本注意

`package.json` 固定了 `vite@5.2.8` 并 `overrides` 了 `rollup@4.59.0`——因为更高版本的 rollup 原生二进制在本机 OS（Kylin/较旧 glibc）上无法加载。请勿随意升级这两个，否则构建会报 `Cannot find module @rollup/rollup-linux-x64-gnu`。

## 公共代码同步

两个项目的 `src/{components,api,stores,utils,styles,types}` 是同一份代码的两份拷贝。修改公共逻辑时，两边都要改（或改一处后 `cp` 同步）。差异化部分（主题、logo、manifest、特有页面）各自维护。
