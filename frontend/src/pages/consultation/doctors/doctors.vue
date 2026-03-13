<script setup lang="ts">
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { useUserStore } from '../../../stores/user'
import { getDoctorList, createSession } from '../../../api/consultation'

const userStore = useUserStore()

interface DoctorItem {
  id: number
  nickname: string
  avatar_url?: string
  specialty?: string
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
const creatingSession = ref<number | null>(null)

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

async function handleStartConsultation(doctor: DoctorItem) {
  if (creatingSession.value !== null) return
  creatingSession.value = doctor.id
  try {
    const session = await createSession(doctor.id)
    uni.navigateTo({
      url: `/pages/consultation/chat/chat?sessionUid=${session.session_uid}&doctorName=${encodeURIComponent(doctor.nickname)}`,
    })
  } catch (err: any) {
    uni.showToast({ title: err.message || '创建失败，请重试', icon: 'none' })
  } finally {
    creatingSession.value = null
  }
}

function getInitial(name: string) {
  return name ? name.slice(0, 1) : '医'
}
</script>

<template>
  <view class="page">
    <!-- Search bar -->
    <view class="search-bar">
      <view class="search-input-wrap">
        <text class="search-icon">&#x1F50D;</text>
        <input
          v-model="searchText"
          class="search-input"
          placeholder="搜索医生姓名或专科"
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
      <text class="empty-icon">&#x1F468;&#x200D;&#x2695;&#xFE0F;</text>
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
      >
        <!-- Avatar -->
        <view class="avatar-wrap">
          <image
            v-if="doctor.avatar_url"
            class="avatar-img"
            :src="doctor.avatar_url"
            mode="aspectFill"
          />
          <view v-else class="avatar-placeholder">
            <text class="avatar-text">{{ getInitial(doctor.nickname) }}</text>
          </view>
        </view>

        <!-- Info -->
        <view class="doctor-info">
          <text class="doctor-name">{{ doctor.nickname }}</text>
          <text v-if="doctor.specialty" class="doctor-specialty">{{ doctor.specialty }}</text>
          <text v-if="doctor.introduction" class="doctor-intro">{{ doctor.introduction }}</text>
        </view>

        <!-- Consult button -->
        <view
          :class="['consult-btn', creatingSession === doctor.id ? 'consult-btn-loading' : '']"
          @tap="handleStartConsultation(doctor)"
        >
          <text class="consult-text">{{ creatingSession === doctor.id ? '...' : '问诊' }}</text>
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
@import '../../../uni.scss';

.page {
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

.search-icon {
  font-size: 28rpx;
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

.doctor-list {
  flex: 1;
}

.list-header {
  padding: 20rpx 32rpx;
  background: $bg-color;
}

.list-header-text {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

.doctor-card {
  display: flex;
  align-items: center;
  padding: 24rpx 32rpx;
  background: $white;
  margin-bottom: 2rpx;
  gap: 24rpx;
}

.avatar-wrap {
  flex-shrink: 0;
}

.avatar-img {
  width: 96rpx;
  height: 96rpx;
  border-radius: 48rpx;
}

.avatar-placeholder {
  width: 96rpx;
  height: 96rpx;
  border-radius: 48rpx;
  background: #e8f5e9;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-text {
  font-size: 40rpx;
  font-weight: bold;
  color: #4caf50;
}

.doctor-info {
  flex: 1;
  overflow: hidden;
}

.doctor-name {
  font-size: $font-size-md;
  font-weight: bold;
  color: $text-primary;
  display: block;
  margin-bottom: 6rpx;
}

.doctor-specialty {
  font-size: $font-size-sm;
  color: $primary-color;
  display: block;
  margin-bottom: 4rpx;
}

.doctor-intro {
  font-size: $font-size-xs;
  color: $text-secondary;
  display: block;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.consult-btn {
  flex-shrink: 0;
  background: $primary-color;
  border-radius: 32rpx;
  padding: 12rpx 28rpx;

  &:active {
    opacity: 0.85;
  }
}

.consult-btn-loading {
  background: #b0cff7;
}

.consult-text {
  font-size: $font-size-sm;
  font-weight: bold;
  color: $white;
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
