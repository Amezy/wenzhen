<script setup lang="ts">
import { ref } from 'vue'
import { formatTime, truncate } from '../utils/format'
import type { Session } from '../types/session'

const props = defineProps<{
  session: Session
}>()

const emit = defineEmits<{
  click: []
  delete: []
}>()

const showDelete = ref(false)
let startX = 0

function handleTouchStart(e: TouchEvent) {
  startX = e.touches[0].clientX
  showDelete.value = false
}

function handleTouchEnd(e: TouchEvent) {
  const endX = e.changedTouches[0].clientX
  const deltaX = endX - startX
  if (deltaX < -60) {
    showDelete.value = true
  } else if (deltaX > 60) {
    showDelete.value = false
  }
}

function handleCardTap() {
  if (showDelete.value) {
    showDelete.value = false
    return
  }
  emit('click')
}

function handleDelete() {
  emit('delete')
  showDelete.value = false
}

function getLastMessage() {
  return truncate(props.session.last_message || '暂无消息', 30)
}

function getTime() {
  return formatTime(props.session.last_message_at || props.session.created_at)
}
</script>

<template>
  <view class="card-wrapper" @touchstart="handleTouchStart" @touchend="handleTouchEnd">
    <view :class="['card', showDelete ? 'card-shifted' : '']" @tap="handleCardTap">
      <!-- Icon -->
      <view class="icon-wrap">
        <image class="icon-img" src="/static/icon-chat.png" mode="aspectFit" />
      </view>

      <!-- Content -->
      <view class="content">
        <view class="title-row">
          <text class="title">{{ session.title }}</text>
          <text class="time">{{ getTime() }}</text>
        </view>
        <text class="preview">{{ getLastMessage() }}</text>
      </view>
    </view>

    <!-- Delete button revealed on swipe -->
    <view class="delete-btn" @tap="handleDelete">
      <text class="delete-text">删除</text>
    </view>
  </view>
</template>

<style scoped lang="scss">
@import '../uni.scss';

.card-wrapper {
  position: relative;
  overflow: hidden;
  background: $white;
  border-radius: $radius-lg;
  margin-bottom: 16rpx;
  box-shadow: $shadow-sm;
}

.card {
  display: flex;
  flex-direction: row;
  align-items: center;
  padding: 24rpx;
  gap: 20rpx;
  background: $white;
  transition: transform 0.2s ease;
  position: relative;
  z-index: 1;
}

.card-shifted {
  transform: translateX(-160rpx);
}

.icon-wrap {
  width: 88rpx;
  height: 88rpx;
  border-radius: $radius-lg;
  background: $primary-light;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.icon-img {
  width: 48rpx;
  height: 48rpx;
}

.content {
  flex: 1;
  overflow: hidden;
}

.title-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8rpx;
}

.title {
  font-size: $font-size-md;
  font-weight: bold;
  color: $text-primary;
  flex: 1;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.time {
  font-size: $font-size-xs;
  color: $text-placeholder;
  flex-shrink: 0;
  margin-left: 16rpx;
}

.preview {
  font-size: $font-size-sm;
  color: $text-secondary;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.delete-btn {
  position: absolute;
  right: 0;
  top: 0;
  bottom: 0;
  width: 160rpx;
  background: $danger-color;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 0;
}

.delete-text {
  color: $white;
  font-size: $font-size-base;
  font-weight: bold;
}
</style>
