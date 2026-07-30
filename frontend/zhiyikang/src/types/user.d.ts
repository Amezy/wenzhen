export interface UserInfo {
  id: number
  openid?: string | null
  nickname: string
  avatar_url: string
  role: 'patient' | 'admin'
  is_doctor?: boolean
  doctor_nickname?: string | null
  doctor_avatar_url?: string | null
  is_super_admin?: boolean
  username?: string | null
  phone?: string | null
  created_at: string
  updated_at?: string
}
