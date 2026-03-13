import { request } from './request'
import type { LoginResponse } from '../types/api'
import type { PaginatedResponse } from '../types/api'

export function adminLogin(username: string, password: string): Promise<LoginResponse> {
  return request<LoginResponse>({
    url: '/api/auth/admin-login',
    method: 'POST',
    data: { username, password },
  })
}

export interface AdminStats {
  patient_count: number
  session_count: number
  message_count: number
}

export function getAdminStats(): Promise<AdminStats> {
  return request<AdminStats>({
    url: '/api/admin/stats',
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
