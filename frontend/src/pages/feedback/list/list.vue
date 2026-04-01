<script setup lang="ts">
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import CustomTabBar from '../../../components/CustomTabBar.vue'
import SvgIcon from '../../../components/SvgIcon.vue'
import { useUserStore } from '../../../stores/user'
import { getMyFeedbacks, type FeedbackItem } from '../../../api/feedback'
import { API_BASE_URL } from '../../../utils/constants'

const userStore = useUserStore()
const feedbacks = ref<FeedbackItem[]>([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const PAGE_SIZE = 20

const categoryMap: Record<string, string> = {
  bug: '功能异常',
  experience: '体验问题',
  suggestion: '功能建议',
  other: '其他',
}

const statusMap: Record<string, string> = {
  pending: '待处理',
  processing: '处理中',
  resolved: '已解决',
  closed: '已关闭',
}

const statusColorMap: Record<string, string> = {
  pending: '#f59e0b',
  processing: '#3b82f6',
  resolved: '#22c55e',
  closed: '#94a3b8',
}

onShow(async () => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  await loadFeedbacks(1)
})

async function loadFeedbacks(p: number = 1) {
  page.value = p
  loading.value = true
  try {
    const res = await getMyFeedbacks(p, PAGE_SIZE)
    feedbacks.value = res.items
    total.value = res.total
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function goSubmit() {
  uni.navigateTo({ url: '/pages/feedback/submit/submit' })
}

function formatTime(timeStr?: string) {
  if (!timeStr) return '--'
  const normalized = /[Zz]$/.test(timeStr) || /[+-]\d{2}:\d{2}$/.test(timeStr) ? timeStr : timeStr + 'Z'
  const d = new Date(normalized)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

function parseImages(images?: string): string[] {
  if (!images) return []
  try {
    const arr = JSON.parse(images)
    return Array.isArray(arr) ? arr : []
  } catch {
    return []
  }
}

function getImageUrl(url: string) {
  if (url.startsWith('http')) return url
  return `${API_BASE_URL}${url}`
}

function previewImage(url: string, list: string[]) {
  uni.previewImage({
    current: getImageUrl(url),
    urls: list.map(getImageUrl),
  })
}

function loadMore() {
  if (feedbacks.value.length >= total.value) return
  loadFeedbacks(page.value + 1)
}
</script>

<template>
  <view class="page" :class="{ 'care-mode': userStore.careMode }">
    <view class="header-bar">
      <text class="header-title">我的反馈</text>
      <view class="submit-btn" @tap="goSubmit">
        <SvgIcon name="plus" :size="16" color="#fff" />
        <text class="submit-btn-text">提交反馈</text>
      </view>
    </view>

    <scroll-view class="scroll" scroll-y @scrolltolower="loadMore">
      <!-- Loading -->
      <view v-if="loading && feedbacks.length === 0" class="loading-state">
        <view class="loading-spinner" />
        <text class="loading-text">加载中...</text>
      </view>

      <!-- Empty -->
      <view v-else-if="!loading && feedbacks.length === 0" class="empty-state">
        <SvgIcon name="message-square" :size="48" color="#ccc" />
        <text class="empty-title">暂无反馈记录</text>
        <text class="empty-desc">点击右上角提交您的反馈</text>
      </view>

      <!-- List -->
      <view v-else class="feedback-list">
        <view
          v-for="item in feedbacks"
          :key="item.id"
          class="feedback-card"
        >
          <view class="card-header">
            <view class="card-category">
              <text class="category-text">{{ categoryMap[item.category] || item.category }}</text>
            </view>
            <view class="card-status" :style="{ background: statusColorMap[item.status] + '18', }">
              <text class="status-text" :style="{ color: statusColorMap[item.status] }">{{ statusMap[item.status] || item.status }}</text>
            </view>
          </view>

          <text class="card-content">{{ item.content }}</text>

          <!-- Images -->
          <view v-if="parseImages(item.images).length > 0" class="card-images">
            <image
              v-for="(img, idx) in parseImages(item.images)"
              :key="idx"
              class="card-img"
              :src="getImageUrl(img)"
              mode="aspectFill"
              @tap="previewImage(img, parseImages(item.images))"
            />
          </view>

          <text class="card-time">{{ formatTime(item.created_at) }}</text>

          <!-- Admin reply -->
          <view v-if="item.admin_reply" class="reply-block">
            <text class="reply-label">管理员回复：</text>
            <text class="reply-content">{{ item.admin_reply }}</text>
          </view>
        </view>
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

.header-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24rpx 32rpx;
  background: $white;
  border-bottom: 2rpx solid $border-color;
}

.header-title {
  font-size: $font-size-lg;
  font-weight: 700;
  color: $text-primary;
}

.submit-btn {
  display: flex;
  align-items: center;
  gap: 8rpx;
  background: $primary-color;
  border-radius: 16rpx;
  padding: 14rpx 28rpx;

  &:active { opacity: 0.85; }
}

.submit-btn-text {
  font-size: $font-size-sm;
  color: $white;
  font-weight: 600;
}

.scroll {
  flex: 1;
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding-top: 200rpx;
  gap: 20rpx;
}

.loading-spinner {
  width: 48rpx;
  height: 48rpx;
  border: 4rpx solid $border-color;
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
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding-top: 200rpx;
  gap: 16rpx;
}

.empty-title {
  font-size: $font-size-md;
  color: $text-secondary;
}

.empty-desc {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

.feedback-list {
  padding: 24rpx;
}

.feedback-card {
  background: $white;
  border-radius: $radius-lg;
  padding: 28rpx;
  margin-bottom: 20rpx;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16rpx;
}

.card-category {
  background: #eef4ff;
  border-radius: 8rpx;
  padding: 4rpx 16rpx;
}

.category-text {
  font-size: $font-size-xs;
  color: $primary-color;
  font-weight: 600;
}

.card-status {
  border-radius: 8rpx;
  padding: 4rpx 16rpx;
}

.status-text {
  font-size: $font-size-xs;
  font-weight: 600;
}

.card-content {
  font-size: $font-size-base;
  color: $text-primary;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 4;
  overflow: hidden;
}

.card-images {
  display: flex;
  gap: 12rpx;
  margin-top: 16rpx;
}

.card-img {
  width: 160rpx;
  height: 160rpx;
  border-radius: 12rpx;
}

.card-time {
  font-size: $font-size-xs;
  color: $text-placeholder;
  margin-top: 16rpx;
  display: block;
}

.reply-block {
  margin-top: 16rpx;
  padding: 20rpx;
  background: #f0fdf4;
  border-radius: 12rpx;
  border-left: 6rpx solid #22c55e;
}

.reply-label {
  font-size: $font-size-xs;
  color: #16a34a;
  font-weight: 600;
}

.reply-content {
  font-size: $font-size-sm;
  color: $text-primary;
  line-height: 1.6;
  margin-top: 8rpx;
  display: block;
}

.bottom-space {
  height: 32rpx;
}
</style>
