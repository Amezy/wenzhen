<script setup lang="ts">
import { onShow } from '@dcloudio/uni-app'
import { useUserStore } from '../../stores/user'
import { useHealthProfileStore } from '../../stores/health-profile'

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
  <view class="page">
    <scroll-view class="scroll" scroll-y>
      <!-- Loading -->
      <view v-if="healthStore.loading" class="loading-state">
        <view class="loading-spinner" />
      </view>

      <!-- Empty state -->
      <view v-else-if="!healthStore.profile" class="empty-state">
        <text class="empty-icon">📋</text>
        <text class="empty-title">尚未填写健康档案</text>
        <text class="empty-desc">填写健康档案帮助医生和AI更好地为您提供服务</text>
        <view class="fill-btn" @tap="navigateToEdit">
          <text class="fill-btn-text">立即填写</text>
        </view>
      </view>

      <template v-else>
        <!-- Basic info -->
        <view class="section">
          <text class="section-title">基本信息</text>
          <view class="info-card">
            <view class="info-row last">
              <text class="info-label">性别</text>
              <text class="info-value">{{ healthStore.profile.gender || '--' }}</text>
            </view>
          </view>
        </view>

        <!-- Body metrics section -->
        <view class="section">
          <text class="section-title">体型数据</text>
          <view class="info-card">
            <view class="info-row">
              <text class="info-label">身高</text>
              <text class="info-value">{{ healthStore.profile.height ? `${healthStore.profile.height} cm` : '--' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">体重</text>
              <text class="info-value">{{ healthStore.profile.weight ? `${healthStore.profile.weight} kg` : '--' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">BMI</text>
              <view class="info-value-row">
                <text class="info-value">{{ formatBmi(healthStore.profile) }}</text>
                <text v-if="getBmiStatus(formatBmi(healthStore.profile))" class="info-tag">{{ getBmiStatus(formatBmi(healthStore.profile)) }}</text>
              </view>
            </view>
            <view class="info-row last">
              <text class="info-label">血型</text>
              <text class="info-value">{{ healthStore.profile.blood_type || '--' }}</text>
            </view>
          </view>
        </view>

        <!-- Health data section -->
        <view class="section">
          <text class="section-title">健康数据</text>
          <view class="info-card">
            <view class="info-row">
              <text class="info-label">慢性疾病</text>
              <view v-if="parseDiseases(healthStore.profile.chronic_diseases).length" class="tag-row">
                <view v-for="d in parseDiseases(healthStore.profile.chronic_diseases)" :key="d" class="disease-tag">
                  <text class="disease-tag-text">{{ d }}</text>
                </view>
              </view>
              <text v-else class="info-value">--</text>
            </view>
            <view class="info-row">
              <text class="info-label">过敏史</text>
              <text class="info-value">{{ healthStore.profile.allergies || '--' }}</text>
            </view>
            <view class="info-row last">
              <text class="info-label">当前用药</text>
              <text class="info-value">{{ healthStore.profile.current_medications || '--' }}</text>
            </view>
          </view>
        </view>

        <!-- Medical history section -->
        <view class="section">
          <text class="section-title">就医资料</text>
          <view class="info-card">
            <view class="info-row">
              <text class="info-label">就医历史</text>
              <text class="info-value">{{ healthStore.profile.medical_history || '--' }}</text>
            </view>
            <view class="info-row last">
              <text class="info-label">近期检查报告</text>
              <text class="info-value">{{ healthStore.profile.recent_reports || '--' }}</text>
            </view>
          </view>
        </view>

        <!-- Lifestyle section -->
        <view class="section">
          <text class="section-title">生活信息</text>
          <view class="info-card">
            <view class="info-row">
              <text class="info-label">运动频率</text>
              <text class="info-value">{{ healthStore.profile.exercise_frequency || '--' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">睡眠质量</text>
              <text class="info-value">{{ healthStore.profile.sleep_quality || '--' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">饮食习惯</text>
              <text class="info-value">{{ healthStore.profile.diet_habits || '--' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">吸烟</text>
              <text class="info-value">{{ healthStore.profile.smoking === true ? '是' : healthStore.profile.smoking === false ? '否' : '--' }}</text>
            </view>
            <view class="info-row">
              <text class="info-label">饮酒</text>
              <text class="info-value">{{ healthStore.profile.drinking === true ? '是' : healthStore.profile.drinking === false ? '否' : '--' }}</text>
            </view>
            <view class="info-row last">
              <text class="info-label">其他备注</text>
              <text class="info-value">{{ healthStore.profile.notes || '--' }}</text>
            </view>
          </view>
        </view>

        <!-- Edit button -->
        <view class="section">
          <view class="edit-btn" @tap="navigateToEdit">
            <text class="edit-btn-text">编辑健康档案</text>
          </view>
        </view>

        <view class="bottom-space" />
      </template>
    </scroll-view>

  </view>
</template>

<style scoped lang="scss">
@import '../../uni.scss';

.page {
  min-height: 100vh;
  background: $bg-color;
}

.scroll {
  height: 100vh;
}

.loading-state {
  display: flex;
  justify-content: center;
  padding: 80rpx;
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

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 120rpx 80rpx;
  gap: 16rpx;
}

.empty-icon {
  font-size: 96rpx;
}

.empty-title {
  font-size: $font-size-lg;
  font-weight: bold;
  color: $text-primary;
}

.empty-desc {
  font-size: $font-size-sm;
  color: $text-secondary;
  text-align: center;
  line-height: 1.6;
}

.fill-btn {
  margin-top: 24rpx;
  height: 88rpx;
  padding: 0 64rpx;
  border-radius: 44rpx;
  background: $primary-color;
  display: flex;
  align-items: center;
  justify-content: center;
}

.fill-btn-text {
  font-size: $font-size-base;
  font-weight: bold;
  color: $white;
}

.section {
  padding: 0 24rpx;
  margin-bottom: 16rpx;
}

.section-title {
  font-size: $font-size-sm;
  color: $text-placeholder;
  padding: 16rpx 8rpx 12rpx;
  display: block;
}

.info-card {
  background: $white;
  border-radius: $radius-lg;
  overflow: hidden;
  box-shadow: $shadow-sm;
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

.info-tag {
  font-size: $font-size-xs;
  color: $primary-color;
  background: #e8f3ff;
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
  background: #e8f3ff;
  border-radius: 20rpx;
  padding: 4rpx 16rpx;
}

.disease-tag-text {
  font-size: $font-size-xs;
  color: $primary-color;
}

.edit-btn {
  background: $white;
  border-radius: $radius-lg;
  padding: 32rpx;
  text-align: center;
  box-shadow: $shadow-sm;

  &:active {
    background: #f8f8f8;
  }
}

.edit-btn-text {
  font-size: $font-size-md;
  color: $primary-color;
  font-weight: bold;
}

.bottom-space {
  height: 32rpx;
}
</style>
