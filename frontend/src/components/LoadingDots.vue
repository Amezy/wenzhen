<script setup lang="ts">
// No props needed
</script>

<template>
  <view class="message-wrapper">
    <view class="avatar">
      <image class="avatar-img" src="/static/logo.png" mode="aspectFill" />
    </view>
    <view class="bubble">
      <view class="dots">
        <view class="dot dot-1" />
        <view class="dot dot-2" />
        <view class="dot dot-3" />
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
  overflow: hidden;
  flex-shrink: 0;
}

.avatar-img {
  width: 72rpx;
  height: 72rpx;
}

.bubble {
  background: $white;
  border-radius: $radius-lg;
  border-top-left-radius: $radius-sm;
  padding: 24rpx 32rpx;
  box-shadow: $shadow-sm;
}

.dots {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.dot {
  width: 16rpx;
  height: 16rpx;
  border-radius: 50%;
  background: $primary-color;
  animation: bounce 1.2s infinite ease-in-out;
}

.dot-1 {
  animation-delay: 0s;
}

.dot-2 {
  animation-delay: 0.2s;
}

.dot-3 {
  animation-delay: 0.4s;
}

@keyframes bounce {
  0%, 60%, 100% {
    transform: translateY(0);
    opacity: 0.4;
  }
  30% {
    transform: translateY(-12rpx);
    opacity: 1;
  }
}
</style>
