<script setup lang="ts">
import { ref } from 'vue'
import { onShow, onPullDownRefresh } from '@dcloudio/uni-app'
import SessionCard from '@shared/components/SessionCard.vue'
import { useSessionStore } from '@shared/stores/session'
import { useUserStore } from '@shared/stores/user'
import SvgIcon from '@shared/components/SvgIcon.vue'

const sessionStore = useSessionStore()
const userStore = useUserStore()
const creating = ref(false)
const ready = ref(false)

onShow(async () => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  // Redirect to new patient home page
  uni.reLaunch({ url: '/pages/patient-home/patient-home' })
})

onPullDownRefresh(async () => {
  await loadSessions()
  uni.stopPullDownRefresh()
})

async function loadSessions() {
  try {
    await sessionStore.fetchSessions(true)
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  }
}

async function loadMore() {
  try {
    await sessionStore.fetchSessions(false)
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  }
}

function navigateToChat(sessionUid: string, title: string) {
  uni.navigateTo({
    url: `/pages/chat/chat?sessionId=${sessionUid}&title=${encodeURIComponent(title)}`,
  })
}

async function handleCreateSession() {
  if (creating.value) return
  creating.value = true
  try {
    const session = await sessionStore.createSession('新对话')
    // 先跳转，回来后 onShow 会自动刷新列表
    navigateToChat(session.session_uid, session.title)
  } catch {
    uni.showToast({ title: '创建会话失败', icon: 'none' })
  } finally {
    creating.value = false
  }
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
</script>

<template>
  <view class="page">
    <!-- 未登录或未就绪时不渲染任何内容，避免闪屏 -->
    <template v-if="ready">
      <!-- Loading state -->
      <view v-if="sessionStore.loading && sessionStore.sessions.length === 0" class="loading-state">
        <view class="loading-wrap">
          <view class="loading-spinner" />
          <text class="loading-text">加载中...</text>
        </view>
      </view>

      <!-- Empty state - welcome page -->
      <view v-else-if="!sessionStore.loading && sessionStore.sessions.length === 0" class="welcome-wrap">
        <view class="welcome-content">
          <image class="welcome-logo" src="/static/logo.png" mode="aspectFit" />
          <text class="welcome-title">欢迎使用智益康</text>
          <text class="welcome-subtitle">您的专属智能健康问诊助手</text>

          <view class="welcome-tips">
            <view class="tip-item">
              <view class="tip-icon-wrap">
                <SvgIcon name="pill" :size="22" color="#21a675"  />
              </view>
              <view class="tip-text-wrap">
                <text class="tip-title">用药咨询</text>
                <text class="tip-desc">日常用药搭配与注意事项</text>
              </view>
            </view>
            <view class="tip-item">
              <view class="tip-icon-wrap">
                <SvgIcon name="salad" :size="22" color="#43a047"  />
              </view>
              <view class="tip-text-wrap">
                <text class="tip-title">饮食建议</text>
                <text class="tip-desc">科学膳食方案与营养指导</text>
              </view>
            </view>
            <view class="tip-item">
              <view class="tip-icon-wrap">
                <SvgIcon name="dumbbell" :size="22" color="#f57c00"  />
              </view>
              <view class="tip-text-wrap">
                <text class="tip-title">运动方案</text>
                <text class="tip-desc">科学健身与日常锻炼指导</text>
              </view>
            </view>
            <view class="tip-item">
              <view class="tip-icon-wrap">
                <SvgIcon name="heart-pulse" :size="22" color="#e53935"  />
              </view>
              <view class="tip-text-wrap">
                <text class="tip-title">健康指导</text>
                <text class="tip-desc">高血压、糖尿病等日常管理</text>
              </view>
            </view>
          </view>

          <view class="welcome-btn" @tap="handleCreateSession">
            <text class="welcome-btn-text">开始问诊</text>
          </view>
        </view>
      </view>

      <!-- Session list with header -->
      <scroll-view
        v-else
        class="session-list"
        scroll-y
        @scrolltolower="loadMore"
      >
        <!-- 顶部提示 -->
        <view class="list-header">
          <image class="list-header-logo" src="/static/logo.png" mode="aspectFit" />
          <view class="list-header-text">
            <text class="list-header-title">智益康问诊助手</text>
            <text class="list-header-desc">您的智能健康顾问，随时为您解答</text>
          </view>
        </view>

        <SessionCard
          v-for="session in sessionStore.sessions"
          :key="session.session_uid"
          :session="session"
          @click="navigateToChat(session.session_uid, session.title)"
          @delete="handleDeleteSession(session.session_uid)"
        />

        <view v-if="!sessionStore.hasMore && sessionStore.sessions.length > 0" class="no-more">
          <text class="no-more-text">没有更多了</text>
        </view>
      </scroll-view>

      <!-- FAB: new session -->
      <view class="fab" @tap="handleCreateSession">
        <text class="fab-icon">+</text>
      </view>
    </template>
  </view>
</template>

<style scoped lang="scss">

.page {
  height: 100vh;
  background: $bg-color;
  position: relative;
}

.loading-state {
  height: 100%;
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
  to {
    transform: rotate(360deg);
  }
}

.welcome-wrap {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 40rpx;
}

.welcome-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;
}

.welcome-logo {
  width: 140rpx;
  height: 140rpx;
  border-radius: 32rpx;
  margin-bottom: 24rpx;
}

.welcome-title {
  font-size: 44rpx;
  font-weight: bold;
  color: $text-primary;
  margin-bottom: 12rpx;
}

.welcome-subtitle {
  font-size: $font-size-base;
  color: $text-secondary;
  margin-bottom: 56rpx;
}

.welcome-tips {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 20rpx;
  margin-bottom: 56rpx;
}

.tip-item {
  display: flex;
  align-items: center;
  gap: 24rpx;
  padding: 28rpx 32rpx;
  background: $white;
  border-radius: $radius-lg;
  box-shadow: $shadow-sm;
}

.tip-icon-wrap {
  width: 44rpx;
  height: 44rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.tip-text-wrap {
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.tip-title {
  font-size: $font-size-md;
  font-weight: bold;
  color: $text-primary;
}

.tip-desc {
  font-size: $font-size-sm;
  color: $text-secondary;
}

.welcome-btn {
  width: 80%;
  height: 96rpx;
  border-radius: 48rpx;
  background: $primary-color;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8rpx 32rpx rgba(25, 137, 250, 0.3);
}

.welcome-btn-text {
  font-size: $font-size-lg;
  font-weight: bold;
  color: $white;
}

.session-list {
  height: calc(100vh - env(safe-area-inset-bottom));
}

.list-header {
  display: flex;
  align-items: center;
  gap: 20rpx;
  padding: 28rpx 32rpx;
  background: linear-gradient(135deg, $primary-light 0%, #eafaf3 100%);
  margin-bottom: 4rpx;
}

.list-header-logo {
  width: 80rpx;
  height: 80rpx;
  border-radius: 20rpx;
  flex-shrink: 0;
}

.list-header-text {
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.list-header-title {
  font-size: $font-size-md;
  font-weight: bold;
  color: $primary-color;
}

.list-header-desc {
  font-size: $font-size-xs;
  color: $text-secondary;
}

.no-more {
  padding: 32rpx;
  text-align: center;
}

.no-more-text {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.fab {
  position: fixed;
  right: 48rpx;
  bottom: calc(120rpx + env(safe-area-inset-bottom));
  width: 104rpx;
  height: 104rpx;
  border-radius: 52rpx;
  background: $primary-color;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8rpx 32rpx rgba(25, 137, 250, 0.4);
  z-index: 100;
}

.fab-icon {
  font-size: 64rpx;
  color: $white;
  font-weight: 300;
  line-height: 1;
  margin-top: -4rpx;
}
</style>
