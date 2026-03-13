import { API_BASE_URL } from '../utils/constants'
import { getToken } from '../utils/storage'

export interface ReportUploadResult {
  session_uid: string
  title: string
}

export function uploadReport(filePath: string): Promise<ReportUploadResult> {
  return new Promise((resolve, reject) => {
    const token = getToken()
    uni.uploadFile({
      url: `${API_BASE_URL}/api/chat/report-analysis`,
      filePath,
      name: 'file',
      header: token ? { Authorization: `Bearer ${token}` } : {},
      success: (res) => {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(JSON.parse(res.data as string))
        } else {
          reject(new Error('上传失败'))
        }
      },
      fail: (err) => reject(err),
    })
  })
}
