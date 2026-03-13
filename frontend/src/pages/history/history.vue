<script setup lang="ts">
import { onShow, onPullDownRefresh, onReachBottom } from '@dcloudio/uni-app'
import SessionCard from '../../components/SessionCard.vue'
import { useSessionStore } from '../../stores/session'
import { useUserStore } from '../../stores/user'

const sessionStore = useSessionStore()
const userStore = useUserStore()

onShow(async () => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  await sessionStore.fetchSessions(true)
})

onPullDownRefresh(async () => {
  await sessionStore.fetchSessions(true)
  uni.stopPullDownRefresh()
})

onReachBottom(async () => {
  if (sessionStore.hasMore && !sessionStore.loading) {
    await sessionStore.fetchSessions(false)
  }
})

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
</script>

<template>
  <view class="page">
    <view v-if="sessionStore.sessions.length === 0 && !sessionStore.loading" class="empty">
      <text class="empty-icon">📋</text>
      <text class="empty-text">暂无咨询记录</text>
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
</template>

<style scoped lang="scss">
@import '../../uni.scss';

.page {
  min-height: 100vh;
  background: $bg-color;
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

.loading, .no-more {
  padding: 32rpx;
  text-align: center;
}

.loading-text, .no-more-text {
  font-size: $font-size-sm;
  color: $text-placeholder;
}
</style>
