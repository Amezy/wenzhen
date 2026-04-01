<script setup lang="ts">
import { computed } from 'vue'
import { onShow, onPullDownRefresh } from '@dcloudio/uni-app'
import CustomTabBar from '../../components/CustomTabBar.vue'
import { useUserStore } from '../../stores/user'
import { useHealthProfileStore } from '../../stores/health-profile'
import SvgIcon from '../../components/SvgIcon.vue'

const userStore = useUserStore()
const healthStore = useHealthProfileStore()

onShow(async () => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  if (userStore.isAdmin) {
    uni.reLaunch({ url: '/pages/admin/patients/patients' })
    return
  }
  await healthStore.fetchProfile()
})

onPullDownRefresh(async () => {
  await healthStore.fetchProfile()
  uni.stopPullDownRefresh()
})

const bmi = computed(() => {
  const p = healthStore.profile
  if (p?.bmi) return p.bmi.toFixed(1)
  if (p?.height && p?.weight) {
    const h = p.height / 100
    return (p.weight / (h * h)).toFixed(1)
  }
  return null
})

const bmiStatus = computed(() => {
  const b = parseFloat(bmi.value ?? '0')
  if (!b) return ''
  if (b < 18.5) return '偏瘦'
  if (b < 24) return '正常'
  if (b < 28) return '超重'
  return '肥胖'
})

function navigateToConsult() {
  uni.reLaunch({ url: '/pages/sessions/sessions' })
}

function navigateToDoctorConsultation() {
  uni.navigateTo({ url: '/pages/consultation/doctors/doctors' })
}

function navigateToHealthProfile() {
  uni.navigateTo({ url: '/pages/health-profile/index' })
}

function navigateToArticles() {
  uni.navigateTo({ url: '/pages/articles/list/list' })
}

function getUserName() {
  return userStore.userInfo?.nickname || '用户'
}

const careIcon = (normal: number) => userStore.careMode ? Math.round(normal * 1.35) : normal

function parseDiseases(raw: string | null | undefined): string[] {
  if (!raw) return []
  try {
    const arr = JSON.parse(raw)
    return Array.isArray(arr) ? arr : []
  } catch {
    return raw ? [raw] : []
  }
}
</script>

<template>
  <view class="page" :class="{ 'care-mode': userStore.careMode }">
    <scroll-view class="scroll" scroll-y>
      <!-- Header + Mascot zone -->
      <view class="header-zone">
        <view class="header">
          <view class="header-left">
            <view class="header-info">
              <text class="greeting">你好，{{ getUserName() }}</text>
              <text class="greeting-sub">今天感觉怎么样？</text>
            </view>
          </view>
        </view>
        <image class="header-mascot" src="/static/mascot.png" mode="aspectFit" />
      </view>

      <!-- Health overview card -->
      <view class="health-card" @tap="navigateToHealthProfile">
        <view class="health-card-header">
          <text class="health-card-title">我的健康档案</text>
          <SvgIcon name="chevron-right" :size="careIcon(18)" color="#999" />
        </view>

        <view v-if="healthStore.profile" class="health-metrics">
          <view v-if="bmi" class="metric-item">
            <text class="metric-value">{{ bmi }}</text>
            <text class="metric-label">BMI {{ bmiStatus }}</text>
          </view>
          <view v-if="healthStore.profile.blood_type" class="metric-item">
            <text class="metric-value">{{ healthStore.profile.blood_type }}</text>
            <text class="metric-label">血型</text>
          </view>
          <view v-if="healthStore.profile.exercise_frequency" class="metric-item">
            <text class="metric-value">{{ healthStore.profile.exercise_frequency }}</text>
            <text class="metric-label">运动频率</text>
          </view>
        </view>

        <view v-if="!healthStore.profile && !healthStore.loading" class="health-empty">
          <text class="health-empty-text">点击填写您的健康档案，获得更精准的咨询服务</text>
        </view>

        <view v-if="parseDiseases(healthStore.profile?.chronic_diseases).length" class="disease-tags">
          <view
            v-for="disease in parseDiseases(healthStore.profile?.chronic_diseases)"
            :key="disease"
            class="disease-tag"
          >
            <text class="disease-tag-text">{{ disease }}</text>
          </view>
        </view>
      </view>

      <!-- Quick actions -->
      <view class="section">
        <text class="section-title">快速操作</text>
        <view class="quick-actions">
          <view class="action-card action-primary" @tap="navigateToConsult">
            <SvgIcon name="message-square" :size="careIcon(24)" color="#fff" class="action-icon" />
            <text class="action-text">AI助理</text>
            <text class="action-desc">AI 智能咨询服务</text>
          </view>
          <view class="action-card action-secondary" @tap="navigateToHealthProfile">
            <SvgIcon name="clipboard-list" :size="careIcon(24)" color="#1a6dfa" class="action-icon" />
            <text class="action-text">健康档案</text>
            <text class="action-desc">查看或更新档案</text>
          </view>
          <view class="action-card action-doctor" @tap="navigateToDoctorConsultation">
            <SvgIcon name="stethoscope" :size="careIcon(24)" color="#fff" class="action-icon" />
            <text class="action-text">医生问诊</text>
            <text class="action-desc">在线咨询专业医生</text>
          </view>
          <view class="action-card action-article" @tap="navigateToArticles">
            <SvgIcon name="book-open" :size="careIcon(24)" color="#fff" class="action-icon" />
            <text class="action-text">健康科普</text>
            <text class="action-desc">健康知识与科普</text>
          </view>
        </view>
      </view>

      <view class="bottom-space" />
    </scroll-view>

    <CustomTabBar active="home" />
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

.header-zone {
  position: relative;
  padding-bottom: 60rpx;
}

.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 40rpx 32rpx 24rpx;
  background: linear-gradient(180deg, #e8f3ff 0%, $bg-color 100%);
}

.header-left {
  display: flex;
  align-items: center;
}

.header-info {
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.greeting {
  font-size: 40rpx;
  font-weight: bold;
  color: $text-primary;
}

.greeting-sub {
  font-size: $font-size-sm;
  color: $text-secondary;
}

.header-mascot {
  width: 380rpx;
  height: 380rpx;
  position: absolute;
  right: 20rpx;
  bottom: -190rpx;
  z-index: 30;
  pointer-events: none;
}

.health-card {
  position: relative;
  z-index: 20;
  margin: 24rpx;
  background: $white;
  border-radius: $radius-lg;
  padding: 32rpx;
  box-shadow: $shadow-base;
  border-left: 6rpx solid $primary-color;
}

.health-card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24rpx;
}

.health-card-title {
  font-size: $font-size-md;
  font-weight: bold;
  color: $text-primary;
}

.health-card-arrow {
  display: flex;
  align-items: center;
}

.health-metrics {
  display: flex;
  gap: 32rpx;
  margin-bottom: 20rpx;
}

.metric-item {
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.metric-value {
  font-size: 36rpx;
  font-weight: bold;
  color: $primary-color;
}

.metric-label {
  font-size: $font-size-xs;
  color: $text-secondary;
}

.health-empty {
  padding: 16rpx 0;
}

.health-empty-text {
  font-size: $font-size-sm;
  color: $text-placeholder;
  line-height: 1.6;
}

.disease-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
  margin-top: 12rpx;
}

.disease-tag {
  background: #e8f3ff;
  border-radius: 20rpx;
  padding: 6rpx 16rpx;
}

.disease-tag-text {
  font-size: $font-size-xs;
  color: $primary-color;
}

.section {
  position: relative;
  z-index: 20;
  padding: 0 24rpx;
  margin-bottom: 24rpx;
}

.section-title {
  font-size: $font-size-sm;
  color: $text-placeholder;
  padding: 16rpx 8rpx 12rpx;
  display: block;
}

.quick-actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20rpx;
}

.action-card {
  border-radius: $radius-lg;
  padding: 28rpx;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
  box-shadow: $shadow-sm;
}

.action-primary {
  background: linear-gradient(135deg, #1a6dfa 0%, #4facfe 100%);
}

.action-secondary {
  background: $white;
  border: 2rpx solid $border-color;
}

.action-doctor {
  background: linear-gradient(135deg, #43a047 0%, #81c784 100%);
}

.action-article {
  background: linear-gradient(135deg, #f57c00 0%, #ffb74d 100%);
}

.action-icon {
  flex-shrink: 0;
  margin-bottom: 4rpx;
}

.action-text {
  font-size: $font-size-md;
  font-weight: bold;

  .action-primary & {
    color: $white;
  }

  .action-secondary & {
    color: $text-primary;
  }

  .action-doctor & {
    color: $white;
  }

  .action-article & {
    color: $white;
  }
}

.action-desc {
  font-size: $font-size-xs;

  .action-primary & {
    color: rgba(255, 255, 255, 0.8);
  }

  .action-secondary & {
    color: $text-secondary;
  }

  .action-doctor & {
    color: rgba(255, 255, 255, 0.85);
  }

  .action-article & {
    color: rgba(255, 255, 255, 0.85);
  }
}

.bottom-space {
  height: 32rpx;
}
</style>
