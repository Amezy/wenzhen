import { request } from './request'
import { API_BASE_URL } from '../utils/constants'
import { getToken } from '../utils/storage'
import type { PaginatedResponse } from '../types/api'

export function getDoctorList(page: number = 1, pageSize: number = 20, search?: string): Promise<PaginatedResponse<any>> {
  const data: any = { page, page_size: pageSize }
  if (search) data.search = search
  return request<PaginatedResponse<any>>({
    url: '/api/consultation/doctors',
    method: 'GET',
    data,
  })
}

export function getDoctorDetail(doctorId: number): Promise<any> {
  return request<any>({
    url: `/api/consultation/doctors/${doctorId}`,
    method: 'GET',
  })
}

export function createSession(doctorProfileId: number): Promise<any> {
  return request<any>({
    url: '/api/consultation/sessions',
    method: 'POST',
    data: { doctor_profile_id: doctorProfileId },
  })
}

export function getConsultationSessions(page: number = 1, pageSize: number = 20): Promise<PaginatedResponse<any>> {
  return request<PaginatedResponse<any>>({
    url: '/api/consultation/sessions',
    method: 'GET',
    data: { page, page_size: pageSize },
  })
}

export function getConsultationMessages(sessionUid: string, page: number = 1, pageSize: number = 20): Promise<PaginatedResponse<any>> {
  return request<PaginatedResponse<any>>({
    url: `/api/consultation/sessions/${sessionUid}/messages`,
    method: 'GET',
    data: { page, page_size: pageSize },
  })
}

export function sendMessage(sessionUid: string, content: string): Promise<any> {
  return request<any>({
    url: `/api/consultation/sessions/${sessionUid}/send`,
    method: 'POST',
    data: { content },
  })
}

export function uploadConsultationImage(sessionUid: string, filePath: string): Promise<any> {
  return new Promise((resolve, reject) => {
    const token = getToken()
    uni.uploadFile({
      url: `${API_BASE_URL}/api/consultation/sessions/${sessionUid}/upload-image`,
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
      fail: (err) => reject(err),
    })
  })
}
