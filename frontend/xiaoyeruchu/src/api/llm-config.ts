import { request } from './request'
import type { PaginatedResponse } from '../types/api'

// ── Types ──

export interface LLMConfig {
  id: number
  name: string
  provider: string
  api_base: string
  api_key_masked: string
  model: string
  vision_model: string | null
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface LLMUsageLog {
  id: number
  config_id: number | null
  user_id: number | null
  session_id: number | null
  model_name: string
  prompt_tokens: number
  completion_tokens: number
  total_tokens: number
  request_type: string
  created_at: string
}

export interface DailyUsage {
  date: string
  total_tokens: number
  request_count: number
}

export interface ModelUsage {
  model_name: string
  total_tokens: number
  prompt_tokens: number
  completion_tokens: number
  request_count: number
}

export interface UsageStats {
  today_tokens: number
  month_tokens: number
  all_time_tokens: number
  today_requests: number
  month_requests: number
  daily_usage: DailyUsage[]
  model_usage: ModelUsage[]
}

// ── Config APIs ──

export function getLLMConfigs(page = 1, pageSize = 20): Promise<PaginatedResponse<LLMConfig>> {
  return request<PaginatedResponse<LLMConfig>>({
    url: '/api/admin/llm-configs',
    method: 'GET',
    data: { page, page_size: pageSize },
  })
}

export function createLLMConfig(data: {
  name: string
  provider: string
  api_base: string
  api_key: string
  model: string
  vision_model?: string
}): Promise<LLMConfig> {
  return request<LLMConfig>({
    url: '/api/admin/llm-configs',
    method: 'POST',
    data,
  })
}

export function updateLLMConfig(id: number, data: {
  name?: string
  provider?: string
  api_base?: string
  api_key?: string
  model?: string
  vision_model?: string
}): Promise<LLMConfig> {
  return request<LLMConfig>({
    url: `/api/admin/llm-configs/${id}`,
    method: 'PUT',
    data,
  })
}

export function deleteLLMConfig(id: number): Promise<any> {
  return request<any>({
    url: `/api/admin/llm-configs/${id}`,
    method: 'DELETE',
  })
}

export function activateLLMConfig(id: number): Promise<LLMConfig> {
  return request<LLMConfig>({
    url: `/api/admin/llm-configs/${id}/activate`,
    method: 'POST',
  })
}

export function testLLMConfig(data: {
  api_base: string
  api_key: string
  model: string
}): Promise<{ success: boolean; message: string }> {
  return request<{ success: boolean; message: string }>({
    url: '/api/admin/llm-configs/test',
    method: 'POST',
    data,
  })
}

// ── Usage APIs ──

export function getLLMUsageStats(): Promise<UsageStats> {
  return request<UsageStats>({
    url: '/api/admin/llm-usage/stats',
    method: 'GET',
  })
}

export function getLLMUsageLogs(params: {
  page?: number
  page_size?: number
  model_name?: string
  date_from?: string
  date_to?: string
} = {}): Promise<PaginatedResponse<LLMUsageLog>> {
  return request<PaginatedResponse<LLMUsageLog>>({
    url: '/api/admin/llm-usage/logs',
    method: 'GET',
    data: { page: 1, page_size: 20, ...params },
  })
}
