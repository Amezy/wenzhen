import { request } from './request'
import type { LoginResponse } from '../types/api'
import type { PaginatedResponse } from '../types/api'

export function doctorLogin(username: string, password: string): Promise<LoginResponse> {
  return request<LoginResponse>({
    url: '/api/auth/doctor-login',
    method: 'POST',
    data: { username, password },
  })
}

export interface DoctorStats {
  patient_count: number
  session_count: number
  message_count: number
}

export function getDoctorStats(): Promise<DoctorStats> {
  return request<DoctorStats>({
    url: '/api/doctor/stats',
    method: 'GET',
  })
}

export function getPatients(page: number = 1, pageSize: number = 20, search?: string): Promise<PaginatedResponse<any>> {
  const data: any = { page, page_size: pageSize }
  if (search) data.search = search
  return request<PaginatedResponse<any>>({
    url: '/api/doctor/patients',
    method: 'GET',
    data,
  })
}

export function getPatientProfile(userId: number): Promise<any> {
  return request<any>({
    url: `/api/doctor/patients/${userId}/profile`,
    method: 'GET',
  })
}

export function getPatientSessions(userId: number, page: number = 1): Promise<PaginatedResponse<any>> {
  return request<PaginatedResponse<any>>({
    url: `/api/doctor/patients/${userId}/sessions`,
    method: 'GET',
    data: { page },
  })
}

export function getPatientMessages(userId: number, sessionUid: string, page: number = 1): Promise<PaginatedResponse<any>> {
  return request<PaginatedResponse<any>>({
    url: `/api/doctor/patients/${userId}/sessions/${sessionUid}/messages`,
    method: 'GET',
    data: { page },
  })
}
