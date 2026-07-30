import { request } from './request'
import { API_BASE_URL } from '../utils/constants'
import { getToken } from '../utils/storage'

export interface FeedbackItem {
  id: number
  user_id: number
  user_nickname?: string
  category: string
  content: string
  images?: string
  status: string
  admin_reply?: string
  created_at: string
  updated_at: string
}

export interface FeedbackListResponse {
  total: number
  page: number
  page_size: number
  items: FeedbackItem[]
}

// ── Patient-facing ──

export function createFeedback(data: { category: string; content: string; images?: string }): Promise<FeedbackItem> {
  return request<FeedbackItem>({
    url: '/api/feedback',
    method: 'POST',
    data,
  })
}

export function getMyFeedbacks(page: number = 1, pageSize: number = 20): Promise<FeedbackListResponse> {
  return request<FeedbackListResponse>({
    url: '/api/feedback',
    method: 'GET',
    data: { page, page_size: pageSize },
  })
}

export function uploadFeedbackImage(filePath: string): Promise<{ url: string }> {
  return new Promise((resolve, reject) => {
    const token = getToken()
    uni.uploadFile({
      url: `${API_BASE_URL}/api/feedback/upload-image`,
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

// ── Admin ──

export function getAdminFeedbacks(
  page: number = 1,
  pageSize: number = 20,
  status?: string,
  category?: string,
): Promise<FeedbackListResponse> {
  const data: any = { page, page_size: pageSize }
  if (status) data.status = status
  if (category) data.category = category
  return request<FeedbackListResponse>({
    url: '/api/admin/feedback',
    method: 'GET',
    data,
  })
}

export function updateAdminFeedback(id: number, data: { status?: string; admin_reply?: string }): Promise<FeedbackItem> {
  return request<FeedbackItem>({
    url: `/api/admin/feedback/${id}`,
    method: 'PUT',
    data,
  })
}

export function deleteAdminFeedback(id: number): Promise<any> {
  return request<any>({
    url: `/api/admin/feedback/${id}`,
    method: 'DELETE',
  })
}
