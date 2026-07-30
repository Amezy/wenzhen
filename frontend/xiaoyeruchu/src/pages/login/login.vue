<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useUserStore } from '@shared/stores/user'
import { removeToken, removeUserInfo } from '@shared/utils/storage'
import SvgIcon from '@shared/components/SvgIcon.vue'

const userStore = useUserStore()
const loading = ref(false)
const agreed = ref(false)

// Avatar and nickname collected in popup
const tempAvatarUrl = ref('')
const tempNickname = ref('')
const showProfilePopup = ref(false)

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
const showPhoneVerify = ref(false)
const doctorPhone = ref('')
const doctorName = ref('')
const tapCount = ref(0)
let tapTimer: ReturnType<typeof setTimeout> | null = null

const statusBarHeight = uni.getSystemInfoSync().statusBarHeight || 0

onMounted(() => {
  // Re-sync from storage: if token was cleared by 401 handler, update pinia store
  userStore.initFromStorage()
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

async function handlePhoneVerify() {
  const phone = doctorPhone.value.trim()
  const name = doctorName.value.trim()
  if (!name) {
    uni.showToast({ title: '请输入姓名', icon: 'none' })
    return
  }
  if (!phone) {
    uni.showToast({ title: '请输入手机号', icon: 'none' })
    return
  }
  if (!/^1\d{10}$/.test(phone)) {
    uni.showToast({ title: '请输入正确的手机号', icon: 'none' })
    return
  }

  if (loading.value) return
  loading.value = true
  try {
    await userStore.bindDoctor(phone, name)
    uni.showToast({ title: '验证成功', icon: 'success' })
    setTimeout(() => {
      uni.reLaunch({ url: '/pages/doctor-portal/consultations/consultations' })
    }, 500)
  } catch (err: any) {
    uni.showToast({
      title: err.message || '验证失败，请重试',
      icon: 'none',
      duration: 3000,
    })
  } finally {
    loading.value = false
  }
}

function cancelPhoneVerify() {
  showPhoneVerify.value = false
  // Clear login state without navigating (already on login page)
  userStore.token = ''
  userStore.userInfo = null
  removeToken()
  removeUserInfo()
  showDoctorLogin.value = true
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

    // Already a doctor → go directly to portal
    if (userStore.isDoctor) {
      uni.reLaunch({ url: '/pages/doctor-portal/consultations/consultations' })
      return
    }

    // Not a doctor yet → show phone verification
    showPhoneVerify.value = true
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

// Patient login button → login first, then decide if popup needed
async function handleLoginTap() {
  if (!agreed.value) {
    uni.showToast({ title: '请先同意隐私协议', icon: 'none' })
    return
  }
  if (showProfilePopup.value) return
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

    const info = userStore.userInfo
    // Old user with real nickname → skip popup, go directly
    if (info && info.nickname && info.nickname !== '微信用户') {
      if (info.role === 'admin') {
        uni.reLaunch({ url: '/pages/admin/patients/patients' })
      } else {
        // 患者入口登录 → 始终进入患者首页（即使是医生角色）
        uni.reLaunch({ url: '/pages/patient-home/patient-home' })
      }
      return
    }

    // New user or default nickname → show profile popup
    tempAvatarUrl.value = ''
    tempNickname.value = ''
    showProfilePopup.value = true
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

// Confirm from profile popup (new user only)
async function handleConfirmLogin() {
  if (!tempNickname.value.trim()) {
    uni.showToast({ title: '请填写用户名后登录', icon: 'none' })
    return
  }
  if (loading.value) return
  loading.value = true

  try {
    // Upload avatar and update nickname
    if (tempAvatarUrl.value) {
      await userStore.uploadAvatar(tempAvatarUrl.value)
    }
    if (tempNickname.value.trim()) {
      await userStore.updateNickname(tempNickname.value.trim())
    }

    showProfilePopup.value = false

    const info = userStore.userInfo
    if (info?.role === 'admin') {
      uni.reLaunch({ url: '/pages/admin/patients/patients' })
    } else {
      // 患者入口确认登录 → 始终进入患者首页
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

function closeProfilePopup() {
  showProfilePopup.value = false
}

function toggleAgreed() {
  agreed.value = !agreed.value
}

function handleWxAvatar(e: any) {
  tempAvatarUrl.value = e.detail.avatarUrl
}

function handleAlbumAvatar() {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album', 'camera'],
    success: (res) => {
      tempAvatarUrl.value = res.tempFilePaths[0]
    },
  })
}

function handleNicknameChange(e: any) {
  tempNickname.value = e.detail.value
}

function handleNicknameBlur(e: any) {
  tempNickname.value = e.detail.value
}

</script>

<template>
  <view class="page">
    <!-- Status bar placeholder -->
    <view class="status-bar" :style="{ height: `${statusBarHeight}px` }" />

    <!-- Main content -->
    <view class="content">
      <!-- Logo area -->
      <view class="logo-area">
        <image class="logo-img" src="/static/logo.png" mode="aspectFit" @tap="handleLogoTap" />
        <text class="app-name">{{ isH5 ? '智益康管理端' : showDoctorLogin ? '智益康医生端' : '智益康' }}</text>
        <text class="app-subtitle">{{ isH5 ? '管理员登录' : showDoctorLogin ? '授权医生微信登录' : '智能健康问诊服务' }}</text>
      </view>

      <!-- H5: Admin login form -->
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

      <!-- Mini-program: Patient feature highlights -->
      <view v-if="!isH5 && !showDoctorLogin" class="features">
        <view class="feature-item">
          <SvgIcon name="zap" :size="20" color="#f59e0b"  />
          <text class="feature-text">AI 实时解答健康问题</text>
        </view>
        <view class="feature-item">
          <SvgIcon name="lock" :size="20" color="#21a675"  />
          <text class="feature-text">数据安全，隐私保护</text>
        </view>
        <view class="feature-item">
          <SvgIcon name="clipboard-list" :size="20" color="#10b981"  />
          <text class="feature-text">历史记录随时查看</text>
        </view>
      </view>

      <!-- Mini-program: Doctor login info -->
      <view v-if="!isH5 && showDoctorLogin" class="doctor-info">
        <view class="feature-item">
          <SvgIcon name="stethoscope" :size="20" color="#16a34a"  />
          <text class="feature-text">使用微信登录进入医生工作台</text>
        </view>
        <view class="feature-item">
          <SvgIcon name="shield-check" :size="20" color="#21a675"  />
          <text class="feature-text">需由管理员授权后方可使用</text>
        </view>
        <view class="feature-item">
          <SvgIcon name="info" :size="20" color="#f59e0b"  />
          <text class="feature-text">首次登录需绑定医生身份</text>
        </view>
      </view>
    </view>

    <!-- Bottom area (WeChat login - mini-program only) -->
    <view v-if="!isH5" class="bottom-area">
      <!-- Privacy agreement -->
      <view class="agreement" @tap="toggleAgreed">
        <view :class="['checkbox', agreed ? 'checkbox-checked' : '']">
          <text v-if="agreed" class="checkbox-icon">✓</text>
        </view>
        <text class="agreement-text">
          我已阅读并同意<text class="link">《用户隐私协议》</text>
        </text>
      </view>

      <!-- Patient login button -->
      <button
        v-if="!showDoctorLogin"
        :class="['login-btn', agreed ? 'login-btn-active' : 'login-btn-inactive']"
        @tap="handleLoginTap"
      >
        <text class="login-btn-text">微信一键登录</text>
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

      <text v-if="showDoctorLogin" class="hint-link" @tap="hideDoctorLogin">返回患者登录</text>
    </view>

    <!-- Phone verification popup for doctor binding -->
    <view v-if="showPhoneVerify" class="popup-mask">
      <view class="popup-card" @tap.stop>
        <text class="popup-title">医生身份验证</text>
        <text class="popup-tip">请输入管理员预留的姓名和手机号</text>

        <view class="phone-input-area">
          <view class="phone-input-wrap">
            <SvgIcon name="user" :size="16" color="#999" />
            <input
              v-model="doctorName"
              class="phone-input name-input"
              placeholder="请输入真实姓名"
              placeholder-class="input-placeholder"
            />
          </view>
          <view class="phone-input-wrap">
            <text class="phone-prefix">+86</text>
            <input
              v-model="doctorPhone"
              class="phone-input"
              type="number"
              maxlength="11"
              placeholder="请输入手机号"
              placeholder-class="input-placeholder"
            />
          </view>
        </view>

        <view class="popup-actions">
          <view class="popup-cancel-btn" @tap="cancelPhoneVerify">
            <text class="popup-cancel-text">取消</text>
          </view>
          <view
            :class="['popup-confirm-btn', 'phone-verify-btn-wrap', loading ? 'popup-confirm-disabled' : '']"
            @tap="handlePhoneVerify"
          >
            <text class="popup-confirm-text">{{ loading ? '验证中...' : '验证绑定' }}</text>
          </view>
        </view>
      </view>
    </view>

    <!-- Profile popup -->
    <view v-if="showProfilePopup" class="popup-mask">
      <view class="popup-card" @tap.stop>
        <text class="popup-title">完善个人信息</text>
        <text class="popup-tip">请授权或填写用户名后登录</text>

        <!-- Avatar picker -->
        <view class="popup-avatar-area">
          <view class="popup-avatar-preview" @tap="handleAlbumAvatar">
            <image
              v-if="tempAvatarUrl"
              class="popup-avatar-img"
              :src="tempAvatarUrl"
              mode="aspectFill"
            />
            <view v-else class="popup-avatar-placeholder">
              <SvgIcon name="user" :size="24" color="#999"  />
            </view>
          </view>
          <view class="popup-avatar-actions">
            <button class="popup-wx-avatar-btn" open-type="chooseAvatar" @chooseavatar="handleWxAvatar">
              <text class="popup-wx-avatar-text">授权微信头像</text>
            </button>
            <text class="popup-album-link" @tap.stop="handleAlbumAvatar">从相册选择</text>
          </view>
        </view>

        <!-- Nickname input: WeChat authorize + manual input -->
        <view class="popup-nickname-wrap">
          <input
            class="popup-nickname-input"
            type="nickname"
            :value="tempNickname"
            placeholder="点击授权微信昵称或手动输入"
            placeholder-class="input-placeholder"
            @change="handleNicknameChange"
            @blur="handleNicknameBlur"
            @input="handleNicknameBlur"
          />
        </view>
        <text class="popup-nickname-required">* 用户名为必填项</text>

        <!-- Action buttons -->
        <view class="popup-actions">
          <view class="popup-cancel-btn" @tap="closeProfilePopup">
            <text class="popup-cancel-text">取消</text>
          </view>
          <view
            :class="['popup-confirm-btn', loading ? 'popup-confirm-disabled' : '']"
            @tap="handleConfirmLogin"
          >
            <text class="popup-confirm-text">{{ loading ? '登录中...' : '确认登录' }}</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<style scoped lang="scss">

.page {
  min-height: 100vh;
  background: linear-gradient(180deg, $primary-light 0%, $bg-color 40%, $bg-color 100%);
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
  justify-content: center;
  gap: 20rpx;
  padding: 24rpx 32rpx;
  background: $white;
  border-radius: $radius-lg;
  box-shadow: $shadow-sm;
}

.feature-icon {
  font-size: 40rpx;
  flex-shrink: 0;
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

/* Profile popup */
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
  width: 620rpx;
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

.popup-tip {
  font-size: $font-size-sm;
  color: $text-placeholder;
  margin-bottom: 40rpx;
}

.popup-avatar-area {
  display: flex;
  align-items: center;
  gap: 32rpx;
  margin-bottom: 32rpx;
  width: 100%;
}

.popup-avatar-preview {
  flex-shrink: 0;
}

.popup-avatar-img {
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  border: 4rpx solid $primary-color;
}

.popup-avatar-placeholder {
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  background: $bg-color;
  border: 4rpx dashed $border-color;
  display: flex;
  align-items: center;
  justify-content: center;
}

.popup-avatar-icon {
  font-size: 48rpx;
}

.popup-avatar-actions {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.popup-wx-avatar-btn {
  background: $primary-color;
  border-radius: 32rpx;
  padding: 12rpx 28rpx;
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
}

.popup-wx-avatar-btn::after {
  border: none;
}

.popup-wx-avatar-text {
  font-size: $font-size-sm;
  color: $white;
}

.popup-album-link {
  font-size: $font-size-xs;
  color: $text-placeholder;
  text-align: center;
}

.popup-nickname-wrap {
  width: 100%;
  background: $bg-color;
  border-radius: $radius-lg;
  padding: 0 28rpx;
  height: 88rpx;
  display: flex;
  align-items: center;
}

.popup-nickname-input {
  width: 100%;
  font-size: $font-size-base;
  color: $text-primary;
  text-align: center;
}

.popup-nickname-required {
  font-size: $font-size-xs;
  color: $danger-color;
  margin-top: 12rpx;
  align-self: flex-start;
  padding-left: 8rpx;
}

.popup-actions {
  display: flex;
  gap: 24rpx;
  width: 100%;
  margin-top: 36rpx;
}

.popup-cancel-btn {
  flex: 1;
  height: 88rpx;
  border-radius: 44rpx;
  background: $bg-color;
  display: flex;
  align-items: center;
  justify-content: center;

  &:active {
    background: #ebebeb;
  }
}

.popup-cancel-text {
  font-size: $font-size-base;
  color: $text-secondary;
}

.popup-confirm-btn {
  flex: 1;
  height: 88rpx;
  border-radius: 44rpx;
  background: $primary-color;
  display: flex;
  align-items: center;
  justify-content: center;

  &:active {
    opacity: 0.85;
  }
}

.popup-confirm-disabled {
  opacity: 0.6;
}

.popup-confirm-text {
  font-size: $font-size-base;
  font-weight: bold;
  color: $white;
}

.phone-input-area {
  width: 100%;
  padding: 24rpx 0 8rpx;
}

.phone-input-wrap {
  display: flex;
  align-items: center;
  background: $bg-color;
  border-radius: $radius-lg;
  padding: 0 28rpx;
  height: 96rpx;
}

.phone-prefix {
  font-size: $font-size-lg;
  color: $text-primary;
  font-weight: 600;
  margin-right: 16rpx;
  flex-shrink: 0;
}

.phone-input {
  flex: 1;
  font-size: 36rpx;
  color: $text-primary;
  height: 96rpx;
  letter-spacing: 4rpx;
}

.name-input {
  text-align: center;
}

.phone-verify-btn-wrap {
  background: #16a34a !important;
}
</style>
