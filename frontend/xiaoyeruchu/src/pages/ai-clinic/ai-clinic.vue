<script setup lang="ts">
import { ref, nextTick } from 'vue'
import { onLoad, onUnload } from '@dcloudio/uni-app'
import MessageBubble from '@shared/components/MessageBubble.vue'
import StreamingText from '@shared/components/StreamingText.vue'
import LoadingDots from '@shared/components/LoadingDots.vue'
import InputBar from '@shared/components/InputBar.vue'
import VoiceOverlay from '@shared/components/VoiceOverlay.vue'
import SvgIcon from '@shared/components/SvgIcon.vue'
import { useChatStore } from '@shared/stores/chat'
import { useSessionStore } from '@shared/stores/session'
import { useUserStore } from '@shared/stores/user'
import { formatMessageTime } from '@shared/utils/format'

const chatStore = useChatStore()
const sessionStore = useSessionStore()
const userStore = useUserStore()

const sessionId = ref('')
const showVoiceMode = ref(false)
const scrollToId = ref('msg-bottom-a')
const scrollWithAnimation = ref(false)

onLoad(() => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  createSession()
})

onUnload(() => {
  chatStore.clearMessages()
})

async function createSession() {
  try {
    const session = await sessionStore.createSession('AI诊室')
    sessionId.value = session.session_uid
    chatStore.setSession(session.session_uid)
  } catch {
    uni.showToast({ title: '创建会话失败', icon: 'none' })
  }
}

function goBack() {
  uni.navigateBack()
}

function scrollToBottom(animate = true) {
  scrollWithAnimation.value = animate
  nextTick(() => {
    scrollToId.value = scrollToId.value === 'msg-bottom-a' ? 'msg-bottom-b' : 'msg-bottom-a'
  })
}

async function handleSend(content: string) {
  if (!sessionId.value || chatStore.isStreaming) return
  scrollToBottom(true)
  try {
    const sendPromise = chatStore.sendMessage(content)
    sessionStore.updateSessionPreview(sessionId.value, content)
    await sendPromise
    scrollToBottom(true)
  } catch {
    uni.showToast({ title: '发送失败，请重试', icon: 'none' })
  }
}

async function handleSendImage(filePath: string) {
  if (!sessionId.value || chatStore.isStreaming) return
  scrollToBottom(true)
  try {
    await chatStore.sendImageMessage(filePath)
    scrollToBottom(true)
  } catch {
    uni.showToast({ title: '发送图片失败', icon: 'none' })
  }
}

function getMessageTime(msg: any) {
  return formatMessageTime(msg.created_at)
}
</script>

<template>
  <view class="page" :class="{ 'care-mode': userStore.careMode }">
    <scroll-view
      class="chat-scroll"
      scroll-y
      :scroll-into-view="scrollToId"
      :scroll-with-animation="scrollWithAnimation"
    >
      <!-- Doctor intro section -->
      <view class="intro-section">
        <view class="doctor-area">
          <image class="doctor-avatar" src="/static/logo.png" mode="aspectFill" />
          <view class="doctor-badges">
            <view class="badge badge-hello">
              <text class="badge-text">Hi~</text>
            </view>
            <view class="badge badge-feature">
              <text class="badge-text">模拟医生问诊</text>
            </view>
            <view class="badge-row">
              <view class="badge badge-cert">
                <text class="badge-text">通过国家执业医师考试</text>
              </view>
              <view class="badge badge-pro">
                <text class="badge-text">专业有保障</text>
              </view>
            </view>
          </view>
        </view>
      </view>

      <!-- Welcome banner -->
      <view class="welcome-banner">
        <view class="welcome-left">
          <text class="welcome-icon">+</text>
          <text class="welcome-title">✨ 欢迎进入AI诊室</text>
        </view>
        <view class="exit-btn" @tap="goBack">
          <text class="exit-text">退出</text>
        </view>
      </view>

      <!-- Info card -->
      <view class="info-card">
        <view class="consultant-row">
          <text class="consultant-label">当前咨询人：</text>
          <text class="consultant-name">本人</text>
        </view>
        <view class="doctor-msg">
          <text class="doctor-msg-text">我是你的AI医生晓医，请描述你的症状，描述的信息越详细，我的回答越精准哦～</text>
        </view>
      </view>

      <!-- Loading -->
      <view v-if="chatStore.loading" class="list-loading">
        <text class="list-loading-text">加载中...</text>
      </view>

      <!-- Chat messages -->
      <view v-if="chatStore.messages.length > 0" class="messages-container">
        <template v-for="msg in chatStore.messages" :key="msg.id">
          <LoadingDots v-if="msg.isLoading" />
          <StreamingText
            v-else-if="msg.isStreaming && msg.role === 'assistant'"
            :content="msg.content"
          />
          <MessageBubble
            v-else
            :role="msg.role as 'user' | 'assistant'"
            :content="msg.content"
            :time="getMessageTime(msg)"
            :user-avatar="userStore.userInfo?.avatar_url"
          />
        </template>
      </view>

      <!-- Scroll anchors -->
      <view id="msg-bottom-a" class="scroll-anchor" />
      <view id="msg-bottom-b" class="scroll-anchor" />
    </scroll-view>

    <!-- Bottom area -->
    <view class="bottom-area">
      <view class="bottom-header">
        <view class="bottom-header-left">
          <text class="bottom-icon">+</text>
          <text class="bottom-title">AI诊室</text>
        </view>
        <text class="bottom-close" @tap="goBack">×</text>
      </view>
      <!-- #ifdef MP-WEIXIN -->
      <view class="voice-action" @tap="showVoiceMode = true">
        <SvgIcon name="mic" :size="14" color="#8b5cf6" />
        <text class="voice-action-text">语音咨询</text>
      </view>
      <!-- #endif -->
      <InputBar
        :disabled="chatStore.isStreaming"
        placeholder="请详细描述【本人】的症状～"
        show-image
        @send="handleSend"
        @send-image="handleSendImage"
      />
    </view>

    <!-- 语音问诊浮层（仅小程序端） -->
    <!-- #ifdef MP-WEIXIN -->
    <VoiceOverlay
      v-model:visible="showVoiceMode"
      @send="handleSend"
    />
    <!-- #endif -->
  </view>
</template>

<style scoped lang="scss">
@use '../../styles/care-mode' as care;

.page {
  @include care.mode;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: $bg-color;
}

.chat-scroll {
  flex: 1;
  overflow: hidden;
}

/* Doctor intro section */
.intro-section {
  background: linear-gradient(180deg, $primary-light 0%, $bg-color 100%);
  padding: 40rpx 32rpx 24rpx;
}

.doctor-area {
  display: flex;
  align-items: flex-start;
  gap: 20rpx;
}

.doctor-avatar {
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  flex-shrink: 0;
}

.doctor-badges {
  display: flex;
  flex-direction: column;
  gap: 12rpx;
  padding-top: 8rpx;
}

.badge-row {
  display: flex;
  gap: 12rpx;
}

.badge {
  padding: 8rpx 20rpx;
  border-radius: 24rpx;
  display: inline-flex;
  align-items: center;
}

.badge-hello {
  background: $primary-color;
  align-self: flex-start;
}

.badge-feature {
  background: #7bb3f7;
  align-self: flex-start;
}

.badge-cert {
  background: #a0c4f7;
}

.badge-pro {
  background: #b8a4f8;
}

.badge-text {
  font-size: $font-size-sm;
  color: $white;
  font-weight: 500;
}

/* Welcome banner */
.welcome-banner {
  background: linear-gradient(135deg, #21a675 0%, #5fd0a0 100%);
  margin: 0 24rpx;
  padding: 28rpx 32rpx;
  border-radius: $radius-lg $radius-lg 0 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.welcome-left {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.welcome-icon {
  font-size: 32rpx;
  color: $white;
  font-weight: bold;
}

.welcome-title {
  font-size: 36rpx;
  font-weight: bold;
  color: $white;
}

.exit-btn {
  background: rgba(255, 255, 255, 0.25);
  padding: 10rpx 32rpx;
  border-radius: 32rpx;

  &:active {
    background: rgba(255, 255, 255, 0.4);
  }
}

.exit-text {
  font-size: $font-size-sm;
  color: $white;
}

/* Info card */
.info-card {
  margin: 0 24rpx 24rpx;
  background: $white;
  border-radius: 0 0 $radius-lg $radius-lg;
  padding: 28rpx 32rpx;
  box-shadow: $shadow-sm;
}

.consultant-row {
  display: flex;
  align-items: center;
  margin-bottom: 20rpx;
  padding-bottom: 20rpx;
  border-bottom: 2rpx solid $border-color;
}

.consultant-label {
  font-size: $font-size-base;
  color: $text-secondary;
}

.consultant-name {
  font-size: $font-size-base;
  color: $primary-color;
  font-weight: 600;
}

.doctor-msg {
  padding: 0;
}

.doctor-msg-text {
  font-size: $font-size-base;
  color: $text-primary;
  line-height: 1.7;
}

/* Loading */
.list-loading {
  padding: 40rpx;
  text-align: center;
}

.list-loading-text {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

/* Messages */
.messages-container {
  padding: 16rpx 0;
}

.scroll-anchor {
  height: 24rpx;
}

/* Bottom area */
.bottom-area {
  flex-shrink: 0;
  background: $white;
  border-top-left-radius: 32rpx;
  border-top-right-radius: 32rpx;
  box-shadow: 0 -4rpx 24rpx rgba(0, 0, 0, 0.08);
  padding: 20rpx 32rpx 0;
  padding-bottom: env(safe-area-inset-bottom);
}

.bottom-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8rpx;
}

.bottom-header-left {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.bottom-icon {
  font-size: 28rpx;
  font-weight: bold;
  color: $primary-color;
}

.bottom-title {
  font-size: $font-size-lg;
  font-weight: bold;
  color: $text-primary;
}

.bottom-close {
  font-size: 48rpx;
  color: $text-placeholder;
  font-weight: 300;
  line-height: 1;
  padding: 0 8rpx;
}

.voice-action {
  display: inline-flex;
  align-items: center;
  gap: 8rpx;
  padding: 10rpx 24rpx;
  background: $bg-color;
  border-radius: 32rpx;
  border: 2rpx solid $border-color;
  margin-bottom: 8rpx;

  &:active {
    background: #f0eaff;
    border-color: #8b5cf6;
  }
}

.voice-action-text {
  font-size: $font-size-sm;
  color: $text-primary;
}

:deep(.input-bar) {
  padding: 12rpx 0 12rpx 0 !important;
  border-top: none !important;
}
</style>
