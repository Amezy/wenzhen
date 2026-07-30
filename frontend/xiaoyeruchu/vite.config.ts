import { defineConfig } from 'vite'
import uni from '@dcloudio/vite-plugin-uni'
import path from 'path'
const SRC = path.resolve(__dirname, 'src')
export default defineConfig({
  plugins: [uni()],
  define: { __TENANT__: JSON.stringify('xiaoyeruchu') },
  resolve: { alias: [{ find: '@shared', replacement: SRC }] },
  build: { minify: 'terser', terserOptions: { compress: { drop_console: true, drop_debugger: true }, format: { comments: false } } },
  css: { preprocessorOptions: { scss: { api: 'modern', silenceDeprecations: ['legacy-js-api'], loadPaths: [path.join(SRC, 'styles')] } } },
})
