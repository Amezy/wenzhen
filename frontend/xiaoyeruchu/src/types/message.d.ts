export type MessageRole = 'user' | 'assistant' | 'system'

export interface Message {
  id: number | string
  session_uid: string
  role: MessageRole
  content: string
  created_at: string
  isStreaming?: boolean
  isLoading?: boolean
}

export interface SendMessageRequest {
  session_id: string
  content: string
}

export interface SSEChunk {
  content: string
  done: boolean
}
