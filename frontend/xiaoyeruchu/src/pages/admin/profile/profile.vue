<script setup lang="ts">
import { onMounted } from 'vue'
import CustomTabBar from '@shared/components/CustomTabBar.vue'
import SvgIcon from '@shared/components/SvgIcon.vue'
import { useUserStore } from '@shared/stores/user'
import { APP_VERSION } from '@shared/utils/constants'

const userStore = useUserStore()

onMounted(() => {
  if (!userStore.isLoggedIn || !userStore.isAdmin) {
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

function handleAbout() {
  uni.showModal({
    title: '关于智益康',
    content: `版本: v${APP_VERSION}\n\n智益康是一款智能健康问诊小程序，为管理员提供患者管理和医生授权功能。`,
    showCancel: false,
    confirmText: '确定',
  })
}

function getAdminName() {
  return userStore.userInfo?.nickname || '管理员'
}
</script>

<template>
  <view class="page">
    <!-- Admin profile card -->
    <view class="profile-card">
      <view class="avatar-placeholder">
        <text class="avatar-text">{{ getAdminName().slice(0, 1) }}</text>
      </view>
      <view class="user-info">
        <text class="nickname">{{ getAdminName() }}</text>
        <view class="role-badge">
          <text class="role-text">管理员账号</text>
        </view>
      </view>
    </view>

    <!-- Menu list -->
    <view class="section">
      <text class="section-title">功能</text>

      <view class="menu-list">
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

    <CustomTabBar active="admin-profile" />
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

.avatar-placeholder {
  width: 128rpx;
  height: 128rpx;
  border-radius: 64rpx;
  background: $primary-color;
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
  background: $primary-light;
  border-radius: 20rpx;
  padding: 4rpx 20rpx;
  display: inline-flex;
  align-self: flex-start;
}

.role-text {
  font-size: $font-size-xs;
  color: $primary-color;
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
