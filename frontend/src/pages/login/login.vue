<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useUserStore } from '../../stores/user'

const userStore = useUserStore()
const loading = ref(false)
const agreed = ref(false)

// Profile setup step (after WeChat login, before entering app)
const showProfileSetup = ref(false)
const tempAvatarUrl = ref('')
const tempNickname = ref('')

// H5 admin login
// #ifdef H5
const isH5 = true
// #endif
// #ifndef H5
const isH5 = false
// #endif
const adminUsername = ref('')
const adminPassword = ref('')

// Doctor login easter egg (5 taps on logo)
const showDoctorLogin = ref(false)
const tapCount = ref(0)
let tapTimer: ReturnType<typeof setTimeout> | null = null

const statusBarHeight = uni.getSystemInfoSync().statusBarHeight || 0

onMounted(() => {
  // If already logged in, redirect based on role
  if (userStore.isLoggedIn) {
    if (userStore.isAdmin) {
      uni.reLaunch({ url: '/pages/admin/patients/patients' })
    } else if (userStore.isDoctor) {
      uni.reLaunch({ url: '/pages/doctor-portal/consultations/consultations' })
    } else {
      uni.reLaunch({ url: '/pages/patient-home/patient-home' })
    }
  }
})

async function handleAdminLogin() {
  if (!adminUsername.value.trim() || !adminPassword.value.trim()) {
    uni.showToast({ title: '请输入用户名和密码', icon: 'none' })
    return
  }
  if (loading.value) return
  loading.value = true
  try {
    await userStore.adminLogin(adminUsername.value.trim(), adminPassword.value.trim())
  } catch (err: any) {
    uni.showToast({
      title: err.message || '登录失败，请重试',
      icon: 'none',
      duration: 3000,
    })
  } finally {
    loading.value = false
  }
}

function handleLogoTap() {
  if (isH5) return
  tapCount.value += 1
  if (tapTimer) clearTimeout(tapTimer)
  if (tapCount.value >= 5) {
    showDoctorLogin.value = true
    tapCount.value = 0
    tapTimer = null
  } else {
    tapTimer = setTimeout(() => {
      tapCount.value = 0
      tapTimer = null
    }, 5000)
  }
}

function hideDoctorLogin() {
  showDoctorLogin.value = false
}

async function handleDoctorLogin() {
  if (!agreed.value) {
    uni.showToast({ title: '请先同意隐私协议', icon: 'none' })
    return
  }
  if (loading.value) return
  loading.value = true

  try {
    const loginRes = await new Promise<{ code: string }>((resolve, reject) => {
      uni.login({
        provider: 'weixin',
        success: (res) => {
          if (res.code) resolve({ code: res.code })
          else reject(new Error('获取登录code失败'))
        },
        fail: (err) => reject(new Error(err.errMsg || '登录失败')),
      })
    })

    await userStore.login(loginRes.code)

    if (userStore.userInfo?.role === 'doctor') {
      uni.reLaunch({ url: '/pages/doctor-portal/consultations/consultations' })
    } else {
      // Not an authorized doctor, logout and show error
      userStore.logout()
      uni.showToast({
        title: '您的账号未获得医生授权，请联系管理员',
        icon: 'none',
        duration: 3000,
      })
      showDoctorLogin.value = true
    }
  } catch (err: any) {
    uni.showToast({
      title: err.message || '登录失败，请重试',
      icon: 'none',
      duration: 3000,
    })
  } finally {
    loading.value = false
  }
}

async function handleLogin() {
  if (!agreed.value) {
    uni.showToast({
      title: '请先同意隐私协议',
      icon: 'none',
    })
    return
  }

  if (loading.value) return
  loading.value = true

  try {
    const loginRes = await new Promise<{ code: string }>((resolve, reject) => {
      uni.login({
        provider: 'weixin',
        success: (res) => {
          if (res.code) {
            resolve({ code: res.code })
          } else {
            reject(new Error('获取登录code失败'))
          }
        },
        fail: (err) => {
          reject(new Error(err.errMsg || '登录失败'))
        },
      })
    })

    await userStore.login(loginRes.code)

    // Check if user needs to set up profile (first-time login for patients)
    const nickname = userStore.userInfo?.nickname || ''
    const userRole = userStore.userInfo?.role

    if (userRole === 'admin') {
      uni.reLaunch({ url: '/pages/admin/patients/patients' })
    } else if (userRole === 'doctor') {
      uni.reLaunch({ url: '/pages/doctor-portal/consultations/consultations' })
    } else if (!nickname || nickname === '微信用户') {
      showProfileSetup.value = true
    } else {
      uni.reLaunch({ url: '/pages/patient-home/patient-home' })
    }
  } catch (err: any) {
    uni.showToast({
      title: err.message || '登录失败，请重试',
      icon: 'none',
      duration: 3000,
    })
  } finally {
    loading.value = false
  }
}

function toggleAgreed() {
  agreed.value = !agreed.value
}

// Profile setup handlers
function handleChooseAvatar(e: any) {
  tempAvatarUrl.value = e.detail.avatarUrl
}

function handleNicknameInput(e: any) {
  tempNickname.value = e.detail.value
}

async function handleFinishSetup() {
  loading.value = true
  try {
    // Upload avatar if selected
    if (tempAvatarUrl.value) {
      await userStore.uploadAvatar(tempAvatarUrl.value)
    }
    // Update nickname if provided
    if (tempNickname.value.trim()) {
      await userStore.updateNickname(tempNickname.value.trim())
    }
  } catch {
    // Silently continue even if profile update fails
  } finally {
    loading.value = false
  }
  uni.reLaunch({ url: '/pages/patient-home/patient-home' })
}

function handleSkipSetup() {
  uni.reLaunch({ url: '/pages/patient-home/patient-home' })
}
</script>

<template>
  <view class="page">
    <!-- Status bar placeholder -->
    <view class="status-bar" :style="{ height: `${statusBarHeight}px` }" />

    <!-- Profile Authorization Popup -->
    <view v-if="showProfileSetup" class="popup-mask" @tap.self="handleSkipSetup">
      <view class="popup-card">
        <text class="popup-title">授权头像和昵称</text>
        <text class="popup-desc">为了更好的体验，请授权使用您的微信头像和昵称</text>

        <!-- Avatar picker -->
        <button class="popup-avatar-btn" open-type="chooseAvatar" @chooseavatar="handleChooseAvatar">
          <image
            v-if="tempAvatarUrl"
            class="popup-avatar-img"
            :src="tempAvatarUrl"
            mode="aspectFill"
          />
          <view v-else class="popup-avatar-placeholder">
            <text class="popup-avatar-icon">👤</text>
          </view>
          <text class="popup-avatar-hint">{{ tempAvatarUrl ? '已选择，点击更换' : '点击授权头像' }}</text>
        </button>

        <!-- Nickname input -->
        <view class="popup-nickname-wrap">
          <input
            class="popup-nickname-input"
            type="nickname"
            placeholder="点击授权微信昵称"
            placeholder-class="input-placeholder"
            @change="handleNicknameInput"
          />
        </view>

        <!-- Confirm button -->
        <button
          class="popup-confirm-btn"
          :loading="loading"
          :disabled="loading"
          @tap="handleFinishSetup"
        >
          <text class="popup-confirm-text">{{ loading ? '保存中...' : '确认授权' }}</text>
        </button>

        <text class="popup-skip" @tap="handleSkipSetup">暂不授权</text>
      </view>
    </view>

    <!-- Main content (login step) -->
    <view class="content">
      <!-- Logo area -->
      <view class="logo-area">
        <image class="logo-img" src="/static/logo.png" mode="aspectFit" @tap="handleLogoTap" />
        <text class="app-name">{{ isH5 ? '智慢康管理端' : showDoctorLogin ? '智慢康医生端' : '智慢康' }}</text>
        <text class="app-subtitle">{{ isH5 ? '管理员登录' : showDoctorLogin ? '授权医生微信登录' : '智能慢性病康复问诊服务' }}</text>
      </view>

      <!-- H5: Admin login form (web browser) -->
      <view v-if="isH5" class="admin-form">
        <input
          class="admin-input"
          v-model="adminUsername"
          placeholder="请输入用户名"
          placeholder-class="input-placeholder"
        />
        <input
          class="admin-input"
          v-model="adminPassword"
          password
          placeholder="请输入密码"
          placeholder-class="input-placeholder"
        />
        <button
          class="admin-login-btn"
          :loading="loading"
          :disabled="loading"
          @tap="handleAdminLogin"
        >
          <text class="login-btn-text">{{ loading ? '登录中...' : '登录' }}</text>
        </button>
      </view>

      <!-- Mini-program: Feature cards (patient mode) -->
      <view v-if="!isH5 && !showDoctorLogin" class="features">
        <view class="feature-item">
          <text class="feature-icon">⚡</text>
          <text class="feature-text">AI 实时解答康复问题</text>
        </view>
        <view class="feature-item">
          <text class="feature-icon">🔒</text>
          <text class="feature-text">数据安全，隐私保护</text>
        </view>
        <view class="feature-item">
          <text class="feature-icon">📋</text>
          <text class="feature-text">历史记录随时查看</text>
        </view>
      </view>

      <!-- Mini-program: Doctor login info -->
      <view v-if="!isH5 && showDoctorLogin" class="doctor-info">
        <view class="feature-item">
          <text class="feature-icon">👨‍⚕️</text>
          <text class="feature-text">使用微信登录进入医生工作台</text>
        </view>
        <view class="feature-item">
          <text class="feature-icon">🔐</text>
          <text class="feature-text">需由管理员授权后方可使用</text>
        </view>
      </view>
    </view>

    <!-- Bottom area (WeChat login - mini-program only) -->
    <view v-if="!isH5 && !showProfileSetup" class="bottom-area">
      <!-- Privacy agreement -->
      <view class="agreement" @tap="toggleAgreed">
        <view :class="['checkbox', agreed ? 'checkbox-checked' : '']">
          <text v-if="agreed" class="checkbox-icon">✓</text>
        </view>
        <text class="agreement-text">
          我已阅读并同意<text class="link">《用户隐私协议》</text>
        </text>
      </view>

      <!-- Login button -->
      <button
        v-if="!showDoctorLogin"
        :class="['login-btn', agreed ? 'login-btn-active' : 'login-btn-inactive']"
        :loading="loading"
        :disabled="loading"
        @tap="handleLogin"
      >
        <text class="login-btn-text">{{ loading ? '登录中...' : '微信一键登录' }}</text>
      </button>

      <!-- Doctor WeChat login button -->
      <button
        v-if="showDoctorLogin"
        :class="['login-btn', 'login-btn-doctor', agreed ? 'login-btn-active' : 'login-btn-inactive']"
        :loading="loading"
        :disabled="loading"
        @tap="handleDoctorLogin"
      >
        <text class="login-btn-text">{{ loading ? '登录中...' : '医生微信登录' }}</text>
      </button>

      <text v-if="!showDoctorLogin" class="hint">登录即可享受完整的慢性病康复问诊服务</text>
      <text v-if="showDoctorLogin" class="hint-link" @tap="hideDoctorLogin">返回患者登录</text>
    </view>
  </view>
</template>

<style scoped lang="scss">
@import '../../uni.scss';

.page {
  min-height: 100vh;
  background: linear-gradient(180deg, #e8f3ff 0%, $bg-color 40%, $bg-color 100%);
  display: flex;
  flex-direction: column;
}

.content {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: $spacing-xl;
}

.logo-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 80rpx;
}

.logo-img {
  width: 160rpx;
  height: 160rpx;
  border-radius: 40rpx;
  margin-bottom: 32rpx;
  box-shadow: 0 8rpx 32rpx rgba(25, 137, 250, 0.15);
}

.app-name {
  font-size: 48rpx;
  font-weight: bold;
  color: $text-primary;
  margin-bottom: 16rpx;
}

.app-subtitle {
  font-size: $font-size-base;
  color: $text-secondary;
}

.features {
  display: flex;
  flex-direction: column;
  gap: 24rpx;
  width: 100%;
  max-width: 540rpx;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 20rpx;
  padding: 24rpx 32rpx;
  background: $white;
  border-radius: $radius-lg;
  box-shadow: $shadow-sm;
}

.feature-icon {
  font-size: 40rpx;
}

.feature-text {
  font-size: $font-size-base;
  color: $text-primary;
}

.admin-form {
  width: 100%;
  max-width: 540rpx;
  display: flex;
  flex-direction: column;
  gap: 24rpx;
}

.admin-input {
  width: 100%;
  height: 88rpx;
  background: $white;
  border-radius: $radius-base;
  padding: 0 32rpx;
  font-size: $font-size-base;
  color: $text-primary;
  box-sizing: border-box;
  box-shadow: $shadow-sm;
}

.input-placeholder {
  color: $text-placeholder;
}

.admin-login-btn {
  width: 100%;
  height: 96rpx;
  border-radius: 48rpx;
  background: $primary-color;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
  box-shadow: $shadow-base;
  margin-top: 8rpx;
}

.admin-login-btn::after {
  border: none;
}

.bottom-area {
  padding: 32rpx 48rpx;
  padding-bottom: calc(48rpx + env(safe-area-inset-bottom));
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 24rpx;
}

.agreement {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.checkbox {
  width: 36rpx;
  height: 36rpx;
  border-radius: 8rpx;
  border: 3rpx solid $text-placeholder;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.checkbox-checked {
  background: $primary-color;
  border-color: $primary-color;
}

.checkbox-icon {
  font-size: 24rpx;
  color: $white;
  font-weight: bold;
}

.agreement-text {
  font-size: $font-size-sm;
  color: $text-secondary;
}

.link {
  color: $primary-color;
}

.login-btn {
  width: 100%;
  height: 96rpx;
  border-radius: 48rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
  box-shadow: $shadow-base;
}

.login-btn::after {
  border: none;
}

.login-btn-active {
  background: $primary-color;
}

.login-btn-inactive {
  background: #b0cff7;
}

.login-btn-text {
  font-size: $font-size-lg;
  font-weight: bold;
  color: $white;
}

.hint {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.hint-link {
  font-size: $font-size-sm;
  color: $text-secondary;
  text-align: center;
  padding: 8rpx;
}

.doctor-info {
  display: flex;
  flex-direction: column;
  gap: 24rpx;
  width: 100%;
  max-width: 540rpx;
}

.login-btn-doctor {
  background: #16a34a;
}

.login-btn-doctor.login-btn-inactive {
  background: #86d9a0;
}

/* Profile authorization popup */
.popup-mask {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 999;
}

.popup-card {
  width: 600rpx;
  background: $white;
  border-radius: 32rpx;
  padding: 48rpx 40rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.popup-title {
  font-size: 36rpx;
  font-weight: bold;
  color: $text-primary;
  margin-bottom: 12rpx;
}

.popup-desc {
  font-size: $font-size-sm;
  color: $text-secondary;
  text-align: center;
  margin-bottom: 40rpx;
  line-height: 1.5;
}

.popup-avatar-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12rpx;
  background: transparent;
  border: none;
  padding: 0;
  margin-bottom: 32rpx;
}

.popup-avatar-btn::after {
  border: none;
}

.popup-avatar-img {
  width: 128rpx;
  height: 128rpx;
  border-radius: 50%;
  border: 4rpx solid $primary-color;
}

.popup-avatar-placeholder {
  width: 128rpx;
  height: 128rpx;
  border-radius: 50%;
  background: #f0f7ff;
  border: 4rpx dashed $primary-color;
  display: flex;
  align-items: center;
  justify-content: center;
}

.popup-avatar-icon {
  font-size: 48rpx;
}

.popup-avatar-hint {
  font-size: $font-size-xs;
  color: $primary-color;
}

.popup-nickname-wrap {
  width: 100%;
  background: $bg-color;
  border-radius: $radius-base;
  padding: 0 28rpx;
  margin-bottom: 36rpx;
  height: 80rpx;
  display: flex;
  align-items: center;
}

.popup-nickname-input {
  width: 100%;
  font-size: $font-size-base;
  color: $text-primary;
  text-align: center;
}

.popup-confirm-btn {
  width: 100%;
  height: 88rpx;
  border-radius: 44rpx;
  background: $primary-color;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
  box-shadow: $shadow-base;
}

.popup-confirm-btn::after {
  border: none;
}

.popup-confirm-text {
  font-size: $font-size-lg;
  font-weight: bold;
  color: $white;
}

.popup-skip {
  font-size: $font-size-sm;
  color: $text-placeholder;
  margin-top: 20rpx;
  padding: 8rpx 16rpx;
}
</style>
