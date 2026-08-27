<script setup lang="ts">
import { ref, onMounted } from 'vue'
import CustomTabBar from '@shared/components/CustomTabBar.vue'
import SvgIcon from '@shared/components/SvgIcon.vue'
import { useUserStore } from '@shared/stores/user'
import { useSessionStore } from '@shared/stores/session'
import { useChatStore } from '@shared/stores/chat'
import { APP_VERSION, API_BASE_URL } from '@shared/utils/constants'

const userStore = useUserStore()
const sessionStore = useSessionStore()
const chatStore = useChatStore()
const editingNickname = ref(false)
const nicknameInput = ref('')

onMounted(() => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  userStore.loadProfile()
})

function getAvatarUrl() {
  const url = userStore.userInfo?.avatar_url
  if (!url) return ''
  if (url.startsWith('http')) return url
  return `${API_BASE_URL}${url}`
}

function getUserName() {
  return userStore.userInfo?.nickname || '用户'
}

function handleChooseAvatar(e: any) {
  const tempUrl = e.detail?.avatarUrl
  if (!tempUrl) return
  userStore.uploadAvatar(tempUrl).then(() => {
    uni.showToast({ title: '头像已更新', icon: 'success' })
  }).catch(() => {
    uni.showToast({ title: '更新头像失败', icon: 'none' })
  })
}

function startEditNickname() {
  nicknameInput.value = getUserName()
  editingNickname.value = true
}

function handleNicknameConfirm(e: any) {
  const val = (e.detail?.value || '').trim()
  editingNickname.value = false
  if (!val || val === userStore.userInfo?.nickname) return
  userStore.updateNickname(val).then(() => {
    uni.showToast({ title: '昵称已更新', icon: 'success' })
  }).catch(() => {
    uni.showToast({ title: '更新昵称失败', icon: 'none' })
  })
}

async function handleClearAllSessions() {
  const confirmed = await new Promise<boolean>((resolve) => {
    uni.showModal({
      title: '清除所有对话',
      content: '将删除所有对话记录，此操作不可撤销，确定继续？',
      confirmText: '确定清除',
      confirmColor: '#ee0a24',
      success: (res) => resolve(res.confirm),
    })
  })
  if (!confirmed) return

  uni.showLoading({ title: '清除中...' })
  try {
    // Delete all sessions
    const sessionUids = sessionStore.sessions.map(s => s.session_uid)
    for (const uid of sessionUids) {
      await sessionStore.deleteSession(uid)
    }
    chatStore.clearMessages()
    uni.hideLoading()
    uni.showToast({ title: '已清除所有对话', icon: 'success' })
  } catch {
    uni.hideLoading()
    uni.showToast({ title: '清除失败', icon: 'none' })
  }
}

function handleHistory() {
  uni.navigateTo({ url: '/pages/history/history' })
}

function handleFeedback() {
  uni.navigateTo({ url: '/pages/feedback/list/list' })
}

function handleExamReminders() {
  uni.navigateTo({ url: '/pages/exam-reminder/list/list' })
}

function handleExamRecords() {
  uni.navigateTo({ url: '/pages/exam-record/list/list' })
}

function handleTimeline() {
  uni.navigateTo({ url: '/pages/timeline/timeline' })
}

function handleMedicalRecords() {
  uni.navigateTo({ url: '/pages/medical-record/list/list' })
}

const careIcon = (normal: number) => userStore.careMode ? Math.round(normal * 1.35) : normal

function handleToggleCareMode() {
  const enabled = userStore.toggleCareMode()
  uni.showToast({ title: enabled ? '关怀模式已开启' : '关怀模式已关闭', icon: 'none' })
}

function handleAbout() {
  uni.showModal({
    title: '关于智益康',
    content: `版本: v${APP_VERSION}\n\n智益康是一款智能健康问诊小程序，基于先进的AI技术，为用户提供专业的健康指导和咨询服务。`,
    showCancel: false,
    confirmText: '确定',
  })
}

function handleLogout() {
  uni.showModal({
    title: '退出登录',
    content: '确定要退出登录吗？',
    confirmText: '退出',
    confirmColor: '#ee0a24',
    success: (res) => {
      if (res.confirm) {
        sessionStore.sessions.splice(0)
        chatStore.clearMessages()
        userStore.logout()
      }
    },
  })
}
</script>

<template>
  <view class="page" :class="{ 'care-mode': userStore.careMode }">
    <scroll-view class="scroll" scroll-y>
    <!-- User profile card -->
    <view class="profile-card">
      <button class="avatar-btn" open-type="chooseAvatar" @chooseavatar="handleChooseAvatar">
        <image
          v-if="getAvatarUrl()"
          class="avatar-img"
          :src="getAvatarUrl()"
          mode="aspectFill"
        />
        <view v-else class="avatar-placeholder">
          <text class="avatar-text">{{ getUserName().slice(0, 1) }}</text>
        </view>
        <text class="avatar-edit-hint">点击更换</text>
      </button>
      <view class="user-info" @tap="startEditNickname">
        <input
          v-if="editingNickname"
          class="nickname-input"
          type="nickname"
          :value="nicknameInput"
          :focus="true"
          @blur="handleNicknameConfirm"
          @confirm="handleNicknameConfirm"
        />
        <text v-else class="nickname">{{ getUserName() }}</text>
        <text class="user-label">点击修改昵称</text>
      </view>
    </view>

    <!-- Menu list -->
    <view class="section">
      <text class="section-title">功能</text>

      <view class="menu-list">
        <!-- History -->
        <view class="menu-item" @tap="handleHistory">
          <view class="menu-left">
            <view class="menu-icon-wrap menu-icon-purple">
              <SvgIcon name="history" :size="careIcon(20)" color="#7c3aed" />
            </view>
            <text class="menu-label">历史咨询</text>
          </view>
          <text class="menu-arrow">›</text>
        </view>

        <!-- Clear all sessions -->
        <view class="menu-item" @tap="handleClearAllSessions">
          <view class="menu-left">
            <view class="menu-icon-wrap menu-icon-red">
              <SvgIcon name="trash-2" :size="careIcon(20)" color="#e53935" />
            </view>
            <text class="menu-label">清除所有对话</text>
          </view>
          <text class="menu-arrow">›</text>
        </view>

        <!-- Timeline -->
        <view class="menu-item" @tap="handleTimeline">
          <view class="menu-left">
            <view class="menu-icon-wrap menu-icon-green">
              <SvgIcon name="history" :size="careIcon(20)" color="#21a675" />
            </view>
            <text class="menu-label">就诊记录</text>
          </view>
          <text class="menu-arrow">›</text>
        </view>

        <!-- Medical Records -->
        <view class="menu-item" @tap="handleMedicalRecords">
          <view class="menu-left">
            <view class="menu-icon-wrap menu-icon-green">
              <SvgIcon name="clipboard-list" :size="careIcon(20)" color="#21a675" />
            </view>
            <text class="menu-label">我的病历</text>
          </view>
          <text class="menu-arrow">›</text>
        </view>

        <!-- Exam Reminders -->
        <view class="menu-item" @tap="handleExamRecords">
          <view class="menu-left">
            <view class="menu-icon-wrap menu-icon-green">
              <SvgIcon name="clipboard-list" :size="careIcon(20)" color="#21a675" />
            </view>
            <text class="menu-label">检查记录</text>
          </view>
          <text class="menu-arrow">›</text>
        </view>

        <view class="menu-item" @tap="handleExamReminders">
          <view class="menu-left">
            <view class="menu-icon-wrap menu-icon-green">
              <SvgIcon name="alert-triangle" :size="careIcon(20)" color="#21a675" />
            </view>
            <text class="menu-label">复诊提醒</text>
          </view>
          <text class="menu-arrow">›</text>
        </view>

        <!-- Feedback -->
        <view class="menu-item" @tap="handleFeedback">
          <view class="menu-left">
            <view class="menu-icon-wrap menu-icon-orange">
              <SvgIcon name="message-square" :size="careIcon(20)" color="#ea580c" />
            </view>
            <text class="menu-label">问题反馈</text>
          </view>
          <text class="menu-arrow">›</text>
        </view>

        <!-- Care Mode -->
        <view class="menu-item">
          <view class="menu-left">
            <view class="menu-icon-wrap menu-icon-green">
              <SvgIcon name="heart" :size="careIcon(20)" color="#16a34a" />
            </view>
            <view class="menu-label-group">
              <text class="menu-label">关怀模式</text>
              <text class="menu-desc">字体和按钮更大，更方便操作</text>
            </view>
          </view>
          <switch :checked="userStore.careMode" color="#16a34a" @change="handleToggleCareMode" />
        </view>

        <!-- About -->
        <view class="menu-item" @tap="handleAbout">
          <view class="menu-left">
            <view class="menu-icon-wrap menu-icon-blue">
              <SvgIcon name="info" :size="careIcon(20)" color="#1a8a5f" />
            </view>
            <text class="menu-label">关于智益康</text>
          </view>
          <view class="menu-right">
            <text class="menu-version">v{{ APP_VERSION }}</text>
            <text class="menu-arrow">›</text>
          </view>
        </view>
      </view>
    </view>

    <!-- Logout -->
    <view class="section">
      <view class="logout-btn" @tap="handleLogout">
        <text class="logout-text">退出登录</text>
      </view>
    </view>

    <view class="bottom-space" />
    </scroll-view>

    <CustomTabBar active="profile" />
  </view>
</template>

<style scoped lang="scss">
@use '../../styles/care-mode' as care;

.page {
  @include care.mode;
  height: 100vh;
  background: $bg-color;
  position: relative;
}

.scroll {
  height: calc(100vh - 100rpx - env(safe-area-inset-bottom));
}

.bottom-space {
  height: 32rpx;
}

.profile-card {
  background: linear-gradient(180deg, $primary-light 0%, $white 60%);
  padding: 48rpx;
  display: flex;
  align-items: center;
  gap: 32rpx;
  margin-bottom: 24rpx;
}

.avatar-btn {
  flex-shrink: 0;
  width: 128rpx;
  padding: 0;
  margin: 0;
  border: none;
  background: transparent;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
  line-height: normal;

  &::after {
    border: none;
  }
}

.avatar-img {
  width: 128rpx;
  height: 128rpx;
  border-radius: 64rpx;
}

.avatar-placeholder {
  width: 128rpx;
  height: 128rpx;
  border-radius: 64rpx;
  background: $primary-color;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-text {
  font-size: 56rpx;
  font-weight: bold;
  color: $white;
}

.avatar-edit-hint {
  font-size: 20rpx;
  color: $text-placeholder;
}

.user-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.nickname {
  font-size: $font-size-xl;
  font-weight: bold;
  color: $text-primary;
}

.nickname-input {
  font-size: $font-size-xl;
  font-weight: bold;
  color: $text-primary;
  border-bottom: 2rpx solid $primary-color;
  padding-bottom: 4rpx;
}

.user-label {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

.section {
  padding: 0 24rpx;
  margin-bottom: 24rpx;
}

.section-title {
  font-size: $font-size-sm;
  color: $text-placeholder;
  padding: 16rpx 24rpx 12rpx;
  display: block;
}

.menu-list {
  background: $white;
  border-radius: $radius-lg;
  overflow: hidden;
}

.menu-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 28rpx 32rpx;
  border-bottom: 2rpx solid $border-color;
  background: $white;

  &:last-child {
    border-bottom: none;
  }

  &:active {
    background: #f8f8f8;
  }
}

.menu-left {
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.menu-right {
  display: flex;
  align-items: center;
  gap: 8rpx;
}

.menu-icon-wrap {
  width: 64rpx;
  height: 64rpx;
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.menu-icon-blue {
  background: $primary-light;
}

.menu-icon-purple {
  background: #f0e8ff;
}

.menu-icon-red {
  background: #ffeef0;
}

.menu-icon-orange {
  background: #fff4e6;
}

.menu-icon-green {
  background: #dcfce7;
}

.menu-icon {
  font-size: 32rpx;
}

.menu-label {
  font-size: $font-size-base;
  color: $text-primary;
}

.menu-version {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

.menu-arrow {
  font-size: 40rpx;
  color: $text-placeholder;
  font-weight: 300;
}

.logout-btn {
  background: $white;
  border-radius: $radius-lg;
  padding: 32rpx;
  text-align: center;

  &:active {
    background: #f8f8f8;
  }
}

.logout-text {
  font-size: $font-size-md;
  color: $danger-color;
  font-weight: bold;
}

.menu-label-group {
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.menu-desc {
  font-size: $font-size-xs;
  color: $text-placeholder;
}
</style>
