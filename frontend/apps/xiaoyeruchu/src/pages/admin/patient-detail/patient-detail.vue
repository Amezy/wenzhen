<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useUserStore } from '@shared/stores/user'
import AdminLayout from '@shared/components/AdminLayout.vue'
import { getPatientProfile } from '@shared/api/admin'
import { API_BASE_URL } from '@shared/utils/constants'

const userStore = useUserStore()

const userId = ref<number>(0)
const nickname = ref('')
const avatarUrl = ref('')
const loading = ref(false)

// Health profile
const profile = ref<any>(null)
const profileLoading = ref(false)


onMounted(async () => {
  if (!userStore.isLoggedIn || !userStore.isAdmin) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }

  const pages = getCurrentPages()
  const currentPage = pages[pages.length - 1] as any
  const options = currentPage?.options || {}
  userId.value = parseInt(options.userId || '0')
  nickname.value = options.nickname || '患者'
  avatarUrl.value = decodeURIComponent(options.avatarUrl || '')

  if (!userId.value) {
    uni.navigateBack()
    return
  }

  loadProfile()
})

async function loadProfile() {
  profileLoading.value = true
  try {
    profile.value = await getPatientProfile(userId.value)
  } catch {
    profile.value = null
  } finally {
    profileLoading.value = false
  }
}

function navigateToSessions() {
  uni.navigateTo({
    url: `/pages/admin/patient-sessions/patient-sessions?userId=${userId.value}&nickname=${nickname.value}&avatarUrl=${encodeURIComponent(avatarUrl.value)}`,
  })
}

function getAvatarFullUrl() {
  if (!avatarUrl.value) return ''
  return avatarUrl.value.startsWith('http') ? avatarUrl.value : `${API_BASE_URL}${avatarUrl.value}`
}

function goBack() {
  uni.navigateBack({
    fail: () => {
      uni.reLaunch({ url: '/pages/admin/patients/patients' })
    },
  })
}

function formatTime(timeStr?: string) {
  if (!timeStr) return '--'
  const normalized = /[Zz]$/.test(timeStr) || /[+-]\d{2}:\d{2}$/.test(timeStr) ? timeStr : timeStr + 'Z'
  const d = new Date(normalized)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

function getInitial(name: string) {
  return name ? name.slice(0, 1) : '患'
}

function parseDiseases(raw: string | null | undefined): string[] {
  if (!raw) return []
  try {
    const arr = JSON.parse(raw)
    return Array.isArray(arr) ? arr : []
  } catch {
    return raw ? [raw] : []
  }
}

function getBmiStatus(bmi: number | null | undefined) {
  if (!bmi) return ''
  if (bmi < 18.5) return '偏瘦'
  if (bmi < 24) return '正常'
  if (bmi < 28) return '超重'
  return '肥胖'
}

function calcBmi(p: any) {
  if (p.bmi) return p.bmi.toFixed(1)
  if (p.height && p.weight) {
    const h = p.height / 100
    return (p.weight / (h * h)).toFixed(1)
  }
  return null
}
</script>

<template>
  <AdminLayout title="患者详情">
    <scroll-view class="page" scroll-y>
      <!-- Back button -->
      <view class="back-bar" @tap="goBack">
        <text class="back-arrow">&lt;</text>
        <text class="back-text">返回患者列表</text>
      </view>

      <!-- Patient header -->
      <view class="header-card">
        <view class="header-left">
          <image v-if="avatarUrl" class="avatar-img" :src="getAvatarFullUrl()" mode="aspectFill" />
          <view v-else class="avatar-placeholder">
            <text class="avatar-text">{{ getInitial(nickname) }}</text>
          </view>
          <view class="header-meta">
            <text class="header-name">{{ nickname }}</text>
            <text class="header-id">ID: {{ userId }}</text>
          </view>
        </view>
        <view class="session-btn" @tap="navigateToSessions">
          <text class="session-btn-text">咨询记录 ›</text>
        </view>
      </view>

      <!-- Health Profile Section -->
      <view class="section">
        <text class="section-title">健康档案</text>

        <view v-if="profileLoading" class="section-loading">
          <view class="loading-spinner" />
        </view>

        <view v-else-if="!profile" class="section-empty">
          <text class="section-empty-text">该患者尚未填写健康档案</text>
        </view>

        <template v-else>
          <!-- Basic info -->
          <view class="info-card">
            <view class="info-row">
              <text class="info-label">性别</text>
              <text class="info-value">{{ profile.gender || '--' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">出生日期</text>
              <text class="info-value">{{ profile.birth_date || '--' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">身高</text>
              <text class="info-value">{{ profile.height ? `${profile.height} cm` : '--' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">体重</text>
              <text class="info-value">{{ profile.weight ? `${profile.weight} kg` : '--' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">BMI</text>
              <view class="info-value-row">
                <text class="info-value">{{ calcBmi(profile) || '--' }}</text>
                <text v-if="calcBmi(profile)" class="bmi-tag">{{ getBmiStatus(parseFloat(calcBmi(profile)!)) }}</text>
              </view>
            </view>
            <view class="info-row last">
              <text class="info-label">血型</text>
              <text class="info-value">{{ profile.blood_type || '--' }}</text>
            </view>
          </view>

          <!-- Health data -->
          <view class="info-card">
            <view class="info-row">
              <text class="info-label">慢性疾病</text>
              <view v-if="parseDiseases(profile.chronic_diseases).length" class="tag-row">
                <view v-for="d in parseDiseases(profile.chronic_diseases)" :key="d" class="disease-tag">
                  <text class="disease-tag-text">{{ d }}</text>
                </view>
              </view>
              <text v-else class="info-value">无</text>
            </view>
            <view class="info-row">
              <text class="info-label">过敏史</text>
              <text class="info-value">{{ profile.allergies || '无' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">手术史</text>
              <text class="info-value">{{ profile.surgery_history || '无' }}</text>
            </view>
            <view class="info-row last">
              <text class="info-label">当前用药</text>
              <text class="info-value">{{ profile.current_medications || '--' }}</text>
            </view>
          </view>

          <!-- Lifestyle -->
          <view class="info-card">
            <view class="info-row">
              <text class="info-label">运动频率</text>
              <text class="info-value">{{ profile.exercise_frequency || '--' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">睡眠质量</text>
              <text class="info-value">{{ profile.sleep_quality || '--' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">饮食习惯</text>
              <text class="info-value">{{ profile.diet_habits || '--' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">吸烟</text>
              <text class="info-value">{{ profile.smoking === true ? '是' : profile.smoking === false ? '否' : '--' }}</text>
            </view>
            <view class="info-row last">
              <text class="info-label">饮酒</text>
              <text class="info-value">{{ profile.drinking === true ? '是' : profile.drinking === false ? '否' : '--' }}</text>
            </view>
          </view>

          <!-- Notes -->
          <view v-if="profile.notes || profile.medical_history || profile.recent_reports" class="info-card">
            <view v-if="profile.medical_history" class="info-row">
              <text class="info-label">就医历史</text>
              <text class="info-value">{{ profile.medical_history }}</text>
            </view>
            <view v-if="profile.recent_reports" class="info-row">
              <text class="info-label">近期检查</text>
              <text class="info-value">{{ profile.recent_reports }}</text>
            </view>
            <view v-if="profile.notes" class="info-row last">
              <text class="info-label">备注</text>
              <text class="info-value">{{ profile.notes }}</text>
            </view>
          </view>
        </template>
      </view>

      <view class="bottom-space" />
    </scroll-view>
  </AdminLayout>
</template>

<style scoped lang="scss">

.page {
  height: 100%;
  background: $bg-color;
  padding: 0 24rpx;
}

.back-bar {
  display: flex;
  align-items: center;
  gap: 8rpx;
  padding: 24rpx 0;
  cursor: pointer;
}

.back-arrow {
  font-size: $font-size-lg;
  color: $primary-color;
  font-weight: bold;
}

.back-text {
  font-size: $font-size-base;
  color: $primary-color;
}

/* Header card */
.header-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: $white;
  border-radius: $radius-lg;
  padding: 32rpx;
  box-shadow: $shadow-sm;
  margin-bottom: 24rpx;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 24rpx;
}

.session-btn {
  background: $primary-color;
  border-radius: $radius-lg;
  padding: 14rpx 28rpx;
  cursor: pointer;

  &:active {
    opacity: 0.85;
  }
}

.session-btn-text {
  font-size: $font-size-sm;
  color: $white;
  white-space: nowrap;
}

.avatar-img {
  width: 96rpx;
  height: 96rpx;
  border-radius: 48rpx;
  flex-shrink: 0;
}

.avatar-placeholder {
  width: 96rpx;
  height: 96rpx;
  border-radius: 48rpx;
  background: $primary-light;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.avatar-text {
  font-size: 40rpx;
  font-weight: bold;
  color: $primary-color;
}

.header-meta {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.header-name {
  font-size: $font-size-xl;
  font-weight: bold;
  color: $text-primary;
}

.header-id {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

/* Section */
.section {
  margin-bottom: 24rpx;
}

.section-title {
  font-size: $font-size-sm;
  color: $text-placeholder;
  padding: 12rpx 8rpx;
  display: block;
}

.section-loading {
  display: flex;
  justify-content: center;
  padding: 48rpx;
}

.loading-spinner {
  width: 48rpx;
  height: 48rpx;
  border: 5rpx solid $border-color;
  border-top-color: $primary-color;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.section-empty {
  background: $white;
  border-radius: $radius-lg;
  padding: 48rpx;
  text-align: center;
  box-shadow: $shadow-sm;
}

.section-empty-text {
  font-size: $font-size-base;
  color: $text-placeholder;
}

/* Info card */
.info-card {
  background: $white;
  border-radius: $radius-lg;
  overflow: hidden;
  box-shadow: $shadow-sm;
  margin-bottom: 16rpx;
}

.info-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24rpx 28rpx;
  border-bottom: 2rpx solid $border-color;

  &.last {
    border-bottom: none;
  }
}

.info-label {
  font-size: $font-size-base;
  color: $text-secondary;
  flex-shrink: 0;
  min-width: 140rpx;
}

.info-value {
  font-size: $font-size-base;
  color: $text-primary;
  text-align: right;
  flex: 1;
}

.info-value-row {
  display: flex;
  align-items: center;
  gap: 12rpx;
  justify-content: flex-end;
}

.bmi-tag {
  font-size: $font-size-xs;
  color: $primary-color;
  background: $primary-light;
  border-radius: 20rpx;
  padding: 4rpx 12rpx;
}

.tag-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8rpx;
  justify-content: flex-end;
}

.disease-tag {
  background: $primary-light;
  border-radius: 20rpx;
  padding: 4rpx 16rpx;
}

.disease-tag-text {
  font-size: $font-size-xs;
  color: $primary-color;
}

.bottom-space {
  height: 48rpx;
}
</style>
