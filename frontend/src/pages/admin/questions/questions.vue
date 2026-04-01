<script setup lang="ts">
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import AdminLayout from '../../../components/AdminLayout.vue'
import { useUserStore } from '../../../stores/user'
import {
  getAdminQuestions,
  createQuestion,
  updateQuestion,
  deleteQuestion,
  batchDeleteQuestions,
  clearAllQuestions,
  aiGenerateQuestions,
  type SuggestedQuestion,
} from '../../../api/suggested-question'
import SvgIcon from '../../../components/SvgIcon.vue'

const userStore = useUserStore()

const questions = ref<SuggestedQuestion[]>([])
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

// Multi-select
const selectedIds = ref<Set<number>>(new Set())
const isAllSelected = computed(() => questions.value.length > 0 && selectedIds.value.size === questions.value.length)
const hasSelection = computed(() => selectedIds.value.size > 0)

function toggleSelect(id: number) {
  const s = new Set(selectedIds.value)
  if (s.has(id)) s.delete(id)
  else s.add(id)
  selectedIds.value = s
}

function toggleSelectAll() {
  if (isAllSelected.value) {
    selectedIds.value = new Set()
  } else {
    selectedIds.value = new Set(questions.value.map(q => q.id))
  }
}

// Add/Edit modal
const showModal = ref(false)
const modalMode = ref<'add' | 'edit'>('add')
const modalForm = ref({ id: 0, content: '', is_active: true, sort_order: 0 })
const modalLoading = ref(false)

// AI generate
const aiLoading = ref(false)

onShow(async () => {
  if (!userStore.isLoggedIn || !userStore.isAdmin) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  await loadQuestions(1)
})

async function loadQuestions(p: number = 1) {
  page.value = p
  selectedIds.value = new Set()
  loading.value = true
  try {
    const res = await getAdminQuestions(p, PAGE_SIZE)
    questions.value = res.items
    total.value = res.total
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function goPage(p: number) {
  if (p < 1 || p > totalPages.value || p === page.value) return
  loadQuestions(p)
}

function openAddModal() {
  modalMode.value = 'add'
  modalForm.value = { id: 0, content: '', is_active: true, sort_order: 0 }
  showModal.value = true
}

function openEditModal(q: SuggestedQuestion) {
  modalMode.value = 'edit'
  modalForm.value = { id: q.id, content: q.content, is_active: q.is_active, sort_order: q.sort_order }
  showModal.value = true
}

function closeModal() {
  showModal.value = false
}

async function handleSubmit() {
  if (!modalForm.value.content.trim()) {
    uni.showToast({ title: '请输入问题内容', icon: 'none' })
    return
  }
  if (modalLoading.value) return
  modalLoading.value = true
  try {
    if (modalMode.value === 'add') {
      await createQuestion({
        content: modalForm.value.content.trim(),
        is_active: modalForm.value.is_active,
        sort_order: modalForm.value.sort_order,
      })
      uni.showToast({ title: '添加成功', icon: 'success' })
    } else {
      await updateQuestion(modalForm.value.id, {
        content: modalForm.value.content.trim(),
        is_active: modalForm.value.is_active,
        sort_order: modalForm.value.sort_order,
      })
      uni.showToast({ title: '保存成功', icon: 'success' })
    }
    closeModal()
    await loadQuestions(1)
  } catch (err: any) {
    uni.showToast({ title: err.message || '操作失败', icon: 'none' })
  } finally {
    modalLoading.value = false
  }
}

async function handleToggleActive(q: SuggestedQuestion) {
  const newActive = !q.is_active
  try {
    await updateQuestion(q.id, { is_active: newActive })
    q.is_active = newActive
    uni.showToast({ title: newActive ? '已启用' : '已停用', icon: 'success' })
  } catch (err: any) {
    uni.showToast({ title: err.message || '操作失败', icon: 'none' })
  }
}

function confirmDelete(q: SuggestedQuestion) {
  uni.showModal({
    title: '删除确认',
    content: `确定要删除"${q.content}"吗？`,
    confirmText: '删除',
    confirmColor: '#ee0a24',
    success: async (res) => {
      if (res.confirm) {
        try {
          await deleteQuestion(q.id)
          uni.showToast({ title: '已删除', icon: 'success' })
          await loadQuestions(1)
        } catch (err: any) {
          uni.showToast({ title: err.message || '删除失败', icon: 'none' })
        }
      }
    },
  })
}

function handleBatchDelete() {
  const count = selectedIds.value.size
  uni.showModal({
    title: '批量删除',
    content: `确定要删除选中的 ${count} 条问题吗？`,
    confirmText: '删除',
    confirmColor: '#ee0a24',
    success: async (res) => {
      if (res.confirm) {
        try {
          await batchDeleteQuestions([...selectedIds.value])
          uni.showToast({ title: `已删除 ${count} 条`, icon: 'success' })
          await loadQuestions(1)
        } catch (err: any) {
          uni.showToast({ title: err.message || '删除失败', icon: 'none' })
        }
      }
    },
  })
}

function handleClearAll() {
  uni.showModal({
    title: '一键清空',
    content: `确定要清空全部 ${total.value} 条推荐问题吗？此操作不可恢复！`,
    confirmText: '清空',
    confirmColor: '#ee0a24',
    success: async (res) => {
      if (res.confirm) {
        try {
          const result = await clearAllQuestions()
          uni.showToast({ title: `已清空 ${result.count} 条`, icon: 'success' })
          await loadQuestions(1)
        } catch (err: any) {
          uni.showToast({ title: err.message || '清空失败', icon: 'none' })
        }
      }
    },
  })
}

async function handleAIGenerate() {
  if (aiLoading.value) return
  uni.showModal({
    title: 'AI一键生成',
    content: '将使用AI生成5个推荐问题，确定继续？',
    success: async (res) => {
      if (res.confirm) {
        aiLoading.value = true
        try {
          await aiGenerateQuestions(5)
          uni.showToast({ title: '生成成功', icon: 'success' })
          await loadQuestions(1)
        } catch (err: any) {
          uni.showToast({ title: err.message || '生成失败', icon: 'none' })
        } finally {
          aiLoading.value = false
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
</script>

<template>
  <AdminLayout active="questions" title="推荐问题管理">
    <view class="page">
      <!-- Header -->
      <view class="header-bar">
        <view class="header-left">
          <text class="header-title">推荐问题列表</text>
          <text class="header-count">共 {{ total }} 条</text>
        </view>
        <view class="header-actions">
          <view class="clear-btn" @tap="handleClearAll" v-if="total > 0">
            <SvgIcon name="trash" :size="14" color="#e53935" />
            <text class="clear-btn-text">一键清空</text>
          </view>
          <view :class="['ai-btn', aiLoading ? 'ai-btn-disabled' : '']" @tap="handleAIGenerate">
            <SvgIcon name="sparkles" :size="14" color="#fff" />
            <text class="ai-btn-text">{{ aiLoading ? '生成中...' : 'AI一键生成' }}</text>
          </view>
          <view class="add-btn" @tap="openAddModal">
            <text class="add-btn-text">+ 手动添加</text>
          </view>
        </view>
      </view>

      <!-- Batch action bar -->
      <view v-if="hasSelection" class="batch-bar">
        <text class="batch-info">已选 {{ selectedIds.size }} 条</text>
        <view class="batch-delete-btn" @tap="handleBatchDelete">
          <SvgIcon name="trash" :size="14" color="#fff" />
          <text class="batch-delete-text">批量删除</text>
        </view>
        <text class="batch-cancel" @tap="selectedIds = new Set()">取消选择</text>
      </view>

      <!-- Loading -->
      <view v-if="loading && questions.length === 0" class="loading-state">
        <view class="loading-wrap">
          <view class="loading-spinner" />
          <text class="loading-text">加载中...</text>
        </view>
      </view>

      <!-- Empty -->
      <view v-else-if="!loading && questions.length === 0" class="empty-state">
        <SvgIcon name="help-circle" :size="48" color="#999" />
        <text class="empty-title">暂无推荐问题</text>
        <text class="empty-desc">点击"手动添加"或"AI一键生成"来创建</text>
      </view>

      <!-- Table -->
      <template v-else>
        <view class="table-head">
          <view class="th th-check" @tap="toggleSelectAll">
            <view :class="['checkbox-icon', isAllSelected ? 'checkbox-checked' : '']" />
          </view>
          <text class="th th-content">问题内容</text>
          <text class="th th-order">排序</text>
          <text class="th th-status">状态</text>
          <text class="th th-time">创建时间</text>
          <text class="th th-actions">操作</text>
        </view>
        <view class="table-body">
          <view v-for="q in questions" :key="q.id" class="table-row">
            <view class="td td-check" @tap="toggleSelect(q.id)">
              <view :class="['checkbox-icon', selectedIds.has(q.id) ? 'checkbox-checked' : '']" />
            </view>
            <text class="td td-content">{{ q.content }}</text>
            <text class="td td-order">{{ q.sort_order }}</text>
            <view class="td td-status">
              <view :class="['badge', q.is_active ? 'badge-active' : 'badge-inactive']">
                <text class="badge-text">{{ q.is_active ? '已启用' : '已停用' }}</text>
              </view>
            </view>
            <text class="td td-time">{{ formatTime(q.created_at) }}</text>
            <view class="td td-actions">
              <switch :checked="q.is_active" :color="'#4caf50'" class="mini-switch" @change="handleToggleActive(q)" />
              <text class="action-link" @tap="openEditModal(q)">编辑</text>
              <text class="action-link action-danger" @tap="confirmDelete(q)">删除</text>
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

      <!-- Add/Edit Modal -->
      <view v-if="showModal" class="modal-mask" @tap.self="closeModal">
        <view class="modal-card">
          <view class="modal-header">
            <text class="modal-title">{{ modalMode === 'add' ? '添加推荐问题' : '编辑推荐问题' }}</text>
            <view class="modal-close" @tap="closeModal">
              <SvgIcon name="x" :size="18" color="#999" />
            </view>
          </view>
          <view class="modal-body">
            <view class="form-group">
              <text class="form-label">问题内容 *</text>
              <textarea
                class="form-textarea"
                v-model="modalForm.content"
                placeholder="请输入推荐问题，建议不超过20字"
                placeholder-class="input-placeholder"
                :maxlength="512"
                :auto-height="true"
              />
            </view>
            <view class="form-row">
              <view class="form-group form-group-half">
                <text class="form-label">排序值</text>
                <input class="form-input" v-model.number="modalForm.sort_order" type="number" placeholder="0" placeholder-class="input-placeholder" />
              </view>
              <view class="form-group form-group-half">
                <text class="form-label">启用状态</text>
                <view class="switch-row">
                  <switch :checked="modalForm.is_active" :color="'#4caf50'" @change="(e: any) => modalForm.is_active = e.detail.value" />
                  <text class="switch-label">{{ modalForm.is_active ? '已启用' : '已停用' }}</text>
                </view>
              </view>
            </view>
          </view>
          <view class="modal-footer">
            <view class="cancel-btn" @tap="closeModal">
              <text class="cancel-text">取消</text>
            </view>
            <view :class="['confirm-btn', modalLoading ? 'confirm-btn-disabled' : '']" @tap="handleSubmit">
              <text class="confirm-text">{{ modalLoading ? '提交中...' : '确认' }}</text>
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

.header-actions {
  display: flex;
  gap: 10px;
}

.clear-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  border: 1px solid #e53935;
  border-radius: 8px;
  padding: 7px 14px;
  cursor: pointer;
  transition: background 0.15s;

  &:active { background: #fce4ec; }
}

.clear-btn-text {
  font-size: 13px;
  color: #e53935;
  font-weight: 600;
}

.ai-btn {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;

  &:active { opacity: 0.85; }
}

.ai-btn-disabled {
  opacity: 0.5;
  pointer-events: none;
}

.ai-btn-text {
  font-size: 13px;
  color: $white;
  font-weight: 600;
}

.add-btn {
  background: $primary-color;
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;

  &:active { opacity: 0.85; }
}

.add-btn-text {
  font-size: 13px;
  color: $white;
  font-weight: 600;
}

/* ── Batch action bar ── */
.batch-bar {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 10px 20px;
  background: #eef4ff;
  border-bottom: 1px solid #d4e4ff;
}

.batch-info {
  font-size: 13px;
  color: $primary-color;
  font-weight: 600;
}

.batch-delete-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  background: #e53935;
  border-radius: 6px;
  padding: 5px 12px;
  cursor: pointer;

  &:active { opacity: 0.85; }
}

.batch-delete-text {
  font-size: 12px;
  color: $white;
  font-weight: 600;
}

.batch-cancel {
  font-size: 13px;
  color: $text-secondary;
  cursor: pointer;

  &:hover { text-decoration: underline; }
}

/* ── Checkbox ── */
.checkbox-icon {
  width: 16px;
  height: 16px;
  border: 2px solid #d0d5dd;
  border-radius: 4px;
  transition: all 0.15s;
  cursor: pointer;
  position: relative;
}

.checkbox-checked {
  background: $primary-color;
  border-color: $primary-color;

  &::after {
    content: '';
    position: absolute;
    top: 2px;
    left: 5px;
    width: 4px;
    height: 8px;
    border: solid $white;
    border-width: 0 2px 2px 0;
    transform: rotate(45deg);
  }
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

.empty-desc {
  font-size: 13px;
  color: $text-placeholder;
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

.th-check { width: 36px; display: flex; align-items: center; cursor: pointer; }
.th-content { flex: 1; }
.th-order { width: 60px; text-align: center; }
.th-status { width: 80px; }
.th-time { width: 140px; }
.th-actions { width: 180px; text-align: right; }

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
.td-check { width: 36px; display: flex; align-items: center; }
.td-content { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.td-order { width: 60px; text-align: center; color: $text-secondary; }
.td-status { width: 80px; }
.td-time { width: 140px; color: $text-secondary; font-size: 12px; }
.td-actions { width: 180px; display: flex; align-items: center; justify-content: flex-end; gap: 10px; }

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

.badge-active { background: #e8f5e9; }
.badge-active .badge-text { color: #4caf50; }
.badge-inactive { background: #f5f5f5; }
.badge-inactive .badge-text { color: $text-placeholder; }

/* Actions */
.mini-switch {
  transform: scale(0.7);
  flex-shrink: 0;
}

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
  width: 520px;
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
}

.form-group {
  margin-bottom: 16px;
}

.form-row {
  display: flex;
  gap: 16px;
}

.form-group-half {
  flex: 1;
}

.form-label {
  font-size: 12px;
  font-weight: 600;
  color: $text-secondary;
  display: block;
  margin-bottom: 6px;
}

.form-input {
  width: 100%;
  height: 38px;
  background: #f8fafc;
  border: 1.5px solid transparent;
  border-radius: 8px;
  padding: 0 12px;
  font-size: 13px;
  color: $text-primary;
  box-sizing: border-box;
  transition: border-color 0.15s;

  &:focus {
    border-color: $primary-color;
    background: $white;
  }
}

.form-textarea {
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
  transition: border-color 0.15s;

  &:focus {
    border-color: $primary-color;
    background: $white;
  }
}

.input-placeholder {
  color: $text-placeholder;
}

.switch-row {
  display: flex;
  align-items: center;
  gap: 10px;
  height: 38px;
}

.switch-label {
  font-size: 13px;
  color: $text-secondary;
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
