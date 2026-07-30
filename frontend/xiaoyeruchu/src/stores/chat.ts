import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getMessages } from '../api/session'
import { sendMessage as apiSendMessage, sendReportAnalysis as apiSendReportAnalysis, uploadChatImage } from '../api/chat'
import { generateId, nowISO } from '../utils/format'
import type { Message } from '../types/message'

export const useChatStore = defineStore('chat', () => {
  const messages = ref<Message[]>([])
  const currentSessionId = ref<string>('')
  const isStreaming = ref(false)
  const streamingContent = ref('')
  const loading = ref(false)
  const currentTask = ref<any>(null)
  const onStreamChunk = ref<((chunk: string) => void) | null>(null)

  function setSession(sessionId: string) {
    currentSessionId.value = sessionId
    messages.value = []
    streamingContent.value = ''
    isStreaming.value = false
  }

  /**
   * Merge image + text messages for display.
   * Backend stores them separately, but UI should show them together.
   */
  function mergeImageTextMessages(msgs: Message[]): Message[] {
    const result: Message[] = []
    let i = 0
    while (i < msgs.length) {
      const msg = msgs[i]
      if (msg.role === 'user') {
        try {
          const parsed = JSON.parse(msg.content)
          if (parsed && (parsed.type === 'chat_image' || parsed.type === 'report_image') && !parsed.text) {
            // Check if next message is a user plain-text message
            if (i + 1 < msgs.length && msgs[i + 1].role === 'user') {
              let isNextJson = false
              try { JSON.parse(msgs[i + 1].content); isNextJson = true } catch {}
              if (!isNextJson) {
                // Merge text into image JSON, skip the text message
                parsed.text = msgs[i + 1].content
                result.push({ ...msg, content: JSON.stringify(parsed) })
                i += 2
                continue
              }
            }
            // Report image with no following user text: add default prompt
            if (parsed.type === 'report_image') {
              parsed.text = '请帮我分析这份报告'
              result.push({ ...msg, content: JSON.stringify(parsed) })
              i++
              continue
            }
          }
        } catch {
          // Not JSON, keep as is
        }
      }
      result.push(msg)
      i++
    }
    return result
  }

  async function fetchMessages(sessionUid: string) {
    loading.value = true
    try {
      const res = await getMessages(sessionUid)
      const rawMessages = res.items.map(m => ({
        ...m,
        isStreaming: false,
        isLoading: false,
      }))
      messages.value = mergeImageTextMessages(rawMessages)
    } catch (err) {
      console.error('获取消息失败', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  async function sendMessage(content: string, skipUserMsg = false): Promise<void> {
    if (!currentSessionId.value || isStreaming.value) return

    if (!skipUserMsg) {
      // Add user message immediately
      const userMsg: Message = {
        id: generateId(),
        session_uid: currentSessionId.value,
        role: 'user',
        content,
        created_at: nowISO(),
      }
      messages.value.push(userMsg)
    }

    // Add loading placeholder for assistant
    const assistantMsgId = generateId()
    const assistantMsg: Message = {
      id: assistantMsgId,
      session_uid: currentSessionId.value,
      role: 'assistant',
      content: '',
      created_at: nowISO(),
      isLoading: true,
      isStreaming: false,
    }
    messages.value.push(assistantMsg)

    isStreaming.value = true
    streamingContent.value = ''

    return new Promise((resolve, reject) => {
      const task = apiSendMessage(
        currentSessionId.value,
        content,
        (text, done) => {
          const msgIndex = messages.value.findIndex(m => m.id === assistantMsgId)
          if (msgIndex === -1) return

          if (done) {
            const finalContent = streamingContent.value
            messages.value[msgIndex] = {
              ...messages.value[msgIndex],
              content: finalContent,
              isLoading: false,
              isStreaming: false,
            }
            isStreaming.value = false
            streamingContent.value = ''
            currentTask.value = null
            onStreamChunk.value?.('')  // signal done with empty string after final
            resolve()
          } else if (text) {
            streamingContent.value += text
            messages.value[msgIndex] = {
              ...messages.value[msgIndex],
              content: streamingContent.value,
              isLoading: false,
              isStreaming: true,
            }
            onStreamChunk.value?.(text)
          }
        },
        (err) => {
          const msgIndex = messages.value.findIndex(m => m.id === assistantMsgId)
          if (msgIndex !== -1) {
            messages.value[msgIndex] = {
              ...messages.value[msgIndex],
              content: '消息发送失败，请重试',
              isLoading: false,
              isStreaming: false,
            }
          }
          isStreaming.value = false
          streamingContent.value = ''
          currentTask.value = null
          reject(err)
        },
      )
      currentTask.value = task
    })
  }

  async function startReportAnalysis(sessionId: string): Promise<void> {
    if (isStreaming.value) return

    const assistantMsgId = generateId()
    const assistantMsg: Message = {
      id: assistantMsgId,
      session_uid: sessionId,
      role: 'assistant',
      content: '',
      created_at: nowISO(),
      isLoading: true,
      isStreaming: false,
    }
    messages.value.push(assistantMsg)

    isStreaming.value = true
    streamingContent.value = ''

    return new Promise((resolve, reject) => {
      apiSendReportAnalysis(
        sessionId,
        (text, done) => {
          const msgIndex = messages.value.findIndex(m => m.id === assistantMsgId)
          if (msgIndex === -1) return

          if (done) {
            const finalContent = streamingContent.value
            messages.value[msgIndex] = {
              ...messages.value[msgIndex],
              content: finalContent,
              isLoading: false,
              isStreaming: false,
            }
            isStreaming.value = false
            streamingContent.value = ''
            resolve()
          } else if (text) {
            streamingContent.value += text
            messages.value[msgIndex] = {
              ...messages.value[msgIndex],
              content: streamingContent.value,
              isLoading: false,
              isStreaming: true,
            }
          }
        },
        (err) => {
          const msgIndex = messages.value.findIndex(m => m.id === assistantMsgId)
          if (msgIndex !== -1) {
            messages.value[msgIndex] = {
              ...messages.value[msgIndex],
              content: '报告分析失败，请重试',
              isLoading: false,
              isStreaming: false,
            }
          }
          isStreaming.value = false
          streamingContent.value = ''
          reject(err)
        },
      )
    })
  }

  async function sendImageMessage(imagePath: string): Promise<void> {
    const sid = currentSessionId.value
    if (!sid || isStreaming.value) return

    // Add image message to UI immediately (using local temp path)
    const userMsg: Message = {
      id: generateId(),
      session_uid: sid,
      role: 'user',
      content: JSON.stringify({ type: 'chat_image', localPath: imagePath }),
      created_at: nowISO(),
    }
    messages.value.push(userMsg)

    // Upload image to server
    const result = await uploadChatImage(sid, imagePath)

    // Update message with server filename
    const msgIndex = messages.value.findIndex(m => m.id === userMsg.id)
    if (msgIndex !== -1) {
      messages.value[msgIndex] = {
        ...messages.value[msgIndex],
        content: JSON.stringify({ type: 'chat_image', filename: result.filename }),
      }
    }

    // Auto-send text to trigger AI vision analysis
    await sendMessage('请帮我看看这张图片')
  }

  function abortStreaming() {
    if (currentTask.value && typeof currentTask.value.abort === 'function') {
      currentTask.value.abort()
    }
    currentTask.value = null
    isStreaming.value = false
    streamingContent.value = ''
    // 移除最后的 loading/streaming 消息
    const lastMsg = messages.value[messages.value.length - 1]
    if (lastMsg && lastMsg.role === 'assistant' && (lastMsg.isLoading || lastMsg.isStreaming)) {
      if (!lastMsg.content?.trim()) {
        messages.value.pop()
      } else {
        messages.value[messages.value.length - 1] = {
          ...lastMsg,
          isLoading: false,
          isStreaming: false,
        }
      }
    }
  }

  function clearMessages() {
    messages.value = []
    streamingContent.value = ''
    isStreaming.value = false
  }

  return {
    messages,
    currentSessionId,
    isStreaming,
    streamingContent,
    loading,
    currentTask,
    onStreamChunk,
    setSession,
    fetchMessages,
    sendMessage,
    sendImageMessage,
    startReportAnalysis,
    abortStreaming,
    clearMessages,
  }
})
