<script setup lang="ts">
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { useUserStore } from '@shared/stores/user'
import {
  getDoctorArticleDetail,
  createDoctorArticle,
  updateDoctorArticle,
  deleteDoctorArticle,
  submitDoctorArticle,
  uploadArticleCover,
  uploadArticleImage,
} from '@shared/api/article'
import { API_BASE_URL } from '@shared/utils/constants'
import { extractFirstImage } from '@shared/utils/article-content'
import SvgIcon from '@shared/components/SvgIcon.vue'

const userStore = useUserStore()

const categories = ['健康管理', '健康饮食', '运动健康', '心理健康', '用药指导', '健康科普']

const articleId = ref<number | null>(null)
const isEditing = ref(false)
const articleStatus = ref('')

const form = ref({
  title: '',
  category: '',
  summary: '',
  content: '',
  coverPath: '',
  coverUrl: '',
})

const saving = ref(false)
const submitting = ref(false)
const uploadingImage = ref(false)
const categoryIndex = ref(-1)

onLoad(async (options: any) => {
  if (!userStore.isLoggedIn || !userStore.isDoctor) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  const id = Number(options?.id)
  if (id) {
    articleId.value = id
    isEditing.value = true
    await loadArticle(id)
  }
})

async function loadArticle(id: number) {
  try {
    const data = await getDoctorArticleDetail(id)
    form.value.title = data.title || ''
    form.value.category = data.category || ''
    form.value.summary = data.summary || ''
    form.value.content = data.content || ''
    form.value.coverUrl = data.cover_image_url || ''
    articleStatus.value = data.status || ''
    categoryIndex.value = categories.indexOf(data.category)
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  }
}

function handleCategoryChange(e: any) {
  const idx = Number(e.detail.value)
  categoryIndex.value = idx
  form.value.category = categories[idx]
}

function chooseCover() {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album', 'camera'],
    success: (res) => {
      form.value.coverPath = res.tempFilePaths[0]
    },
  })
}

function getCoverDisplay() {
  if (form.value.coverPath) return form.value.coverPath
  if (form.value.coverUrl) {
    if (form.value.coverUrl.startsWith('http')) return form.value.coverUrl
    return API_BASE_URL + form.value.coverUrl
  }
  return ''
}

function validate(): boolean {
  if (!form.value.title.trim()) {
    uni.showToast({ title: '请输入标题', icon: 'none' })
    return false
  }
  if (!form.value.category) {
    uni.showToast({ title: '请选择分类', icon: 'none' })
    return false
  }
  if (!form.value.content.trim()) {
    uni.showToast({ title: '请输入内容', icon: 'none' })
    return false
  }
  return true
}

async function handleSaveDraft() {
  if (!validate()) return
  if (saving.value) return
  saving.value = true
  try {
    const payload = {
      title: form.value.title.trim(),
      category: form.value.category,
      summary: form.value.summary.trim() || undefined,
      content: form.value.content.trim(),
      status: 'draft',
    }
    let id = articleId.value
    if (isEditing.value && id) {
      await updateDoctorArticle(id, payload)
    } else {
      const res = await createDoctorArticle(payload)
      id = res.id
      articleId.value = id
      isEditing.value = true
    }
    // Upload cover if new image selected
    if (form.value.coverPath && id) {
      try {
        const coverRes = await uploadArticleCover(id, form.value.coverPath)
        form.value.coverUrl = coverRes.cover_image_url || ''
        form.value.coverPath = ''
      } catch {
        // Cover upload failed but article saved
      }
    }
    articleStatus.value = 'draft'
    uni.showToast({ title: '已保存草稿', icon: 'success' })
  } catch (err: any) {
    uni.showToast({ title: err.message || '保存失败', icon: 'none' })
  } finally {
    saving.value = false
  }
}

async function handleSubmit() {
  if (!validate()) return
  if (submitting.value) return
  submitting.value = true
  try {
    const payload = {
      title: form.value.title.trim(),
      category: form.value.category,
      summary: form.value.summary.trim() || undefined,
      content: form.value.content.trim(),
    }
    let id = articleId.value
    if (isEditing.value && id) {
      await updateDoctorArticle(id, payload)
    } else {
      const res = await createDoctorArticle(payload)
      id = res.id
      articleId.value = id
      isEditing.value = true
    }
    // Upload cover if new image selected
    if (form.value.coverPath && id) {
      try {
        const coverRes = await uploadArticleCover(id, form.value.coverPath)
        form.value.coverUrl = coverRes.cover_image_url || ''
        form.value.coverPath = ''
      } catch {
        // Cover upload failed but article saved
      }
    }
    // Submit for review
    if (id) {
      await submitDoctorArticle(id)
    }
    articleStatus.value = 'pending'
    uni.showToast({ title: '已提交审核', icon: 'success' })
    setTimeout(() => {
      uni.navigateBack()
    }, 1200)
  } catch (err: any) {
    uni.showToast({ title: err.message || '提交失败', icon: 'none' })
  } finally {
    submitting.value = false
  }
}

function getContentImageUrls(): string[] {
  const re = /^!\[image\]\((.+?)\)$/gm
  const urls: string[] = []
  let m
  while ((m = re.exec(form.value.content)) !== null) {
    urls.push(m[1].startsWith('http') ? m[1] : API_BASE_URL + m[1])
  }
  return urls
}

async function ensureArticleSaved(): Promise<number | null> {
  if (articleId.value) return articleId.value
  // Auto-save as draft first
  if (!form.value.title.trim()) {
    form.value.title = '未命名文章'
  }
  if (!form.value.category) {
    form.value.category = categories[0]
    categoryIndex.value = 0
  }
  try {
    const res = await createDoctorArticle({
      title: form.value.title.trim(),
      category: form.value.category,
      summary: form.value.summary.trim() || undefined,
      content: form.value.content.trim() || ' ',
    })
    articleId.value = res.id
    isEditing.value = true
    articleStatus.value = 'draft'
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
        const id = await ensureArticleSaved()
        if (!id) return
        const result = await uploadArticleImage(id, tempPath)
        const marker = `\n![image](${result.url})\n`
        form.value.content = form.value.content + marker
        uni.showToast({ title: '图片已插入', icon: 'success' })
      } catch {
        uni.showToast({ title: '图片上传失败', icon: 'none' })
      } finally {
        uploadingImage.value = false
      }
    },
  })
}

function handleDelete() {
  if (!articleId.value) return
  uni.showModal({
    title: '删除文章',
    content: '确定要删除这篇文章吗？',
    confirmText: '删除',
    confirmColor: '#ee0a24',
    success: async (res) => {
      if (res.confirm && articleId.value) {
        try {
          await deleteDoctorArticle(articleId.value)
          uni.showToast({ title: '已删除', icon: 'success' })
          setTimeout(() => uni.navigateBack(), 1000)
        } catch (err: any) {
          uni.showToast({ title: err.message || '删除失败', icon: 'none' })
        }
      }
    },
  })
}
</script>

<template>
  <view class="page">
    <scroll-view class="scroll" scroll-y>
      <!-- Rejection notice -->
      <view v-if="articleStatus === 'rejected'" class="reject-notice">
        <view class="reject-content">
          <SvgIcon name="alert-triangle" :size="16" color="#e65100"  />
          <text class="reject-text">该文章审核未通过，请修改后重新提交</text>
        </view>
      </view>

      <!-- Form -->
      <view class="form">
        <view class="form-group">
          <text class="form-label">标题</text>
          <input
            v-model="form.title"
            class="form-input"
            placeholder="请输入文章标题"
            placeholder-class="input-placeholder"
            :maxlength="100"
          />
        </view>

        <view class="form-group">
          <text class="form-label">分类</text>
          <picker :range="categories" :value="categoryIndex" @change="handleCategoryChange">
            <view class="form-input picker-display">
              <text :class="['picker-text', !form.category ? 'picker-placeholder' : '']">
                {{ form.category || '请选择分类' }}
              </text>
              <text class="picker-arrow">&#9662;</text>
            </view>
          </picker>
        </view>

        <view class="form-group">
          <text class="form-label">摘要（选填）</text>
          <textarea
            v-model="form.summary"
            class="form-textarea"
            placeholder="简要描述文章内容"
            placeholder-class="input-placeholder"
            :maxlength="200"
            :auto-height="true"
          />
        </view>

        <view class="form-group">
          <view class="form-label-row">
            <text class="form-label">正文</text>
            <view :class="['insert-image-btn', uploadingImage ? 'insert-image-btn-disabled' : '']" @tap="handleInsertImage">
              <text class="insert-image-text">{{ uploadingImage ? '上传中...' : '+ 插入图片' }}</text>
            </view>
          </view>
          <textarea
            v-model="form.content"
            class="form-textarea form-textarea-lg"
            placeholder="请输入文章正文内容"
            placeholder-class="input-placeholder"
            :maxlength="50000"
          />
          <!-- Inserted image thumbnails -->
          <scroll-view v-if="getContentImageUrls().length" class="image-strip" scroll-x :show-scrollbar="false">
            <view class="image-strip-inner">
              <image
                v-for="(url, idx) in getContentImageUrls()"
                :key="idx"
                class="image-thumb"
                :src="url"
                mode="aspectFill"
              />
            </view>
          </scroll-view>
        </view>

        <view class="form-group">
          <text class="form-label">封面图片（选填）</text>
          <view class="cover-picker" @tap="chooseCover">
            <image v-if="getCoverDisplay()" class="cover-preview" :src="getCoverDisplay()" mode="aspectFill" />
            <view v-else class="cover-placeholder">
              <text class="cover-plus">+</text>
              <text class="cover-tip">选择封面</text>
            </view>
          </view>
        </view>

        <!-- Delete option for editing -->
        <view v-if="isEditing" class="delete-area" @tap="handleDelete">
          <text class="delete-text">删除文章</text>
        </view>
      </view>
    </scroll-view>

    <!-- Bottom actions -->
    <view class="action-bar">
      <view :class="['action-btn action-draft', saving ? 'action-disabled' : '']" @tap="handleSaveDraft">
        <text class="action-draft-text">{{ saving ? '保存中...' : '保存草稿' }}</text>
      </view>
      <view :class="['action-btn action-submit', submitting ? 'action-disabled' : '']" @tap="handleSubmit">
        <text class="action-submit-text">{{ submitting ? '提交中...' : '提交审核' }}</text>
      </view>
    </view>
  </view>
</template>

<style scoped lang="scss">

.page {
  height: 100vh;
  background: $bg-color;
  display: flex;
  flex-direction: column;
}

.scroll {
  flex: 1;
}

.reject-notice {
  margin: 24rpx 24rpx 0;
  padding: 20rpx 24rpx;
  background: #fff3e0;
  border-radius: $radius-lg;
  border-left: 6rpx solid #f57c00;
}

.reject-content {
  display: flex;
  align-items: center;
  gap: 8rpx;
}

.reject-text {
  font-size: $font-size-sm;
  color: #e65100;
  line-height: 1.5;
}

.form {
  padding: 24rpx;
}

.form-group {
  margin-bottom: 28rpx;
}

.form-label-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12rpx;
}

.form-label {
  font-size: $font-size-sm;
  color: $text-secondary;
  display: block;
  font-weight: bold;
}

.form-label-row + .form-textarea {
  /* already has margin from label-row */
}

.insert-image-btn {
  padding: 6rpx 20rpx;
  border-radius: 24rpx;
  background: $primary-light;

  &:active {
    opacity: 0.85;
  }
}

.insert-image-btn-disabled {
  opacity: 0.6;
}

.insert-image-text {
  font-size: $font-size-xs;
  color: $primary-color;
  font-weight: bold;
}

.image-strip {
  margin-top: 16rpx;
  white-space: nowrap;
}

.image-strip-inner {
  display: inline-flex;
  gap: 12rpx;
}

.image-thumb {
  width: 120rpx;
  height: 120rpx;
  border-radius: $radius-lg;
  flex-shrink: 0;
}

.form-input {
  width: 100%;
  height: 88rpx;
  background: $white;
  border-radius: $radius-lg;
  padding: 0 24rpx;
  font-size: $font-size-base;
  color: $text-primary;
  box-sizing: border-box;
  box-shadow: $shadow-sm;
}

.input-placeholder {
  color: $text-placeholder;
}

.form-textarea {
  width: 100%;
  min-height: 120rpx;
  background: $white;
  border-radius: $radius-lg;
  padding: 20rpx 24rpx;
  font-size: $font-size-base;
  color: $text-primary;
  box-sizing: border-box;
  line-height: 1.6;
  box-shadow: $shadow-sm;
}

.form-textarea-lg {
  min-height: 400rpx;
  height: 400rpx;
}

.picker-display {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.picker-text {
  font-size: $font-size-base;
  color: $text-primary;
  flex: 1;
}

.picker-placeholder {
  color: $text-placeholder;
}

.picker-arrow {
  font-size: 24rpx;
  color: $text-placeholder;
  margin-left: 8rpx;
}

.cover-picker {
  width: 240rpx;
  height: 160rpx;
  border-radius: $radius-lg;
  overflow: hidden;
}

.cover-preview {
  width: 240rpx;
  height: 160rpx;
}

.cover-placeholder {
  width: 240rpx;
  height: 160rpx;
  background: $white;
  border: 2rpx dashed $border-color;
  border-radius: $radius-lg;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
}

.cover-plus {
  font-size: 48rpx;
  color: $text-placeholder;
  line-height: 1;
}

.cover-tip {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.delete-area {
  padding: 32rpx 0;
  text-align: center;
}

.delete-text {
  font-size: $font-size-sm;
  color: #e53935;
}

.action-bar {
  display: flex;
  gap: 20rpx;
  padding: 20rpx 24rpx;
  padding-bottom: calc(20rpx + env(safe-area-inset-bottom));
  background: $white;
  border-top: 2rpx solid $border-color;
}

.action-btn {
  flex: 1;
  height: 88rpx;
  border-radius: 44rpx;
  display: flex;
  align-items: center;
  justify-content: center;

  &:active {
    opacity: 0.85;
  }
}

.action-draft {
  background: $bg-color;
  border: 2rpx solid $border-color;
}

.action-submit {
  background: $primary-color;
}

.action-disabled {
  opacity: 0.6;
}

.action-draft-text {
  font-size: $font-size-base;
  color: $text-secondary;
  font-weight: bold;
}

.action-submit-text {
  font-size: $font-size-base;
  color: $white;
  font-weight: bold;
}
</style>
