import { request } from './request'
import type { PaginatedResponse } from '../types/api'

export interface SuggestedQuestion {
  id: number
  content: string
  is_active: boolean
  sort_order: number
  created_at: string
  updated_at: string
}

// Patient-facing: get random active questions
export function getSuggestedQuestions(count: number = 3): Promise<SuggestedQuestion[]> {
  return request<SuggestedQuestion[]>({
    url: '/api/suggested-questions',
    method: 'GET',
    data: { count },
  })
}

// Admin: paginated list
export function getAdminQuestions(page: number = 1, pageSize: number = 20): Promise<PaginatedResponse<SuggestedQuestion>> {
  return request<PaginatedResponse<SuggestedQuestion>>({
    url: '/api/admin/questions',
    method: 'GET',
    data: { page, page_size: pageSize },
  })
}

// Admin: create
export function createQuestion(data: { content: string; is_active?: boolean; sort_order?: number }): Promise<SuggestedQuestion> {
  return request<SuggestedQuestion>({
    url: '/api/admin/questions',
    method: 'POST',
    data,
  })
}

// Admin: update
export function updateQuestion(id: number, data: { content?: string; is_active?: boolean; sort_order?: number }): Promise<SuggestedQuestion> {
  return request<SuggestedQuestion>({
    url: `/api/admin/questions/${id}`,
    method: 'PUT',
    data,
  })
}

// Admin: delete
export function deleteQuestion(id: number): Promise<any> {
  return request<any>({
    url: `/api/admin/questions/${id}`,
    method: 'DELETE',
  })
}

// Admin: batch delete
export function batchDeleteQuestions(ids: number[]): Promise<{ count: number }> {
  return request<{ count: number }>({
    url: '/api/admin/questions/batch-delete',
    method: 'POST',
    data: { ids },
  })
}

// Admin: clear all
export function clearAllQuestions(): Promise<{ count: number }> {
  return request<{ count: number }>({
    url: '/api/admin/questions/clear-all',
    method: 'POST',
  })
}

// Admin: AI generate
export function aiGenerateQuestions(count: number = 5): Promise<SuggestedQuestion[]> {
  return request<SuggestedQuestion[]>({
    url: '/api/admin/questions/ai-generate',
    method: 'POST',
    data: { count },
  })
}
