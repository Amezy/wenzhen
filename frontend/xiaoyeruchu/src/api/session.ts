import { request } from './request'
import type { Session } from '../types/session'

export interface SessionListResponse {
  items: Session[]
  total: number
  page: number
  page_size: number
}

export interface MessageListResponse {
  items: import('../types/message').Message[]
  total: number
  page: number
  page_size: number
}

export function getSessions(page = 1, pageSize = 20): Promise<SessionListResponse> {
  return request<SessionListResponse>({
    url: `/api/sessions?page=${page}&page_size=${pageSize}`,
    method: 'GET',
  })
}

export function createSession(title?: string): Promise<Session> {
  return request<Session>({
    url: '/api/sessions',
    method: 'POST',
    data: { title: title || '新对话' },
  })
}

export function deleteSession(sessionUid: string): Promise<void> {
  return request<void>({
    url: `/api/sessions/${sessionUid}`,
    method: 'DELETE',
  })
}

export function getMessages(sessionUid: string, page = 1, pageSize = 50): Promise<MessageListResponse> {
  return request<MessageListResponse>({
    url: `/api/sessions/${sessionUid}/messages?page=${page}&page_size=${pageSize}`,
    method: 'GET',
  })
}
