<script setup lang="ts">
withDefaults(defineProps<{
  icon?: string
  text: string
}>(), {
  icon: '💬',
})
</script>

<template>
  <view class="empty-state">
    <text class="icon">{{ icon }}</text>
    <text class="text">{{ text }}</text>
  </view>
</template>

<style scoped lang="scss">
@import '../uni.scss';

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: $spacing-xl;
  gap: $spacing-base;
}

.icon {
  font-size: 96rpx;
  line-height: 1;
}

.text {
  font-size: $font-size-base;
  color: $text-placeholder;
  text-align: center;
  line-height: 1.6;
}
</style>
