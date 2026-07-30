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
          try {
            resolve(JSON.parse(res.data as string))
          } catch {
            reject(new Error('响应解析失败'))
          }
        } else {
          let errMsg = '上传失败'
          try { errMsg = JSON.parse(res.data as string)?.detail || errMsg } catch {}
          reject(new Error(errMsg))
        }
      },
      fail: (err) => reject(err),
    })
  })
}
