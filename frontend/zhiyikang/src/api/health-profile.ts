import { request } from './request'
import type { HealthProfile, HealthProfileUpdateRequest } from '../types/health-profile'

export function getHealthProfile(): Promise<HealthProfile> {
  return request<HealthProfile>({
    url: '/api/health-profile',
    method: 'GET',
  })
}

export function updateHealthProfile(data: HealthProfileUpdateRequest): Promise<HealthProfile> {
  return request<HealthProfile>({
    url: '/api/health-profile',
    method: 'PUT',
    data,
  })
}
