<script setup lang="ts">
import { ref } from 'vue'
import { onShow, onPullDownRefresh } from '@dcloudio/uni-app'
import CustomTabBar from '@shared/components/CustomTabBar.vue'
import { useUserStore } from '@shared/stores/user'
import { getDoctorArticles, getDoctorPublishedArticles } from '@shared/api/article'
import { API_BASE_URL } from '@shared/utils/constants'
import SvgIcon from '@shared/components/SvgIcon.vue'

const userStore = useUserStore()

const activeTab = ref<'all' | 'mine'>('all')

// All published articles
const allArticles = ref<any[]>([])
const allLoading = ref(false)
const allTotal = ref(0)
const allPage = ref(1)
const allHasMore = ref(true)

// My articles
const myArticles = ref<any[]>([])
const myLoading = ref(false)
const myTotal = ref(0)
const myPage = ref(1)
const myHasMore = ref(true)

const PAGE_SIZE = 20

onShow(async () => {
  if (!userStore.isLoggedIn || !userStore.isDoctor) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  await loadCurrentTab(true)
})

onPullDownRefresh(async () => {
  await loadCurrentTab(true)
  uni.stopPullDownRefresh()
})

async function loadCurrentTab(reset = true) {
  if (activeTab.value === 'all') {
    await loadAllArticles(reset)
  } else {
    await loadMyArticles(reset)
  }
}

async function loadAllArticles(reset = true) {
  if (reset) {
    allPage.value = 1
    allHasMore.value = true
  }
  if (!allHasMore.value) return

  allLoading.value = true
  try {
    const res = await getDoctorPublishedArticles(allPage.value, PAGE_SIZE)
    if (reset) {
      allArticles.value = res.items
    } else {
      allArticles.value = [...allArticles.value, ...res.items]
    }
    allTotal.value = res.total
    allHasMore.value = allArticles.value.length < res.total
    allPage.value++
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    allLoading.value = false
  }
}

async function loadMyArticles(reset = true) {
  if (reset) {
    myPage.value = 1
    myHasMore.value = true
  }
  if (!myHasMore.value) return

  myLoading.value = true
  try {
    const res = await getDoctorArticles(myPage.value, PAGE_SIZE)
    if (reset) {
      myArticles.value = res.items
    } else {
      myArticles.value = [...myArticles.value, ...res.items]
    }
    myTotal.value = res.total
    myHasMore.value = myArticles.value.length < res.total
    myPage.value++
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    myLoading.value = false
  }
}

function switchTab(tab: 'all' | 'mine') {
  if (activeTab.value === tab) return
  activeTab.value = tab
  loadCurrentTab(true)
}

function loadMore() {
  loadCurrentTab(false)
}

function navigateToDetail(article: any) {
  uni.navigateTo({ url: `/pages/articles/detail/detail?id=${article.id}` })
}

function navigateToEdit(article?: any) {
  if (article) {
    uni.navigateTo({ url: `/pages/doctor-portal/article-edit/article-edit?id=${article.id}` })
  } else {
    uni.navigateTo({ url: '/pages/doctor-portal/article-edit/article-edit' })
  }
}

function getCoverUrl(url?: string) {
  if (!url) return ''
  if (url.startsWith('http')) return url
  return API_BASE_URL + url
}


function formatTime(timeStr?: string) {
  if (!timeStr) return '--'
  const normalized = /[Zz]$/.test(timeStr) || /[+-]\d{2}:\d{2}$/.test(timeStr) ? timeStr : timeStr + 'Z'
  const d = new Date(normalized)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

function getStatusText(status: string) {
  const map: Record<string, string> = { draft: '草稿', pending: '待审核', published: '已发布', rejected: '已拒绝' }
  return map[status] || status
}

function getStatusClass(status: string) {
  return `status-${status}`
}
</script>

<template>
  <view class="page">
    <!-- Tabs -->
    <view class="tab-bar">
      <view :class="['tab-item', activeTab === 'all' ? 'tab-active' : '']" @tap="switchTab('all')">
        <text :class="['tab-text', activeTab === 'all' ? 'tab-text-active' : '']">全部文章</text>
        <view v-if="activeTab === 'all'" class="tab-indicator" />
      </view>
      <view :class="['tab-item', activeTab === 'mine' ? 'tab-active' : '']" @tap="switchTab('mine')">
        <text :class="['tab-text', activeTab === 'mine' ? 'tab-text-active' : '']">我的文章</text>
        <view v-if="activeTab === 'mine'" class="tab-indicator" />
      </view>
    </view>

    <!-- All published articles -->
    <view v-if="activeTab === 'all'" class="tab-content">
      <view v-if="allLoading && allArticles.length === 0" class="loading-state">
        <view class="loading-wrap">
          <view class="loading-spinner" />
          <text class="loading-text">加载中...</text>
        </view>
      </view>

      <view v-else-if="!allLoading && allArticles.length === 0" class="empty-state">
        <SvgIcon name="book-open" :size="48" color="#999"  />
        <text class="empty-title">暂无文章</text>
      </view>

      <scroll-view v-else class="article-scroll" scroll-y @scrolltolower="loadMore">
        <view
          v-for="article in allArticles"
          :key="article.id"
          class="article-card"
          @tap="navigateToDetail(article)"
        >
          <view class="article-info">
            <text class="article-title">{{ article.title }}</text>
            <text v-if="article.summary" class="article-summary">{{ article.summary }}</text>
            <view class="article-meta">
              <text class="meta-category">{{ article.category }}</text>
              <text class="meta-views">{{ article.view_count }} 阅读</text>
              <text class="meta-time">{{ formatTime(article.published_at || article.created_at) }}</text>
            </view>
          </view>
          <image
            v-if="article.cover_image_url"
            class="article-cover"
            :src="getCoverUrl(article.cover_image_url)"
            mode="aspectFill"
          />
        </view>

        <view v-if="!allHasMore && allArticles.length > 0" class="no-more">
          <text class="no-more-text">没有更多了</text>
        </view>
        <view class="bottom-space" />
      </scroll-view>
    </view>

    <!-- My articles -->
    <view v-else class="tab-content">
      <view v-if="myLoading && myArticles.length === 0" class="loading-state">
        <view class="loading-wrap">
          <view class="loading-spinner" />
          <text class="loading-text">加载中...</text>
        </view>
      </view>

      <view v-else-if="!myLoading && myArticles.length === 0" class="empty-state">
        <SvgIcon name="pen-line" :size="48" color="#999"  />
        <text class="empty-title">暂无文章</text>
        <text class="empty-desc">点击右下角按钮写一篇</text>
      </view>

      <scroll-view v-else class="article-scroll" scroll-y @scrolltolower="loadMore">
        <view
          v-for="article in myArticles"
          :key="article.id"
          class="article-card"
          @tap="navigateToEdit(article)"
        >
          <view class="article-info">
            <view class="title-row">
              <text class="article-title">{{ article.title }}</text>
              <view :class="['status-badge', getStatusClass(article.status)]">
                <text class="status-text">{{ getStatusText(article.status) }}</text>
              </view>
            </view>
            <text v-if="article.summary" class="article-summary">{{ article.summary }}</text>
            <view class="article-meta">
              <text class="meta-category">{{ article.category }}</text>
              <text class="meta-time">{{ formatTime(article.updated_at || article.created_at) }}</text>
            </view>
          </view>
        </view>

        <view v-if="!myHasMore && myArticles.length > 0" class="no-more">
          <text class="no-more-text">没有更多了</text>
        </view>
        <view class="bottom-space" />
      </scroll-view>
    </view>

    <!-- FAB -->
    <view class="fab" @tap="navigateToEdit()">
      <text class="fab-text">+ 写文章</text>
    </view>

    <CustomTabBar active="doctor-articles" />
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

.tab-bar {
  display: flex;
  background: $white;
  border-bottom: 2rpx solid $border-color;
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
  font-size: $font-size-md;
  color: $text-secondary;
}

.tab-text-active {
  color: $primary-color;
  font-weight: bold;
}

.tab-indicator {
  width: 48rpx;
  height: 6rpx;
  background: $primary-color;
  border-radius: 3rpx;
  margin-top: 8rpx;
}

.tab-content {
  flex: 1;
  display: flex;
  flex-direction: column;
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
  gap: 16rpx;
}

.empty-icon {
  font-size: 96rpx;
}

.empty-title {
  font-size: $font-size-lg;
  color: $text-secondary;
}

.empty-desc {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

.article-scroll {
  flex: 1;
}

.article-card {
  display: flex;
  margin: 16rpx 24rpx;
  padding: 28rpx;
  background: $white;
  border-radius: $radius-lg;
  box-shadow: $shadow-sm;
  gap: 24rpx;

  &:active {
    background: #f8fbff;
  }
}

.article-info {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  gap: 12rpx;
}

.title-row {
  display: flex;
  align-items: flex-start;
  gap: 12rpx;
}

.article-title {
  font-size: 30rpx;
  font-weight: bold;
  color: $text-primary;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  overflow: hidden;
  flex: 1;
}

.article-summary {
  font-size: $font-size-sm;
  color: $text-secondary;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  overflow: hidden;
}

.article-meta {
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.meta-category {
  font-size: 20rpx;
  color: $primary-color;
  background: $primary-light;
  border-radius: 6rpx;
  padding: 2rpx 12rpx;
}

.meta-views {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.meta-time {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.article-cover {
  width: 180rpx;
  height: 130rpx;
  border-radius: $radius-lg;
  flex-shrink: 0;
}

.status-badge {
  border-radius: 6rpx;
  padding: 2rpx 12rpx;
  flex-shrink: 0;
}

.status-draft {
  background: #f5f5f5;
}

.status-pending {
  background: #fff3e0;
}

.status-published {
  background: #e8f5e9;
}

.status-rejected {
  background: #fce4ec;
}

.status-text {
  font-size: 20rpx;
}

.status-draft .status-text {
  color: #9e9e9e;
}

.status-pending .status-text {
  color: #f57c00;
}

.status-published .status-text {
  color: #4caf50;
}

.status-rejected .status-text {
  color: #e53935;
}

.fab {
  position: fixed;
  right: 32rpx;
  bottom: calc(120rpx + env(safe-area-inset-bottom));
  background: $primary-color;
  border-radius: 40rpx;
  padding: 20rpx 32rpx;
  box-shadow: 0 8rpx 24rpx rgba(26, 109, 250, 0.35);
  z-index: 100;

  &:active {
    opacity: 0.85;
  }
}

.fab-text {
  font-size: $font-size-sm;
  color: $white;
  font-weight: bold;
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
