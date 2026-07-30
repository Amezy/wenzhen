<script setup lang="ts">
import { ref, computed, nextTick } from 'vue'
import { onShow, onHide, onPullDownRefresh } from '@dcloudio/uni-app'
import CustomTabBar from '@shared/components/CustomTabBar.vue'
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
import { getSuggestedQuestions, type SuggestedQuestion } from '@shared/api/suggested-question'

const chatStore = useChatStore()
const sessionStore = useSessionStore()
const userStore = useUserStore()

const suggestedQuestions = ref<SuggestedQuestion[]>([])
const showVoiceMode = ref(false)

const currentSessionId = ref('')
const scrollToId = ref('msg-bottom-a')
const scrollWithAnimation = ref(false)

const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 12) return '上午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

const hasMessages = computed(() => chatStore.messages.length > 0)

onShow(async () => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  // Always start fresh - don't load previous session
  chatStore.clearMessages()
  currentSessionId.value = ''
  fetchSuggestedQuestions()
})

async function fetchSuggestedQuestions() {
  try {
    suggestedQuestions.value = await getSuggestedQuestions(3)
  } catch {
    // Optional feature, fail silently
  }
}

onHide(() => {
  // Preserve state when hiding
})

onPullDownRefresh(async () => {
  chatStore.clearMessages()
  currentSessionId.value = ''
  uni.stopPullDownRefresh()
})

async function createNewSession() {
  try {
    const session = await sessionStore.createSession('新对话')
    currentSessionId.value = session.session_uid
    chatStore.setSession(session.session_uid)
  } catch {
    uni.showToast({ title: '创建会话失败', icon: 'none' })
  }
}

function scrollToBottom(animate = true) {
  scrollWithAnimation.value = animate
  nextTick(() => {
    scrollToId.value = scrollToId.value === 'msg-bottom-a' ? 'msg-bottom-b' : 'msg-bottom-a'
  })
}

async function handleSend(content: string) {
  if (!currentSessionId.value) await createNewSession()
  if (!currentSessionId.value || chatStore.isStreaming) return

  scrollToBottom(true)
  try {
    const sendPromise = chatStore.sendMessage(content)
    sessionStore.updateSessionPreview(currentSessionId.value, content)
    await sendPromise
    scrollToBottom(true)
  } catch {
    uni.showToast({ title: '发送失败，请重试', icon: 'none' })
  }
}

async function handleSendImage(filePath: string) {
  if (!currentSessionId.value) await createNewSession()
  if (!currentSessionId.value || chatStore.isStreaming) return

  scrollToBottom(true)
  try {
    await chatStore.sendImageMessage(filePath)
    scrollToBottom(true)
  } catch {
    uni.showToast({ title: '发送图片失败', icon: 'none' })
  }
}

function handleNewSession() {
  uni.navigateTo({ url: '/pages/ai-clinic/ai-clinic' })
}

function handleViewReport() {
  uni.navigateTo({ url: '/pages/report/report' })
}

function handleMedicineQuery() {
  uni.navigateTo({ url: '/pages/medication/medication' })
}

function handleHealthProfile() {
  uni.navigateTo({ url: '/pages/health-profile/index' })
}

async function handleOpenVoice() {
  if (!currentSessionId.value) await createNewSession()
  showVoiceMode.value = true
}

const careIcon = (normal: number) => userStore.careMode ? Math.round(normal * 1.35) : normal

function getMessageTime(msg: any) {
  return formatMessageTime(msg.created_at)
}
</script>

<template>
  <view class="page" :class="{ 'care-mode': userStore.careMode }">
    <!-- Main chat scroll area -->
    <scroll-view
      class="chat-scroll"
      scroll-y
      :scroll-into-view="scrollToId"
      :scroll-with-animation="scrollWithAnimation"
    >
      <!-- Greeting header -->
      <view class="greeting-header">
        <view class="greeting-top">
          <image class="greeting-avatar" src="/static/logo.png" mode="aspectFill" />
          <text class="greeting-text">Hi~ {{ greeting }}</text>
        </view>
        <text class="greeting-subtitle">健康问题问智益康</text>
      </view>

      <!-- Feature cards - always visible -->
      <view class="feature-cards">
        <view class="feature-card card-consult" @tap="handleNewSession">
          <view class="card-icon icon-blue">
            <SvgIcon name="sparkles" :size="careIcon(22)" color="#fff" />
          </view>
          <text class="card-title">AI诊室</text>
          <text class="card-desc">这个症状严重吗？为什么？</text>
        </view>

        <view class="feature-card card-report" @tap="handleViewReport">
          <view class="card-icon icon-orange">
            <SvgIcon name="file-scan" :size="careIcon(22)" color="#fff" />
          </view>
          <text class="card-title">看报告</text>
          <text class="card-desc">体检报告有异常项？</text>
        </view>

        <view class="feature-card card-medicine" @tap="handleMedicineQuery">
          <view class="card-icon icon-green">
            <SvgIcon name="pill" :size="careIcon(22)" color="#fff" />
          </view>
          <text class="card-title">查用药</text>
          <text class="card-desc">用药疑问快速解答</text>
        </view>
      </view>

      <!-- Suggested questions -->
      <view v-if="suggestedQuestions.length > 0 && !hasMessages && !userStore.careMode" class="suggest-section">
        <view
          v-for="q in suggestedQuestions"
          :key="q.id"
          class="suggest-card"
          @tap="handleSend(q.content)"
        >
          <view class="suggest-icon">
            <text class="suggest-hash">#</text>
          </view>
          <text class="suggest-text">{{ q.content }}</text>
          <text class="suggest-arrow">&#10132;</text>
        </view>
      </view>

      <!-- Loading state -->
      <view v-if="chatStore.loading" class="list-loading">
        <text class="list-loading-text">加载中...</text>
      </view>

      <!-- Chat messages -->
      <view v-if="hasMessages" class="messages-container">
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

    <!-- Bottom area: quick actions + input -->
    <view class="bottom-area">
      <!-- Quick action tags -->
      <scroll-view class="quick-actions" scroll-x :show-scrollbar="false">
        <view class="action-tags">
          <view class="action-tag" @tap="handleNewSession">
            <SvgIcon name="sparkles" :size="careIcon(14)" color="#21a675" />
            <text class="tag-text">AI诊室</text>
          </view>
          <!-- #ifdef MP-WEIXIN -->
          <view class="action-tag" @tap="handleOpenVoice">
            <SvgIcon name="mic" :size="careIcon(14)" color="#8b5cf6" />
            <text class="tag-text">语音咨询</text>
          </view>
          <!-- #endif -->
          <view class="action-tag" @tap="handleViewReport">
            <SvgIcon name="file-scan" :size="careIcon(14)" color="#f57c00" />
            <text class="tag-text">看报告</text>
          </view>
          <view class="action-tag" @tap="handleMedicineQuery">
            <SvgIcon name="pill" :size="careIcon(14)" color="#43a047" />
            <text class="tag-text">查用药</text>
          </view>
        </view>
      </scroll-view>

      <!-- Input bar -->
      <InputBar
        :disabled="chatStore.isStreaming"
        placeholder="问答已结合【本人】的健康档案~"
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

    <CustomTabBar active="sessions" />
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
  // Reserve space for fixed TabBar
  padding-bottom: calc(100rpx + env(safe-area-inset-bottom));
  box-sizing: border-box;
}

.chat-scroll {
  flex: 1;
  overflow: hidden;
}

/* Greeting header */
.greeting-header {
  padding: 32rpx 32rpx 24rpx;
  background: linear-gradient(135deg, $primary-light 0%, #eafaf3 100%);
}

.greeting-top {
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.greeting-avatar {
  width: 64rpx;
  height: 64rpx;
  border-radius: 50%;
}

.greeting-text {
  font-size: 36rpx;
  font-weight: bold;
  color: $text-primary;
}

.greeting-subtitle {
  font-size: $font-size-sm;
  color: $text-secondary;
  margin-top: 4rpx;
  padding-left: 80rpx;
}

/* Feature cards */
.feature-cards {
  display: flex;
  gap: 16rpx;
  padding: 24rpx 32rpx;
  background: $white;
  border-radius: $radius-lg;
  margin: 0 24rpx;
  box-shadow: $shadow-sm;
}

.feature-card {
  flex: 1;
  border-radius: $radius-lg;
  padding: 28rpx 20rpx;
}

.card-consult {
  background: rgba(79, 172, 254, 0.1);
}

.card-report {
  background: rgba(251, 176, 52, 0.08);
}

.card-medicine {
  background: rgba(7, 193, 96, 0.08);
}

.card-icon {
  width: 64rpx;
  height: 64rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16rpx;
}

.icon-blue {
  background: linear-gradient(135deg, #5fd0a0 0%, $primary-color 100%);
}

.icon-orange {
  background: linear-gradient(135deg, #fbb034 0%, #f5792a 100%);
}

.icon-green {
  background: linear-gradient(135deg, #38ef7d 0%, #07c160 100%);
}

.card-title {
  font-size: $font-size-base;
  font-weight: bold;
  color: $text-primary;
  display: block;
  margin-bottom: 6rpx;
}

.card-desc {
  font-size: $font-size-xs;
  color: $text-secondary;
  line-height: 1.4;
}

/* Suggested questions */
.suggest-section {
  padding: 16rpx 24rpx 8rpx;
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.suggest-card {
  display: flex;
  align-items: center;
  background: $white;
  border-radius: $radius-lg;
  padding: 28rpx 32rpx;
  box-shadow: $shadow-sm;

  &:active {
    background: #f8f9fa;
  }
}

.suggest-icon {
  width: 64rpx;
  height: 64rpx;
  border-radius: 50%;
  background: linear-gradient(135deg, #4a6cf7 0%, #6366f1 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-right: 24rpx;
}

.suggest-hash {
  font-size: 32rpx;
  font-weight: 700;
  color: $white;
}

.suggest-text {
  flex: 1;
  font-size: $font-size-base;
  color: #1e293b;
  font-weight: 500;
  line-height: 1.5;
}

.suggest-arrow {
  font-size: 28rpx;
  color: #cbd5e1;
  margin-left: 16rpx;
  flex-shrink: 0;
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
  height: 16rpx;
}

/* Bottom area */
.bottom-area {
  flex-shrink: 0;
  background: $white;
  border-top: 2rpx solid $border-color;
}

/* Quick action tags */
.quick-actions {
  white-space: nowrap;
  padding: 16rpx 24rpx 0;
}

.action-tags {
  display: inline-flex;
  gap: 16rpx;
}

.action-tag {
  display: inline-flex;
  align-items: center;
  gap: 8rpx;
  padding: 12rpx 24rpx;
  background: $bg-color;
  border-radius: 32rpx;
  border: 2rpx solid $border-color;
  flex-shrink: 0;
  transition: all 0.2s ease;

  &:active {
    background: $primary-light;
    border-color: $primary-color;
  }
}

.tag-text {
  font-size: $font-size-sm;
  color: $text-primary;
  white-space: nowrap;
}

/* Override InputBar padding since parent handles spacing */
:deep(.input-bar) {
  padding: 12rpx 0 12rpx 0 !important;
  border-top: none !important;
}
</style>
