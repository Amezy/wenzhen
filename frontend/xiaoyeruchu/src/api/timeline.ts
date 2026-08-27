import { request } from './request'

export interface TimelineEvent {
  type: 'medical_record' | 'exam_record' | 'exam_reminder' | 'consultation'
  id: number
  title: string
  subtitle: string
  time: string | null
  extra: Record<string, any>
}

export interface TimelineResponse {
  total: number
  items: TimelineEvent[]
}

export function getMyTimeline(): Promise<TimelineResponse> {
  return request<TimelineResponse>({ url: '/api/timeline/mine', method: 'GET' })
}

export function getPatientTimeline(patientId: number): Promise<TimelineResponse> {
  return request<TimelineResponse>({ url: `/api/timeline/patient/${patientId}`, method: 'GET' })
}
