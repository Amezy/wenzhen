<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { useUserStore } from '../../../stores/user'
import { getConsultationMessages, sendMessage } from '../../../api/consultation'
import { formatMessageTime } from '../../../utils/format'
import MessageBubble from '../../../components/MessageBubble.vue'

const userStore = useUserStore()

interface MessageItem {
  id: number
  message_uid: string
  role: 'user' | 'assistant' | 'doctor'
  content: string
  created_at: string
}

const sessionUid = ref('')
const doctorName = ref('')
const messages = ref<MessageItem[]>([])
const loading = ref(false)
const sending = ref(false)
const page = ref(1)
const hasMore = ref(true)
const PAGE_SIZE = 50
const inputContent = ref('')
const scrollToMessage = ref('')

onMounted(async () => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }

  const pages = getCurrentPages()
  const currentPage = pages[pages.length - 1] as any
  const options = currentPage?.options || {}
  sessionUid.value = options.sessionUid || ''
  doctorName.value = decodeURIComponent(options.doctorName || '医生')

  uni.setNavigationBarTitle({ title: doctorName.value })

  if (!sessionUid.value) {
    uni.navigateBack()
    return
  }

  await loadMessages(true)
})

async function loadMessages(reset = true) {
  if (reset) {
    page.value = 1
    hasMore.value = true
  }
  loading.value = true
  try {
    const res = await getConsultationMessages(sessionUid.value, page.value, PAGE_SIZE)
    if (reset) {
      messages.value = res.items
    } else {
      messages.value = [...res.items, ...messages.value]
    }
    hasMore.value = messages.value.length < res.total
    page.value++
    await nextTick()
    if (reset && messages.value.length > 0) {
      scrollToMessage.value = String(messages.value[messages.value.length - 1].id)
    }
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

async function loadMore() {
  if (!hasMore.value || loading.value) return
  await loadMessages(false)
}

async function handleSend() {
  const content = inputContent.value.trim()
  if (!content) return
  if (sending.value) return
  sending.value = true
  try {
    await sendMessage(sessionUid.value, content)
    inputContent.value = ''
    await loadMessages(true)
  } catch (err: any) {
    uni.showToast({ title: err.message || '发送失败', icon: 'none' })
  } finally {
    sending.value = false
  }
}

function getDoctorInitial() {
  return doctorName.value ? doctorName.value.slice(0, 1) : '医'
}
</script>

<template>
  <view class="page">
    <!-- Load more at top -->
    <view v-if="hasMore" class="load-more-top" @tap="loadMore">
      <text class="load-more-text">{{ loading ? '加载中...' : '查看更多消息' }}</text>
    </view>

    <!-- Empty hint when no messages -->
    <view v-if="!loading && messages.length === 0" class="empty-hint">
      <text class="empty-hint-text">向 {{ doctorName }} 医生发送您的第一条消息吧</text>
    </view>

    <!-- Messages -->
    <scroll-view
      class="messages-scroll"
      scroll-y
      :scroll-into-view="scrollToMessage ? `msg-${scrollToMessage}` : ''"
    >
      <view class="messages-list">
        <view
          v-for="msg in messages"
          :key="msg.message_uid || msg.id"
          :id="`msg-${msg.id}`"
        >
          <MessageBubble
            :role="msg.role === 'doctor' ? 'assistant' : msg.role"
            :content="msg.content"
            :time="formatMessageTime(msg.created_at)"
            :userLabel="userStore.userInfo?.nickname?.slice(0, 1) || '我'"
            :assistantLabel="getDoctorInitial()"
          />
        </view>
      </view>

      <view class="bottom-space" />
    </scroll-view>

    <!-- Input bar -->
    <view class="input-bar">
      <input
        class="msg-input"
        v-model="inputContent"
        placeholder="发送消息给医生..."
        placeholder-class="input-placeholder"
        confirm-type="send"
        @confirm="handleSend"
      />
      <view
        :class="['send-btn', (inputContent.trim() && !sending) ? 'send-btn-active' : 'send-btn-disabled']"
        @tap="handleSend"
      >
        <text class="send-text">{{ sending ? '...' : '发送' }}</text>
      </view>
    </view>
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

.load-more-top {
  text-align: center;
  padding: 16rpx;
  background: $bg-color;
}

.load-more-text {
  font-size: $font-size-xs;
  color: $primary-color;
}

.empty-hint {
  padding: 40rpx 48rpx;
  text-align: center;
}

.empty-hint-text {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

.messages-scroll {
  flex: 1;
}

.messages-list {
  padding: 16rpx 0;
}

.bottom-space {
  height: 16rpx;
}

.input-bar {
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 16rpx 24rpx;
  padding-bottom: calc(16rpx + env(safe-area-inset-bottom));
  background: $white;
  border-top: 2rpx solid $border-color;
}

.msg-input {
  flex: 1;
  height: 72rpx;
  background: $bg-color;
  border-radius: 36rpx;
  padding: 0 24rpx;
  font-size: $font-size-base;
  color: $text-primary;
}

.input-placeholder {
  color: $text-placeholder;
}

.send-btn {
  height: 72rpx;
  padding: 0 32rpx;
  border-radius: 36rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.send-btn-active {
  background: $primary-color;

  &:active {
    opacity: 0.85;
  }
}

.send-btn-disabled {
  background: #b0cff7;
}

.send-text {
  font-size: $font-size-base;
  font-weight: bold;
  color: $white;
}
</style>
