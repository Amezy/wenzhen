<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { useUserStore } from '@shared/stores/user'
import { getConsultationMessages, replyToConsultation, uploadConsultationImage } from '@shared/api/doctor-portal'
import { formatMessageTime } from '@shared/utils/format'
import { API_BASE_URL } from '@shared/utils/constants'
import MessageBubble from '@shared/components/MessageBubble.vue'
import InputBar from '@shared/components/InputBar.vue'
import SvgIcon from '@shared/components/SvgIcon.vue'

const userStore = useUserStore()

interface MessageItem {
  id: number
  message_uid: string
  role: 'user' | 'assistant' | 'doctor'
  content: string
  created_at: string
}

const sessionUid = ref('')
const nickname = ref('')
const patientAvatar = ref('')
const patientId = ref(0)

// 跳到检查提醒录入（带患者信息，医生看诊时当场录入）
function goExamEntry() {
  if (!patientId.value) {
    uni.showToast({ title: '缺少患者信息', icon: 'none' })
    return
  }
  uni.navigateTo({
    url: `/pages/doctor-portal/exam-reminders/exam-reminders?patientId=${patientId.value}&patientName=${encodeURIComponent(nickname.value)}`,
  })
}
const messages = ref<MessageItem[]>([])
const loading = ref(false)
const sending = ref(false)
const page = ref(1)
const hasMore = ref(true)
const PAGE_SIZE = 50
const scrollToMessage = ref('')

onMounted(async () => {
  if (!userStore.isLoggedIn || !userStore.isDoctor) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }

  const pages = getCurrentPages()
  const currentPage = pages[pages.length - 1] as any
  const options = currentPage?.options || {}
  sessionUid.value = options.sessionUid || ''
  patientId.value = options.patientId ? Number(options.patientId) : 0
  nickname.value = decodeURIComponent(options.nickname || '患者')
  const rawAvatar = decodeURIComponent(options.patientAvatar || '')
  patientAvatar.value = rawAvatar ? (rawAvatar.startsWith('http') ? rawAvatar : `${API_BASE_URL}${rawAvatar}`) : ''

  uni.setNavigationBarTitle({ title: nickname.value })

  if (!sessionUid.value) {
    uni.navigateBack()
    return
  }

  await loadMessages()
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

async function handleSend(content: string) {
  if (!content) return
  if (sending.value) return
  sending.value = true
  try {
    await replyToConsultation(sessionUid.value, content)
    await loadMessages(true)
  } catch (err: any) {
    uni.showToast({ title: err.message || '发送失败', icon: 'none' })
  } finally {
    sending.value = false
  }
}

async function handleSendImage(filePath: string) {
  if (sending.value) return
  sending.value = true
  try {
    await uploadConsultationImage(sessionUid.value, filePath)
    await loadMessages(true)
  } catch (err: any) {
    uni.showToast({ title: err.message || '发送失败', icon: 'none' })
  } finally {
    sending.value = false
  }
}

function getPatientInitial() {
  return nickname.value ? nickname.value.slice(0, 1) : '患'
}

function getDoctorAvatar() {
  const url = userStore.userInfo?.doctor_avatar_url || userStore.userInfo?.avatar_url
  if (!url) return ''
  return url.startsWith('http') ? url : `${API_BASE_URL}${url}`
}

function getDoctorName() {
  return userStore.userInfo?.doctor_nickname || userStore.userInfo?.nickname || '医生'
}
</script>

<template>
  <view class="page">
    <!-- 医生工具条：看诊时当场录入检查情况 -->
    <view class="doctor-toolbar">
      <view class="tool-btn" @tap="goExamEntry">
        <SvgIcon name="clipboard-list" :size="16" color="#21a675" />
        <text class="tool-btn-text">录入检查 / 设提醒</text>
      </view>
    </view>

    <!-- Load more at top -->
    <view v-if="hasMore" class="load-more-top" @tap="loadMore">
      <text class="load-more-text">{{ loading ? '加载中...' : '加载更多' }}</text>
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
            :role="msg.role === 'user' ? 'assistant' : 'user'"
            :content="msg.content"
            :time="formatMessageTime(msg.created_at)"
            :userLabel="getDoctorName().slice(0, 1)"
            :userAvatar="getDoctorAvatar()"
            :assistantLabel="getPatientInitial()"
            :assistantAvatar="patientAvatar"
          />
        </view>
      </view>

      <view class="bottom-space" />
    </scroll-view>

    <!-- Reply input -->
    <InputBar
      :disabled="sending"
      placeholder="输入回复内容..."
      :showImage="true"
      @send="handleSend"
      @send-image="handleSendImage"
    />
  </view>
</template>

<style scoped lang="scss">

.page {
  height: 100vh;
  background: $bg-color;
  display: flex;
  flex-direction: column;
}

.doctor-toolbar {
  display: flex;
  gap: 16rpx;
  padding: 16rpx 24rpx;
  background: $white;
  border-bottom: 2rpx solid #f0f0f0;
}
.tool-btn {
  display: flex;
  align-items: center;
  gap: 8rpx;
  padding: 12rpx 24rpx;
  background: #e7f6ef;
  border-radius: 28rpx;
}
.tool-btn-text {
  font-size: 24rpx;
  color: #21a675;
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

.messages-scroll {
  flex: 1;
}

.messages-list {
  padding: 16rpx 0;
}

.bottom-space {
  height: 16rpx;
}

</style>
