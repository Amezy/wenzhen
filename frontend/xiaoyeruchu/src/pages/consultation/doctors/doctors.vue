<script setup lang="ts">
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { useUserStore } from '@shared/stores/user'
import { getDoctorList } from '@shared/api/consultation'
import { API_BASE_URL } from '@shared/utils/constants'
import SvgIcon from '@shared/components/SvgIcon.vue'

const userStore = useUserStore()

interface DoctorItem {
  id: number
  user_id: number
  nickname: string
  avatar_url?: string
  title?: string
  specialty?: string
  hospital?: string
  department?: string
  introduction?: string
  is_active: boolean
}

const doctors = ref<DoctorItem[]>([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const hasMore = ref(true)
const PAGE_SIZE = 20
const searchText = ref('')

onShow(async () => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  await loadDoctors(true)
})

async function loadDoctors(reset = true) {
  if (reset) {
    page.value = 1
    hasMore.value = true
  }
  if (!hasMore.value) return

  loading.value = true
  try {
    const keyword = searchText.value.trim() || undefined
    const res = await getDoctorList(page.value, PAGE_SIZE, keyword)
    if (reset) {
      doctors.value = res.items
    } else {
      doctors.value = [...doctors.value, ...res.items]
    }
    total.value = res.total
    hasMore.value = doctors.value.length < res.total
    page.value++
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function parseTitles(title?: string): string[] {
  if (!title) return []
  return title.split('、').filter(Boolean)
}

async function loadMore() {
  await loadDoctors(false)
}

function onSearch() {
  loadDoctors(true)
}

function onClearSearch() {
  searchText.value = ''
  loadDoctors(true)
}

async function handleCardTap(doctor: DoctorItem) {
  uni.navigateTo({
    url: `/pages/consultation/doctor-detail/doctor-detail?doctorId=${doctor.id}`,
  })
}

function getPhotoUrl(url?: string) {
  if (!url) return ''
  if (url.startsWith('http')) return url
  return API_BASE_URL + url
}

const careIcon = (normal: number) => userStore.careMode ? Math.round(normal * 1.35) : normal

function getInitial(name: string) {
  return name ? name.slice(0, 1) : '医'
}
</script>

<template>
  <view class="page" :class="{ 'care-mode': userStore.careMode }">
    <!-- Search bar -->
    <view class="search-bar">
      <view class="search-input-wrap">
        <SvgIcon name="search" :size="careIcon(14)" color="#999" class="search-icon-svg"  />
        <input
          v-model="searchText"
          class="search-input"
          placeholder="搜索医生姓名、科室或专长"
          confirm-type="search"
          @confirm="onSearch"
        />
        <text v-if="searchText" class="search-clear" @tap="onClearSearch">&times;</text>
      </view>
    </view>

    <!-- Loading -->
    <view v-if="loading && doctors.length === 0" class="loading-state">
      <view class="loading-wrap">
        <view class="loading-spinner" />
        <text class="loading-text">加载中...</text>
      </view>
    </view>

    <!-- Empty state -->
    <view v-else-if="!loading && doctors.length === 0" class="empty-state">
      <SvgIcon name="stethoscope" :size="careIcon(48)" color="#999"  />
      <text class="empty-title">{{ searchText ? '未找到匹配的医生' : '暂无可用医生' }}</text>
    </view>

    <!-- Doctor list -->
    <scroll-view
      v-else
      class="doctor-list"
      scroll-y
      @scrolltolower="loadMore"
    >
      <view class="list-header">
        <text class="list-header-text">共 {{ total }} 位医生</text>
      </view>

      <view
        v-for="doctor in doctors"
        :key="doctor.id"
        class="doctor-card"
        @tap="handleCardTap(doctor)"
      >
        <!-- Avatar -->
        <view class="avatar-wrap">
          <image
            v-if="doctor.avatar_url"
            class="avatar-img"
            :src="getPhotoUrl(doctor.avatar_url)"
            mode="aspectFill"
          />
          <view v-else class="avatar-placeholder">
            <text class="avatar-text">{{ getInitial(doctor.nickname) }}</text>
          </view>
        </view>

        <!-- Info -->
        <view class="doctor-info">
          <text class="doctor-name">{{ doctor.nickname }}</text>

          <!-- Tags: department + title -->
          <view class="tag-row">
            <text v-if="doctor.department" class="tag tag-dept">{{ doctor.department }}</text>
            <text v-for="t in parseTitles(doctor.title)" :key="t" class="tag tag-title">{{ t }}</text>
          </view>

          <!-- Hospital -->
          <view v-if="doctor.hospital" class="hospital-row">
            <text class="hospital-text">{{ doctor.hospital }}</text>
          </view>

          <!-- Introduction -->
          <text v-if="doctor.introduction" class="intro-text">简介：{{ doctor.introduction }}</text>
        </view>
      </view>

      <view v-if="!hasMore && doctors.length > 0" class="no-more">
        <text class="no-more-text">没有更多了</text>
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
  margin-bottom: 8rpx;
}

.empty-title {
  font-size: $font-size-lg;
  color: $text-secondary;
}

.doctor-list {
  flex: 1;
}

.list-header {
  padding: 20rpx 32rpx 8rpx;
}

.list-header-text {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

.doctor-card {
  display: flex;
  margin: 16rpx 24rpx;
  padding: 32rpx;
  background: $white;
  border-radius: $radius-lg;
  box-shadow: $shadow-sm;
  gap: 28rpx;

  &:active {
    background: #f8fbff;
  }
}

.avatar-wrap {
  flex-shrink: 0;
  padding-top: 4rpx;
}

.avatar-img {
  width: 120rpx;
  height: 120rpx;
  border-radius: 60rpx;
  border: 2rpx solid $primary-light;
}

.avatar-placeholder {
  width: 120rpx;
  height: 120rpx;
  border-radius: 60rpx;
  background: #e8f5e9;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-text {
  font-size: 48rpx;
  font-weight: bold;
  color: #4caf50;
}

.doctor-info {
  flex: 1;
  overflow: hidden;
}

.doctor-name {
  font-size: 34rpx;
  font-weight: bold;
  color: $text-primary;
  display: block;
  margin-bottom: 12rpx;
}

.tag-row {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
  margin-bottom: 12rpx;
}

.tag {
  font-size: 22rpx;
  padding: 4rpx 16rpx;
  border-radius: 6rpx;
  border: 2rpx solid;
}

.tag-dept {
  color: $primary-color;
  border-color: #c8dffe;
  background: #edf4ff;
}

.tag-title {
  color: #0d9488;
  border-color: #b2dfdb;
  background: #e0f2f1;
}

.hospital-row {
  margin-bottom: 10rpx;
}

.hospital-text {
  font-size: $font-size-sm;
  color: $text-primary;
}

.intro-text {
  font-size: $font-size-sm;
  color: $text-secondary;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  overflow: hidden;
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
