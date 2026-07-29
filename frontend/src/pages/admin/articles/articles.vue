<script setup lang="ts">
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import AdminLayout from '../../../components/AdminLayout.vue'
import { useUserStore } from '../../../stores/user'
import {
  getAdminArticles,
  createAdminArticle,
  updateAdminArticle,
  deleteAdminArticle,
  approveArticle,
  rejectArticle,
  publishArticle,
  unpublishArticle,
  uploadAdminArticleImage,
  uploadAdminArticleCover,
} from '../../../api/article'
import { API_BASE_URL } from '../../../utils/constants'
import { parseArticleContent, type ContentSegment } from '../../../utils/article-content'
import SvgIcon from '../../../components/SvgIcon.vue'

const userStore = useUserStore()

const categories = ['健康管理', '健康饮食', '运动健康', '心理健康', '用药指导', '健康科普']
const statusOptions = [
  { value: '', label: '全部' },
  { value: 'pending', label: '待审核' },
  { value: 'published', label: '已发布' },
  { value: 'draft', label: '草稿' },
  { value: 'rejected', label: '已拒绝' },
]

interface ArticleItem {
  id: number
  title: string
  summary?: string
  content: string
  category: string
  cover_image_url?: string
  status: string
  author_nickname?: string
  view_count: number
  like_count: number
  created_at: string
}

const articles = ref<ArticleItem[]>([])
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
const filterStatus = ref('')
const statusFilterIndex = ref(0)

// Modal
const showModal = ref(false)
const modalTitle = ref('新建文章')
const editingId = ref<number | null>(null)
const modalForm = ref({ title: '', category: '', summary: '', content: '', coverPath: '', coverUrl: '' })
const modalCategoryIndex = ref(-1)
const modalLoading = ref(false)
const uploadingImage = ref(false)

onShow(async () => {
  if (!userStore.isLoggedIn || !userStore.isAdmin) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  await loadArticles(1)
})

async function loadArticles(p: number = 1) {
  page.value = p
  loading.value = true
  try {
    const status = filterStatus.value || undefined
    const search = searchText.value.trim() || undefined
    const res = await getAdminArticles(p, PAGE_SIZE, status, search)
    articles.value = res.items
    total.value = res.total
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function goPage(p: number) {
  if (p < 1 || p > totalPages.value || p === page.value) return
  loadArticles(p)
}

function onSearch() {
  loadArticles(1)
}

function onClearSearch() {
  searchText.value = ''
  loadArticles(1)
}

function handleStatusFilter(e: any) {
  const idx = Number(e.detail.value)
  statusFilterIndex.value = idx
  filterStatus.value = statusOptions[idx].value
  loadArticles(1)
}

function openCreateModal() {
  modalTitle.value = '新建文章'
  editingId.value = null
  modalForm.value = { title: '', category: '', summary: '', content: '', coverPath: '', coverUrl: '' }
  modalCategoryIndex.value = -1
  showModal.value = true
}

function openEditModal(article: ArticleItem) {
  modalTitle.value = '编辑文章'
  editingId.value = article.id
  modalForm.value = {
    title: article.title,
    category: article.category,
    summary: article.summary || '',
    content: article.content,
    coverPath: '',
    coverUrl: article.cover_image_url || '',
  }
  modalCategoryIndex.value = categories.indexOf(article.category)
  showModal.value = true
}

function closeModal() {
  showModal.value = false
}

function chooseCover() {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album', 'camera'],
    success: (res) => {
      modalForm.value.coverPath = res.tempFilePaths[0]
    },
  })
}

function getCoverDisplay() {
  if (modalForm.value.coverPath) return modalForm.value.coverPath
  if (modalForm.value.coverUrl) {
    if (modalForm.value.coverUrl.startsWith('http')) return modalForm.value.coverUrl
    return API_BASE_URL + modalForm.value.coverUrl
  }
  return ''
}

function handleModalCategoryChange(e: any) {
  const idx = Number(e.detail.value)
  modalCategoryIndex.value = idx
  modalForm.value.category = categories[idx]
}

async function handleModalSubmit() {
  if (!modalForm.value.title.trim()) {
    uni.showToast({ title: '请输入标题', icon: 'none' })
    return
  }
  if (!modalForm.value.category) {
    uni.showToast({ title: '请选择分类', icon: 'none' })
    return
  }
  if (!modalForm.value.content.trim()) {
    uni.showToast({ title: '请输入内容', icon: 'none' })
    return
  }
  if (modalLoading.value) return
  modalLoading.value = true
  try {
    const payload = {
      title: modalForm.value.title.trim(),
      category: modalForm.value.category,
      summary: modalForm.value.summary.trim() || undefined,
      content: modalForm.value.content.trim(),
    }
    let id = editingId.value
    if (id) {
      await updateAdminArticle(id, payload)
    } else {
      const res = await createAdminArticle(payload)
      id = res.id
    }
    if (modalForm.value.coverPath && id) {
      try {
        await uploadAdminArticleCover(id, modalForm.value.coverPath)
      } catch {
        // Cover upload failed but article saved
      }
    }
    uni.showToast({ title: editingId.value ? '保存成功' : '创建成功', icon: 'success' })
    closeModal()
    await loadArticles(1)
  } catch (err: any) {
    uni.showToast({ title: err.message || '操作失败', icon: 'none' })
  } finally {
    modalLoading.value = false
  }
}

async function handlePublish(article: ArticleItem) {
  try {
    await publishArticle(article.id)
    article.status = 'published'
    uni.showToast({ title: '已发布', icon: 'success' })
  } catch (err: any) {
    uni.showToast({ title: err.message || '操作失败', icon: 'none' })
  }
}

async function handleUnpublish(article: ArticleItem) {
  try {
    await unpublishArticle(article.id)
    article.status = 'draft'
    uni.showToast({ title: '已下架', icon: 'success' })
  } catch (err: any) {
    uni.showToast({ title: err.message || '操作失败', icon: 'none' })
  }
}

function handleApprove(article: ArticleItem) {
  uni.showModal({
    title: '审核通过',
    content: `确定要通过「${article.title}」吗？`,
    confirmText: '通过',
    success: async (res) => {
      if (res.confirm) {
        try {
          await approveArticle(article.id)
          article.status = 'published'
          uni.showToast({ title: '已通过', icon: 'success' })
        } catch (err: any) {
          uni.showToast({ title: err.message || '操作失败', icon: 'none' })
        }
      }
    },
  })
}

function handleReject(article: ArticleItem) {
  uni.showModal({
    title: '拒绝文章',
    content: `确定要拒绝「${article.title}」吗？`,
    confirmText: '拒绝',
    confirmColor: '#ee0a24',
    success: async (res) => {
      if (res.confirm) {
        try {
          await rejectArticle(article.id)
          article.status = 'rejected'
          uni.showToast({ title: '已拒绝', icon: 'success' })
        } catch (err: any) {
          uni.showToast({ title: err.message || '操作失败', icon: 'none' })
        }
      }
    },
  })
}

function confirmDelete(article: ArticleItem) {
  uni.showModal({
    title: '删除文章',
    content: `确定要删除「${article.title}」吗？`,
    confirmText: '删除',
    confirmColor: '#ee0a24',
    success: async (res) => {
      if (res.confirm) {
        try {
          await deleteAdminArticle(article.id)
          uni.showToast({ title: '已删除', icon: 'success' })
          await loadArticles(1)
        } catch (err: any) {
          uni.showToast({ title: err.message || '删除失败', icon: 'none' })
        }
      }
    },
  })
}

function getModalImageUrls(): string[] {
  const re = /^!\[image\]\((.+?)\)$/gm
  const urls: string[] = []
  let m
  while ((m = re.exec(modalForm.value.content)) !== null) {
    urls.push(m[1].startsWith('http') ? m[1] : API_BASE_URL + m[1])
  }
  return urls
}

async function ensureModalArticleSaved(): Promise<number | null> {
  if (editingId.value) return editingId.value
  if (!modalForm.value.title.trim()) modalForm.value.title = '未命名文章'
  if (!modalForm.value.category) {
    modalForm.value.category = categories[0]
    modalCategoryIndex.value = 0
  }
  try {
    const res = await createAdminArticle({
      title: modalForm.value.title.trim(),
      category: modalForm.value.category,
      summary: modalForm.value.summary.trim() || undefined,
      content: modalForm.value.content.trim() || ' ',
    })
    editingId.value = res.id
    modalTitle.value = '编辑文章'
    return res.id
  } catch {
    uni.showToast({ title: '自动保存失败', icon: 'none' })
    return null
  }
}

async function handleInsertImage() {
  if (uploadingImage.value) return
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album', 'camera'],
    success: async (res) => {
      const tempPath = res.tempFilePaths[0]
      uploadingImage.value = true
      try {
        const id = await ensureModalArticleSaved()
        if (!id) return
        const result = await uploadAdminArticleImage(id, tempPath)
        const marker = `\n![image](${result.url})\n`
        modalForm.value.content = modalForm.value.content + marker
        uni.showToast({ title: '图片已插入', icon: 'success' })
      } catch {
        uni.showToast({ title: '图片上传失败', icon: 'none' })
      } finally {
        uploadingImage.value = false
      }
    },
  })
}

function getStatusText(status: string) {
  const map: Record<string, string> = { draft: '草稿', pending: '待审核', published: '已发布', rejected: '已拒绝' }
  return map[status] || status
}

function getStatusClass(status: string) {
  return `status-${status}`
}

function formatTime(timeStr?: string) {
  if (!timeStr) return '--'
  const normalized = /[Zz]$/.test(timeStr) || /[+-]\d{2}:\d{2}$/.test(timeStr) ? timeStr : timeStr + 'Z'
  const d = new Date(normalized)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

// Preview
const showPreview = ref(false)
const previewArticle = ref<ArticleItem | null>(null)
const previewSegments = ref<ContentSegment[]>([])

function openPreview(article: ArticleItem) {
  previewArticle.value = article
  previewSegments.value = parseArticleContent(article.content)
  showPreview.value = true
}

function closePreview() {
  showPreview.value = false
}

function resolveUrl(url: string) {
  if (url.startsWith('http')) return url
  return API_BASE_URL + url
}
</script>

<template>
  <AdminLayout active="articles" title="文章管理">
    <view class="page">
      <!-- Header bar -->
      <view class="header-bar">
        <view class="header-left">
          <view class="search-input-wrap">
            <input
              v-model="searchText"
              class="search-input"
              placeholder="搜索文章标题"
              confirm-type="search"
              @confirm="onSearch"
            />
            <text v-if="searchText" class="search-clear" @tap="onClearSearch">&times;</text>
          </view>
          <picker :range="statusOptions" range-key="label" :value="statusFilterIndex" @change="handleStatusFilter">
            <view class="filter-btn">
              <text class="filter-text">{{ statusOptions[statusFilterIndex].label }}</text>
              <text class="filter-arrow">&#9662;</text>
            </view>
          </picker>
          <text class="header-count">共 {{ total }} 篇</text>
        </view>
        <view class="add-btn" @tap="openCreateModal">
          <text class="add-btn-text">+ 新建文章</text>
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
        <SvgIcon name="book-open" :size="48" color="#999" />
        <text class="empty-title">暂无文章</text>
      </view>

      <!-- Table -->
      <template v-else>
        <view class="table-head">
          <text class="th th-title">标题</text>
          <text class="th th-category">分类</text>
          <text class="th th-author">作者</text>
          <text class="th th-status">状态</text>
          <text class="th th-views">阅读</text>
          <text class="th th-time">时间</text>
          <text class="th th-actions">操作</text>
        </view>
        <view class="table-body">
          <view v-for="article in articles" :key="article.id" class="table-row">
            <text class="td td-title">{{ article.title }}</text>
            <view class="td td-category">
              <text class="category-tag">{{ article.category }}</text>
            </view>
            <text class="td td-author">{{ article.author_nickname || '--' }}</text>
            <view class="td td-status">
              <view :class="['status-badge', getStatusClass(article.status)]">
                <text class="status-text">{{ getStatusText(article.status) }}</text>
              </view>
            </view>
            <text class="td td-views">{{ article.view_count }}</text>
            <text class="td td-time">{{ formatTime(article.created_at) }}</text>
            <view class="td td-actions">
              <text
                v-if="article.status === 'published'"
                class="action-link action-warning"
                @tap="handleUnpublish(article)"
              >下架</text>
              <text
                v-else-if="article.status !== 'pending'"
                class="action-link action-success"
                @tap="handlePublish(article)"
              >发布</text>
              <text
                v-if="article.status === 'pending'"
                class="action-link action-success"
                @tap="handleApprove(article)"
              >通过</text>
              <text
                v-if="article.status === 'pending'"
                class="action-link action-danger"
                @tap="handleReject(article)"
              >拒绝</text>
              <text class="action-link action-preview" @tap="openPreview(article)">预览</text>
              <text class="action-link" @tap="openEditModal(article)">编辑</text>
              <text class="action-link action-danger" @tap="confirmDelete(article)">删除</text>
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
            <view v-else :class="['page-btn', p === page ? 'page-btn-active' : '']" @tap="goPage(p as number)">
              <text :class="['page-btn-text', p === page ? 'page-btn-text-active' : '']">{{ p }}</text>
            </view>
          </template>
          <view :class="['page-btn', page >= totalPages ? 'page-btn-disabled' : '']" @tap="goPage(page + 1)">
            <text class="page-btn-text">&gt;</text>
          </view>
          <text class="page-info">共 {{ total }} 篇</text>
        </view>
      </template>

      <!-- Create/Edit Modal -->
      <view v-if="showModal" class="modal-mask" @tap.self="closeModal">
        <view class="modal-card">
          <view class="modal-header">
            <text class="modal-title">{{ modalTitle }}</text>
            <view class="modal-close" @tap="closeModal">
              <text class="close-icon">&times;</text>
            </view>
          </view>

          <scroll-view class="modal-body" scroll-y>
            <view class="modal-top-row">
              <view class="cover-picker" @tap="chooseCover">
                <image v-if="getCoverDisplay()" class="cover-preview" :src="getCoverDisplay()" mode="aspectFill" />
                <view v-else class="cover-placeholder">
                  <SvgIcon name="image" :size="24" color="#ccc" />
                  <text class="cover-tip">添加封面</text>
                </view>
              </view>
              <view class="modal-top-fields">
                <input
                  v-model="modalForm.title"
                  class="title-input"
                  placeholder="请输入文章标题"
                  placeholder-class="input-placeholder"
                  :maxlength="100"
                />
                <picker :range="categories" :value="modalCategoryIndex" @change="handleModalCategoryChange">
                  <view class="category-select">
                    <text :class="['category-select-text', !modalForm.category ? 'picker-placeholder' : '']">{{ modalForm.category || '选择分类' }}</text>
                    <text class="picker-arrow">&#9662;</text>
                  </view>
                </picker>
              </view>
            </view>

            <view class="form-section">
              <text class="section-label">摘要</text>
              <textarea
                v-model="modalForm.summary"
                class="form-textarea"
                placeholder="简要描述文章内容（选填）"
                placeholder-class="input-placeholder"
                :maxlength="200"
                :auto-height="true"
              />
            </view>

            <view class="form-section">
              <view class="section-header">
                <text class="section-label">正文</text>
                <view :class="['insert-image-btn', uploadingImage ? 'insert-image-btn-disabled' : '']" @tap="handleInsertImage">
                  <SvgIcon name="image" :size="12" color="#1a6dfa" />
                  <text class="insert-image-text">{{ uploadingImage ? '上传中...' : '插入图片' }}</text>
                </view>
              </view>
              <textarea
                v-model="modalForm.content"
                class="form-textarea content-textarea"
                placeholder="请输入文章正文内容..."
                placeholder-class="input-placeholder"
                :maxlength="50000"
              />
              <scroll-view v-if="getModalImageUrls().length" class="image-strip" scroll-x :show-scrollbar="false">
                <view class="image-strip-inner">
                  <image
                    v-for="(url, idx) in getModalImageUrls()"
                    :key="idx"
                    class="image-thumb"
                    :src="url"
                    mode="aspectFill"
                  />
                </view>
              </scroll-view>
            </view>
          </scroll-view>

          <view class="modal-footer">
            <view class="cancel-btn" @tap="closeModal">
              <text class="cancel-text">取消</text>
            </view>
            <view :class="['confirm-btn', modalLoading ? 'confirm-btn-disabled' : '']" @tap="handleModalSubmit">
              <text class="confirm-text">{{ modalLoading ? '保存中...' : '保存文章' }}</text>
            </view>
          </view>
        </view>
      </view>
      <!-- Preview Modal -->
      <view v-if="showPreview && previewArticle" class="modal-mask" @tap.self="closePreview">
        <view class="preview-card">
          <view class="modal-header">
            <text class="modal-title">文章预览</text>
            <view class="modal-close" @tap="closePreview">
              <text class="close-icon">&times;</text>
            </view>
          </view>
          <scroll-view class="preview-body" scroll-y>
            <!-- Meta -->
            <view class="preview-meta">
              <text class="category-tag">{{ previewArticle.category }}</text>
              <view :class="['status-badge', getStatusClass(previewArticle.status)]">
                <text class="status-text">{{ getStatusText(previewArticle.status) }}</text>
              </view>
              <text class="preview-author">{{ previewArticle.author_nickname || '管理员' }}</text>
              <text class="preview-date">{{ formatTime(previewArticle.created_at) }}</text>
            </view>
            <!-- Title -->
            <text class="preview-title">{{ previewArticle.title }}</text>
            <!-- Summary -->
            <text v-if="previewArticle.summary" class="preview-summary">{{ previewArticle.summary }}</text>
            <!-- Content -->
            <view class="preview-content">
              <template v-for="(seg, idx) in previewSegments" :key="idx">
                <text v-if="seg.type === 'text'" class="preview-text">{{ seg.value }}</text>
                <image
                  v-else-if="seg.type === 'image'"
                  class="preview-image"
                  :src="resolveUrl(seg.value)"
                  mode="widthFix"
                  @tap="uni.previewImage({ urls: [resolveUrl(seg.value)], current: resolveUrl(seg.value) })"
                />
              </template>
            </view>
            <!-- Stats -->
            <view class="preview-stats">
              <text class="preview-stat-item">阅读 {{ previewArticle.view_count }}</text>
              <text class="preview-stat-item">点赞 {{ previewArticle.like_count }}</text>
            </view>
          </scroll-view>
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
  gap: 16px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
}

.header-count {
  font-size: 13px;
  color: $text-placeholder;
  white-space: nowrap;
}

.search-input-wrap {
  display: flex;
  align-items: center;
  background: $bg-color;
  border-radius: 8px;
  padding: 0 12px;
  height: 36px;
  flex: 1;
  max-width: 260px;
}

.search-input {
  flex: 1;
  font-size: 14px;
  color: $text-primary;
  height: 36px;
}

.search-clear {
  font-size: 18px;
  color: $text-placeholder;
  padding: 0 4px;
  cursor: pointer;
}

.filter-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  background: $bg-color;
  border-radius: 8px;
  padding: 0 12px;
  height: 36px;
  cursor: pointer;
}

.filter-text {
  font-size: 13px;
  color: $text-secondary;
}

.filter-arrow {
  font-size: 12px;
  color: $text-placeholder;
}

.add-btn {
  background: $primary-color;
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;
  flex-shrink: 0;

  &:active { opacity: 0.85; }
}

.add-btn-text {
  font-size: 13px;
  color: $white;
  font-weight: bold;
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
  gap: 12px;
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

.th-title { flex: 1; min-width: 0; }
.th-category { width: 80px; }
.th-author { width: 80px; }
.th-status { width: 70px; }
.th-views { width: 50px; text-align: center; }
.th-time { width: 90px; }
.th-actions { width: 230px; text-align: right; }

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
.td-title { flex: 1; min-width: 0; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.td-category { width: 80px; }
.td-author { width: 80px; color: $text-secondary; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.td-status { width: 70px; }
.td-views { width: 50px; text-align: center; color: $text-secondary; }
.td-time { width: 90px; color: $text-secondary; font-size: 12px; }
.td-actions { width: 230px; display: flex; align-items: center; justify-content: flex-end; gap: 10px; }

/* Category tag */
.category-tag {
  font-size: 11px;
  color: $primary-color;
  background: #eef4ff;
  border-radius: 4px;
  padding: 1px 8px;
  white-space: nowrap;
}

/* Status badge */
.status-badge {
  border-radius: 4px;
  padding: 1px 8px;
  display: inline-flex;
}

.status-text { font-size: 11px; font-weight: 500; }
.status-draft { background: #f5f5f5; }
.status-draft .status-text { color: #9e9e9e; }
.status-pending { background: #fff3e0; }
.status-pending .status-text { color: #f57c00; }
.status-published { background: #e8f5e9; }
.status-published .status-text { color: #4caf50; }
.status-rejected { background: #fce4ec; }
.status-rejected .status-text { color: #e53935; }

/* Actions */
.action-link {
  font-size: 13px;
  color: $primary-color;
  cursor: pointer;
  white-space: nowrap;

  &:hover { text-decoration: underline; }
}

.action-preview { color: #7c3aed; }
.action-success { color: #4caf50; }
.action-warning { color: #f57c00; }
.action-danger { color: #e53935; }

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
  width: 640px;
  max-height: 85vh;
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
  padding: 20px 24px;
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

.close-icon {
  font-size: 22px;
  color: #999;
  line-height: 1;
}

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}

.modal-top-row {
  display: flex;
  gap: 20px;
  margin-bottom: 24px;
}

.cover-picker {
  width: 200px;
  height: 134px;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  flex-shrink: 0;
  transition: opacity 0.15s;

  &:hover { opacity: 0.85; }
}

.cover-preview {
  width: 200px;
  height: 134px;
}

.cover-placeholder {
  width: 200px;
  height: 134px;
  background: #f8fafc;
  border: 1.5px dashed #d4d8e0;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
}

.cover-tip {
  font-size: 12px;
  color: $text-placeholder;
}

.modal-top-fields {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 12px;
  justify-content: center;
}

.title-input {
  width: 100%;
  height: 44px;
  background: #f8fafc;
  border: 1.5px solid transparent;
  border-radius: 10px;
  padding: 0 14px;
  font-size: 15px;
  font-weight: 600;
  color: $text-primary;
  box-sizing: border-box;
  transition: border-color 0.15s;

  &:focus {
    border-color: $primary-color;
    background: $white;
  }
}

.category-select {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 40px;
  background: #f8fafc;
  border: 1.5px solid transparent;
  border-radius: 10px;
  padding: 0 14px;
  cursor: pointer;
  transition: border-color 0.15s;

  &:hover { border-color: #d4d8e0; }
}

.category-select-text {
  font-size: 14px;
  color: $text-primary;
}

.picker-placeholder { color: $text-placeholder; }

.picker-arrow {
  font-size: 12px;
  color: $text-placeholder;
  margin-left: 4px;
}

.form-section {
  margin-bottom: 20px;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.section-label {
  font-size: 13px;
  font-weight: 600;
  color: $text-secondary;
  display: block;
  margin-bottom: 8px;
}

.section-header .section-label {
  margin-bottom: 0;
}

.insert-image-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px 12px;
  border-radius: 8px;
  background: #eef4ff;
  cursor: pointer;
  transition: background 0.15s;

  &:hover { background: #ddeaff; }
}

.insert-image-btn-disabled {
  opacity: 0.5;
  pointer-events: none;
}

.insert-image-text {
  font-size: 12px;
  color: $primary-color;
  font-weight: 600;
}

.input-placeholder {
  color: $text-placeholder;
}

.form-textarea {
  width: 100%;
  min-height: 72px;
  background: #f8fafc;
  border: 1.5px solid transparent;
  border-radius: 10px;
  padding: 12px 14px;
  font-size: 14px;
  color: $text-primary;
  box-sizing: border-box;
  line-height: 1.7;
  transition: border-color 0.15s;

  &:focus {
    border-color: $primary-color;
    background: $white;
  }
}

.content-textarea {
  min-height: 240px;
  height: 240px;
}

.image-strip {
  margin-top: 10px;
  white-space: nowrap;
}

.image-strip-inner {
  display: inline-flex;
  gap: 8px;
}

.image-thumb {
  width: 56px;
  height: 56px;
  border-radius: 8px;
  flex-shrink: 0;
}

/* Modal footer */
.modal-footer {
  display: flex;
  gap: 12px;
  padding: 16px 24px;
  border-top: 1px solid $border-color;
  flex-shrink: 0;
}

.cancel-btn {
  flex: 1;
  height: 42px;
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
  height: 42px;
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

/* ══════════════════════════════════════ */
/* ── Preview Modal ── */
/* ══════════════════════════════════════ */
.preview-card {
  width: 560px;
  max-height: 88vh;
  background: $white;
  border-radius: 16px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
}

.preview-body {
  flex: 1;
  overflow-y: auto;
  padding: 0 28px 28px;
}

.preview-meta {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 14px;
  flex-wrap: wrap;
}

.preview-author {
  font-size: 12px;
  color: $text-secondary;
}

.preview-date {
  font-size: 12px;
  color: $text-placeholder;
}

.preview-title {
  display: block;
  font-size: 20px;
  font-weight: 700;
  color: $text-primary;
  line-height: 1.5;
  margin-bottom: 12px;
}

.preview-summary {
  display: block;
  font-size: 14px;
  color: $text-secondary;
  line-height: 1.7;
  margin-bottom: 20px;
  padding: 12px 16px;
  background: #f8fafc;
  border-radius: 10px;
  border-left: 3px solid $primary-color;
}

.preview-content {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.preview-text {
  font-size: 15px;
  color: $text-primary;
  line-height: 1.9;
  white-space: pre-wrap;
  word-break: break-all;
}

.preview-image {
  width: 100%;
  border-radius: 10px;
  margin: 8px 0;
  cursor: pointer;
}

.preview-stats {
  display: flex;
  gap: 20px;
  margin-top: 24px;
  padding-top: 16px;
  border-top: 1px solid $border-color;
}

.preview-stat-item {
  font-size: 12px;
  color: $text-placeholder;
}
</style>
