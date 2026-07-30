import { defineConfig } from 'vite'
import uni from '@dcloudio/vite-plugin-uni'
import path from 'path'
import fs from 'fs'

// 共享包源码目录（monorepo：packages/shared/src）
const SHARED = path.resolve(__dirname, '../../packages/shared/src')
// workspace 根 node_modules（依赖 hoist 到此）
const NM = path.resolve(__dirname, '../../node_modules')

// 按平台把 `vue` 指向 uni 自带的兼容 vue 运行时。
// monorepo/子目录布局下 uni 插件未自动注入该别名，导致解析到原始 vue
// （3.5 已移除 isInSSRComponentSetup、且 @vue/shared 版本不匹配）而构建失败。
const platform = process.env.UNI_PLATFORM || 'h5'
const uniVuePkg = platform.startsWith('mp-') ? '@dcloudio/uni-mp-vue' : '@dcloudio/uni-h5-vue'
const uniVueRuntime = path.join(NM, uniVuePkg, 'dist/vue.runtime.esm.js')

const alias: { find: string | RegExp; replacement: string }[] = [
  { find: '@shared', replacement: SHARED },
]
if (fs.existsSync(uniVueRuntime)) {
  alias.push({ find: /^vue$/, replacement: uniVueRuntime })
}

// 租户标识（构建期注入，供 shared/request 带上 X-Tenant 头）
const TENANT = 'xiaoyeruchu'

export default defineConfig({
  plugins: [uni()],
  define: {
    __TENANT__: JSON.stringify(TENANT),
  },
  resolve: { alias },
  build: {
    minify: 'terser',
    terserOptions: {
      compress: {
        drop_console: true,
        drop_debugger: true,
      },
      format: {
        comments: false,
      },
    },
  },
  css: {
    preprocessorOptions: {
      scss: {
        api: 'modern',
        silenceDeprecations: ['legacy-js-api'],
        loadPaths: [path.join(SHARED, 'styles')],
      },
    },
  },
})
