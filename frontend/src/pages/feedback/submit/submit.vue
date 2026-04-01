<script setup lang="ts">
import { ref } from 'vue'
import SvgIcon from '../../../components/SvgIcon.vue'
import { useUserStore } from '../../../stores/user'
import { createFeedback, uploadFeedbackImage } from '../../../api/feedback'
import { API_BASE_URL } from '../../../utils/constants'

const userStore = useUserStore()

const categories = [
  { key: 'bug', label: '功能异常' },
  { key: 'experience', label: '体验问题' },
  { key: 'suggestion', label: '功能建议' },
  { key: 'other', label: '其他' },
]

const selectedCategory = ref('bug')
const content = ref('')
const imageUrls = ref<string[]>([])
const submitting = ref(false)
const uploading = ref(false)
const MAX_IMAGES = 3

function selectCategory(key: string) {
  selectedCategory.value = key
}

async function chooseImage() {
  if (imageUrls.value.length >= MAX_IMAGES) {
    uni.showToast({ title: `最多上传${MAX_IMAGES}张图片`, icon: 'none' })
    return
  }
  const remaining = MAX_IMAGES - imageUrls.value.length
  uni.chooseImage({
    count: remaining,
    sizeType: ['compressed'],
    success: async (res) => {
      uploading.value = true
      for (const tempPath of res.tempFilePaths) {
        try {
          const result = await uploadFeedbackImage(tempPath)
          imageUrls.value.push(result.url)
        } catch {
          uni.showToast({ title: '图片上传失败', icon: 'none' })
        }
        if (imageUrls.value.length >= MAX_IMAGES) break
      }
      uploading.value = false
    },
  })
}

function removeImage(idx: number) {
  imageUrls.value.splice(idx, 1)
}

function getImageUrl(url: string) {
  if (url.startsWith('http')) return url
  return `${API_BASE_URL}${url}`
}

async function handleSubmit() {
  if (!content.value.trim()) {
    uni.showToast({ title: '请输入反馈详情', icon: 'none' })
    return
  }
  if (submitting.value) return
  submitting.value = true

  try {
    await createFeedback({
      category: selectedCategory.value,
      content: content.value.trim(),
      images: imageUrls.value.length > 0 ? JSON.stringify(imageUrls.value) : undefined,
    })
    uni.showToast({ title: '提交成功', icon: 'success' })
    setTimeout(() => {
      uni.navigateBack()
    }, 1500)
  } catch (err: any) {
    uni.showToast({ title: err.message || '提交失败', icon: 'none' })
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <view class="page" :class="{ 'care-mode': userStore.careMode }">
    <scroll-view class="scroll" scroll-y>
      <!-- Category selection -->
      <view class="section">
        <text class="section-title">反馈类型</text>
        <view class="category-grid">
          <view
            v-for="cat in categories"
            :key="cat.key"
            :class="['category-item', selectedCategory === cat.key ? 'category-active' : '']"
            @tap="selectCategory(cat.key)"
          >
            <text :class="['category-text', selectedCategory === cat.key ? 'category-text-active' : '']">{{ cat.label }}</text>
          </view>
        </view>
      </view>

      <!-- Content -->
      <view class="section">
        <text class="section-title">详细描述</text>
        <view class="textarea-wrap">
          <textarea
            class="content-textarea"
            v-model="content"
            placeholder="请详细描述您遇到的问题或建议，我们会尽快处理"
            placeholder-class="input-placeholder"
            :maxlength="2000"
          />
          <text class="char-count">{{ content.length }}/2000</text>
        </view>
      </view>

      <!-- Image upload -->
      <view class="section">
        <text class="section-title">上传截图（可选，最多{{ MAX_IMAGES }}张）</text>
        <view class="image-grid">
          <view
            v-for="(img, idx) in imageUrls"
            :key="idx"
            class="image-item"
          >
            <image class="image-preview" :src="getImageUrl(img)" mode="aspectFill" />
            <view class="image-remove" @tap="removeImage(idx)">
              <SvgIcon name="x" :size="12" color="#fff" />
            </view>
          </view>
          <view
            v-if="imageUrls.length < MAX_IMAGES"
            class="image-add"
            @tap="chooseImage"
          >
            <SvgIcon name="camera" :size="28" color="#999" />
            <text class="image-add-text">{{ uploading ? '上传中...' : '添加图片' }}</text>
          </view>
        </view>
      </view>

      <view class="bottom-space" />
    </scroll-view>

    <!-- Submit button -->
    <view class="submit-bar">
      <view
        :class="['submit-btn', (submitting || !content.trim()) ? 'submit-btn-disabled' : '']"
        @tap="handleSubmit"
      >
        <text class="submit-btn-text">{{ submitting ? '提交中...' : '提交反馈' }}</text>
      </view>
    </view>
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

.scroll {
  flex: 1;
}

.section {
  padding: 24rpx 32rpx;
}

.section-title {
  font-size: $font-size-sm;
  font-weight: 600;
  color: $text-secondary;
  margin-bottom: 16rpx;
  display: block;
}

.category-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.category-item {
  padding: 18rpx 32rpx;
  border-radius: 16rpx;
  background: $white;
  border: 2rpx solid $border-color;
  transition: all 0.15s;

  &:active { opacity: 0.85; }
}

.category-active {
  background: #eef4ff;
  border-color: $primary-color;
}

.category-text {
  font-size: $font-size-base;
  color: $text-secondary;
}

.category-text-active {
  color: $primary-color;
  font-weight: 600;
}

.textarea-wrap {
  background: $white;
  border-radius: $radius-lg;
  padding: 24rpx;
  position: relative;
}

.content-textarea {
  width: 100%;
  min-height: 240rpx;
  font-size: $font-size-base;
  color: $text-primary;
  line-height: 1.6;
}

.input-placeholder {
  color: $text-placeholder;
}

.char-count {
  font-size: $font-size-xs;
  color: $text-placeholder;
  text-align: right;
  display: block;
  margin-top: 8rpx;
}

.image-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.image-item {
  width: 200rpx;
  height: 200rpx;
  border-radius: 16rpx;
  overflow: hidden;
  position: relative;
}

.image-preview {
  width: 100%;
  height: 100%;
}

.image-remove {
  position: absolute;
  top: 8rpx;
  right: 8rpx;
  width: 36rpx;
  height: 36rpx;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
}

.image-add {
  width: 200rpx;
  height: 200rpx;
  border-radius: 16rpx;
  background: $white;
  border: 2rpx dashed #d0d5dd;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8rpx;

  &:active { background: #f8f8f8; }
}

.image-add-text {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.bottom-space {
  height: 160rpx;
}

.submit-bar {
  padding: 20rpx 32rpx;
  padding-bottom: calc(20rpx + env(safe-area-inset-bottom));
  background: $white;
  border-top: 2rpx solid $border-color;
}

.submit-btn {
  height: 88rpx;
  background: $primary-color;
  border-radius: $radius-lg;
  display: flex;
  align-items: center;
  justify-content: center;

  &:active { opacity: 0.85; }
}

.submit-btn-disabled {
  opacity: 0.5;
  pointer-events: none;
}

.submit-btn-text {
  font-size: $font-size-md;
  color: $white;
  font-weight: 700;
}
</style>
