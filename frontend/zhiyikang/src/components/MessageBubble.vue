<script setup lang="ts">
import { computed, ref } from 'vue'
import MarkdownRender from './MarkdownRender.vue'
import SvgIcon from './SvgIcon.vue'
import { API_BASE_URL } from '../utils/constants'

const props = defineProps<{
  role: 'user' | 'assistant'
  content: string
  time?: string
  userLabel?: string
  assistantLabel?: string
  userAvatar?: string
  assistantAvatar?: string
}>()

const imageError = ref(false)

function onImageError() {
  imageError.value = true
}

const resolvedUserAvatar = computed(() => {
  if (!props.userAvatar) return ''
  if (props.userAvatar.startsWith('http')) return props.userAvatar
  return API_BASE_URL + props.userAvatar
})

const reportData = computed(() => {
  try {
    const parsed = JSON.parse(props.content)
    if (parsed && (parsed.filename || parsed.localPath)) {
      if (parsed.type === 'report_image' || parsed.type === 'chat_image') {
        const url = parsed.localPath || `${API_BASE_URL}/uploads/${parsed.filename}`
        return { type: 'image', url, text: parsed.text || '' }
      }
      if (parsed.type === 'report_pdf') {
        return { type: 'pdf', filename: parsed.filename }
      }
    }
  } catch {
    // not JSON, render as normal text
  }
  return null
})
</script>

<template>
  <view :class="['message-wrapper', `message-${role}`]">
    <!-- Avatar -->
    <view :class="['avatar', `avatar-${role}`]">
      <image v-if="role === 'user' && resolvedUserAvatar" class="avatar-img" :src="resolvedUserAvatar" mode="aspectFill" />
      <image v-else-if="role === 'assistant' && assistantAvatar" class="avatar-img" :src="assistantAvatar" mode="aspectFill" />
      <image v-else-if="role === 'assistant' && !assistantLabel" class="avatar-img" src="/static/logo.png" mode="aspectFill" />
      <view v-else-if="role === 'user' && !resolvedUserAvatar" class="avatar-icon-wrap">
        <SvgIcon name="user" :size="18" color="#fff" />
      </view>
      <text v-else class="avatar-text">{{ assistantLabel }}</text>
    </view>

    <!-- Bubble content -->
    <view class="bubble-container">
      <view :class="['bubble', `bubble-${role}`, reportData?.type === 'image' ? 'bubble-image' : '']">
        <template v-if="reportData?.type === 'image'">
          <image v-if="!imageError" class="report-image" :src="reportData.url" mode="widthFix" @error="onImageError" />
          <view v-else class="image-error">
            <text class="image-error-text">图片加载失败</text>
          </view>
          <text v-if="reportData.text" class="image-text">{{ reportData.text }}</text>
        </template>
        <template v-else-if="reportData?.type === 'pdf'">
          <view class="pdf-card">
            <view class="pdf-icon">PDF</view>
            <text class="pdf-name">{{ reportData.filename }}</text>
          </view>
        </template>
        <template v-else-if="role === 'assistant'">
          <MarkdownRender :content="content" />
        </template>
        <template v-else>
          <text class="user-text" selectable>{{ content }}</text>
        </template>
      </view>
      <text v-if="time" class="time">{{ time }}</text>
    </view>
  </view>
</template>

<style scoped lang="scss">

.message-wrapper {
  display: flex;
  flex-direction: row;
  padding: 16rpx 24rpx;
  gap: 16rpx;
  align-items: flex-start;
}

.message-user {
  flex-direction: row-reverse;
}

.avatar {
  width: 72rpx;
  height: 72rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.avatar-user {
  background: $primary-color;
  overflow: hidden;
}

.avatar-assistant {
  background: $primary-light;
  overflow: hidden;
}

.avatar-img {
  width: 72rpx;
  height: 72rpx;
  border-radius: 50%;
}

.avatar-icon-wrap {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
}

.avatar-text {
  font-size: 24rpx;
  font-weight: bold;
  color: $white;
}

.avatar-assistant .avatar-text {
  color: $primary-color;
}

.bubble-container {
  max-width: 70%;
  display: flex;
  flex-direction: column;
}

.message-user .bubble-container {
  align-items: flex-end;
}

.message-assistant .bubble-container {
  align-items: flex-start;
}

.bubble {
  padding: 20rpx 24rpx;
  border-radius: $radius-lg;
  word-break: break-word;
}

.bubble-user {
  background: $primary-color;
  border-top-right-radius: $radius-sm;
}

.bubble-assistant {
  background: $white;
  border-top-left-radius: $radius-sm;
  box-shadow: $shadow-sm;
}

.user-text {
  font-size: $font-size-base;
  color: $white;
  line-height: 1.6;
}

.bubble.bubble-image {
  padding: 8rpx !important;
  overflow: hidden;
  box-shadow: $shadow-sm;
  border-top-right-radius: $radius-lg;
}

.message-assistant .bubble.bubble-image {
  background: $white !important;
}

.message-user .bubble.bubble-image {
  background: $primary-color !important;
}

.report-image {
  display: block;
  width: 400rpx;
  min-height: 200rpx;
  border-radius: $radius-sm;
}

.image-text {
  display: block;
  font-size: $font-size-base;
  color: $white;
  line-height: 1.6;
  padding: 12rpx 16rpx 4rpx;

  .message-assistant & {
    color: $text-primary;
  }
}

.image-error {
  width: 400rpx;
  height: 200rpx;
  background: #f5f5f5;
  border-radius: $radius-sm;
  display: flex;
  align-items: center;
  justify-content: center;
}

.image-error-text {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

.pdf-card {
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.pdf-icon {
  width: 64rpx;
  height: 64rpx;
  border-radius: $radius-sm;
  background: linear-gradient(135deg, #ff6b6b 0%, #ee0a24 100%);
  color: $white;
  font-size: 20rpx;
  font-weight: bold;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.pdf-name {
  font-size: $font-size-sm;
  color: $text-primary;
  word-break: break-all;
  line-height: 1.4;
}

.time {
  font-size: $font-size-xs;
  color: $text-placeholder;
  margin-top: 8rpx;
  padding: 0 4rpx;
}
</style>
