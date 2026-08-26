<script setup lang="ts">
import { ref } from 'vue'
import { onShow, onPullDownRefresh } from '@dcloudio/uni-app'
import CustomTabBar from '@shared/components/CustomTabBar.vue'
import { useUserStore } from '@shared/stores/user'
import { getConsultations, getDoctorStats, type DoctorStats } from '@shared/api/doctor-portal'
import { API_BASE_URL } from '@shared/utils/constants'
import SvgIcon from '@shared/components/SvgIcon.vue'

const userStore = useUserStore()

interface ConsultationItem {
  id: number
  session_uid: string
  patient_id?: number
  has_unread?: boolean
  patient_nickname: string
  patient_avatar?: string
  last_message?: string
  last_message_at?: string
  message_count: number
  unread_count?: number
  created_at: string
}

const consultations = ref<ConsultationItem[]>([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const hasMore = ref(true)
const PAGE_SIZE = 20

const stats = ref<DoctorStats | null>(null)

onShow(async () => {
  if (!userStore.isLoggedIn || !userStore.isDoctor) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  loadStats()
  await loadConsultations(true)
})

onPullDownRefresh(async () => {
  loadStats()
  await loadConsultations(true)
  uni.stopPullDownRefresh()
})

async function loadStats() {
  try {
    stats.value = await getDoctorStats()
  } catch {
    // ignore
  }
}

async function loadConsultations(reset = true) {
  if (reset) {
    page.value = 1
    hasMore.value = true
  }
  if (!hasMore.value) return

  loading.value = true
  try {
    const res = await getConsultations(page.value, PAGE_SIZE)
    if (reset) {
      consultations.value = res.items
    } else {
      consultations.value = [...consultations.value, ...res.items]
    }
    total.value = res.total
    hasMore.value = consultations.value.length < res.total
    page.value++
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

async function loadMore() {
  await loadConsultations(false)
}

function navigateToDetail(item: ConsultationItem) {
  uni.navigateTo({
    url: `/pages/doctor-portal/patient-workspace/patient-workspace?sessionUid=${item.session_uid}&nickname=${encodeURIComponent(item.patient_nickname)}&patientAvatar=${encodeURIComponent(item.patient_avatar || '')}&patientId=${item.patient_id || ''}`,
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
  return name ? name.slice(0, 1) : '患'
}
</script>

<template>
  <view class="page">
    <!-- Stats cards -->
    <view v-if="stats" class="stats-row">
      <view class="stat-card">
        <text class="stat-num">{{ stats.consultation_count }}</text>
        <text class="stat-label">问诊数</text>
      </view>
      <view class="stat-card">
        <text class="stat-num">{{ stats.patient_count }}</text>
        <text class="stat-label">患者数</text>
      </view>
      <view class="stat-card">
        <text class="stat-num">{{ stats.message_count }}</text>
        <text class="stat-label">消息数</text>
      </view>
    </view>

    <!-- Loading -->
    <view v-if="loading && consultations.length === 0" class="loading-state">
      <view class="loading-wrap">
        <view class="loading-spinner" />
        <text class="loading-text">加载中...</text>
      </view>
    </view>

    <!-- Empty state -->
    <view v-else-if="!loading && consultations.length === 0" class="empty-state">
      <SvgIcon name="message-circle" :size="48" color="#999"  />
      <text class="empty-title">暂无问诊记录</text>
    </view>

    <!-- Consultation list -->
    <scroll-view
      v-else
      class="consultation-list"
      scroll-y
      @scrolltolower="loadMore"
    >
      <view class="list-header">
        <text class="list-header-text">共 {{ total }} 条问诊</text>
      </view>

      <view
        v-for="item in consultations"
        :key="item.session_uid"
        class="consultation-card"
        @tap="navigateToDetail(item)"
      >
        <!-- Avatar -->
        <view class="avatar-wrap">
          <view v-if="item.has_unread" class="unread-dot"></view>
          <image
            v-if="item.patient_avatar"
            class="avatar-img"
            :src="getPhotoUrl(item.patient_avatar)"
            mode="aspectFill"
          />
          <view v-else class="avatar-placeholder">
            <text class="avatar-text">{{ getInitial(item.patient_nickname) }}</text>
          </view>
          <view v-if="item.unread_count" class="unread-badge">
            <text class="unread-text">{{ item.unread_count > 99 ? '99+' : item.unread_count }}</text>
          </view>
        </view>

        <!-- Info -->
        <view class="consultation-info">
          <view class="info-top">
            <text class="patient-name">{{ item.patient_nickname }}</text>
            <text class="msg-time">{{ formatTime(item.last_message_at || item.created_at) }}</text>
          </view>
          <text class="msg-preview">{{ item.last_message || '暂无消息' }}</text>
        </view>

        <SvgIcon name="chevron-right" :size="20" color="#999"  />
      </view>

      <view v-if="!hasMore && consultations.length > 0" class="no-more">
        <text class="no-more-text">没有更多了</text>
      </view>

      <view class="bottom-space" />
    </scroll-view>

    <CustomTabBar active="doctor-consultations" />
  </view>
</template>

<style scoped lang="scss">

.page {
  height: 100vh;
  background: $bg-color;
  position: relative;
  display: flex;
  flex-direction: column;
}

.stats-row {
  display: flex;
  gap: 16rpx;
  padding: 24rpx 24rpx 0;
  background: $bg-color;
}

.stat-card {
  flex: 1;
  background: $white;
  border-radius: $radius-lg;
  padding: 24rpx 16rpx;
  text-align: center;
  box-shadow: $shadow-sm;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
}

.stat-num {
  font-size: 40rpx;
  font-weight: bold;
  color: $primary-color;
}

.stat-label {
  font-size: $font-size-xs;
  color: $text-secondary;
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
  gap: 20rpx;
}

.empty-icon {
  font-size: 96rpx;
}

.empty-title {
  font-size: $font-size-lg;
  color: $text-secondary;
}

.consultation-list {
  flex: 1;
}

.list-header {
  padding: 20rpx 32rpx;
  background: $bg-color;
}

.list-header-text {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

.consultation-card {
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
  position: relative;
}
.unread-dot {
  position: absolute;
  top: -4rpx;
  right: -4rpx;
  width: 20rpx;
  height: 20rpx;
  border-radius: 50%;
  background: #ee0a24;
  border: 3rpx solid #fff;
  z-index: 2;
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
  background: $primary-light;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-text {
  font-size: 40rpx;
  font-weight: bold;
  color: $primary-color;
}

.unread-badge {
  position: absolute;
  top: -4rpx;
  right: -4rpx;
  min-width: 32rpx;
  height: 32rpx;
  background: $danger-color;
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 6rpx;
}

.unread-text {
  font-size: 20rpx;
  color: $white;
  font-weight: bold;
}

.consultation-info {
  flex: 1;
  overflow: hidden;
}

.info-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8rpx;
}

.patient-name {
  font-size: $font-size-md;
  font-weight: bold;
  color: $text-primary;
}

.msg-time {
  font-size: $font-size-xs;
  color: $text-placeholder;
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
