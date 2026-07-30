import { request } from './request'
import { API_BASE_URL } from '../utils/constants'
import { getToken } from '../utils/storage'
import type { PaginatedResponse } from '../types/api'

// ── Patient-facing ──────────────────────────────────

export function getArticles(page: number = 1, pageSize: number = 20, category?: string, search?: string): Promise<PaginatedResponse<any>> {
  const data: any = { page, page_size: pageSize }
  if (category) data.category = category
  if (search) data.search = search
  return request<PaginatedResponse<any>>({
    url: '/api/articles',
    method: 'GET',
    data,
  })
}

export function getArticleCategories(): Promise<string[]> {
  return request<string[]>({
    url: '/api/articles/categories',
    method: 'GET',
  })
}

export function getArticleDetail(id: number): Promise<any> {
  return request<any>({
    url: `/api/articles/${id}`,
    method: 'GET',
  })
}

export function likeArticle(id: number): Promise<{ liked: boolean; like_count: number }> {
  return request<{ liked: boolean; like_count: number }>({
    url: `/api/articles/${id}/like`,
    method: 'POST',
  })
}

// ── Doctor portal ───────────────────────────────────

export function getDoctorArticleDetail(id: number): Promise<any> {
  return request<any>({
    url: `/api/doctor-portal/articles/${id}`,
    method: 'GET',
  })
}

export function getDoctorArticles(page: number = 1, pageSize: number = 20, status?: string): Promise<PaginatedResponse<any>> {
  const data: any = { page, page_size: pageSize }
  if (status) data.status = status
  return request<PaginatedResponse<any>>({
    url: '/api/doctor-portal/articles',
    method: 'GET',
    data,
  })
}

export function getDoctorPublishedArticles(page: number = 1, pageSize: number = 20, category?: string, search?: string): Promise<PaginatedResponse<any>> {
  const data: any = { page, page_size: pageSize }
  if (category) data.category = category
  if (search) data.search = search
  return request<PaginatedResponse<any>>({
    url: '/api/doctor-portal/articles/published',
    method: 'GET',
    data,
  })
}

export function createDoctorArticle(data: any): Promise<any> {
  return request<any>({
    url: '/api/doctor-portal/articles',
    method: 'POST',
    data,
  })
}

export function updateDoctorArticle(id: number, data: any): Promise<any> {
  return request<any>({
    url: `/api/doctor-portal/articles/${id}`,
    method: 'PUT',
    data,
  })
}

export function deleteDoctorArticle(id: number): Promise<any> {
  return request<any>({
    url: `/api/doctor-portal/articles/${id}`,
    method: 'DELETE',
  })
}

export function submitDoctorArticle(id: number): Promise<any> {
  return request<any>({
    url: `/api/doctor-portal/articles/${id}/submit`,
    method: 'POST',
  })
}

function parseUploadResponse(res: UniApp.UploadFileSuccessCallbackResult): any {
  if (res.statusCode >= 200 && res.statusCode < 300) {
    try {
      return JSON.parse(res.data as string)
    } catch {
      throw new Error('响应解析失败')
    }
  }
  let errMsg = '上传失败'
  try { errMsg = JSON.parse(res.data as string)?.detail || errMsg } catch {}
  throw new Error(errMsg)
}

export function uploadArticleCover(id: number, filePath: string): Promise<any> {
  return new Promise((resolve, reject) => {
    const token = getToken()
    uni.uploadFile({
      url: `${API_BASE_URL}/api/doctor-portal/articles/${id}/cover`,
      filePath,
      name: 'file',
      header: token ? { Authorization: `Bearer ${token}` } : {},
      success: (res) => {
        try { resolve(parseUploadResponse(res)) } catch (e) { reject(e) }
      },
      fail: (err) => reject(err),
    })
  })
}

export function uploadArticleImage(id: number, filePath: string): Promise<{ url: string }> {
  return new Promise((resolve, reject) => {
    const token = getToken()
    uni.uploadFile({
      url: `${API_BASE_URL}/api/doctor-portal/articles/${id}/images`,
      filePath,
      name: 'file',
      header: token ? { Authorization: `Bearer ${token}` } : {},
      success: (res) => {
        try { resolve(parseUploadResponse(res)) } catch (e) { reject(e) }
      },
      fail: (err) => reject(err),
    })
  })
}

export function uploadAdminArticleImage(id: number, filePath: string): Promise<{ url: string }> {
  return new Promise((resolve, reject) => {
    const token = getToken()
    uni.uploadFile({
      url: `${API_BASE_URL}/api/admin/articles/${id}/images`,
      filePath,
      name: 'file',
      header: token ? { Authorization: `Bearer ${token}` } : {},
      success: (res) => {
        try { resolve(parseUploadResponse(res)) } catch (e) { reject(e) }
      },
      fail: (err) => reject(err),
    })
  })
}

export function uploadAdminArticleCover(id: number, filePath: string): Promise<any> {
  return new Promise((resolve, reject) => {
    const token = getToken()
    uni.uploadFile({
      url: `${API_BASE_URL}/api/admin/articles/${id}/cover`,
      filePath,
      name: 'file',
      header: token ? { Authorization: `Bearer ${token}` } : {},
      success: (res) => {
        try { resolve(parseUploadResponse(res)) } catch (e) { reject(e) }
      },
      fail: (err) => reject(err),
    })
  })
}

// ── Admin ───────────────────────────────────────────

export function getAdminArticles(page: number = 1, pageSize: number = 20, status?: string, search?: string): Promise<PaginatedResponse<any>> {
  const data: any = { page, page_size: pageSize }
  if (status) data.status = status
  if (search) data.search = search
  return request<PaginatedResponse<any>>({
    url: '/api/admin/articles',
    method: 'GET',
    data,
  })
}

export function createAdminArticle(data: any): Promise<any> {
  return request<any>({
    url: '/api/admin/articles',
    method: 'POST',
    data,
  })
}

export function updateAdminArticle(id: number, data: any): Promise<any> {
  return request<any>({
    url: `/api/admin/articles/${id}`,
    method: 'PUT',
    data,
  })
}

export function deleteAdminArticle(id: number): Promise<any> {
  return request<any>({
    url: `/api/admin/articles/${id}`,
    method: 'DELETE',
  })
}

export function approveArticle(id: number): Promise<any> {
  return request<any>({
    url: `/api/admin/articles/${id}/approve`,
    method: 'POST',
  })
}

export function rejectArticle(id: number): Promise<any> {
  return request<any>({
    url: `/api/admin/articles/${id}/reject`,
    method: 'POST',
  })
}

export function publishArticle(id: number): Promise<any> {
  return request<any>({
    url: `/api/admin/articles/${id}/publish`,
    method: 'POST',
  })
}

export function unpublishArticle(id: number): Promise<any> {
  return request<any>({
    url: `/api/admin/articles/${id}/unpublish`,
    method: 'POST',
  })
}
