import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getSessions, createSession as apiCreateSession, deleteSession as apiDeleteSession } from '../api/session'
import type { Session } from '../types/session'

export const useSessionStore = defineStore('session', () => {
  const sessions = ref<Session[]>([])
  const loading = ref(false)
  const total = ref(0)
  const currentPage = ref(1)
  const hasMore = ref(true)

  async function fetchSessions(reset = true) {
    if (reset) {
      currentPage.value = 1
      hasMore.value = true
    }
    if (!hasMore.value) return

    loading.value = true
    try {
      const res = await getSessions(currentPage.value)
      if (reset) {
        sessions.value = res.items
      } else {
        sessions.value = [...sessions.value, ...res.items]
      }
      total.value = res.total
      hasMore.value = sessions.value.length < res.total
      currentPage.value++
    } catch (err) {
      console.error('获取会话列表失败', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  async function createSession(title?: string): Promise<Session> {
    const session = await apiCreateSession(title)
    // 不立即 unshift 到列表，避免跳转前首页闪现新卡片
    // 返回后 onShow 会自动刷新列表
    return session
  }

  async function deleteSession(sessionUid: string) {
    await apiDeleteSession(sessionUid)
    sessions.value = sessions.value.filter(s => s.session_uid !== sessionUid)
    total.value = Math.max(0, total.value - 1)
  }

  function updateSessionPreview(sessionUid: string, lastMessage: string) {
    const session = sessions.value.find(s => s.session_uid === sessionUid)
    if (session) {
      session.last_message = lastMessage
      session.last_message_at = new Date().toISOString()
      // Move to top
      const index = sessions.value.indexOf(session)
      if (index > 0) {
        sessions.value.splice(index, 1)
        sessions.value.unshift(session)
      }
    }
  }

  return {
    sessions,
    loading,
    total,
    hasMore,
    fetchSessions,
    createSession,
    deleteSession,
    updateSessionPreview,
  }
})
