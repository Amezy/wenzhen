<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useUserStore } from '../../../stores/user'
import AdminLayout from '../../../components/AdminLayout.vue'
import { getPatientSessions } from '../../../api/admin'

const userStore = useUserStore()

const userId = ref<number>(0)
const nickname = ref('')
const avatarUrl = ref('')

const sessions = ref<any[]>([])
const loading = ref(false)
const page = ref(1)
const hasMore = ref(true)
const PAGE_SIZE = 20

onMounted(async () => {
  if (!userStore.isLoggedIn || !userStore.isAdmin) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }

  const pages = getCurrentPages()
  const currentPage = pages[pages.length - 1] as any
  const options = currentPage?.options || {}
  userId.value = parseInt(options.userId || '0')
  nickname.value = options.nickname || '患者'
  avatarUrl.value = decodeURIComponent(options.avatarUrl || '')

  if (!userId.value) {
    uni.navigateBack()
    return
  }

  loadSessions()
})

async function loadSessions() {
  if (loading.value) return
  loading.value = true
  try {
    const res = await getPatientSessions(userId.value, page.value)
    sessions.value = [...sessions.value, ...(res.items || [])]
    hasMore.value = sessions.value.length < (res.total || 0)
    page.value++
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function loadMore() {
  if (!hasMore.value || loading.value) return
  loadSessions()
}

function goBack() {
  uni.navigateBack({
    fail: () => {
      uni.reLaunch({ url: '/pages/admin/patients/patients' })
    },
  })
}

function viewSession(session: any) {
  uni.navigateTo({
    url: `/pages/admin/session-messages/session-messages?userId=${userId.value}&sessionUid=${session.session_uid}&title=${session.title || 'AI咨询'}&nickname=${nickname.value}&avatarUrl=${encodeURIComponent(avatarUrl.value)}`,
  })
}

function formatDateTime(timeStr?: string) {
  if (!timeStr) return '--'
  const normalized = /[Zz]$/.test(timeStr) || /[+-]\d{2}:\d{2}$/.test(timeStr) ? timeStr : timeStr + 'Z'
  const d = new Date(normalized)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

function formatDate(timeStr?: string) {
  if (!timeStr) return '--'
  const normalized = /[Zz]$/.test(timeStr) || /[+-]\d{2}:\d{2}$/.test(timeStr) ? timeStr : timeStr + 'Z'
  const d = new Date(normalized)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}
</script>

<template>
  <AdminLayout title="咨询记录">
    <scroll-view class="page" scroll-y @scrolltolower="loadMore">
      <!-- Back bar -->
      <view class="back-bar" @tap="goBack">
        <text class="back-arrow">&lt;</text>
        <text class="back-text">返回 {{ nickname }} 的详情</text>
      </view>

      <!-- Loading -->
      <view v-if="loading && sessions.length === 0" class="loading-state">
        <view class="loading-spinner" />
      </view>

      <!-- Empty -->
      <view v-else-if="!loading && sessions.length === 0" class="empty-state">
        <text class="empty-text">暂无咨询记录</text>
      </view>

      <!-- Session list -->
      <view v-else class="session-list">
        <view
          v-for="session in sessions"
          :key="session.session_uid || session.id"
          class="session-card"
          @tap="viewSession(session)"
        >
          <view class="session-header">
            <text class="session-title">{{ session.title || 'AI咨询' }}</text>
            <text class="session-arrow">›</text>
          </view>
          <text v-if="session.last_message" class="session-preview">{{ session.last_message }}</text>
          <view class="session-meta">
            <text class="session-count">{{ session.message_count || 0 }} 条消息</text>
            <text class="session-time">{{ formatDateTime(session.last_message_at || session.created_at) }}</text>
          </view>
        </view>
      </view>

      <!-- Load more -->
      <view v-if="loading && sessions.length > 0" class="loading-more">
        <view class="loading-spinner-sm" />
        <text class="loading-more-text">加载中...</text>
      </view>

      <view v-if="!hasMore && sessions.length > 0" class="no-more">
        <text class="no-more-text">-- 全部记录 --</text>
      </view>

      <view class="bottom-space" />
    </scroll-view>
  </AdminLayout>
</template>

<style scoped lang="scss">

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

.loading-state {
  display: flex;
  justify-content: center;
  padding: 120rpx;
}

.loading-spinner {
  width: 60rpx;
  height: 60rpx;
  border: 6rpx solid $border-color;
  border-top-color: $primary-color;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.empty-state {
  text-align: center;
  padding: 120rpx 0;
}

.empty-text {
  font-size: $font-size-base;
  color: $text-placeholder;
}

.session-list {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.session-card {
  background: $white;
  border-radius: $radius-lg;
  padding: 28rpx;
  box-shadow: $shadow-sm;
  cursor: pointer;

  &:active {
    opacity: 0.85;
  }
}

.session-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12rpx;
}

.session-title {
  font-size: $font-size-md;
  font-weight: bold;
  color: $text-primary;
  flex: 1;
}

.session-arrow {
  font-size: 36rpx;
  color: $text-placeholder;
  font-weight: 300;
}

.session-preview {
  font-size: $font-size-sm;
  color: $text-secondary;
  display: block;
  margin-bottom: 12rpx;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.session-count {
  font-size: $font-size-xs;
  color: $primary-color;
}

.session-time {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.loading-more {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12rpx;
  padding: 24rpx;
}

.loading-spinner-sm {
  width: 36rpx;
  height: 36rpx;
  border: 4rpx solid $border-color;
  border-top-color: $primary-color;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.loading-more-text {
  font-size: $font-size-xs;
  color: $text-placeholder;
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
  height: 48rpx;
}
</style>
