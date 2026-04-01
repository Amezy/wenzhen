<script setup lang="ts">
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import AdminLayout from '../../../components/AdminLayout.vue'
import SvgIcon from '../../../components/SvgIcon.vue'
import { useUserStore } from '../../../stores/user'
import {
  getAdminFeedbacks,
  updateAdminFeedback,
  deleteAdminFeedback,
  type FeedbackItem,
} from '../../../api/feedback'
import { API_BASE_URL } from '../../../utils/constants'

const userStore = useUserStore()

const feedbacks = ref<FeedbackItem[]>([])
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

// Filters
const filterStatus = ref('')
const filterCategory = ref('')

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

const statusColors: Record<string, string> = {
  pending: '#f59e0b',
  processing: '#3b82f6',
  resolved: '#22c55e',
  closed: '#94a3b8',
}

// Detail modal
const showDetail = ref(false)
const detailItem = ref<FeedbackItem | null>(null)
const replyText = ref('')
const replyStatus = ref('')
const updating = ref(false)

onShow(async () => {
  if (!userStore.isLoggedIn || !userStore.isAdmin) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  await loadFeedbacks(1)
})

async function loadFeedbacks(p: number = 1) {
  page.value = p
  loading.value = true
  try {
    const res = await getAdminFeedbacks(
      p,
      PAGE_SIZE,
      filterStatus.value || undefined,
      filterCategory.value || undefined,
    )
    feedbacks.value = res.items
    total.value = res.total
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function goPage(p: number) {
  if (p < 1 || p > totalPages.value || p === page.value) return
  loadFeedbacks(p)
}

function handleFilterChange() {
  loadFeedbacks(1)
}

function openDetail(item: FeedbackItem) {
  detailItem.value = item
  replyText.value = item.admin_reply || ''
  replyStatus.value = item.status
  showDetail.value = true
}

function closeDetail() {
  showDetail.value = false
  detailItem.value = null
}

async function handleUpdate() {
  if (!detailItem.value || updating.value) return
  updating.value = true
  try {
    const data: any = {}
    if (replyStatus.value !== detailItem.value.status) data.status = replyStatus.value
    if (replyText.value.trim() !== (detailItem.value.admin_reply || '')) data.admin_reply = replyText.value.trim()
    if (Object.keys(data).length === 0) {
      uni.showToast({ title: '无修改内容', icon: 'none' })
      updating.value = false
      return
    }
    await updateAdminFeedback(detailItem.value.id, data)
    uni.showToast({ title: '更新成功', icon: 'success' })
    closeDetail()
    await loadFeedbacks(page.value)
  } catch (err: any) {
    uni.showToast({ title: err.message || '更新失败', icon: 'none' })
  } finally {
    updating.value = false
  }
}

function confirmDelete(item: FeedbackItem) {
  uni.showModal({
    title: '删除确认',
    content: '确定要删除该反馈吗？此操作不可恢复。',
    confirmText: '删除',
    confirmColor: '#ee0a24',
    success: async (res) => {
      if (res.confirm) {
        try {
          await deleteAdminFeedback(item.id)
          uni.showToast({ title: '已删除', icon: 'success' })
          await loadFeedbacks(page.value)
        } catch (err: any) {
          uni.showToast({ title: err.message || '删除失败', icon: 'none' })
        }
      }
    },
  })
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
</script>

<template>
  <AdminLayout active="feedback" title="问题反馈">
    <view class="page">
      <!-- Header with filters -->
      <view class="header-bar">
        <view class="header-left">
          <text class="header-title">反馈列表</text>
          <text class="header-count">共 {{ total }} 条</text>
        </view>
        <view class="header-filters">
          <view class="filter-group">
            <text class="filter-label">状态：</text>
            <picker :value="0" :range="['全部', '待处理', '处理中', '已解决', '已关闭']" @change="(e: any) => { filterStatus = ['', 'pending', 'processing', 'resolved', 'closed'][e.detail.value]; handleFilterChange() }">
              <text class="filter-value">{{ filterStatus ? statusMap[filterStatus] : '全部' }}</text>
            </picker>
          </view>
          <view class="filter-group">
            <text class="filter-label">类型：</text>
            <picker :value="0" :range="['全部', '功能异常', '体验问题', '功能建议', '其他']" @change="(e: any) => { filterCategory = ['', 'bug', 'experience', 'suggestion', 'other'][e.detail.value]; handleFilterChange() }">
              <text class="filter-value">{{ filterCategory ? categoryMap[filterCategory] : '全部' }}</text>
            </picker>
          </view>
        </view>
      </view>

      <!-- Loading -->
      <view v-if="loading && feedbacks.length === 0" class="loading-state">
        <view class="loading-wrap">
          <view class="loading-spinner" />
          <text class="loading-text">加载中...</text>
        </view>
      </view>

      <!-- Empty -->
      <view v-else-if="!loading && feedbacks.length === 0" class="empty-state">
        <SvgIcon name="message-square" :size="48" color="#999" />
        <text class="empty-title">暂无反馈记录</text>
      </view>

      <!-- Table -->
      <template v-else>
        <view class="table-head">
          <text class="th th-user">用户</text>
          <text class="th th-category">类型</text>
          <text class="th th-content">内容</text>
          <text class="th th-status">状态</text>
          <text class="th th-time">时间</text>
          <text class="th th-actions">操作</text>
        </view>
        <view class="table-body">
          <view v-for="item in feedbacks" :key="item.id" class="table-row">
            <text class="td td-user">{{ item.user_nickname || `用户${item.user_id}` }}</text>
            <view class="td td-category">
              <view class="badge badge-category">
                <text class="badge-text">{{ categoryMap[item.category] || item.category }}</text>
              </view>
            </view>
            <text class="td td-content" @tap="openDetail(item)">{{ item.content }}</text>
            <view class="td td-status">
              <view class="badge" :style="{ background: statusColors[item.status] + '18' }">
                <text class="badge-text" :style="{ color: statusColors[item.status] }">{{ statusMap[item.status] || item.status }}</text>
              </view>
            </view>
            <text class="td td-time">{{ formatTime(item.created_at) }}</text>
            <view class="td td-actions">
              <text class="action-link" @tap="openDetail(item)">处理</text>
              <text class="action-link action-danger" @tap="confirmDelete(item)">删除</text>
            </view>
          </view>
        </view>

        <!-- Pagination -->
        <view v-if="totalPages > 1" class="pagination">
          <view :class="['page-btn', page <= 1 ? 'page-btn-disabled' : '']" @tap="goPage(page - 1)">
            <text class="page-btn-text">&lt;</text>
          </view>
          <template v-for="(p, idx) in visiblePages" :key="idx">
            <text v-if="p === '...'" class="page-ellipsis">...</text>
            <view
              v-else
              :class="['page-btn', p === page ? 'page-btn-active' : '']"
              @tap="goPage(p as number)"
            >
              <text :class="['page-btn-text', p === page ? 'page-btn-text-active' : '']">{{ p }}</text>
            </view>
          </template>
          <view :class="['page-btn', page >= totalPages ? 'page-btn-disabled' : '']" @tap="goPage(page + 1)">
            <text class="page-btn-text">&gt;</text>
          </view>
          <text class="page-info">共 {{ total }} 条</text>
        </view>
      </template>

      <!-- Detail / Reply Modal -->
      <view v-if="showDetail && detailItem" class="modal-mask" @tap.self="closeDetail">
        <view class="modal-card">
          <view class="modal-header">
            <text class="modal-title">反馈详情</text>
            <view class="modal-close" @tap="closeDetail">
              <SvgIcon name="x" :size="18" color="#999" />
            </view>
          </view>
          <scroll-view class="modal-body" scroll-y>
            <view class="detail-row">
              <text class="detail-label">用户</text>
              <text class="detail-value">{{ detailItem.user_nickname || `用户${detailItem.user_id}` }}</text>
            </view>
            <view class="detail-row">
              <text class="detail-label">类型</text>
              <text class="detail-value">{{ categoryMap[detailItem.category] || detailItem.category }}</text>
            </view>
            <view class="detail-row">
              <text class="detail-label">提交时间</text>
              <text class="detail-value">{{ formatTime(detailItem.created_at) }}</text>
            </view>
            <view class="detail-section">
              <text class="detail-label">反馈内容</text>
              <text class="detail-content">{{ detailItem.content }}</text>
            </view>

            <!-- Images -->
            <view v-if="parseImages(detailItem.images).length > 0" class="detail-section">
              <text class="detail-label">截图</text>
              <view class="detail-images">
                <image
                  v-for="(img, idx) in parseImages(detailItem.images)"
                  :key="idx"
                  class="detail-img"
                  :src="getImageUrl(img)"
                  mode="aspectFill"
                  @tap="previewImage(img, parseImages(detailItem.images))"
                />
              </view>
            </view>

            <!-- Status select -->
            <view class="detail-section">
              <text class="detail-label">处理状态</text>
              <view class="status-options">
                <view
                  v-for="s in ['pending', 'processing', 'resolved', 'closed']"
                  :key="s"
                  :class="['status-option', replyStatus === s ? 'status-option-active' : '']"
                  :style="replyStatus === s ? { borderColor: statusColors[s], background: statusColors[s] + '18' } : {}"
                  @tap="replyStatus = s"
                >
                  <text class="status-option-text" :style="replyStatus === s ? { color: statusColors[s] } : {}">{{ statusMap[s] }}</text>
                </view>
              </view>
            </view>

            <!-- Reply -->
            <view class="detail-section">
              <text class="detail-label">管理员回复</text>
              <textarea
                class="reply-textarea"
                v-model="replyText"
                placeholder="输入回复内容..."
                placeholder-class="input-placeholder"
                :maxlength="2000"
                :auto-height="true"
              />
            </view>
          </scroll-view>
          <view class="modal-footer">
            <view class="cancel-btn" @tap="closeDetail">
              <text class="cancel-text">取消</text>
            </view>
            <view :class="['confirm-btn', updating ? 'confirm-btn-disabled' : '']" @tap="handleUpdate">
              <text class="confirm-text">{{ updating ? '更新中...' : '更新' }}</text>
            </view>
          </view>
        </view>
      </view>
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

/* ── Header ── */
.header-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  background: $white;
  border-bottom: 1px solid $border-color;
}

.header-left {
  display: flex;
  align-items: baseline;
  gap: 10px;
}

.header-title {
  font-size: 16px;
  font-weight: 700;
  color: $text-primary;
}

.header-count {
  font-size: 13px;
  color: $text-placeholder;
}

.header-filters {
  display: flex;
  gap: 16px;
}

.filter-group {
  display: flex;
  align-items: center;
  gap: 4px;
}

.filter-label {
  font-size: 13px;
  color: $text-secondary;
}

.filter-value {
  font-size: 13px;
  color: $primary-color;
  font-weight: 500;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 6px;
  background: #f0f4ff;
}

/* ── Loading / Empty ── */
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
  gap: 12px;
}

.loading-spinner {
  width: 32px;
  height: 32px;
  border: 3px solid $border-color;
  border-top-color: $primary-color;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.loading-text {
  font-size: 13px;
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
  gap: 10px;
}

.empty-title {
  font-size: 16px;
  color: $text-secondary;
}

/* ── Table ── */
.table-head {
  display: flex;
  align-items: center;
  padding: 10px 20px;
  background: #f8fafc;
  border-bottom: 1px solid $border-color;
}

.th {
  font-size: 12px;
  font-weight: 600;
  color: $text-placeholder;
  text-transform: uppercase;
}

.th-user { width: 100px; }
.th-category { width: 80px; }
.th-content { flex: 1; }
.th-status { width: 80px; }
.th-time { width: 140px; }
.th-actions { width: 120px; text-align: right; }

.table-body {
  flex: 1;
}

.table-row {
  display: flex;
  align-items: center;
  padding: 12px 20px;
  background: $white;
  border-bottom: 1px solid #f0f0f0;
  transition: background 0.1s;

  &:hover { background: #fafbfc; }
}

.td { font-size: 13px; color: $text-primary; }
.td-user { width: 100px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.td-category { width: 80px; }
.td-content {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  cursor: pointer;
  color: $primary-color;

  &:hover { text-decoration: underline; }
}
.td-status { width: 80px; }
.td-time { width: 140px; color: $text-secondary; font-size: 12px; }
.td-actions { width: 120px; display: flex; align-items: center; justify-content: flex-end; gap: 10px; }

/* Badges */
.badge {
  border-radius: 10px;
  padding: 2px 8px;
  display: inline-flex;
}

.badge-text {
  font-size: 11px;
  font-weight: 500;
}

.badge-category {
  background: #eef4ff;
}

.badge-category .badge-text {
  color: $primary-color;
}

/* Actions */
.action-link {
  font-size: 13px;
  color: $primary-color;
  cursor: pointer;
  white-space: nowrap;

  &:hover { text-decoration: underline; }
}

.action-danger {
  color: #e53935;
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

/* ══════════════════════════════════════ */
/* ── Modal ── */
/* ══════════════════════════════════════ */
.modal-mask {
  position: fixed;
  top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(0, 0, 0, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 999;
  backdrop-filter: blur(4px);
}

.modal-card {
  width: 600px;
  max-height: 80vh;
  background: $white;
  border-radius: 16px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 18px 24px;
  border-bottom: 1px solid $border-color;
  flex-shrink: 0;
}

.modal-title {
  font-size: 17px;
  font-weight: 700;
  color: $text-primary;
}

.modal-close {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background 0.15s;

  &:hover { background: $bg-color; }
}

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: 20px 24px;
  max-height: 60vh;
}

.detail-row {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
}

.detail-label {
  font-size: 12px;
  font-weight: 600;
  color: $text-secondary;
  width: 80px;
  flex-shrink: 0;
  display: block;
}

.detail-value {
  font-size: 13px;
  color: $text-primary;
}

.detail-section {
  margin-bottom: 16px;
}

.detail-content {
  font-size: 13px;
  color: $text-primary;
  line-height: 1.6;
  margin-top: 8px;
  display: block;
  white-space: pre-wrap;
}

.detail-images {
  display: flex;
  gap: 10px;
  margin-top: 8px;
  flex-wrap: wrap;
}

.detail-img {
  width: 120px;
  height: 120px;
  border-radius: 8px;
  cursor: pointer;
}

.status-options {
  display: flex;
  gap: 8px;
  margin-top: 8px;
  flex-wrap: wrap;
}

.status-option {
  padding: 6px 14px;
  border-radius: 8px;
  border: 1.5px solid $border-color;
  cursor: pointer;
  transition: all 0.15s;
}

.status-option-active {
  font-weight: 600;
}

.status-option-text {
  font-size: 13px;
  color: $text-secondary;
}

.reply-textarea {
  width: 100%;
  min-height: 80px;
  background: #f8fafc;
  border: 1.5px solid transparent;
  border-radius: 8px;
  padding: 10px 12px;
  font-size: 13px;
  color: $text-primary;
  box-sizing: border-box;
  line-height: 1.6;
  margin-top: 8px;
  transition: border-color 0.15s;

  &:focus {
    border-color: $primary-color;
    background: $white;
  }
}

.input-placeholder {
  color: $text-placeholder;
}

/* Modal footer */
.modal-footer {
  display: flex;
  gap: 12px;
  padding: 14px 24px;
  border-top: 1px solid $border-color;
  flex-shrink: 0;
}

.cancel-btn {
  flex: 1;
  height: 40px;
  border-radius: 10px;
  background: $bg-color;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background 0.15s;

  &:hover { background: #e8eaed; }
}

.cancel-text {
  font-size: 14px;
  color: $text-secondary;
  font-weight: 500;
}

.confirm-btn {
  flex: 1.5;
  height: 40px;
  border-radius: 10px;
  background: $primary-color;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: opacity 0.15s;

  &:hover { opacity: 0.9; }
}

.confirm-btn-disabled {
  opacity: 0.5;
  pointer-events: none;
}

.confirm-text {
  font-size: 14px;
  font-weight: 600;
  color: $white;
}
</style>
