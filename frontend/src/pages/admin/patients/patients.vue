<script setup lang="ts">
import { ref, computed } from 'vue'
import { onShow, onPullDownRefresh } from '@dcloudio/uni-app'
import AdminLayout from '../../../components/AdminLayout.vue'
import { useUserStore } from '../../../stores/user'
import { getPatients, getAdminStats, type AdminStats } from '../../../api/admin'
import SvgIcon from '../../../components/SvgIcon.vue'

const userStore = useUserStore()

interface PatientItem {
  id: number
  nickname: string
  avatar_url?: string
  role?: string
  phone?: string
  created_at: string
}

const patients = ref<PatientItem[]>([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const PAGE_SIZE = 20
const totalPages = computed(() => Math.ceil(total.value / PAGE_SIZE))
const visiblePages = computed(() => {
  const tp = totalPages.value
  const cur = page.value
  if (tp <= 7) return Array.from({ length: tp }, (_, i) => i + 1)
  const pages: (number | string)[] = [1]
  const start = Math.max(2, cur - 1)
  const end = Math.min(tp - 1, cur + 1)
  if (start > 2) pages.push('...')
  for (let i = start; i <= end; i++) pages.push(i)
  if (end < tp - 1) pages.push('...')
  pages.push(tp)
  return pages
})

const searchText = ref('')
const stats = ref<AdminStats | null>(null)

onShow(async () => {
  if (!userStore.isLoggedIn || !userStore.isAdmin) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  loadStats()
  await loadPatients(1)
})

onPullDownRefresh(async () => {
  loadStats()
  await loadPatients(1)
  uni.stopPullDownRefresh()
})

async function loadStats() {
  try {
    stats.value = await getAdminStats()
  } catch {
    // ignore
  }
}

async function loadPatients(p: number = 1) {
  page.value = p
  loading.value = true
  try {
    const keyword = searchText.value.trim() || undefined
    const res = await getPatients(p, PAGE_SIZE, keyword)
    patients.value = res.items
    total.value = res.total
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function goPage(p: number) {
  if (p < 1 || p > totalPages.value || p === page.value) return
  loadPatients(p)
}

function onSearch() {
  loadPatients(1)
}

function onClearSearch() {
  searchText.value = ''
  loadPatients(1)
}

function navigateToDetail(patient: PatientItem) {
  uni.navigateTo({
    url: `/pages/admin/patient-detail/patient-detail?userId=${patient.id}&nickname=${encodeURIComponent(patient.nickname)}&avatarUrl=${encodeURIComponent(patient.avatar_url || '')}`,
  })
}

function formatTime(timeStr?: string) {
  if (!timeStr) return '--'
  const normalized = /[Zz]$/.test(timeStr) || /[+-]\d{2}:\d{2}$/.test(timeStr) ? timeStr : timeStr + 'Z'
  const d = new Date(normalized)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

function getInitial(name: string) {
  return name ? name.slice(0, 1) : '患'
}
</script>

<template>
  <AdminLayout active="patients" title="患者管理">
    <view class="page">
    <!-- Stats cards -->
    <view v-if="stats" class="stats-row">
      <view class="stat-card">
        <text class="stat-num">{{ stats.patient_count }}</text>
        <text class="stat-label">患者数</text>
      </view>
      <view class="stat-card">
        <text class="stat-num">{{ stats.doctor_count }}</text>
        <text class="stat-label">医生数</text>
      </view>
    </view>

    <!-- Search bar -->
    <view class="search-bar">
      <view class="search-input-wrap">
        <SvgIcon name="search" :size="14" color="#999" class="search-icon-svg"  />
        <input
          v-model="searchText"
          class="search-input"
          placeholder="搜索患者姓名或手机号"
          confirm-type="search"
          @confirm="onSearch"
        />
        <text v-if="searchText" class="search-clear" @tap="onClearSearch">&times;</text>
      </view>
    </view>

    <!-- Loading -->
    <view v-if="loading && patients.length === 0" class="loading-state">
      <view class="loading-wrap">
        <view class="loading-spinner" />
        <text class="loading-text">加载中...</text>
      </view>
    </view>

    <!-- Empty state -->
    <view v-else-if="!loading && patients.length === 0" class="empty-state">
      <SvgIcon name="users" :size="48" color="#999"  />
      <text class="empty-title">{{ searchText ? '未找到匹配的患者' : '暂无患者数据' }}</text>
    </view>

    <!-- Patient list -->
    <template v-else>
      <view class="patient-list">
        <view class="list-header">
          <text class="list-header-text">共 {{ total }} 名患者</text>
        </view>

        <view
          v-for="patient in patients"
          :key="patient.id"
          class="patient-card"
          @tap="navigateToDetail(patient)"
        >
          <view class="avatar-wrap">
            <image
              v-if="patient.avatar_url"
              class="avatar-img"
              :src="patient.avatar_url"
              mode="aspectFill"
            />
            <view v-else class="avatar-placeholder">
              <text class="avatar-text">{{ getInitial(patient.nickname) }}</text>
            </view>
          </view>

          <view class="patient-info">
            <view class="patient-name-row">
              <text class="patient-name">{{ patient.nickname }}</text>
              <text class="patient-time">注册于 {{ formatTime(patient.created_at) }}</text>
            </view>
            <text v-if="patient.phone" class="patient-phone">{{ patient.phone }}</text>
          </view>

          <SvgIcon name="chevron-right" :size="20" color="#999" />
        </view>
      </view>

      <!-- Pagination -->
      <view v-if="totalPages > 1" class="pagination">
        <view :class="['page-btn', page <= 1 ? 'page-btn-disabled' : '']" @tap="goPage(page - 1)">
          <text class="page-btn-text">&lt;</text>
        </view>
        <template v-for="(p, idx) in visiblePages" :key="idx">
          <text v-if="p === '...'" class="page-ellipsis">...</text>
          <view v-else :class="['page-btn', p === page ? 'page-btn-active' : '']" @tap="goPage(p as number)">
            <text :class="['page-btn-text', p === page ? 'page-btn-text-active' : '']">{{ p }}</text>
          </view>
        </template>
        <view :class="['page-btn', page >= totalPages ? 'page-btn-disabled' : '']" @tap="goPage(page + 1)">
          <text class="page-btn-text">&gt;</text>
        </view>
        <text class="page-info">共 {{ total }} 条</text>
      </view>
    </template>
    </view>
  </AdminLayout>
</template>

<style scoped lang="scss">

.page {
  height: 100%;
  background: $bg-color;
  display: flex;
  flex-direction: column;
}

.stats-row {
  display: flex;
  gap: 16rpx;
  padding: 24rpx 24rpx 0;
  background: $bg-color;
}

.stat-card {
  flex: 1;
  background: $white;
  border-radius: $radius-lg;
  padding: 24rpx 16rpx;
  text-align: center;
  box-shadow: $shadow-sm;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
}

.stat-num {
  font-size: 40rpx;
  font-weight: bold;
  color: $primary-color;
}

.stat-label {
  font-size: $font-size-xs;
  color: $text-secondary;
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

.patient-list {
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

.patient-card {
  display: flex;
  align-items: center;
  padding: 24rpx 32rpx;
  background: $white;
  margin-bottom: 2rpx;
  gap: 24rpx;

  &:active {
    background: #f8f8f8;
  }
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
  background: $primary-light;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-text {
  font-size: 40rpx;
  font-weight: bold;
  color: $primary-color;
}

.patient-info {
  flex: 1;
  overflow: hidden;
}

.patient-name-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12rpx;
}

.patient-name {
  font-size: $font-size-md;
  font-weight: bold;
  color: $text-primary;
}

.patient-time {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.patient-phone {
  font-size: $font-size-sm;
  color: $text-secondary;
}

.card-arrow {
  font-size: 40rpx;
  color: $text-placeholder;
  font-weight: 300;
  flex-shrink: 0;
}

/* ── Pagination ── */
.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 16px 20px;
  background: $white;
  border-top: 1px solid $border-color;
  flex-shrink: 0;
}

.page-btn {
  min-width: 32px;
  height: 32px;
  border-radius: 6px;
  background: #f8fafc;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  padding: 0 6px;
  transition: all 0.15s;

  &:hover { background: #eef4ff; }
}

.page-btn-active {
  background: $primary-color;

  &:hover { background: $primary-color; }
}

.page-btn-disabled {
  opacity: 0.35;
  pointer-events: none;
}

.page-btn-text {
  font-size: 13px;
  color: $text-secondary;
}

.page-btn-text-active {
  color: $white;
  font-weight: 600;
}

.page-ellipsis {
  font-size: 13px;
  color: $text-placeholder;
  padding: 0 2px;
}

.page-info {
  font-size: 12px;
  color: $text-placeholder;
  margin-left: 10px;
}
</style>
