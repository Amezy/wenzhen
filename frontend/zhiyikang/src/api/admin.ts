import { request } from './request'
import type { LoginResponse } from '../types/api'
import type { PaginatedResponse } from '../types/api'
import { API_BASE_URL } from '../utils/constants'
import { getToken } from '../utils/storage'

export function adminLogin(username: string, password: string): Promise<LoginResponse> {
  return request<LoginResponse>({
    url: '/api/auth/admin-login',
    method: 'POST',
    data: { username, password },
  })
}

export interface AdminStats {
  patient_count: number
  doctor_count: number
}

export function getAdminStats(): Promise<AdminStats> {
  return request<AdminStats>({
    url: '/api/admin/stats',
    method: 'GET',
  })
}

export function getDashboardStats(): Promise<any> {
  return request<any>({
    url: '/api/admin/dashboard',
    method: 'GET',
  })
}

export function getPatients(page: number = 1, pageSize: number = 20, search?: string): Promise<PaginatedResponse<any>> {
  const data: any = { page, page_size: pageSize }
  if (search) data.search = search
  return request<PaginatedResponse<any>>({
    url: '/api/admin/patients',
    method: 'GET',
    data,
  })
}

export function getPatientProfile(userId: number): Promise<any> {
  return request<any>({
    url: `/api/admin/patients/${userId}/profile`,
    method: 'GET',
  })
}

export function getPatientSessions(userId: number, page: number = 1): Promise<PaginatedResponse<any>> {
  return request<PaginatedResponse<any>>({
    url: `/api/admin/patients/${userId}/sessions`,
    method: 'GET',
    data: { page },
  })
}

export function getPatientMessages(userId: number, sessionUid: string, page: number = 1): Promise<PaginatedResponse<any>> {
  return request<PaginatedResponse<any>>({
    url: `/api/admin/patients/${userId}/sessions/${sessionUid}/messages`,
    method: 'GET',
    data: { page },
  })
}

export function getDoctors(page: number = 1, pageSize: number = 20): Promise<PaginatedResponse<any>> {
  return request<PaginatedResponse<any>>({
    url: '/api/admin/doctors',
    method: 'GET',
    data: { page, page_size: pageSize },
  })
}

export function authorizeDoctor(data: any): Promise<any> {
  return request<any>({
    url: '/api/admin/doctors',
    method: 'POST',
    data,
  })
}

export function updateDoctorProfile(doctorId: number, data: any): Promise<any> {
  return request<any>({
    url: `/api/admin/doctors/${doctorId}`,
    method: 'PUT',
    data,
  })
}

export function unbindDoctor(doctorId: number): Promise<any> {
  return request<any>({
    url: `/api/admin/doctors/${doctorId}/unbind`,
    method: 'POST',
  })
}

export function revokeDoctor(doctorId: number): Promise<any> {
  return request<any>({
    url: `/api/admin/doctors/${doctorId}`,
    method: 'DELETE',
  })
}

// ── Admin user management (super admin only) ──

export function getAdmins(page: number = 1, pageSize: number = 20): Promise<PaginatedResponse<any>> {
  return request<PaginatedResponse<any>>({
    url: '/api/admin/admins',
    method: 'GET',
    data: { page, page_size: pageSize },
  })
}

export function createAdmin(data: { username: string; password: string; nickname?: string }): Promise<any> {
  return request<any>({
    url: '/api/admin/admins',
    method: 'POST',
    data,
  })
}

export function deleteAdmin(adminId: number): Promise<any> {
  return request<any>({
    url: `/api/admin/admins/${adminId}`,
    method: 'DELETE',
  })
}

export function uploadDoctorPhoto(doctorId: number, filePath: string): Promise<{ avatar_url: string }> {
  return new Promise((resolve, reject) => {
    const token = getToken()
    uni.uploadFile({
      url: `${API_BASE_URL}/api/admin/doctors/${doctorId}/photo`,
      filePath,
      name: 'file',
      header: token ? { Authorization: `Bearer ${token}` } : {},
      success: (res) => {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          try {
            resolve(JSON.parse(res.data as string))
          } catch {
            reject(new Error('响应解析失败'))
          }
        } else {
          let errMsg = '上传失败'
          try { errMsg = JSON.parse(res.data as string)?.detail || errMsg } catch {}
          reject(new Error(errMsg))
        }
      },
      fail: () => {
        reject(new Error('网络请求失败'))
      },
    })
  })
}
