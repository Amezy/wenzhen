import { request } from './request'
import { API_BASE_URL } from '../utils/constants'
import { getToken } from '../utils/storage'

export interface FormTemplateSummary {
  id: number
  name: string
  department?: string
  render_type: string   // 'fields' | 'perio'
  description?: string
}

export interface FormTemplateDetail extends FormTemplateSummary {
  schema: any
}

export function getFormTemplates(department?: string): Promise<{ total: number; items: FormTemplateSummary[] }> {
  const data: any = {}
  if (department) data.department = department
  return request({ url: '/api/form-templates', method: 'GET', data })
}

export function getFormTemplate(id: number): Promise<FormTemplateDetail> {
  return request({ url: `/api/form-templates/${id}`, method: 'GET' })
}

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

// ── 拍照存档（L1）──
export function uploadExamScan(filePath: string): Promise<{ url: string }> {
  return new Promise((resolve, reject) => {
    const token = getToken()
    uni.uploadFile({
      url: `${API_BASE_URL}/api/exam-reminders/upload-scan`,
      filePath,
      name: 'file',
      header: token ? { Authorization: `Bearer ${token}` } : {},
      success: (res) => {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          try { resolve(JSON.parse(res.data as string)) } catch { reject(new Error('响应解析失败')) }
        } else {
          let msg = '上传失败'
          try { msg = JSON.parse(res.data as string)?.detail || msg } catch {}
          reject(new Error(msg))
        }
      },
      fail: (err) => reject(err),
    })
  })
}
