import { request } from './request'
import { API_BASE_URL } from '../utils/constants'
import { getToken } from '../utils/storage'
import type { PaginatedResponse } from '../types/api'

export interface DoctorStats {
  consultation_count: number
  patient_count: number
  message_count: number
}

export function getDoctorStats(): Promise<DoctorStats> {
  return request<DoctorStats>({
    url: '/api/doctor-portal/stats',
    method: 'GET',
  })
}

export function getConsultations(page: number = 1, pageSize: number = 20): Promise<PaginatedResponse<any>> {
  return request<PaginatedResponse<any>>({
    url: '/api/doctor-portal/consultations',
    method: 'GET',
    data: { page, page_size: pageSize },
  })
}

export function getConsultationMessages(sessionUid: string, page: number = 1, pageSize: number = 20): Promise<PaginatedResponse<any>> {
  return request<PaginatedResponse<any>>({
    url: `/api/doctor-portal/consultations/${sessionUid}/messages`,
    method: 'GET',
    data: { page, page_size: pageSize },
  })
}

export function replyToConsultation(sessionUid: string, content: string): Promise<any> {
  return request<any>({
    url: `/api/doctor-portal/consultations/${sessionUid}/reply`,
    method: 'POST',
    data: { content },
  })
}

export function uploadConsultationImage(sessionUid: string, filePath: string): Promise<any> {
  return new Promise((resolve, reject) => {
    const token = getToken()
    uni.uploadFile({
      url: `${API_BASE_URL}/api/doctor-portal/consultations/${sessionUid}/upload-image`,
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
