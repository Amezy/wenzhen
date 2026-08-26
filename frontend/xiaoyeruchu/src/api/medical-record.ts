import { request } from './request'

export interface MedicalRecord {
  id: number
  patient_id: number
  doctor_id: number
  doctor_nickname?: string
  patient_nickname?: string
  patient_name?: string
  patient_gender?: string
  patient_age?: string
  card_no?: string
  department?: string
  visit_date?: string
  chief_complaint?: string
  present_illness?: string
  past_history?: string
  examination?: string
  diagnosis?: string
  treatment_plan?: string
  disposal?: string
  advice?: string
  doctor_signature?: string
  created_at: string
  updated_at: string
}

export interface MedicalRecordListResponse {
  total: number
  items: MedicalRecord[]
}

// 医生端
export function createMedicalRecord(data: Partial<MedicalRecord> & { patient_id: number }): Promise<MedicalRecord> {
  return request<MedicalRecord>({ url: '/api/medical-records', method: 'POST', data })
}

export function updateMedicalRecord(id: number, data: Partial<MedicalRecord>): Promise<MedicalRecord> {
  return request<MedicalRecord>({ url: `/api/medical-records/${id}`, method: 'PUT', data })
}

export function deleteMedicalRecord(id: number): Promise<any> {
  return request<any>({ url: `/api/medical-records/${id}`, method: 'DELETE' })
}

export function getDoctorMedicalRecords(patientId?: number): Promise<MedicalRecordListResponse> {
  const data: any = {}
  if (patientId) data.patient_id = patientId
  return request<MedicalRecordListResponse>({ url: '/api/medical-records/doctor', method: 'GET', data })
}

// 患者端
export function getMyMedicalRecords(): Promise<MedicalRecordListResponse> {
  return request<MedicalRecordListResponse>({ url: '/api/medical-records/mine', method: 'GET' })
}

// 详情（医生患者共用，后端已校验访问权）
export function getMedicalRecord(id: number): Promise<MedicalRecord> {
  return request<MedicalRecord>({ url: `/api/medical-records/${id}`, method: 'GET' })
}
