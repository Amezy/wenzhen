import { API_BASE_URL } from '../utils/constants'
import { getToken } from '../utils/storage'

/**
 * ArrayBuffer 转 UTF-8 字符串（兼容不支持 TextDecoder 的环境）
 */
function arrayBufferToString(buffer: ArrayBuffer): string {
  // @ts-ignore
  if (typeof TextDecoder !== 'undefined') {
    return new TextDecoder('utf-8').decode(new Uint8Array(buffer))
  }
  const bytes = new Uint8Array(buffer)
  let result = ''
  let i = 0
  while (i < bytes.length) {
    let code: number
    if (bytes[i] < 0x80) {
      code = bytes[i++]
    } else if (bytes[i] < 0xe0) {
      code = ((bytes[i++] & 0x1f) << 6) | (bytes[i++] & 0x3f)
    } else if (bytes[i] < 0xf0) {
      code = ((bytes[i++] & 0x0f) << 12) | ((bytes[i++] & 0x3f) << 6) | (bytes[i++] & 0x3f)
    } else {
      code = ((bytes[i++] & 0x07) << 18) | ((bytes[i++] & 0x3f) << 12) | ((bytes[i++] & 0x3f) << 6) | (bytes[i++] & 0x3f)
    }
    result += String.fromCodePoint(code)
  }
  return result
}

/**
 * 解析 SSE buffer 中的 data 行
 */
function parseSSELines(text: string, onChunk: (text: string, done: boolean) => void) {
  const lines = text.split('\n')
  for (const line of lines) {
    const trimmed = line.trim()
    if (!trimmed.startsWith('data: ')) continue
    const jsonStr = trimmed.slice(6)
    if (jsonStr === '[DONE]') {
      onChunk('', true)
      continue
    }
    try {
      const data = JSON.parse(jsonStr)
      onChunk(data.content ?? '', data.done ?? false)
    } catch {
      // skip
    }
  }
}

export function sendMessage(
  sessionId: string,
  content: string,
  onChunk: (text: string, done: boolean) => void,
  onError?: (err: any) => void,
) {
  const token = getToken()
  const header: Record<string, string> = {
    'Content-Type': 'application/json',
  }
  if (token) {
    header['Authorization'] = `Bearer ${token}`
  }

  let buffer = ''
  let chunkedWorking = false
  let alreadyDone = false

  function safeDone() {
    if (alreadyDone) return
    alreadyDone = true
    onChunk('', true)
  }

  // @ts-ignore
  const requestFn = typeof wx !== 'undefined' ? wx.request : uni.request

  const task = requestFn({
    url: `${API_BASE_URL}/api/chat/completions`,
    method: 'POST',
    header,
    data: JSON.stringify({ session_id: sessionId, content }),
    enableChunked: true,
    success: (res: any) => {
      if (!chunkedWorking) {
        // enableChunked 没生效，降级：一次性解析完整响应
        const responseText = typeof res.data === 'string' ? res.data : JSON.stringify(res.data)
        if (responseText) {
          parseSSELines(responseText, onChunk)
        }
      } else {
        // chunked 模式：刷新剩余 buffer
        if (buffer.trim()) {
          parseSSELines(buffer, onChunk)
          buffer = ''
        }
      }
      // 确保最终发出 done 信号（仅一次）
      safeDone()
    },
    fail: (err: any) => {
      onError?.(err)
    },
  })

  if (task && typeof task.onChunkReceived === 'function') {
    task.onChunkReceived((res: { data: ArrayBuffer }) => {
      chunkedWorking = true
      const text = arrayBufferToString(res.data)
      buffer += text

      // 按行分割，最后一个不完整行留在 buffer
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      for (const line of lines) {
        const trimmed = line.trim()
        if (!trimmed.startsWith('data: ')) continue
        const jsonStr = trimmed.slice(6)
        if (jsonStr === '[DONE]') {
          safeDone()
          continue
        }
        try {
          const data = JSON.parse(jsonStr)
          const chunkContent = data.content ?? ''
          const isDone = data.done ?? false
          if (isDone) {
            safeDone()
          } else if (chunkContent) {
            onChunk(chunkContent, false)
          }
        } catch {
          // skip
        }
      }
    })
  }

  return task
}

export function uploadChatImage(sessionId: string, filePath: string): Promise<{ filename: string }> {
  return new Promise((resolve, reject) => {
    const token = getToken()
    uni.uploadFile({
      url: `${API_BASE_URL}/api/chat/upload-image`,
      filePath,
      name: 'file',
      formData: { session_id: sessionId },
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

export function sendReportAnalysis(
  sessionId: string,
  onChunk: (text: string, done: boolean) => void,
  onError?: (err: any) => void,
) {
  const token = getToken()
  const header: Record<string, string> = {
    'Content-Type': 'application/json',
  }
  if (token) {
    header['Authorization'] = `Bearer ${token}`
  }

  let buffer = ''
  let chunkedWorking = false
  let alreadyDone = false

  function safeDone() {
    if (alreadyDone) return
    alreadyDone = true
    onChunk('', true)
  }

  // @ts-ignore
  const requestFn = typeof wx !== 'undefined' ? wx.request : uni.request

  const task = requestFn({
    url: `${API_BASE_URL}/api/chat/report-completions`,
    method: 'POST',
    header,
    data: JSON.stringify({ session_id: sessionId }),
    enableChunked: true,
    success: (res: any) => {
      if (!chunkedWorking) {
        const responseText = typeof res.data === 'string' ? res.data : JSON.stringify(res.data)
        if (responseText) {
          parseSSELines(responseText, onChunk)
        }
      } else {
        if (buffer.trim()) {
          parseSSELines(buffer, onChunk)
          buffer = ''
        }
      }
      safeDone()
    },
    fail: (err: any) => {
      onError?.(err)
    },
  })

  if (task && typeof task.onChunkReceived === 'function') {
    task.onChunkReceived((res: { data: ArrayBuffer }) => {
      chunkedWorking = true
      const text = arrayBufferToString(res.data)
      buffer += text

      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      for (const line of lines) {
        const trimmed = line.trim()
        if (!trimmed.startsWith('data: ')) continue
        const jsonStr = trimmed.slice(6)
        if (jsonStr === '[DONE]') {
          safeDone()
          continue
        }
        try {
          const data = JSON.parse(jsonStr)
          const chunkContent = data.content ?? ''
          const isDone = data.done ?? false
          if (isDone) {
            safeDone()
          } else if (chunkContent) {
            onChunk(chunkContent, false)
          }
        } catch {
          // skip
        }
      }
    })
  }

  return task
}
