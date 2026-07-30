<script setup lang="ts">
import { ref, computed } from 'vue'
import SvgIcon from './SvgIcon.vue'

const props = withDefaults(defineProps<{
  disabled: boolean
  placeholder?: string
  showImage?: boolean
  showVoice?: boolean
}>(), {
  placeholder: '请输入您的问题...',
  showImage: false,
  showVoice: false,
})

const emit = defineEmits<{
  send: [content: string]
  'send-image': [filePath: string]
  'voice-mode': []
}>()

const inputValue = ref('')
const hasContent = computed(() => inputValue.value.trim().length > 0)

function handleSend() {
  if (!hasContent.value || props.disabled) return
  const content = inputValue.value.trim()
  inputValue.value = ''
  emit('send', content)
}

function handleInput(e: any) {
  inputValue.value = e.detail.value
}

function handleChooseImage() {
  if (props.disabled) return
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album', 'camera'],
    success: (res) => {
      emit('send-image', res.tempFilePaths[0])
    },
  })
}

function handleConfirm() {
  // On mobile, don't send on Enter key press (use button instead)
}
</script>

<template>
  <view class="input-bar">
    <!-- 语音按钮（仅小程序端） -->
    <!-- #ifdef MP-WEIXIN -->
    <view v-if="showVoice" class="mic-btn" @tap="emit('voice-mode')">
      <SvgIcon name="mic" :size="20" color="#1989fa" />
    </view>
    <!-- #endif -->
    <view class="input-container">
      <input
        class="input"
        :value="inputValue"
        :disabled="disabled"
        :placeholder="placeholder"
        placeholder-class="input-placeholder"
        :maxlength="2000"
        :cursor-spacing="20"
        confirm-type="send"
        @input="handleInput"
        @confirm="handleSend"
      />
      <!-- Image button inside input area -->
      <view v-if="showImage" class="image-btn" @tap="handleChooseImage">
        <SvgIcon name="camera" :size="18" color="#666" />
      </view>
    </view>
    <button
      :class="['send-btn', hasContent && !disabled ? 'send-btn-active' : 'send-btn-disabled']"
      :disabled="!hasContent || disabled"
      @tap="handleSend"
    >
      <image class="send-icon-img" src="/static/icon-send.png" mode="aspectFit" />
    </button>
  </view>
</template>

<style scoped lang="scss">

.input-bar {
  display: flex;
  flex-direction: row;
  align-items: center;
  padding: 16rpx 24rpx;
  padding-bottom: calc(16rpx + env(safe-area-inset-bottom));
  background: $white;
  border-top: 2rpx solid $border-color;
  gap: 16rpx;
}

.mic-btn {
  width: 68rpx;
  height: 68rpx;
  border-radius: 50%;
  background: $primary-light;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;

  &:active {
    background: #d0e8ff;
  }
}

.input-container {
  flex: 1;
  background: $bg-color;
  border-radius: 38rpx;
  height: 76rpx;
  padding: 0 20rpx;
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 12rpx;
}

.input {
  flex: 1;
  font-size: $font-size-base;
  color: $text-primary;
  height: 76rpx;
  background: transparent;
}

.input-placeholder {
  color: $text-placeholder;
  font-size: $font-size-base;
}

.image-btn {
  width: 48rpx;
  height: 48rpx;
  border-radius: 50%;
  background: $white;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.06);

  &:active {
    opacity: 0.7;
  }
}


.send-btn {
  width: 76rpx;
  height: 76rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
  border: none;
  flex-shrink: 0;
}

.send-btn::after {
  border: none;
}

.send-btn-active {
  background: $primary-color;
  box-shadow: 0 4rpx 16rpx rgba(25, 137, 250, 0.35);
}

.send-btn-disabled {
  background: #d0d0d0;
}

.send-icon-img {
  width: 38rpx;
  height: 38rpx;
  margin-left: 4rpx;
  margin-top: -4rpx;
}
</style>
