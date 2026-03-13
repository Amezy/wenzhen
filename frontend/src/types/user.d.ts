export interface UserInfo {
  id: number
  openid?: string | null
  nickname: string
  avatar_url: string
  role: 'patient' | 'doctor' | 'admin'
  is_super_admin?: boolean
  username?: string | null
  phone?: string | null
  created_at: string
  updated_at?: string
}
