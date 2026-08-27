import { request } from './request'

export type AIAssistKind = 'medical_record' | 'diagnosis' | 'exam_interpret'

export function aiGenerate(kind: AIAssistKind, context: string): Promise<{ content: string }> {
  return request<{ content: string }>({
    url: '/api/ai-assist/generate',
    method: 'POST',
    data: { kind, context },
  })
}
