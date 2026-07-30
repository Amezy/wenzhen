<script setup lang="ts">
import { ref, watch, onUnmounted, nextTick } from 'vue'
import SvgIcon from './SvgIcon.vue'
import { useVoiceService } from '../utils/voice'
import { useChatStore } from '../stores/chat'
import { useUserStore } from '../stores/user'

const props = defineProps<{ visible: boolean }>()
const emit = defineEmits<{
  'update:visible': [val: boolean]
  'send': [content: string]
}>()

const chatStore = useChatStore()
const userStore = useUserStore()
const voice = useVoiceService()

interface VoiceMsg { role: 'user' | 'assistant'; content: string }
const conversation = ref<VoiceMsg[]>([])
const currentAiText = ref('')
const errorText = ref('')
const scrollAnchor = ref('cv-end-a')
const userScrolled = ref(false)
const ttsEnabled = ref(true)

const careIcon = (n: number) => userStore.careMode ? Math.round(n * 1.35) : n

function stateLabel(s: string) {
  switch (s) {
    case 'listening': return '正在聆听，请说话...'
    case 'thinking': return 'AI 思考中...'
    case 'speaking': return 'AI 正在回复...'
    default: return '准备就绪'
  }
}

// ===== 生命周期 =====
watch(() => props.visible, async (val) => {
  if (val) {
    conversation.value = []
    currentAiText.value = ''
    errorText.value = ''
    userScrolled.value = false
    ttsEnabled.value = true
    chatStore.onStreamChunk = handleStreamChunk
    await nextTick()
    startLoop()
  } else {
    cleanup()
  }
})

onUnmounted(() => {
  cleanup()
  chatStore.onStreamChunk = null
})

// ===== 聆听循环 =====
let loopActive = false

function startLoop() {
  if (loopActive) return
  loopActive = true
  doListenCycle()
}

async function doListenCycle() {
  if (!props.visible || !loopActive) return

  try {
    errorText.value = ''
    const text = await voice.startListening()
    if (!props.visible || !loopActive) return

    conversation.value.push({ role: 'user', content: text })
    currentAiText.value = ''
    userScrolled.value = false
    scrollDown()

    voice.prepareForResponse()
    emit('send', text)
  } catch (err: any) {
    if (!props.visible || !loopActive) return
    const msg = err?.message || '识别失败'
    if (msg !== '未识别到语音') {
      errorText.value = msg
    }
    setTimeout(() => {
      if (props.visible && loopActive) doListenCycle()
    }, 1500)
  }
}

// ===== 流式回复 =====
function handleStreamChunk(chunk: string) {
  if (!props.visible) return

  if (chunk === '' && !chatStore.isStreaming) {
    if (ttsEnabled.value) {
      voice.flushBuffer()
    } else {
      // 静音模式下直接回到 idle
      voice.interrupt()
    }
    finalizeAiMessage()
    waitForPlaybackThenListen()
    return
  }

  if (chunk) {
    currentAiText.value += chunk
    if (ttsEnabled.value) {
      voice.feedChunk(chunk)
      voice.notifyQueue()
    }
    scrollDown()
  }
}

function finalizeAiMessage() {
  if (currentAiText.value.trim()) {
    conversation.value.push({ role: 'assistant', content: currentAiText.value })
    currentAiText.value = ''
    scrollDown()
  }
}

function waitForPlaybackThenListen() {
  const check = () => {
    if (!props.visible || !loopActive) return
    if (voice.state.value === 'idle' || voice.state.value === 'listening') {
      doListenCycle()
    } else {
      setTimeout(check, 300)
    }
  }
  check()
}

// ===== 交互 =====
function handleInterrupt() {
  if (voice.state.value === 'speaking') {
    voice.interrupt()
    finalizeAiMessage()
    setTimeout(() => {
      if (props.visible && loopActive) doListenCycle()
    }, 300)
  }
}

function handleBack() {
  cleanup()
  emit('update:visible', false)
}

function cleanup() {
  loopActive = false
  voice.stopListening()
  voice.interrupt()
  voice.reset()
  chatStore.onStreamChunk = null
  currentAiText.value = ''
  errorText.value = ''
}

function handleToggleTts() {
  ttsEnabled.value = !ttsEnabled.value
  if (!ttsEnabled.value) {
    // 关闭 TTS 时，停止当前播报
    voice.interrupt()
    // 如果还在流式输出中，恢复到 thinking 状态
    if (chatStore.isStreaming) {
      voice.reset()
      voice.state.value = 'thinking'
    }
  }
}

let scrollTouchActive = false

function handleScrollTouchStart() {
  scrollTouchActive = true
}

function handleScrollTouchEnd() {
  scrollTouchActive = false
}

function handleScroll() {
  // 只有手指触摸时的滚动才算用户主动滚动
  if (scrollTouchActive) {
    userScrolled.value = true
  }
}

function scrollDown() {
  if (userScrolled.value) return
  nextTick(() => {
    scrollAnchor.value = scrollAnchor.value === 'cv-end-a' ? 'cv-end-b' : 'cv-end-a'
  })
}
</script>

<template>
  <view v-if="visible" class="vo" :class="{ 'care-mode': userStore.careMode }">
    <!-- 顶部蓝色区域 -->
    <view class="vo-top">
      <!-- 导航 -->
      <view class="vo-nav">
        <view class="vo-nav-back" @tap="handleBack">
          <SvgIcon name="chevron-right" :size="careIcon(18)" color="#fff" style="transform: rotate(180deg)" />
          <text class="vo-nav-text">返回</text>
        </view>
        <text class="vo-nav-title">AI 语音问诊</text>
        <view class="vo-nav-ph" />
      </view>
      <!-- 状态球 -->
      <view class="vo-indicator">
        <view class="vo-orb" :class="'is-' + voice.state.value">
          <SvgIcon
            :name="voice.state.value === 'listening' ? 'mic' : 'sparkles'"
            :size="careIcon(28)"
            color="#fff"
          />
          <view v-if="voice.state.value === 'listening'" class="orb-ripple r1" />
          <view v-if="voice.state.value === 'listening'" class="orb-ripple r2" />
          <view v-if="voice.state.value === 'thinking'" class="orb-spin" />
          <view v-if="voice.state.value === 'speaking'" class="orb-ring" />
        </view>
        <text class="vo-label">{{ stateLabel(voice.state.value) }}</text>
        <text v-if="errorText" class="vo-err">{{ errorText }}</text>
        <text
          v-if="voice.state.value === 'listening' && voice.recognizedText.value"
          class="vo-rt"
        >"{{ voice.recognizedText.value }}"</text>
      </view>
    </view>

    <!-- 对话区（flex:1 可滚动） -->
    <view class="vo-body">
      <scroll-view
        class="vo-scroll"
        scroll-y
        :scroll-into-view="scrollAnchor"
        scroll-with-animation
        @touchstart="handleScrollTouchStart"
        @touchend="handleScrollTouchEnd"
        @scroll="handleScroll"
      >
        <view v-if="conversation.length === 0 && !currentAiText" class="vo-hint">
          <text class="vo-hint-text">说出您的症状，AI医生为您解答</text>
        </view>

        <template v-for="(msg, idx) in conversation" :key="idx">
          <view v-if="msg.role === 'user'" class="msg msg-r">
            <view class="bbl bbl-u">
              <text class="bbl-t">{{ msg.content }}</text>
            </view>
          </view>
          <view v-else class="msg msg-l">
            <image class="ai-ava" src="/static/logo.png" mode="aspectFill" />
            <view class="bbl bbl-a">
              <text class="bbl-t">{{ msg.content }}</text>
            </view>
          </view>
        </template>

        <!-- 流式输出中 -->
        <view v-if="currentAiText" class="msg msg-l">
          <image class="ai-ava" src="/static/logo.png" mode="aspectFill" />
          <view class="bbl bbl-a bbl-s">
            <text class="bbl-t">{{ currentAiText }}</text>
          </view>
        </view>

        <view id="cv-end-a" style="height:4rpx" />
        <view id="cv-end-b" style="height:4rpx" />
      </scroll-view>
    </view>

    <!-- 底部固定区 -->
    <view class="vo-foot">
      <view
        v-if="voice.state.value === 'speaking'"
        class="vo-cut"
        @tap="handleInterrupt"
      >
        <text class="vo-cut-t">点击打断播报</text>
      </view>
      <view class="vo-btns">
        <view class="vo-btn-col">
          <view class="vo-hang" @tap="handleBack">
            <SvgIcon name="phone-off" :size="careIcon(22)" color="#fff" />
          </view>
          <text class="vo-hang-t">结束通话</text>
        </view>
        <view class="vo-btn-col vo-btn-side" @tap="handleToggleTts">
          <view class="vo-btn-circle" :class="{ 'is-off': !ttsEnabled }">
            <SvgIcon :name="ttsEnabled ? 'volume-2' : 'volume-x'" :size="careIcon(18)" :color="ttsEnabled ? '#4facfe' : '#999'" />
          </view>
          <text class="vo-btn-label">{{ ttsEnabled ? '语音播报' : '已静音' }}</text>
        </view>
      </view>
    </view>
  </view>
</template>

<style scoped lang="scss">
.vo {
  position: fixed;
  top: 0; left: 0; right: 0; bottom: 0;
  z-index: 999;
  display: flex;
  flex-direction: column;
  background: #f5f6fa;
}

// ===== 顶部蓝色区 =====
.vo-top {
  flex-shrink: 0;
  background: linear-gradient(135deg, #1a6dfa 0%, #4facfe 100%);
  padding-top: env(safe-area-inset-top);
  border-radius: 0 0 40rpx 40rpx;
}

.vo-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16rpx 28rpx;
}

.vo-nav-back {
  display: flex; align-items: center; gap: 4rpx;
  padding: 8rpx;
  &:active { opacity: 0.6; }
}

.vo-nav-text { font-size: 28rpx; color: rgba(255,255,255,0.9); }
.vo-nav-title { font-size: 32rpx; font-weight: 600; color: #fff; }
.vo-nav-ph { width: 80rpx; }

// 状态指示
.vo-indicator {
  display: flex; flex-direction: column; align-items: center;
  padding: 24rpx 0 36rpx;
}

.vo-orb {
  position: relative;
  width: 120rpx; height: 120rpx;
  border-radius: 60rpx;
  display: flex; align-items: center; justify-content: center;
  margin-bottom: 16rpx;
  transition: background 0.3s, box-shadow 0.3s;
}

.vo-orb.is-idle { background: rgba(255,255,255,0.2); }
.vo-orb.is-listening { background: #07c160; box-shadow: 0 0 30rpx rgba(7,193,96,0.5); }
.vo-orb.is-thinking { background: #f59e0b; box-shadow: 0 0 30rpx rgba(245,158,11,0.5); }
.vo-orb.is-speaking { background: #4facfe; box-shadow: 0 0 30rpx rgba(79,172,254,0.5); }

.orb-ripple {
  position: absolute; top: 0; left: 0;
  width: 120rpx; height: 120rpx;
  border-radius: 60rpx;
  border: 3rpx solid rgba(7,193,96,0.6);
  animation: rpl 2s ease-out infinite;
}
.r2 { animation-delay: 1s; }
@keyframes rpl { 0% { transform: scale(1); opacity: 0.6; } 100% { transform: scale(1.8); opacity: 0; } }

.orb-spin {
  position: absolute; top: -10rpx; left: -10rpx; right: -10rpx; bottom: -10rpx;
  border-radius: 50%;
  border: 3rpx solid transparent; border-top-color: #fff; border-right-color: #fff;
  animation: spin 0.8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.orb-ring {
  position: absolute; top: -8rpx; left: -8rpx; right: -8rpx; bottom: -8rpx;
  border-radius: 50%;
  border: 4rpx solid rgba(255,255,255,0.4);
  animation: rng 1s ease-in-out infinite alternate;
}
@keyframes rng { 0% { transform: scale(1); opacity: 0.3; } 100% { transform: scale(1.15); opacity: 0.8; } }

.vo-label { font-size: 26rpx; color: rgba(255,255,255,0.9); }
.vo-err { font-size: 24rpx; color: #fca5a5; margin-top: 6rpx; }
.vo-rt { font-size: 24rpx; color: rgba(255,255,255,0.65); margin-top: 10rpx; padding: 0 48rpx; text-align: center; }

// ===== 对话区（flex:1 填满剩余空间）=====
.vo-body {
  flex: 1;
  overflow: hidden;
  padding: 0 24rpx;
}

.vo-scroll {
  height: 100%;
  padding: 24rpx 0;
}

.vo-hint {
  padding: 60rpx 0;
  text-align: center;
}
.vo-hint-text { font-size: 26rpx; color: $text-placeholder; }

// 消息气泡
.msg { display: flex; margin-bottom: 20rpx; }
.msg-r { justify-content: flex-end; }
.msg-l { justify-content: flex-start; align-items: flex-start; gap: 10rpx; }

.ai-ava { flex-shrink: 0; width: 48rpx; height: 48rpx; border-radius: 24rpx; }

.bbl { max-width: 78%; padding: 18rpx 24rpx; border-radius: 20rpx; }
.bbl-u { background: $primary-color; border-bottom-right-radius: 6rpx; }
.bbl-u .bbl-t { color: #fff; }
.bbl-a { background: #f0f4ff; border-bottom-left-radius: 6rpx; }
.bbl-a .bbl-t { color: $text-primary; }
.bbl-t { font-size: 28rpx; line-height: 1.65; }

.bbl-s::after {
  content: ''; display: inline-block;
  width: 6rpx; height: 24rpx;
  background: $primary-color; margin-left: 4rpx; vertical-align: middle;
  animation: blk 0.8s infinite;
}
@keyframes blk { 0%,100% { opacity: 1; } 50% { opacity: 0; } }

// ===== 底部固定区 =====
.vo-foot {
  flex-shrink: 0;
  display: flex; flex-direction: column; align-items: center;
  padding: 12rpx 0 20rpx;
  padding-bottom: calc(120rpx + env(safe-area-inset-bottom));
  background: #f5f6fa;
}

.vo-cut {
  margin-bottom: 12rpx;
  &:active { opacity: 0.7; }
}
.vo-cut-t {
  font-size: 24rpx; color: $primary-color;
  padding: 8rpx 28rpx; background: $primary-light; border-radius: 28rpx;
}

.vo-btns {
  position: relative;
  display: flex; align-items: flex-start; justify-content: center;
}

.vo-btn-col {
  display: flex; flex-direction: column; align-items: center; gap: 8rpx;
}

.vo-btn-side {
  position: absolute; right: 60rpx; top: 0;
}

.vo-btn-circle {
  width: 72rpx; height: 72rpx; border-radius: 36rpx;
  background: #fff;
  box-shadow: 0 2rpx 12rpx rgba(0,0,0,0.08);
  display: flex; align-items: center; justify-content: center;
  transition: all 0.2s;
  &:active { opacity: 0.7; }
  &.is-off { background: #f0f0f0; }
}

.vo-btn-label { font-size: 22rpx; color: $text-secondary; }

.vo-hang {
  width: 88rpx; height: 88rpx; border-radius: 44rpx;
  background: #ee4d4d;
  box-shadow: 0 4rpx 16rpx rgba(238,77,77,0.3);
  display: flex; align-items: center; justify-content: center;
  &:active { opacity: 0.8; }
}
.vo-hang-t { font-size: 22rpx; color: $text-secondary; }

// ===== 关怀模式 =====
.vo.care-mode {
  .vo-nav-text { font-size: 36rpx; }
  .vo-nav-title { font-size: 40rpx; }
  .vo-label { font-size: 34rpx; }
  .vo-rt { font-size: 32rpx; }
  .vo-err { font-size: 30rpx; }
  .vo-hint-text { font-size: 32rpx; }
  .bbl-t { font-size: 36rpx; }
  .vo-cut-t { font-size: 30rpx; }
  .vo-hang { width: 104rpx; height: 104rpx; border-radius: 52rpx; }
  .vo-hang-t { font-size: 28rpx; }
  .vo-btn-circle { width: 88rpx; height: 88rpx; border-radius: 44rpx; }
  .vo-btn-label { font-size: 28rpx; }
  .vo-orb { width: 148rpx; height: 148rpx; border-radius: 74rpx; }
  .orb-ripple { width: 148rpx; height: 148rpx; border-radius: 74rpx; }
  .ai-ava { width: 60rpx; height: 60rpx; border-radius: 30rpx; }
}
</style>
