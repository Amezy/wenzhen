import { request } from './request'
import { API_BASE_URL } from '../utils/constants'
import { getToken } from '../utils/storage'

// 检查表模板（供录入检查选表用）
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

export interface ExamRecord {
  id: number
  patient_id: number
  doctor_id: number
  exam_name: string
  exam_date?: string
  result_summary?: string
  template_id?: number
  form_data?: any
  attachments?: string[]
  patient_nickname?: string
  doctor_nickname?: string
  created_at: string
}

export interface ExamRecordListResponse {
  total: number
  items: ExamRecord[]
}

// 医生端
export function createExamRecord(data: {
  patient_id: number
  exam_name: string
  exam_date?: string
  result_summary?: string
  template_id?: number
  form_data?: any
  attachments?: string[]
}): Promise<ExamRecord> {
  return request<ExamRecord>({ url: '/api/exam-records', method: 'POST', data })
}

export function getDoctorExamRecords(patientId?: number): Promise<ExamRecordListResponse> {
  const data: any = {}
  if (patientId) data.patient_id = patientId
  return request<ExamRecordListResponse>({ url: '/api/exam-records/doctor', method: 'GET', data })
}

export function deleteExamRecord(id: number): Promise<any> {
  return request<any>({ url: `/api/exam-records/${id}`, method: 'DELETE' })
}

// 患者端
export function getMyExamRecords(): Promise<ExamRecordListResponse> {
  return request<ExamRecordListResponse>({ url: '/api/exam-records/mine', method: 'GET' })
}

export function getExamRecord(id: number): Promise<ExamRecord> {
  return request<ExamRecord>({ url: `/api/exam-records/${id}`, method: 'GET' })
}

// L2 扫描识别：上传图片 → 视觉模型提取字段
export interface RecognizeResult {
  exam_name: string
  result_summary: string
  items: { name?: string; value?: string; unit?: string; ref?: string }[]
  raw?: string | null
}
export function recognizeExamScan(filePath: string): Promise<RecognizeResult> {
  return new Promise((resolve, reject) => {
    const token = getToken()
    uni.uploadFile({
      url: `${API_BASE_URL}/api/exam-records/recognize`,
      filePath,
      name: 'file',
      timeout: 90000,
      header: token ? { Authorization: `Bearer ${token}` } : {},
      success: (res) => {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          try { resolve(JSON.parse(res.data as string)) } catch { reject(new Error('响应解析失败')) }
        } else {
          let msg = '识别失败'
          try { msg = JSON.parse(res.data as string)?.detail || msg } catch {}
          reject(new Error(msg))
        }
      },
      fail: (err) => reject(err),
    })
  })
}

// 拍照存档
export function uploadExamScan(filePath: string): Promise<{ url: string }> {
  return new Promise((resolve, reject) => {
    const token = getToken()
    uni.uploadFile({
      url: `${API_BASE_URL}/api/exam-records/upload-scan`,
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
