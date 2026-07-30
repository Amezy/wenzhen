import { API_BASE_URL } from '../utils/constants'
import { getToken, removeToken, removeUserInfo } from '../utils/storage'

// 由各 app 的 vite define 注入；未注入时回退空串（后端可按域名/默认租户兜底）
declare const __TENANT__: string | undefined
const TENANT: string = typeof __TENANT__ !== 'undefined' ? __TENANT__ : ''

export interface RequestOptions {
  url: string
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH'
  data?: any
  header?: Record<string, string>
}

export class ApiError extends Error {
  statusCode: number
  constructor(message: string, statusCode: number) {
    super(message)
    this.statusCode = statusCode
  }
}

let isRedirecting = false

function redirectToLogin() {
  if (isRedirecting) return
  isRedirecting = true
  removeToken()
  removeUserInfo()
  uni.reLaunch({
    url: '/pages/login/login',
    complete: () => { isRedirecting = false },
  })
}

export function request<T = any>(options: RequestOptions): Promise<T> {
  const token = getToken()
  const header: Record<string, string> = {
    'Content-Type': 'application/json',
    // 租户标识（各 app 构建期通过 vite define 注入 __TENANT__）
    'X-Tenant': TENANT,
    ...options.header,
  }
  if (token) {
    header['Authorization'] = `Bearer ${token}`
  }

  return new Promise((resolve, reject) => {
    uni.request({
      url: `${API_BASE_URL}${options.url}`,
      method: options.method || 'GET',
      data: options.data,
      header,
      success: (res) => {
        const statusCode = res.statusCode
        if (statusCode === 401 || (statusCode === 422 && !token)) {
          redirectToLogin()
          reject(new ApiError('Unauthorized', 401))
          return
        }
        if (statusCode >= 200 && statusCode < 300) {
          resolve(res.data as T)
        } else {
          const errMsg = (res.data as any)?.detail || (res.data as any)?.message || '请求失败'
          reject(new ApiError(errMsg, statusCode))
        }
      },
      fail: (err) => {
        reject(new ApiError(err.errMsg || '网络请求失败', 0))
      },
    })
  })
}
