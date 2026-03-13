import { TOKEN_KEY, USER_INFO_KEY } from './constants'
import type { UserInfo } from '../types/user'

export function getToken(): string {
  return uni.getStorageSync(TOKEN_KEY) || ''
}

export function setToken(token: string): void {
  uni.setStorageSync(TOKEN_KEY, token)
}

export function removeToken(): void {
  uni.removeStorageSync(TOKEN_KEY)
}

export function getUserInfo(): UserInfo | null {
  const info = uni.getStorageSync(USER_INFO_KEY)
  if (!info) return null
  try {
    return typeof info === 'string' ? JSON.parse(info) : info
  } catch {
    return null
  }
}

export function setUserInfo(userInfo: UserInfo): void {
  uni.setStorageSync(USER_INFO_KEY, userInfo)
}

export function removeUserInfo(): void {
  uni.removeStorageSync(USER_INFO_KEY)
}

export function clearAll(): void {
  uni.clearStorageSync()
}
