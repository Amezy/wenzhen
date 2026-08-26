import { request } from './request'

export interface ExamReminder {
  id: number
  patient_id: number
  doctor_id: number
  exam_name: string
  exam_info?: string
  remind_at: string
  status: string          // pending / done / cancelled
  is_due: boolean
  patient_nickname?: string
  doctor_nickname?: string
  created_at: string
}

export interface ExamReminderListResponse {
  total: number
  items: ExamReminder[]
}

// ── 医生端 ──
export function createExamReminder(data: {
  patient_id: number
  exam_name: string
  exam_info?: string
  remind_at: string
}): Promise<ExamReminder> {
  return request<ExamReminder>({ url: '/api/exam-reminders', method: 'POST', data })
}

export function getDoctorExamReminders(patientId?: number): Promise<ExamReminderListResponse> {
  const data: any = {}
  if (patientId) data.patient_id = patientId
  return request<ExamReminderListResponse>({ url: '/api/exam-reminders/doctor', method: 'GET', data })
}

export function updateExamReminder(id: number, data: {
  exam_name?: string
  exam_info?: string
  remind_at?: string
  status?: string
}): Promise<ExamReminder> {
  return request<ExamReminder>({ url: `/api/exam-reminders/${id}`, method: 'PUT', data })
}

export function deleteExamReminder(id: number): Promise<any> {
  return request<any>({ url: `/api/exam-reminders/${id}`, method: 'DELETE' })
}

// ── 患者端 ──
export function getMyExamReminders(): Promise<ExamReminderListResponse> {
  return request<ExamReminderListResponse>({ url: '/api/exam-reminders/mine', method: 'GET' })
}

export function markExamReminderDone(id: number): Promise<ExamReminder> {
  return request<ExamReminder>({ url: `/api/exam-reminders/${id}/done`, method: 'POST' })
}
