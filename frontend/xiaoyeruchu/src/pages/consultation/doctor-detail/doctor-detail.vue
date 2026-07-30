<script setup lang="ts">
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getDoctorDetail, createSession } from '@shared/api/consultation'
import { getHealthProfile } from '@shared/api/health-profile'
import { API_BASE_URL } from '@shared/utils/constants'
import { useUserStore } from '@shared/stores/user'

const userStore = useUserStore()

interface DoctorDetail {
  id: number
  user_id: number
  nickname: string
  avatar_url?: string
  title?: string
  specialty?: string
  hospital?: string
  department?: string
  introduction?: string
  is_active: boolean
}

const doctor = ref<DoctorDetail | null>(null)
const loading = ref(true)
const creatingSession = ref(false)

onLoad(async (options: any) => {
  const doctorId = Number(options?.doctorId)
  if (!doctorId) {
    uni.showToast({ title: '参数错误', icon: 'none' })
    setTimeout(() => uni.navigateBack(), 1500)
    return
  }
  try {
    doctor.value = await getDoctorDetail(doctorId)
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
})

function getPhotoUrl(url?: string) {
  if (!url) return ''
  if (url.startsWith('http')) return url
  return API_BASE_URL + url
}

function parseTitles(title?: string): string[] {
  if (!title) return []
  return title.split('、').filter(Boolean)
}

function getInitial(name: string) {
  return name ? name.slice(0, 1) : '医'
}

async function handleStartConsultation() {
  if (!doctor.value || creatingSession.value) return
  creatingSession.value = true
  try {
    // Check health profile before creating session
    let hasProfile = false
    try {
      const profile = await getHealthProfile()
      hasProfile = !!(profile && profile.gender && profile.birth_date)
    } catch {
      hasProfile = false
    }
    if (!hasProfile) {
      uni.showModal({
        title: '请先完善健康档案',
        content: '问诊前需要填写健康档案（至少填写性别和出生日期），以便医生更好地了解您的情况。',
        confirmText: '去填写',
        cancelText: '取消',
        success: (res) => {
          if (res.confirm) {
            uni.navigateTo({ url: '/pages/health-profile/edit' })
          }
        },
      })
      return
    }

    const session = await createSession(doctor.value.id)
    uni.redirectTo({
      url: `/pages/consultation/chat/chat?sessionUid=${session.session_uid}&doctorName=${encodeURIComponent(doctor.value.nickname)}&doctorAvatar=${encodeURIComponent(doctor.value.avatar_url || '')}`,
    })
  } catch (err: any) {
    uni.showToast({ title: err.message || '创建失败，请重试', icon: 'none' })
  } finally {
    creatingSession.value = false
  }
}
</script>

<template>
  <view class="page" :class="{ 'care-mode': userStore.careMode }">
    <!-- Loading -->
    <view v-if="loading" class="loading-state">
      <view class="loading-spinner" />
      <text class="loading-text">加载中...</text>
    </view>

    <template v-else-if="doctor">
      <scroll-view class="scroll" scroll-y>
        <!-- Header card -->
        <view class="header-card">
          <view class="avatar-wrap">
            <image
              v-if="doctor.avatar_url"
              class="avatar-img"
              :src="getPhotoUrl(doctor.avatar_url)"
              mode="aspectFill"
            />
            <view v-else class="avatar-placeholder">
              <text class="avatar-text">{{ getInitial(doctor.nickname) }}</text>
            </view>
          </view>
          <text class="doctor-name">{{ doctor.nickname }}</text>
          <view v-if="doctor.title" class="title-tags">
            <text v-for="t in parseTitles(doctor.title)" :key="t" class="title-tag">{{ t }}</text>
          </view>
        </view>

        <!-- Info section -->
        <view class="info-section">
          <view v-if="doctor.department" class="info-item">
            <text class="info-label">科室</text>
            <text class="info-value">{{ doctor.department }}</text>
          </view>
          <view v-if="doctor.title" class="info-item">
            <text class="info-label">职称</text>
            <view class="info-tags">
              <text v-for="t in parseTitles(doctor.title)" :key="t" class="info-tag">{{ t }}</text>
            </view>
          </view>
          <view v-if="doctor.hospital" class="info-item">
            <text class="info-label">所属医院</text>
            <text class="info-value">{{ doctor.hospital }}</text>
          </view>
        </view>

        <!-- Introduction -->
        <view v-if="doctor.introduction" class="intro-section">
          <text class="section-title">简介</text>
          <text class="intro-text">{{ doctor.introduction }}</text>
        </view>

        <view class="bottom-space" />
      </scroll-view>

      <!-- Bottom consult button -->
      <view class="bottom-bar">
        <button
          :class="['consult-btn', creatingSession ? 'consult-btn-loading' : '']"
          :loading="creatingSession"
          :disabled="creatingSession"
          @tap="handleStartConsultation"
        >
          <text class="consult-text">{{ creatingSession ? '创建中...' : '立即问诊' }}</text>
        </button>
      </view>
    </template>
  </view>
</template>

<style scoped lang="scss">
@use '../../../styles/care-mode' as care;

.page {
  @include care.mode;
  height: 100vh;
  background: $bg-color;
  display: flex;
  flex-direction: column;
}

.loading-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 20rpx;
}

.loading-spinner {
  width: 60rpx;
  height: 60rpx;
  border: 6rpx solid $border-color;
  border-top-color: $primary-color;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.loading-text {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.scroll {
  flex: 1;
  height: 0;
}

.header-card {
  background: linear-gradient(180deg, $primary-light 0%, $white 100%);
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 48rpx 32rpx 40rpx;
}

.avatar-wrap {
  margin-bottom: 24rpx;
}

.avatar-img {
  width: 160rpx;
  height: 160rpx;
  border-radius: 80rpx;
  border: 4rpx solid $white;
  box-shadow: 0 4rpx 16rpx rgba(0, 0, 0, 0.1);
}

.avatar-placeholder {
  width: 160rpx;
  height: 160rpx;
  border-radius: 80rpx;
  background: #e8f5e9;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-text {
  font-size: 64rpx;
  font-weight: bold;
  color: #4caf50;
}

.doctor-name {
  font-size: 40rpx;
  font-weight: bold;
  color: $text-primary;
  margin-bottom: 8rpx;
}

.title-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10rpx;
  justify-content: center;
}

.title-tag {
  font-size: $font-size-sm;
  color: $primary-color;
  background: $primary-light;
  padding: 6rpx 20rpx;
  border-radius: 20rpx;
}

.info-section {
  margin: 24rpx;
  background: $white;
  border-radius: $radius-lg;
  overflow: hidden;
}

.info-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 28rpx 32rpx;
  border-bottom: 2rpx solid $border-color;

  &:last-child {
    border-bottom: none;
  }
}

.info-label {
  font-size: $font-size-base;
  color: $text-secondary;
  flex-shrink: 0;
}

.info-value {
  font-size: $font-size-base;
  color: $text-primary;
  text-align: right;
  flex: 1;
  margin-left: 24rpx;
}

.info-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8rpx;
  justify-content: flex-end;
  flex: 1;
  margin-left: 24rpx;
}

.info-tag {
  font-size: $font-size-xs;
  color: $primary-color;
  background: $primary-light;
  padding: 4rpx 16rpx;
  border-radius: 20rpx;
}

.intro-section {
  margin: 0 24rpx 24rpx;
  background: $white;
  border-radius: $radius-lg;
  padding: 28rpx 32rpx;
}

.section-title {
  font-size: $font-size-md;
  font-weight: bold;
  color: $text-primary;
  margin-bottom: 16rpx;
  display: block;
}

.intro-text {
  font-size: $font-size-base;
  color: $text-secondary;
  line-height: 1.8;
}

.bottom-space {
  height: 32rpx;
}

.bottom-bar {
  padding: 16rpx 32rpx;
  padding-bottom: calc(16rpx + env(safe-area-inset-bottom));
  background: $white;
  box-shadow: 0 -2rpx 8rpx rgba(0, 0, 0, 0.05);
}

.consult-btn {
  width: 100%;
  height: 88rpx;
  border-radius: 44rpx;
  background: $primary-color;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;

  &::after {
    border: none;
  }

  &:active {
    opacity: 0.85;
  }
}

.consult-btn-loading {
  background: #b0cff7;
}

.consult-text {
  font-size: $font-size-lg;
  font-weight: bold;
  color: $white;
}
</style>
