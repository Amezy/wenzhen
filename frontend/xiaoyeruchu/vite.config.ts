import { defineConfig } from 'vite'
import uni from '@dcloudio/vite-plugin-uni'
import path from 'path'
const SRC = path.resolve(__dirname, 'src')
// h5 部署到子路径 /xiaoyeruchu/（与智益康共用 8080，避免额外开端口）；小程序不受影响
const isH5 = (process.env.UNI_PLATFORM || 'h5') === 'h5'
export default defineConfig({
  base: isH5 ? '/xiaoyeruchu/' : '/',
  plugins: [uni()],
  define: { __TENANT__: JSON.stringify('xiaoyeruchu') },
  resolve: { alias: [{ find: '@shared', replacement: SRC }] },
  build: { minify: 'terser', terserOptions: { compress: { drop_console: true, drop_debugger: true }, format: { comments: false } } },
  css: { preprocessorOptions: { scss: { api: 'modern', silenceDeprecations: ['legacy-js-api'], loadPaths: [path.join(SRC, 'styles')] } } },
})
