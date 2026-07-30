export interface HealthProfile {
  id: number
  user_id: number
  // 基本信息
  height?: number | null
  weight?: number | null
  bmi?: number | null
  blood_type?: string | null
  gender?: string | null
  birth_date?: string | null
  // 健康数据
  chronic_diseases?: string | null   // JSON array string, e.g. '["高血压","糖尿病"]'
  allergies?: string | null
  current_medications?: string | null
  surgery_history?: string | null
  // 就医资料
  medical_history?: string | null
  recent_reports?: string | null
  // 健康信息
  diet_habits?: string | null
  exercise_frequency?: string | null
  sleep_quality?: string | null
  smoking?: boolean | null
  drinking?: boolean | null
  notes?: string | null
  created_at: string
  updated_at: string
}

export interface HealthProfileUpdateRequest {
  height?: number | null
  weight?: number | null
  blood_type?: string | null
  gender?: string | null
  birth_date?: string | null
  chronic_diseases?: string | null   // JSON array string
  allergies?: string | null
  current_medications?: string | null
  surgery_history?: string | null
  medical_history?: string | null
  recent_reports?: string | null
  diet_habits?: string | null
  exercise_frequency?: string | null
  sleep_quality?: string | null
  smoking?: boolean | null
  drinking?: boolean | null
  notes?: string | null
}
