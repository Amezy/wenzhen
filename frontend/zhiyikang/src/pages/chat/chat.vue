<script setup lang="ts">
import { ref, nextTick, onMounted } from 'vue'
import { onLoad, onUnload } from '@dcloudio/uni-app'
import MessageBubble from '@shared/components/MessageBubble.vue'
import StreamingText from '@shared/components/StreamingText.vue'
import LoadingDots from '@shared/components/LoadingDots.vue'
import InputBar from '@shared/components/InputBar.vue'
import { useChatStore } from '@shared/stores/chat'
import { useSessionStore } from '@shared/stores/session'
import { useUserStore } from '@shared/stores/user'
import { formatMessageTime, generateId, nowISO } from '@shared/utils/format'
import { API_BASE_URL } from '@shared/utils/constants'

const chatStore = useChatStore()
const sessionStore = useSessionStore()
const userStore = useUserStore()

const sessionId = ref('')
const pageTitle = ref('对话')
const scrollToId = ref('msg-bottom-a')
const scrollWithAnimation = ref(false)

const autoAnalyze = ref(false)

function getUserAvatarUrl() {
  const url = userStore.userInfo?.avatar_url
  if (!url) return ''
  return url.startsWith('http') ? url : `${API_BASE_URL}${url}`
}

onLoad((options: any) => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }

  const id = options?.sessionId || ''
  const title = options?.title ? decodeURIComponent(options.title) : '对话'
  pageTitle.value = title
  autoAnalyze.value = options?.autoAnalyze === 'true'
  const autoMsg = options?.autoMsg ? decodeURIComponent(options.autoMsg) : ''

  uni.setNavigationBarTitle({ title })

  if (id) {
    sessionId.value = id
    chatStore.setSession(id)
    loadMessages(id, autoMsg)
  }
})

onUnload(() => {
  // Clean up streaming if navigating away
  chatStore.clearMessages()
})

async function loadMessages(sid: string, autoMsg = '') {
  try {
    await chatStore.fetchMessages(sid)
    scrollToBottom(false)

    // Auto-trigger report analysis if navigated from report upload
    if (autoAnalyze.value) {
      autoAnalyze.value = false
      const hasAssistantMsg = chatStore.messages.some(m => m.role === 'assistant')
      if (!hasAssistantMsg) {
        const promptText = '请帮我分析这份报告'
        // Merge text into the last image message so they display together
        const lastImgIdx = [...chatStore.messages].reverse().findIndex(
          m => m.role === 'user' && (m.content.includes('"report_image"') || m.content.includes('"chat_image"'))
        )
        if (lastImgIdx !== -1) {
          const idx = chatStore.messages.length - 1 - lastImgIdx
          try {
            const parsed = JSON.parse(chatStore.messages[idx].content)
            parsed.text = promptText
            chatStore.messages[idx] = {
              ...chatStore.messages[idx],
              content: JSON.stringify(parsed),
            }
          } catch { /* not JSON, skip merge */ }
        } else {
          chatStore.messages.push({
            id: generateId(),
            session_uid: sid,
            role: 'user',
            content: promptText,
            created_at: nowISO(),
          })
        }
        scrollToBottom(true)
        try {
          await chatStore.startReportAnalysis(sid)
          scrollToBottom(true)
        } catch {
          uni.showToast({ title: '报告分析失败', icon: 'none' })
        }
      }
    }

    // Auto-send message if navigated with autoMsg (e.g. drug query)
    if (autoMsg) {
      // Merge text into the last image message so they display together
      const lastImageIdx = [...chatStore.messages].reverse().findIndex(
        m => m.role === 'user' && m.content.includes('"chat_image"')
      )
      if (lastImageIdx !== -1) {
        const idx = chatStore.messages.length - 1 - lastImageIdx
        try {
          const parsed = JSON.parse(chatStore.messages[idx].content)
          parsed.text = autoMsg
          chatStore.messages[idx] = {
            ...chatStore.messages[idx],
            content: JSON.stringify(parsed),
          }
        } catch { /* not JSON, skip merge */ }
        // Send to API without adding another user bubble
        await chatStore.sendMessage(autoMsg, true)
        scrollToBottom(true)
      } else {
        await handleSend(autoMsg)
      }
    }
  } catch {
    uni.showToast({ title: '加载消息失败', icon: 'none' })
  }
}

function scrollToBottom(animate = true) {
  scrollWithAnimation.value = animate
  nextTick(() => {
    // Toggle between two IDs to force Vue reactivity
    scrollToId.value = scrollToId.value === 'msg-bottom-a' ? 'msg-bottom-b' : 'msg-bottom-a'
  })
}

async function handleSend(content: string) {
  if (!sessionId.value || chatStore.isStreaming) return

  scrollToBottom(true)

  try {
    // Trigger send and scroll to bottom as content grows
    const sendPromise = chatStore.sendMessage(content)

    // Update session preview in the list
    sessionStore.updateSessionPreview(sessionId.value, content)

    await sendPromise
    scrollToBottom(true)
  } catch {
    uni.showToast({ title: '发送失败，请重试', icon: 'none' })
  }
}

function getMessageTime(msg: any) {
  return formatMessageTime(msg.created_at)
}
</script>

<template>
  <view class="page" :class="{ 'care-mode': userStore.careMode }">
    <!-- Message list -->
    <scroll-view
      class="message-list"
      scroll-y
      :scroll-into-view="scrollToId"
      :scroll-with-animation="scrollWithAnimation"
    >
      <!-- Loading state -->
      <view v-if="chatStore.loading" class="list-loading">
        <text class="list-loading-text">加载中...</text>
      </view>

      <!-- Empty state - no messages -->
      <view v-if="!chatStore.loading && chatStore.messages.length === 0" class="chat-empty">
        <image class="empty-logo" src="/static/logo.png" mode="aspectFit" />
        <text class="empty-title">您好，我是智益康问诊助手</text>
        <text class="empty-subtitle">有什么健康问题可以帮您？</text>
      </view>

      <!-- Messages -->
      <view class="messages-container">
        <template v-for="msg in chatStore.messages" :key="msg.id">
          <!-- Loading placeholder -->
          <LoadingDots v-if="msg.isLoading" />

          <!-- Streaming text -->
          <StreamingText
            v-else-if="msg.isStreaming && msg.role === 'assistant'"
            :content="msg.content"
          />

          <!-- Normal message bubble -->
          <MessageBubble
            v-else
            :role="msg.role as 'user' | 'assistant'"
            :content="msg.content"
            :time="getMessageTime(msg)"
            :userLabel="userStore.userInfo?.nickname?.slice(0, 1) || '我'"
            :userAvatar="getUserAvatarUrl()"
          />
        </template>
      </view>

      <!-- Scroll anchors -->
      <view id="msg-bottom-a" class="scroll-anchor" />
      <view id="msg-bottom-b" class="scroll-anchor" />
    </scroll-view>

    <!-- Input bar -->
    <InputBar :disabled="chatStore.isStreaming" @send="handleSend" />
  </view>
</template>

<style scoped lang="scss">
@use '../../styles/care-mode' as care;

.page {
  @include care.mode;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: $bg-color;
}

.message-list {
  flex: 1;
  overflow: hidden;
}

.list-loading {
  padding: 40rpx;
  text-align: center;
}

.list-loading-text {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

.chat-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 100rpx 48rpx 40rpx;
  gap: 16rpx;
  background: linear-gradient(180deg, rgba(232, 243, 255, 0.5) 0%, transparent 100%);
}

.empty-logo {
  width: 120rpx;
  height: 120rpx;
  border-radius: 60rpx;
  margin-bottom: 16rpx;
  box-shadow: 0 4rpx 16rpx rgba(25, 137, 250, 0.12);
}

.empty-title {
  font-size: $font-size-lg;
  font-weight: bold;
  color: $text-primary;
}

.empty-subtitle {
  font-size: $font-size-base;
  color: $text-secondary;
}

.messages-container {
  padding: 16rpx 0;
}

.scroll-anchor {
  height: 24rpx;
}
</style>
