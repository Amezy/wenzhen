<script setup lang="ts">
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getArticleDetail, likeArticle } from '@shared/api/article'
import { API_BASE_URL } from '@shared/utils/constants'
import { parseArticleContent, type ContentSegment } from '@shared/utils/article-content'
import SvgIcon from '@shared/components/SvgIcon.vue'
import { useUserStore } from '@shared/stores/user'

const userStore = useUserStore()

interface ArticleDetail {
  id: number
  title: string
  content: string
  summary?: string
  category: string
  cover_image_url?: string
  author_nickname?: string
  view_count: number
  like_count: number
  is_liked: boolean
  created_at: string
}

const article = ref<ArticleDetail | null>(null)
const contentSegments = ref<ContentSegment[]>([])
const loading = ref(true)
const liking = ref(false)

onLoad(async (options: any) => {
  const id = Number(options?.id)
  if (!id) {
    uni.showToast({ title: '参数错误', icon: 'none' })
    return
  }
  try {
    article.value = await getArticleDetail(id)
    contentSegments.value = parseArticleContent(article.value.content)
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
})

async function handleLike() {
  if (!article.value || liking.value) return
  liking.value = true

  // Optimistic update
  const wasLiked = article.value.is_liked
  article.value.is_liked = !wasLiked
  article.value.like_count += wasLiked ? -1 : 1

  try {
    const res = await likeArticle(article.value.id)
    article.value.is_liked = res.liked
    article.value.like_count = res.like_count
  } catch {
    // Rollback
    article.value.is_liked = wasLiked
    article.value.like_count += wasLiked ? 1 : -1
    uni.showToast({ title: '操作失败', icon: 'none' })
  } finally {
    liking.value = false
  }
}

function getImageUrl(url?: string) {
  if (!url) return ''
  if (url.startsWith('http')) return url
  return API_BASE_URL + url
}

function previewImage(url: string) {
  const allImages = contentSegments.value
    .filter(s => s.type === 'image')
    .map(s => getImageUrl(s.value))
  uni.previewImage({
    current: getImageUrl(url),
    urls: allImages,
  })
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
    <!-- Loading -->
    <view v-if="loading" class="loading-state">
      <view class="loading-wrap">
        <view class="loading-spinner" />
        <text class="loading-text">加载中...</text>
      </view>
    </view>

    <scroll-view v-else-if="article" class="scroll" scroll-y>
      <view class="article-body">
        <!-- Title -->
        <text class="article-title">{{ article.title }}</text>

        <!-- Meta row -->
        <view class="meta-row">
          <text v-if="article.author_nickname" class="meta-author">{{ article.author_nickname }}</text>
          <text class="meta-category">{{ article.category }}</text>
          <text class="meta-time">{{ formatTime(article.created_at) }}</text>
          <text class="meta-views">{{ article.view_count }} 阅读</text>
        </view>

        <!-- Divider -->
        <view class="divider" />

        <!-- Content -->
        <view class="article-content">
          <template v-for="(seg, idx) in contentSegments" :key="idx">
            <text v-if="seg.type === 'text'" class="content-text">{{ seg.value }}</text>
            <image
              v-else
              class="content-image"
              :src="getImageUrl(seg.value)"
              mode="widthFix"
              @tap="previewImage(seg.value)"
            />
          </template>
        </view>
      </view>

      <!-- Bottom space for fixed bar -->
      <view class="bottom-space" />
    </scroll-view>

    <!-- Fixed bottom action bar -->
    <view v-if="article" class="action-bar">
      <view class="action-item">
        <SvgIcon name="eye" :size="18" color="#999"  />
        <text class="action-text">{{ article.view_count }} 阅读</text>
      </view>
      <view class="action-item action-like" @tap="handleLike">
        <SvgIcon name="heart" :size="18" :color="article.is_liked ? '#e53e3e' : '#999'" :fill="article.is_liked ? '#e53e3e' : 'none'"  />
        <text :class="['action-text', article.is_liked ? 'like-text-active' : '']">{{ article.like_count }} 点赞</text>
      </view>
    </view>

    <!-- Error state -->
    <view v-else class="empty-state">
      <SvgIcon name="book-open" :size="48" color="#999"  />
      <text class="empty-title">文章不存在</text>
    </view>
  </view>
</template>

<style scoped lang="scss">
@use '../../../styles/care-mode' as care;

.page {
  @include care.mode;
  height: 100vh;
  background: $white;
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

.scroll {
  flex: 1;
  background: $white;
}

.article-body {
  padding: 32rpx;
}

.article-title {
  font-size: 40rpx;
  font-weight: bold;
  color: $text-primary;
  line-height: 1.4;
  display: block;
  margin-bottom: 24rpx;
}

.meta-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 16rpx;
  margin-bottom: 24rpx;
}

.meta-author {
  font-size: $font-size-sm;
  color: $primary-color;
  font-weight: bold;
}

.meta-category {
  font-size: 22rpx;
  color: $primary-color;
  background: $primary-light;
  border-radius: 6rpx;
  padding: 2rpx 12rpx;
}

.meta-time {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.meta-views {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.divider {
  height: 2rpx;
  background: $border-color;
  margin-bottom: 32rpx;
}

.article-content {
  display: flex;
  flex-direction: column;
}

.content-text {
  font-size: 30rpx;
  color: $text-primary;
  line-height: 1.8;
  display: block;
  white-space: pre-wrap;
}

.content-image {
  width: 100%;
  border-radius: $radius-lg;
  margin: 16rpx 0;
}

.bottom-space {
  height: 120rpx;
}

.action-bar {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  height: 100rpx;
  background: $white;
  border-top: 2rpx solid $border-color;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 80rpx;
  padding-bottom: env(safe-area-inset-bottom);
  z-index: 10;
}

.action-item {
  display: flex;
  align-items: center;
  gap: 8rpx;
}

.action-like {
  cursor: pointer;
}

.action-icon {
  font-size: 32rpx;
}

.action-text {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

.like-icon {
  font-size: 36rpx;
  color: $text-placeholder;
  transition: color 0.2s, transform 0.2s;
}

.like-icon-active {
  color: #e53e3e;
}

.like-text-active {
  color: #e53e3e;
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
</style>
