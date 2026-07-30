<script setup lang="ts">
import { ref } from 'vue'
import { onShow, onPullDownRefresh } from '@dcloudio/uni-app'
import CustomTabBar from '@shared/components/CustomTabBar.vue'
import { useUserStore } from '@shared/stores/user'
import { getArticles } from '@shared/api/article'
import { API_BASE_URL } from '@shared/utils/constants'
import SvgIcon from '@shared/components/SvgIcon.vue'

const userStore = useUserStore()

const categories = ['全部', '健康管理', '健康饮食', '运动健康', '心理健康', '用药指导', '健康科普']
const activeCategory = ref('全部')
const searchText = ref('')

interface ArticleItem {
  id: number
  title: string
  summary?: string
  content?: string
  category: string
  cover_image_url?: string
  author_nickname?: string
  view_count: number
  like_count: number
  created_at: string
}

const articles = ref<ArticleItem[]>([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const hasMore = ref(true)
const PAGE_SIZE = 20

onShow(async () => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  await loadArticles(true)
})

onPullDownRefresh(async () => {
  await loadArticles(true)
  uni.stopPullDownRefresh()
})

async function loadArticles(reset = true) {
  if (reset) {
    page.value = 1
    hasMore.value = true
  }
  if (!hasMore.value) return

  loading.value = true
  try {
    const category = activeCategory.value === '全部' ? undefined : activeCategory.value
    const search = searchText.value.trim() || undefined
    const res = await getArticles(page.value, PAGE_SIZE, category, search)
    if (reset) {
      articles.value = res.items
    } else {
      articles.value = [...articles.value, ...res.items]
    }
    total.value = res.total
    hasMore.value = articles.value.length < res.total
    page.value++
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function loadMore() {
  loadArticles(false)
}

function selectCategory(cat: string) {
  activeCategory.value = cat
  loadArticles(true)
}

function onSearch() {
  loadArticles(true)
}

function onClearSearch() {
  searchText.value = ''
  loadArticles(true)
}

function navigateToDetail(article: ArticleItem) {
  uni.navigateTo({ url: `/pages/articles/detail/detail?id=${article.id}` })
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
</script>

<template>
  <view class="page" :class="{ 'care-mode': userStore.careMode }">
    <!-- Category tabs -->
    <scroll-view class="category-bar" scroll-x :show-scrollbar="false">
      <view class="category-list">
        <view
          v-for="cat in categories"
          :key="cat"
          :class="['category-item', activeCategory === cat ? 'category-active' : '']"
          @tap="selectCategory(cat)"
        >
          <text :class="['category-text', activeCategory === cat ? 'category-text-active' : '']">{{ cat }}</text>
        </view>
      </view>
    </scroll-view>

    <!-- Search bar -->
    <view class="search-bar">
      <view class="search-input-wrap">
        <SvgIcon name="search" :size="14" color="#999" class="search-icon-svg"  />
        <input
          v-model="searchText"
          class="search-input"
          placeholder="搜索文章标题"
          confirm-type="search"
          @confirm="onSearch"
        />
        <text v-if="searchText" class="search-clear" @tap="onClearSearch">&times;</text>
      </view>
    </view>

    <!-- Loading -->
    <view v-if="loading && articles.length === 0" class="loading-state">
      <view class="loading-wrap">
        <view class="loading-spinner" />
        <text class="loading-text">加载中...</text>
      </view>
    </view>

    <!-- Empty state -->
    <view v-else-if="!loading && articles.length === 0" class="empty-state">
      <SvgIcon name="book-open" :size="48" color="#999"  />
      <text class="empty-title">{{ searchText || activeCategory !== '全部' ? '未找到相关文章' : '暂无文章' }}</text>
    </view>

    <!-- Article list -->
    <scroll-view
      v-else
      class="article-list"
      scroll-y
      @scrolltolower="loadMore"
    >
      <view
        v-for="article in articles"
        :key="article.id"
        class="article-card"
        @tap="navigateToDetail(article)"
      >
        <view class="article-content">
          <text class="article-title">{{ article.title }}</text>
          <text v-if="article.summary" class="article-summary">{{ article.summary }}</text>
          <view class="article-meta">
            <text class="article-category-tag">{{ article.category }}</text>
            <view class="article-stat">
              <SvgIcon name="heart" :size="12" color="#999"  />
              <text class="article-stat-text">{{ article.like_count || 0 }}</text>
            </view>
            <view class="article-stat">
              <SvgIcon name="eye" :size="12" color="#999"  />
              <text class="article-stat-text">{{ article.view_count }}</text>
            </view>
            <text class="article-time">{{ formatTime(article.published_at || article.created_at) }}</text>
          </view>
        </view>
        <image
          v-if="article.cover_image_url"
          class="article-cover"
          :src="getCoverUrl(article.cover_image_url)"
          mode="aspectFill"
        />
      </view>

      <view v-if="!hasMore && articles.length > 0" class="no-more">
        <text class="no-more-text">没有更多了</text>
      </view>

      <view class="bottom-space" />
    </scroll-view>

    <CustomTabBar active="home" />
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

.category-bar {
  background: $white;
  white-space: nowrap;
  border-bottom: 2rpx solid $border-color;
}

.category-list {
  display: inline-flex;
  padding: 16rpx 24rpx;
  gap: 16rpx;
}

.category-item {
  padding: 10rpx 28rpx;
  border-radius: 32rpx;
  background: $bg-color;
  flex-shrink: 0;
}

.category-active {
  background: $primary-color;
}

.category-text {
  font-size: $font-size-sm;
  color: $text-secondary;
  white-space: nowrap;
}

.category-text-active {
  color: $white;
  font-weight: bold;
}

.search-bar {
  padding: 16rpx 24rpx;
  background: $bg-color;
}

.search-input-wrap {
  display: flex;
  align-items: center;
  background: $white;
  border-radius: 60rpx;
  padding: 0 24rpx;
  height: 72rpx;
  box-shadow: $shadow-sm;
}

.search-icon-svg {
  margin-right: 12rpx;
  flex-shrink: 0;
}

.search-input {
  flex: 1;
  font-size: $font-size-base;
  color: $text-primary;
  height: 72rpx;
}

.search-clear {
  font-size: 36rpx;
  color: $text-placeholder;
  padding: 0 8rpx;
  flex-shrink: 0;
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

.article-list {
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

.article-content {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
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
  margin-top: auto;
}

.article-category-tag {
  font-size: 20rpx;
  color: $primary-color;
  background: $primary-light;
  border-radius: 6rpx;
  padding: 2rpx 12rpx;
}

.article-stat {
  display: flex;
  align-items: center;
  gap: 4rpx;
}

.article-stat-text {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.article-time {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.article-cover {
  width: 180rpx;
  height: 130rpx;
  border-radius: $radius-lg;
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
