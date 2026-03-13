<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useUserStore } from '../../../stores/user'
import AdminLayout from '../../../components/AdminLayout.vue'

const userStore = useUserStore()

const userId = ref<number>(0)
const nickname = ref('')
const phone = ref('')
const createdAt = ref('')
const avatarUrl = ref('')
const loading = ref(false)

onMounted(async () => {
  if (!userStore.isLoggedIn || !userStore.isAdmin) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }

  const pages = getCurrentPages()
  const currentPage = pages[pages.length - 1] as any
  const options = currentPage?.options || {}
  userId.value = parseInt(options.userId || '0')
  nickname.value = decodeURIComponent(options.nickname || '患者')

  if (!userId.value) {
    uni.navigateBack()
    return
  }
})

function goBack() {
  uni.navigateBack({
    fail: () => {
      uni.reLaunch({ url: '/pages/admin/patients/patients' })
    },
  })
}

function formatTime(timeStr?: string) {
  if (!timeStr) return '--'
  const normalized = /[Zz]$/.test(timeStr) || /[+-]\d{2}:\d{2}$/.test(timeStr) ? timeStr : timeStr + 'Z'
  const d = new Date(normalized)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

function getInitial(name: string) {
  return name ? name.slice(0, 1) : '患'
}
</script>

<template>
  <AdminLayout title="患者详情">
    <view class="page">
      <!-- Back button -->
      <view class="back-bar" @tap="goBack">
        <text class="back-arrow">&lt;</text>
        <text class="back-text">返回患者列表</text>
      </view>

      <!-- Patient info card -->
      <view class="info-card">
        <view class="patient-header">
          <view class="avatar-placeholder">
            <text class="avatar-text">{{ getInitial(nickname) }}</text>
          </view>
          <view class="patient-meta">
            <text class="patient-name">{{ nickname }}</text>
          </view>
        </view>

        <view class="info-section">
          <view class="info-row">
            <text class="info-label">用户ID</text>
            <text class="info-value">{{ userId }}</text>
          </view>
          <view class="info-row last">
            <text class="info-label">昵称</text>
            <text class="info-value">{{ nickname }}</text>
          </view>
        </view>
      </view>
    </view>
  </AdminLayout>
</template>

<style scoped lang="scss">
@import '../../../uni.scss';

.page {
  height: 100%;
  background: $bg-color;
  padding: 0 24rpx;
}

.back-bar {
  display: flex;
  align-items: center;
  gap: 8rpx;
  padding: 24rpx 0;
  cursor: pointer;
}

.back-arrow {
  font-size: $font-size-lg;
  color: $primary-color;
  font-weight: bold;
}

.back-text {
  font-size: $font-size-base;
  color: $primary-color;
}

.info-card {
  background: $white;
  border-radius: $radius-lg;
  overflow: hidden;
  box-shadow: $shadow-sm;
}

.patient-header {
  padding: 32rpx;
  display: flex;
  align-items: center;
  gap: 24rpx;
  border-bottom: 2rpx solid $border-color;
}

.avatar-placeholder {
  width: 96rpx;
  height: 96rpx;
  border-radius: 48rpx;
  background: $primary-light;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.avatar-text {
  font-size: 40rpx;
  font-weight: bold;
  color: $primary-color;
}

.patient-meta {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.patient-name {
  font-size: $font-size-xl;
  font-weight: bold;
  color: $text-primary;
}

.info-section {
  padding: 0;
}

.info-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24rpx 32rpx;
  border-bottom: 2rpx solid $border-color;

  &.last {
    border-bottom: none;
  }
}

.info-label {
  font-size: $font-size-base;
  color: $text-secondary;
}

.info-value {
  font-size: $font-size-base;
  color: $text-primary;
}
</style>
