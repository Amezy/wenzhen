<script setup lang="ts">
import { ref } from 'vue'
import { onShow, onPullDownRefresh, onReachBottom } from '@dcloudio/uni-app'
import SessionCard from '@shared/components/SessionCard.vue'
import { useSessionStore } from '@shared/stores/session'
import { useUserStore } from '@shared/stores/user'
import { getConsultationSessions } from '@shared/api/consultation'
import { API_BASE_URL } from '@shared/utils/constants'
import SvgIcon from '@shared/components/SvgIcon.vue'

const sessionStore = useSessionStore()
const userStore = useUserStore()

// Tab control
const activeTab = ref<'ai' | 'doctor'>('ai')

// Doctor consultation data
interface ConsultationItem {
  id: number
  session_uid: string
  doctor_nickname: string
  doctor_avatar?: string
  doctor_specialty?: string
  last_message?: string
  last_message_at?: string
  created_at: string
}

const consultations = ref<ConsultationItem[]>([])
const consultLoading = ref(false)
const consultTotal = ref(0)
const consultPage = ref(1)
const consultHasMore = ref(true)
const PAGE_SIZE = 20

onShow(async () => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  await refreshCurrentTab()
})

onPullDownRefresh(async () => {
  await refreshCurrentTab()
  uni.stopPullDownRefresh()
})

onReachBottom(async () => {
  if (activeTab.value === 'ai') {
    if (sessionStore.hasMore && !sessionStore.loading) {
      await sessionStore.fetchSessions(false)
    }
  } else {
    if (consultHasMore.value && !consultLoading.value) {
      await loadConsultations(false)
    }
  }
})

async function refreshCurrentTab() {
  if (activeTab.value === 'ai') {
    await sessionStore.fetchSessions(true)
  } else {
    await loadConsultations(true)
  }
}

async function switchTab(tab: 'ai' | 'doctor') {
  if (activeTab.value === tab) return
  activeTab.value = tab
  if (tab === 'doctor' && consultations.value.length === 0) {
    await loadConsultations(true)
  }
}

async function loadConsultations(reset = true) {
  if (reset) {
    consultPage.value = 1
    consultHasMore.value = true
  }
  if (!consultHasMore.value) return

  consultLoading.value = true
  try {
    const res = await getConsultationSessions(consultPage.value, PAGE_SIZE)
    if (reset) {
      consultations.value = res.items
    } else {
      consultations.value = [...consultations.value, ...res.items]
    }
    consultTotal.value = res.total
    consultHasMore.value = consultations.value.length < res.total
    consultPage.value++
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    consultLoading.value = false
  }
}

// AI session handlers
function navigateToChat(sessionUid: string, title: string) {
  uni.navigateTo({
    url: `/pages/chat/chat?sessionId=${sessionUid}&title=${encodeURIComponent(title)}`,
  })
}

async function handleDeleteSession(sessionUid: string) {
  const confirmed = await new Promise<boolean>((resolve) => {
    uni.showModal({
      title: '确认删除',
      content: '删除后无法恢复，确定要删除这个对话吗？',
      confirmText: '删除',
      confirmColor: '#ee0a24',
      success: (res) => resolve(res.confirm),
    })
  })
  if (!confirmed) return

  try {
    await sessionStore.deleteSession(sessionUid)
    uni.showToast({ title: '已删除', icon: 'success' })
  } catch {
    uni.showToast({ title: '删除失败', icon: 'none' })
  }
}

// Doctor consultation handlers
function navigateToConsultChat(session: ConsultationItem) {
  uni.navigateTo({
    url: `/pages/consultation/chat/chat?sessionUid=${session.session_uid}&doctorName=${encodeURIComponent(session.doctor_nickname)}&doctorAvatar=${encodeURIComponent(session.doctor_avatar || '')}`,
  })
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
  <view class="page">
    <!-- Tabs -->
    <view class="tab-bar">
      <view
        :class="['tab-item', activeTab === 'ai' ? 'tab-active' : '']"
        @tap="switchTab('ai')"
      >
        <text class="tab-text">AI咨询</text>
        <view v-if="activeTab === 'ai'" class="tab-indicator" />
      </view>
      <view
        :class="['tab-item', activeTab === 'doctor' ? 'tab-active' : '']"
        @tap="switchTab('doctor')"
      >
        <text class="tab-text">医生问诊</text>
        <view v-if="activeTab === 'doctor'" class="tab-indicator" />
      </view>
    </view>

    <!-- AI Sessions Tab -->
    <view v-show="activeTab === 'ai'" class="tab-content">
      <view v-if="sessionStore.sessions.length === 0 && !sessionStore.loading" class="empty">
        <SvgIcon name="message-circle" :size="40" color="#999"  />
        <text class="empty-text">暂无AI咨询记录</text>
      </view>

      <view v-else class="session-list">
        <SessionCard
          v-for="session in sessionStore.sessions"
          :key="session.session_uid"
          :session="session"
          @click="navigateToChat(session.session_uid, session.title)"
          @delete="handleDeleteSession(session.session_uid)"
        />
      </view>

      <view v-if="sessionStore.loading" class="loading">
        <text class="loading-text">加载中...</text>
      </view>

      <view v-if="!sessionStore.hasMore && sessionStore.sessions.length > 0" class="no-more">
        <text class="no-more-text">没有更多了</text>
      </view>
    </view>

    <!-- Doctor Consultations Tab -->
    <view v-show="activeTab === 'doctor'" class="tab-content">
      <view v-if="consultations.length === 0 && !consultLoading" class="empty">
        <SvgIcon name="stethoscope" :size="40" color="#999"  />
        <text class="empty-text">暂无医生问诊记录</text>
      </view>

      <view v-else class="consult-list">
        <view
          v-for="session in consultations"
          :key="session.session_uid"
          class="consult-card"
          @tap="navigateToConsultChat(session)"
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
          <view class="consult-info">
            <view class="info-top">
              <text class="doctor-name">{{ session.doctor_nickname }}</text>
              <text class="msg-time">{{ formatTime(session.last_message_at || session.created_at) }}</text>
            </view>
            <text v-if="session.doctor_specialty" class="doctor-specialty">{{ session.doctor_specialty }}</text>
            <text class="msg-preview">{{ session.last_message || '点击进入问诊' }}</text>
          </view>

          <SvgIcon name="chevron-right" :size="20" color="#999"  />
        </view>
      </view>

      <view v-if="consultLoading" class="loading">
        <text class="loading-text">加载中...</text>
      </view>

      <view v-if="!consultHasMore && consultations.length > 0" class="no-more">
        <text class="no-more-text">没有更多了</text>
      </view>
    </view>
  </view>
</template>

<style scoped lang="scss">

.page {
  min-height: 100vh;
  background: $bg-color;
}

.tab-bar {
  display: flex;
  background: $white;
  border-bottom: 2rpx solid $border-color;
  position: sticky;
  top: 0;
  z-index: 10;
}

.tab-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 24rpx 0 16rpx;
  position: relative;
}

.tab-text {
  font-size: $font-size-base;
  color: $text-secondary;
}

.tab-active .tab-text {
  color: $primary-color;
  font-weight: bold;
}

.tab-indicator {
  width: 48rpx;
  height: 6rpx;
  border-radius: 3rpx;
  background: $primary-color;
  margin-top: 8rpx;
}

.tab-content {
  padding: 16rpx 24rpx;
}

.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 200rpx;
  gap: 16rpx;
}

.empty-icon {
  font-size: 80rpx;
}

.empty-text {
  font-size: $font-size-base;
  color: $text-placeholder;
}

.session-list {
  display: flex;
  flex-direction: column;
}

.consult-list {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.consult-card {
  display: flex;
  align-items: center;
  padding: 24rpx;
  background: $white;
  border-radius: $radius-lg;
  box-shadow: $shadow-sm;
  gap: 24rpx;

  &:active {
    background: #f8f8f8;
  }
}

.avatar-wrap {
  flex-shrink: 0;
}

.avatar-img {
  width: 88rpx;
  height: 88rpx;
  border-radius: 44rpx;
}

.avatar-placeholder {
  width: 88rpx;
  height: 88rpx;
  border-radius: 44rpx;
  background: #e8f5e9;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-text {
  font-size: 36rpx;
  font-weight: bold;
  color: #4caf50;
}

.consult-info {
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

.loading, .no-more {
  padding: 32rpx;
  text-align: center;
}

.loading-text, .no-more-text {
  font-size: $font-size-sm;
  color: $text-placeholder;
}
</style>
