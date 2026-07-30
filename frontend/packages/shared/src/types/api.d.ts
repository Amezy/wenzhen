export interface ApiResponse<T = any> {
  code: number
  message: string
  data: T
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}

export interface LoginResponse {
  token: string
  user: import('./user').UserInfo
}

export interface ErrorResponse {
  detail: string
  code?: string
}
