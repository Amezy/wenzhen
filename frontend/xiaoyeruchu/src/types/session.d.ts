export interface Session {
  id: number
  session_uid: string
  title: string
  last_message?: string
  last_message_at?: string
  message_count: number
  created_at: string
  updated_at: string
}

export interface CreateSessionRequest {
  title?: string
}
