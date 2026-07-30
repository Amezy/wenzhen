<script setup lang="ts">
import { onShow } from '@dcloudio/uni-app'
import { useUserStore } from '@shared/stores/user'
import { useHealthProfileStore } from '@shared/stores/health-profile'
import SvgIcon from '@shared/components/SvgIcon.vue'

const userStore = useUserStore()
const healthStore = useHealthProfileStore()

onShow(async () => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  await healthStore.fetchProfile()
})

function navigateToEdit() {
  uni.navigateTo({ url: '/pages/health-profile/edit' })
}

function formatBmi(profile: any) {
  if (profile.bmi) return profile.bmi.toFixed(1)
  if (profile.height && profile.weight) {
    const h = profile.height / 100
    return (profile.weight / (h * h)).toFixed(1)
  }
  return '--'
}

function getBmiStatus(bmiStr: string) {
  const b = parseFloat(bmiStr)
  if (!b || bmiStr === '--') return ''
  if (b < 18.5) return '偏瘦'
  if (b < 24) return '正常'
  if (b < 28) return '超重'
  return '肥胖'
}

function getBmiColor(bmiStr: string) {
  const b = parseFloat(bmiStr)
  if (!b || bmiStr === '--') return '#999'
  if (b < 18.5) return '#f59e0b'
  if (b < 24) return '#10b981'
  if (b < 28) return '#f97316'
  return '#ef4444'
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
      <!-- Loading -->
      <view v-if="healthStore.loading" class="loading-state">
        <view class="loading-spinner" />
      </view>

      <!-- Empty state -->
      <view v-else-if="!healthStore.profile" class="empty-state">
        <view class="empty-icon-wrap">
          <SvgIcon name="clipboard-list" :size="careIcon(56)" color="#1a6dfa" />
        </view>
        <text class="empty-title">尚未填写健康档案</text>
        <text class="empty-desc">填写健康档案帮助医生和AI更好地为您提供个性化服务</text>
        <view class="fill-btn" @tap="navigateToEdit">
          <SvgIcon name="pen-line" :size="careIcon(16)" color="#fff" />
          <text class="fill-btn-text">立即填写</text>
        </view>
      </view>

      <template v-else>
        <!-- Hero header -->
        <view class="hero">
          <view class="hero-content">
            <view class="hero-icon">
              <SvgIcon name="heart" :size="careIcon(22)" color="#fff" />
            </view>
            <view class="hero-text">
              <text class="hero-title">我的健康档案</text>
              <text class="hero-sub">定期更新，助力精准诊疗</text>
            </view>
          </view>
          <view class="hero-edit" @tap="navigateToEdit">
            <SvgIcon name="pen-line" :size="careIcon(14)" color="#1a6dfa" />
            <text class="hero-edit-text">编辑</text>
          </view>
        </view>

        <!-- Quick stats row -->
        <view class="stats-row">
          <view class="stat-card">
            <text class="stat-label">性别</text>
            <text class="stat-value">{{ healthStore.profile.gender || '--' }}</text>
          </view>
          <view class="stat-card">
            <text class="stat-label">出生日期</text>
            <text class="stat-value stat-value-sm">{{ healthStore.profile.birth_date || '--' }}</text>
          </view>
          <view class="stat-card">
            <text class="stat-label">血型</text>
            <text class="stat-value">{{ healthStore.profile.blood_type || '--' }}</text>
          </view>
        </view>

        <!-- Body metrics -->
        <view class="section">
          <view class="section-header">
            <view class="section-icon section-icon-green">
              <SvgIcon name="user" :size="careIcon(14)" color="#10b981" />
            </view>
            <text class="section-title">身体指标</text>
          </view>
          <view class="body-card">
            <view class="bmi-area">
              <view class="bmi-circle" :style="{ borderColor: getBmiColor(formatBmi(healthStore.profile)) }">
                <text class="bmi-number" :style="{ color: getBmiColor(formatBmi(healthStore.profile)) }">{{ formatBmi(healthStore.profile) }}</text>
                <text class="bmi-label">BMI</text>
              </view>
              <text v-if="getBmiStatus(formatBmi(healthStore.profile))" class="bmi-status" :style="{ color: getBmiColor(formatBmi(healthStore.profile)) }">{{ getBmiStatus(formatBmi(healthStore.profile)) }}</text>
            </view>
            <view class="body-metrics">
              <view class="metric-item">
                <text class="metric-value">{{ healthStore.profile.height ? `${healthStore.profile.height}` : '--' }}</text>
                <text class="metric-unit">cm 身高</text>
              </view>
              <view class="metric-divider" />
              <view class="metric-item">
                <text class="metric-value">{{ healthStore.profile.weight ? `${healthStore.profile.weight}` : '--' }}</text>
                <text class="metric-unit">kg 体重</text>
              </view>
            </view>
          </view>
        </view>

        <!-- Chronic diseases -->
        <view v-if="parseDiseases(healthStore.profile.chronic_diseases).length" class="section">
          <view class="section-header">
            <view class="section-icon section-icon-orange">
              <SvgIcon name="alert-triangle" :size="careIcon(14)" color="#f59e0b" />
            </view>
            <text class="section-title">慢性疾病</text>
          </view>
          <view class="tags-card">
            <view v-for="d in parseDiseases(healthStore.profile.chronic_diseases)" :key="d" class="disease-tag">
              <text class="disease-tag-text">{{ d }}</text>
            </view>
          </view>
        </view>

        <!-- Health data -->
        <view class="section">
          <view class="section-header">
            <view class="section-icon section-icon-red">
              <SvgIcon name="clipboard-list" :size="careIcon(14)" color="#ef4444" />
            </view>
            <text class="section-title">健康数据</text>
          </view>
          <view class="info-card">
            <view class="info-row">
              <text class="info-label">过敏史</text>
              <text class="info-value">{{ healthStore.profile.allergies || '无' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">手术史</text>
              <text class="info-value">{{ healthStore.profile.surgery_history || '无' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">当前用药</text>
              <text class="info-value">{{ healthStore.profile.current_medications || '--' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">就医历史</text>
              <text class="info-value">{{ healthStore.profile.medical_history || '--' }}</text>
            </view>
            <view class="info-row last">
              <text class="info-label">近期检查</text>
              <text class="info-value">{{ healthStore.profile.recent_reports || '--' }}</text>
            </view>
          </view>
        </view>

        <!-- Lifestyle -->
        <view class="section">
          <view class="section-header">
            <view class="section-icon section-icon-blue">
              <SvgIcon name="sun" :size="careIcon(14)" color="#1a6dfa" />
            </view>
            <text class="section-title">生活信息</text>
          </view>
          <view class="info-card">
            <view class="lifestyle-grid">
              <view class="lifestyle-item">
                <text class="lifestyle-label">运动频率</text>
                <text class="lifestyle-value">{{ healthStore.profile.exercise_frequency || '--' }}</text>
              </view>
              <view class="lifestyle-item">
                <text class="lifestyle-label">睡眠质量</text>
                <text class="lifestyle-value">{{ healthStore.profile.sleep_quality || '--' }}</text>
              </view>
              <view class="lifestyle-item">
                <text class="lifestyle-label">饮食习惯</text>
                <text class="lifestyle-value">{{ healthStore.profile.diet_habits || '--' }}</text>
              </view>
              <view class="lifestyle-item">
                <text class="lifestyle-label">吸烟</text>
                <text class="lifestyle-value">{{ healthStore.profile.smoking === true ? '是' : healthStore.profile.smoking === false ? '否' : '--' }}</text>
              </view>
              <view class="lifestyle-item">
                <text class="lifestyle-label">饮酒</text>
                <text class="lifestyle-value">{{ healthStore.profile.drinking === true ? '是' : healthStore.profile.drinking === false ? '否' : '--' }}</text>
              </view>
              <view class="lifestyle-item">
                <text class="lifestyle-label">其他备注</text>
                <text class="lifestyle-value">{{ healthStore.profile.notes || '--' }}</text>
              </view>
            </view>
          </view>
        </view>

        <!-- Bottom edit button -->
        <view class="bottom-edit" @tap="navigateToEdit">
          <SvgIcon name="pen-line" :size="careIcon(16)" color="#fff" />
          <text class="bottom-edit-text">编辑健康档案</text>
        </view>

        <view class="bottom-space" />
      </template>
    </scroll-view>
  </view>
</template>

<style scoped lang="scss">
@use '../../styles/care-mode' as care;
.page {
  @include care.mode;
  min-height: 100vh;
  background: $bg-color;
}

.scroll {
  height: 100vh;
}

/* Loading */
.loading-state {
  display: flex;
  justify-content: center;
  padding: 120rpx;
}

.loading-spinner {
  width: 60rpx;
  height: 60rpx;
  border: 6rpx solid $border-color;
  border-top-color: $primary-color;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Empty state */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 160rpx 80rpx 80rpx;
  gap: 20rpx;
}

.empty-icon-wrap {
  width: 120rpx;
  height: 120rpx;
  border-radius: 60rpx;
  background: #eef4ff;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16rpx;
}

.empty-title {
  font-size: 36rpx;
  font-weight: 700;
  color: $text-primary;
}

.empty-desc {
  font-size: 26rpx;
  color: $text-secondary;
  text-align: center;
  line-height: 1.6;
}

.fill-btn {
  margin-top: 32rpx;
  height: 88rpx;
  padding: 0 56rpx;
  border-radius: 44rpx;
  background: linear-gradient(135deg, #1a6dfa, #4d8ffc);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12rpx;
  box-shadow: 0 8rpx 24rpx rgba(26, 109, 250, 0.3);
}

.fill-btn-text {
  font-size: 30rpx;
  font-weight: 600;
  color: $white;
}

/* Hero header */
.hero {
  background: linear-gradient(135deg, #1a6dfa, #4d8ffc);
  padding: 32rpx 32rpx 40rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.hero-content {
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.hero-icon {
  width: 72rpx;
  height: 72rpx;
  border-radius: 36rpx;
  background: rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
}

.hero-text {
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.hero-title {
  font-size: 34rpx;
  font-weight: 700;
  color: $white;
}

.hero-sub {
  font-size: 22rpx;
  color: rgba(255, 255, 255, 0.75);
}

.hero-edit {
  display: flex;
  align-items: center;
  gap: 6rpx;
  background: $white;
  border-radius: 28rpx;
  padding: 12rpx 24rpx;

  &:active { opacity: 0.85; }
}

.hero-edit-text {
  font-size: 24rpx;
  color: $primary-color;
  font-weight: 600;
}

/* Stats row */
.stats-row {
  display: flex;
  gap: 16rpx;
  padding: 0 24rpx;
  margin-top: -20rpx;
  margin-bottom: 8rpx;
}

.stat-card {
  flex: 1;
  background: $white;
  border-radius: 20rpx;
  padding: 24rpx 20rpx;
  text-align: center;
  box-shadow: 0 4rpx 16rpx rgba(0, 0, 0, 0.06);
}

.stat-label {
  font-size: 20rpx;
  color: $text-placeholder;
  display: block;
  margin-bottom: 8rpx;
}

.stat-value {
  font-size: 32rpx;
  font-weight: 700;
  color: $text-primary;
}

.stat-value-sm {
  font-size: 24rpx;
}

/* Sections */
.section {
  padding: 0 24rpx;
  margin-bottom: 20rpx;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 12rpx;
  padding: 20rpx 4rpx 16rpx;
}

.section-icon {
  width: 44rpx;
  height: 44rpx;
  border-radius: 22rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.section-icon-green { background: #ecfdf5; }
.section-icon-orange { background: #fffbeb; }
.section-icon-red { background: #fef2f2; }
.section-icon-blue { background: #eef4ff; }

.section-title {
  font-size: 28rpx;
  font-weight: 700;
  color: $text-primary;
}

/* Body metrics card */
.body-card {
  background: $white;
  border-radius: 24rpx;
  padding: 32rpx;
  box-shadow: 0 4rpx 16rpx rgba(0, 0, 0, 0.06);
}

.bmi-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 28rpx;
}

.bmi-circle {
  width: 140rpx;
  height: 140rpx;
  border-radius: 70rpx;
  border: 6rpx solid;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: $white;
}

.bmi-number {
  font-size: 40rpx;
  font-weight: 800;
  line-height: 1.1;
}

.bmi-label {
  font-size: 20rpx;
  color: $text-placeholder;
  margin-top: 2rpx;
}

.bmi-status {
  font-size: 24rpx;
  font-weight: 600;
  margin-top: 12rpx;
}

.body-metrics {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0;
}

.metric-item {
  flex: 1;
  text-align: center;
}

.metric-value {
  font-size: 36rpx;
  font-weight: 700;
  color: $text-primary;
}

.metric-unit {
  font-size: 22rpx;
  color: $text-placeholder;
  margin-left: 4rpx;
}

.metric-divider {
  width: 2rpx;
  height: 48rpx;
  background: $border-color;
}

/* Disease tags */
.tags-card {
  background: $white;
  border-radius: 24rpx;
  padding: 24rpx;
  box-shadow: 0 4rpx 16rpx rgba(0, 0, 0, 0.06);
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
}

.disease-tag {
  background: #fef3c7;
  border-radius: 24rpx;
  padding: 10rpx 24rpx;
}

.disease-tag-text {
  font-size: 24rpx;
  color: #b45309;
  font-weight: 500;
}

/* Info card */
.info-card {
  background: $white;
  border-radius: 24rpx;
  overflow: hidden;
  box-shadow: 0 4rpx 16rpx rgba(0, 0, 0, 0.06);
}

.info-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  padding: 24rpx 28rpx;
  border-bottom: 2rpx solid #f5f5f5;

  &.last { border-bottom: none; }
}

.info-label {
  font-size: 26rpx;
  color: $text-secondary;
  flex-shrink: 0;
  min-width: 120rpx;
}

.info-value {
  font-size: 26rpx;
  color: $text-primary;
  text-align: right;
  flex: 1;
  word-break: break-all;
}

/* Lifestyle grid */
.lifestyle-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
}

.lifestyle-item {
  padding: 24rpx 28rpx;
  border-bottom: 2rpx solid #f5f5f5;
  border-right: 2rpx solid #f5f5f5;

  &:nth-child(2n) { border-right: none; }
  &:nth-last-child(-n+2) { border-bottom: none; }
  /* Handle odd last item */
  &:last-child { border-right: none; }
}

.lifestyle-label {
  font-size: 22rpx;
  color: $text-placeholder;
  display: block;
  margin-bottom: 8rpx;
}

.lifestyle-value {
  font-size: 28rpx;
  font-weight: 600;
  color: $text-primary;
}

/* Bottom edit */
.bottom-edit {
  margin: 16rpx 24rpx 0;
  height: 88rpx;
  border-radius: 44rpx;
  background: linear-gradient(135deg, #1a6dfa, #4d8ffc);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12rpx;
  box-shadow: 0 8rpx 24rpx rgba(26, 109, 250, 0.3);

  &:active { opacity: 0.85; }
}

.bottom-edit-text {
  font-size: 30rpx;
  font-weight: 600;
  color: $white;
}

.bottom-space {
  height: 60rpx;
}
</style>
