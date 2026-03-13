<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { useUserStore } from '../../../stores/user'
import { getPatientMessages } from '../../../api/doctor'
import { formatMessageTime } from '../../../utils/format'
import MessageBubble from '../../../components/MessageBubble.vue'

const userStore = useUserStore()

interface MessageItem {
  id: number
  message_uid: string
  role: 'user' | 'assistant'
  content: string
  created_at: string
}

const userId = ref(0)
const sessionUid = ref('')
const title = ref('对话详情')
const nickname = ref('')
const messages = ref<MessageItem[]>([])
const loading = ref(false)
const page = ref(1)
const hasMore = ref(true)
const PAGE_SIZE = 50

onMounted(async () => {
  if (!userStore.isLoggedIn || !userStore.isDoctor) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }

  const pages = getCurrentPages()
  const currentPage = pages[pages.length - 1] as any
  const options = currentPage?.options || {}
  userId.value = parseInt(options.userId || '0')
  sessionUid.value = options.sessionUid || ''
  title.value = decodeURIComponent(options.title || '对话详情')
  nickname.value = decodeURIComponent(options.nickname || '患者')

  uni.setNavigationBarTitle({ title: title.value })

  if (!userId.value || !sessionUid.value) {
    uni.navigateBack()
    return
  }

  await loadMessages()
})

/**
 * Merge image + text messages for display (same logic as chat store).
 */
function mergeImageTextMessages(msgs: MessageItem[]): MessageItem[] {
  const result: MessageItem[] = []
  let i = 0
  while (i < msgs.length) {
    const msg = msgs[i]
    if (msg.role === 'user') {
      try {
        const parsed = JSON.parse(msg.content)
        if (parsed && (parsed.type === 'chat_image' || parsed.type === 'report_image') && !parsed.text) {
          if (i + 1 < msgs.length && msgs[i + 1].role === 'user') {
            let isNextJson = false
            try { JSON.parse(msgs[i + 1].content); isNextJson = true } catch {}
            if (!isNextJson) {
              parsed.text = msgs[i + 1].content
              result.push({ ...msg, content: JSON.stringify(parsed) })
              i += 2
              continue
            }
          }
          if (parsed.type === 'report_image') {
            parsed.text = '请帮我分析这份报告'
            result.push({ ...msg, content: JSON.stringify(parsed) })
            i++
            continue
          }
        }
      } catch {
        // Not JSON
      }
    }
    result.push(msg)
    i++
  }
  return result
}

async function loadMessages() {
  loading.value = true
  try {
    const res = await getPatientMessages(userId.value, sessionUid.value, page.value)
    const newMessages = [...messages.value, ...res.items]
    messages.value = mergeImageTextMessages(newMessages)
    hasMore.value = messages.value.length < res.total
    page.value++
    await nextTick()
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

async function loadMore() {
  if (!hasMore.value || loading.value) return
  await loadMessages()
}

function getPatientInitial() {
  return nickname.value ? nickname.value.slice(0, 1) : '患'
}
</script>

<template>
  <view class="page">
    <!-- Loading -->
    <view v-if="loading && messages.length === 0" class="loading-state">
      <view class="loading-spinner" />
    </view>

    <!-- Empty -->
    <view v-else-if="!loading && messages.length === 0" class="empty-state">
      <text class="empty-text">暂无消息记录</text>
    </view>

    <!-- Messages -->
    <scroll-view
      v-else
      class="messages-scroll"
      scroll-y
      @scrolltolower="loadMore"
    >
      <view class="messages-list">
        <MessageBubble
          v-for="msg in messages"
          :key="msg.message_uid || msg.id"
          :role="msg.role"
          :content="msg.content"
          :time="formatMessageTime(msg.created_at)"
          :userLabel="getPatientInitial()"
        />
      </view>

      <view v-if="loading && messages.length > 0" class="loading-more">
        <view class="loading-spinner-sm" />
        <text class="loading-more-text">加载中...</text>
      </view>

      <view v-if="!hasMore && messages.length > 0" class="no-more">
        <text class="no-more-text">-- 全部消息 --</text>
      </view>

      <view class="bottom-space" />
    </scroll-view>
  </view>
</template>

<style scoped lang="scss">
@import '../../../uni.scss';

.page {
  height: 100vh;
  background: $bg-color;
  display: flex;
  flex-direction: column;
}

.loading-state {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

.loading-spinner {
  width: 60rpx;
  height: 60rpx;
  border: 6rpx solid $border-color;
  border-top-color: $primary-color;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.empty-state {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

.empty-text {
  font-size: $font-size-base;
  color: $text-placeholder;
}

.messages-scroll {
  flex: 1;
}

.messages-list {
  padding: 16rpx 0;
}

.loading-more {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12rpx;
  padding: 24rpx;
}

.loading-spinner-sm {
  width: 36rpx;
  height: 36rpx;
  border: 4rpx solid $border-color;
  border-top-color: $primary-color;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.loading-more-text {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.no-more {
  padding: 32rpx;
  text-align: center;
}

.no-more-text {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.bottom-space {
  height: env(safe-area-inset-bottom);
}
</style>
