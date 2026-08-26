<script setup lang="ts">
import { onMounted } from 'vue'
import CustomTabBar from '@shared/components/CustomTabBar.vue'
import SvgIcon from '@shared/components/SvgIcon.vue'
import { useUserStore } from '@shared/stores/user'
import { APP_VERSION, API_BASE_URL } from '@shared/utils/constants'

const userStore = useUserStore()

onMounted(() => {
  if (!userStore.isLoggedIn || !userStore.isDoctor) {
    uni.reLaunch({ url: '/pages/login/login' })
  }
})

function handleLogout() {
  uni.showModal({
    title: '退出登录',
    content: '确定要退出登录吗？',
    confirmText: '退出',
    confirmColor: '#ee0a24',
    success: (res) => {
      if (res.confirm) {
        userStore.logout()
      }
    },
  })
}

function goExamReminders() {
  uni.navigateTo({ url: '/pages/doctor-portal/exam-reminders/exam-reminders' })
}

function handleAbout() {
  uni.showModal({
    title: '关于智益康',
    content: `版本: v${APP_VERSION}\n\n智益康是一款智能健康问诊小程序，为医生提供在线问诊和患者管理功能。`,
    showCancel: false,
    confirmText: '确定',
  })
}

function getDoctorName() {
  return userStore.userInfo?.doctor_nickname || userStore.userInfo?.nickname || '医生'
}

function getAvatarUrl() {
  const url = userStore.userInfo?.doctor_avatar_url || userStore.userInfo?.avatar_url
  if (!url) return ''
  if (url.startsWith('http')) return url
  return API_BASE_URL + url
}
</script>

<template>
  <view class="page">
    <!-- Doctor profile card -->
    <view class="profile-card">
      <image
        v-if="getAvatarUrl()"
        class="avatar-img"
        :src="getAvatarUrl()"
        mode="aspectFill"
      />
      <view v-else class="avatar-placeholder">
        <text class="avatar-text">{{ getDoctorName().slice(0, 1) }}</text>
      </view>
      <view class="user-info">
        <text class="nickname">{{ getDoctorName() }}</text>
        <view class="role-badge">
          <text class="role-text">医生账号</text>
        </view>
      </view>
    </view>

    <!-- Menu list -->
    <view class="section">
      <text class="section-title">功能</text>

      <view class="menu-list">
        <view class="menu-item" @tap="goExamReminders">
          <view class="menu-left">
            <view class="menu-icon-wrap menu-icon-blue">
              <SvgIcon name="clipboard-list" :size="20" color="#1a8a5f" />
            </view>
            <text class="menu-label">检查提醒</text>
          </view>
          <view class="menu-right">
            <text class="menu-arrow">›</text>
          </view>
        </view>
        <view class="menu-item" @tap="handleAbout">
          <view class="menu-left">
            <view class="menu-icon-wrap menu-icon-blue">
              <SvgIcon name="info" :size="20" color="#1a8a5f" />
            </view>
            <text class="menu-label">关于智益康</text>
          </view>
          <view class="menu-right">
            <text class="menu-version">v{{ APP_VERSION }}</text>
            <text class="menu-arrow">›</text>
          </view>
        </view>
      </view>
    </view>

    <!-- Logout -->
    <view class="section">
      <view class="logout-btn" @tap="handleLogout">
        <text class="logout-text">退出登录</text>
      </view>
    </view>

    <CustomTabBar active="doctor-profile" />
  </view>
</template>

<style scoped lang="scss">

.page {
  min-height: 100vh;
  background: $bg-color;
  padding-bottom: calc(40rpx + 100rpx + env(safe-area-inset-bottom));
}

.profile-card {
  background: $white;
  padding: 48rpx;
  display: flex;
  align-items: center;
  gap: 32rpx;
  margin-bottom: 24rpx;
}

.avatar-img {
  width: 128rpx;
  height: 128rpx;
  border-radius: 64rpx;
  flex-shrink: 0;
}

.avatar-placeholder {
  width: 128rpx;
  height: 128rpx;
  border-radius: 64rpx;
  background: #4caf50;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.avatar-text {
  font-size: 56rpx;
  font-weight: bold;
  color: $white;
}

.user-info {
  display: flex;
  flex-direction: column;
  gap: 12rpx;
}

.nickname {
  font-size: $font-size-xl;
  font-weight: bold;
  color: $text-primary;
}

.role-badge {
  background: #e8f5e9;
  border-radius: 20rpx;
  padding: 4rpx 20rpx;
  display: inline-flex;
  align-self: flex-start;
}

.role-text {
  font-size: $font-size-xs;
  color: #4caf50;
  font-weight: bold;
}

.section {
  padding: 0 24rpx;
  margin-bottom: 24rpx;
}

.section-title {
  font-size: $font-size-sm;
  color: $text-placeholder;
  padding: 16rpx 24rpx 12rpx;
  display: block;
}

.menu-list {
  background: $white;
  border-radius: $radius-lg;
  overflow: hidden;
}

.menu-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 28rpx 32rpx;
  border-bottom: 2rpx solid $border-color;
  background: $white;

  &:last-child {
    border-bottom: none;
  }

  &:active {
    background: #f8f8f8;
  }
}

.menu-left {
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.menu-right {
  display: flex;
  align-items: center;
  gap: 8rpx;
}

.menu-icon-wrap {
  width: 64rpx;
  height: 64rpx;
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.menu-icon-blue {
  background: $primary-light;
}

.menu-icon {
  font-size: 32rpx;
}

.menu-label {
  font-size: $font-size-base;
  color: $text-primary;
}

.menu-version {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

.menu-arrow {
  font-size: 40rpx;
  color: $text-placeholder;
  font-weight: 300;
}

.logout-btn {
  background: $white;
  border-radius: $radius-lg;
  padding: 32rpx;
  text-align: center;

  &:active {
    background: #f8f8f8;
  }
}

.logout-text {
  font-size: $font-size-md;
  color: $danger-color;
  font-weight: bold;
}
</style>
