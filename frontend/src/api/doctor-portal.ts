import { request } from './request'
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
