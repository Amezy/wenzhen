import { request } from './request'
import { API_BASE_URL } from '../utils/constants'
import { getToken } from '../utils/storage'
import type { LoginResponse } from '../types/api'
import type { UserInfo } from '../types/user'

export interface LoginRequest {
  code: string
}

export function login(code: string): Promise<LoginResponse> {
  return request<LoginResponse>({
    url: '/api/auth/login',
    method: 'POST',
    data: { code },
  })
}

export function getProfile(): Promise<UserInfo> {
  return request<UserInfo>({
    url: '/api/auth/profile',
    method: 'GET',
  })
}

export function updateProfile(data: { nickname?: string; avatar_url?: string }): Promise<UserInfo> {
  return request<UserInfo>({
    url: '/api/auth/profile',
    method: 'PUT',
    data,
  })
}

export function uploadAvatar(filePath: string): Promise<{ avatar_url: string }> {
  return new Promise((resolve, reject) => {
    uni.uploadFile({
      url: `${API_BASE_URL}/api/auth/avatar`,
      filePath,
      name: 'file',
      header: { Authorization: `Bearer ${getToken()}` },
      success: (res) => {
        if (res.statusCode === 200) {
          resolve(JSON.parse(res.data))
        } else {
          reject(new Error('上传头像失败'))
        }
      },
      fail: () => reject(new Error('上传头像失败')),
    })
  })
}
