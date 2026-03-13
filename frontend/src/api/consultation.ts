import { request } from './request'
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

export function createSession(doctorId: number): Promise<any> {
  return request<any>({
    url: '/api/consultation/sessions',
    method: 'POST',
    data: { doctor_id: doctorId },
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
