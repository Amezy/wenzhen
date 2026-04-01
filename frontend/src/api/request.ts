import { API_BASE_URL } from '../utils/constants'
import { getToken, removeToken, removeUserInfo } from '../utils/storage'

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
