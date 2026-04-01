<script setup lang="ts">
import { ref } from 'vue'
import { onShow, onPullDownRefresh } from '@dcloudio/uni-app'
import { useUserStore } from '../../../stores/user'
import { getConsultationSessions } from '../../../api/consultation'
import { API_BASE_URL } from '../../../utils/constants'
import SvgIcon from '../../../components/SvgIcon.vue'

const userStore = useUserStore()

interface SessionItem {
  id: number
  session_uid: string
  doctor_nickname: string
  doctor_avatar?: string
  doctor_specialty?: string
  last_message?: string
  last_message_at?: string
  created_at: string
}

const sessions = ref<SessionItem[]>([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const hasMore = ref(true)
const PAGE_SIZE = 20

onShow(async () => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  await loadSessions(true)
})

onPullDownRefresh(async () => {
  await loadSessions(true)
  uni.stopPullDownRefresh()
})

async function loadSessions(reset = true) {
  if (reset) {
    page.value = 1
    hasMore.value = true
  }
  if (!hasMore.value) return

  loading.value = true
  try {
    const res = await getConsultationSessions(page.value, PAGE_SIZE)
    if (reset) {
      sessions.value = res.items
    } else {
      sessions.value = [...sessions.value, ...res.items]
    }
    total.value = res.total
    hasMore.value = sessions.value.length < res.total
    page.value++
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

async function loadMore() {
  await loadSessions(false)
}

function navigateToChat(session: SessionItem) {
  uni.navigateTo({
    url: `/pages/consultation/chat/chat?sessionUid=${session.session_uid}&doctorName=${encodeURIComponent(session.doctor_nickname)}&doctorAvatar=${encodeURIComponent(session.doctor_avatar || '')}`,
  })
}

function navigateToDoctors() {
  uni.navigateTo({ url: '/pages/consultation/doctors/doctors' })
}

function formatTime(timeStr?: string) {
  if (!timeStr) return '--'
  const normalized = /[Zz]$/.test(timeStr) || /[+-]\d{2}:\d{2}$/.test(timeStr) ? timeStr : timeStr + 'Z'
  const d = new Date(normalized)
  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  const msgDate = new Date(d.getFullYear(), d.getMonth(), d.getDate())
  if (msgDate.getTime() === today.getTime()) {
    return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
  }
  return `${d.getMonth() + 1}-${String(d.getDate()).padStart(2, '0')}`
}

function getPhotoUrl(url?: string) {
  if (!url) return ''
  if (url.startsWith('http')) return url
  return API_BASE_URL + url
}

function getInitial(name: string) {
  return name ? name.slice(0, 1) : '医'
}
</script>

<template>
  <view class="page" :class="{ 'care-mode': userStore.careMode }">
    <!-- Header with new consultation button -->
    <view class="page-header">
      <text class="page-title">我的问诊</text>
      <view class="new-btn" @tap="navigateToDoctors">
        <text class="new-btn-text">+ 新问诊</text>
      </view>
    </view>

    <!-- Loading -->
    <view v-if="loading && sessions.length === 0" class="loading-state">
      <view class="loading-wrap">
        <view class="loading-spinner" />
        <text class="loading-text">加载中...</text>
      </view>
    </view>

    <!-- Empty state -->
    <view v-else-if="!loading && sessions.length === 0" class="empty-state">
      <SvgIcon name="message-circle" :size="48" color="#999"  />
      <text class="empty-title">还没有问诊记录</text>
      <view class="start-btn" @tap="navigateToDoctors">
        <text class="start-btn-text">立即咨询医生</text>
      </view>
    </view>

    <!-- Sessions list -->
    <scroll-view
      v-else
      class="sessions-list"
      scroll-y
      @scrolltolower="loadMore"
    >
      <view
        v-for="session in sessions"
        :key="session.session_uid"
        class="session-card"
        @tap="navigateToChat(session)"
      >
        <!-- Doctor avatar -->
        <view class="avatar-wrap">
          <image
            v-if="session.doctor_avatar"
            class="avatar-img"
            :src="getPhotoUrl(session.doctor_avatar)"
            mode="aspectFill"
          />
          <view v-else class="avatar-placeholder">
            <text class="avatar-text">{{ getInitial(session.doctor_nickname) }}</text>
          </view>
        </view>

        <!-- Info -->
        <view class="session-info">
          <view class="info-top">
            <text class="doctor-name">{{ session.doctor_nickname }}</text>
            <text class="msg-time">{{ formatTime(session.last_message_at || session.created_at) }}</text>
          </view>
          <text v-if="session.doctor_specialty" class="doctor-specialty">{{ session.doctor_specialty }}</text>
          <text class="msg-preview">{{ session.last_message || '点击进入问诊' }}</text>
        </view>

        <SvgIcon name="chevron-right" :size="20" color="#999"  />
      </view>

      <view v-if="!hasMore && sessions.length > 0" class="no-more">
        <text class="no-more-text">没有更多了</text>
      </view>

      <view class="bottom-space" />
    </scroll-view>
  </view>
</template>

<style scoped lang="scss">
@use '../../../styles/care-mode' as care;

.page {
  @include care.mode;
  height: 100vh;
  background: $bg-color;
  display: flex;
  flex-direction: column;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24rpx 32rpx;
  background: $white;
  border-bottom: 2rpx solid $border-color;
}

.page-title {
  font-size: $font-size-lg;
  font-weight: bold;
  color: $text-primary;
}

.new-btn {
  background: $primary-color;
  border-radius: 32rpx;
  padding: 12rpx 28rpx;

  &:active {
    opacity: 0.85;
  }
}

.new-btn-text {
  font-size: $font-size-sm;
  color: $white;
  font-weight: bold;
}

.loading-state {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

.loading-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20rpx;
}

.loading-spinner {
  width: 60rpx;
  height: 60rpx;
  border: 6rpx solid $border-color;
  border-top-color: $primary-color;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.loading-text {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.empty-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 24rpx;
}

.empty-icon {
  font-size: 96rpx;
}

.empty-title {
  font-size: $font-size-lg;
  color: $text-secondary;
}

.start-btn {
  background: $primary-color;
  border-radius: 48rpx;
  padding: 20rpx 60rpx;

  &:active {
    opacity: 0.85;
  }
}

.start-btn-text {
  font-size: $font-size-base;
  font-weight: bold;
  color: $white;
}

.sessions-list {
  flex: 1;
}

.session-card {
  display: flex;
  align-items: center;
  padding: 24rpx 32rpx;
  background: $white;
  margin-bottom: 2rpx;
  gap: 24rpx;

  &:active {
    background: #f8f8f8;
  }
}

.avatar-wrap {
  flex-shrink: 0;
}

.avatar-img {
  width: 96rpx;
  height: 96rpx;
  border-radius: 48rpx;
}

.avatar-placeholder {
  width: 96rpx;
  height: 96rpx;
  border-radius: 48rpx;
  background: #e8f5e9;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-text {
  font-size: 40rpx;
  font-weight: bold;
  color: #4caf50;
}

.session-info {
  flex: 1;
  overflow: hidden;
}

.info-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 4rpx;
}

.doctor-name {
  font-size: $font-size-md;
  font-weight: bold;
  color: $text-primary;
}

.msg-time {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.doctor-specialty {
  font-size: $font-size-xs;
  color: $primary-color;
  display: block;
  margin-bottom: 4rpx;
}

.msg-preview {
  font-size: $font-size-sm;
  color: $text-secondary;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  display: block;
}

.card-arrow {
  font-size: 40rpx;
  color: $text-placeholder;
  font-weight: 300;
  flex-shrink: 0;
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
  height: 32rpx;
}
</style>
