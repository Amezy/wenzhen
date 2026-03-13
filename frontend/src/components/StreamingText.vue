<script setup lang="ts">
import MarkdownRender from './MarkdownRender.vue'

defineProps<{
  content: string
}>()
</script>

<template>
  <view class="message-wrapper">
    <!-- Avatar -->
    <view class="avatar">
      <image class="avatar-img" src="/static/logo.png" mode="aspectFill" />
    </view>

    <!-- Streaming bubble -->
    <view class="bubble-container">
      <view class="bubble">
        <MarkdownRender v-if="content" :content="content" />
        <text v-else class="placeholder-text">正在思考...</text>
        <text class="cursor">|</text>
      </view>
    </view>
  </view>
</template>

<style scoped lang="scss">
@import '../uni.scss';

.message-wrapper {
  display: flex;
  flex-direction: row;
  padding: 16rpx 24rpx;
  gap: 16rpx;
  align-items: flex-start;
}

.avatar {
  width: 72rpx;
  height: 72rpx;
  border-radius: 50%;
  background: #e8f3ff;
  overflow: hidden;
  flex-shrink: 0;
}

.avatar-img {
  width: 72rpx;
  height: 72rpx;
}

.bubble-container {
  max-width: 70%;
}

.bubble {
  background: $white;
  border-radius: $radius-lg;
  border-top-left-radius: $radius-sm;
  padding: 20rpx 24rpx;
  box-shadow: $shadow-sm;
  display: flex;
  align-items: flex-end;
  flex-wrap: wrap;
}

.placeholder-text {
  font-size: $font-size-base;
  color: $text-secondary;
}

.cursor {
  color: $primary-color;
  font-size: $font-size-base;
  font-weight: bold;
  animation: blink 1s infinite;
  margin-left: 2rpx;
}

@keyframes blink {
  0%, 50% {
    opacity: 1;
  }
  51%, 100% {
    opacity: 0;
  }
}
</style>
