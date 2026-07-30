<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useUserStore } from '@shared/stores/user'
import { getPatientProfile, getPatientSessions } from '@shared/api/doctor'
import SvgIcon from '@shared/components/SvgIcon.vue'
import type { HealthProfile } from '@shared/types/health-profile'

const userStore = useUserStore()

interface SessionItem {
  id: number
  session_uid: string
  title: string
  last_message?: string
  last_message_at?: string
  message_count: number
  created_at: string
}

const userId = ref<number>(0)
const nickname = ref('')
const profile = ref<HealthProfile | null>(null)
const sessions = ref<SessionItem[]>([])
const loading = ref(false)
const sessionsLoading = ref(false)
const activeTab = ref<'profile' | 'sessions'>('profile')

onMounted(async () => {
  if (!userStore.isLoggedIn || !userStore.isDoctor) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }

  const pages = getCurrentPages()
  const currentPage = pages[pages.length - 1] as any
  const options = currentPage?.options || {}
  userId.value = parseInt(options.userId || '0')
  nickname.value = decodeURIComponent(options.nickname || '患者')

  if (!userId.value) {
    uni.navigateBack()
    return
  }

  await loadData()
})

async function loadData() {
  loading.value = true
  try {
    profile.value = await getPatientProfile(userId.value)
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }

  await loadSessions()
}

async function loadSessions() {
  sessionsLoading.value = true
  try {
    const res = await getPatientSessions(userId.value, 1)
    sessions.value = res.items
  } catch {
    // Ignore session load errors
  } finally {
    sessionsLoading.value = false
  }
}

function navigateToMessages(session: SessionItem) {
  uni.navigateTo({
    url: `/pages/doctor/session-messages/session-messages?userId=${userId.value}&sessionUid=${session.session_uid}&title=${encodeURIComponent(session.title)}&nickname=${encodeURIComponent(nickname.value)}`,
  })
}

function formatBmi(p: HealthProfile) {
  if (p.bmi) return p.bmi.toFixed(1)
  if (p.height && p.weight) {
    const h = p.height / 100
    return (p.weight / (h * h)).toFixed(1)
  }
  return '--'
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
</script>

<template>
  <view class="page">
    <!-- Loading -->
    <view v-if="loading" class="loading-state">
      <view class="loading-spinner" />
    </view>

    <template v-else>
      <!-- Patient header -->
      <view class="patient-header">
        <view class="avatar-placeholder">
          <text class="avatar-text">{{ getInitial(nickname) }}</text>
        </view>
        <view class="patient-meta">
          <text class="patient-name">{{ nickname }}</text>
        </view>
      </view>

      <!-- Tabs -->
      <view class="tabs">
        <view
          :class="['tab', activeTab === 'profile' ? 'tab-active' : '']"
          @tap="activeTab = 'profile'"
        >
          <text :class="['tab-text', activeTab === 'profile' ? 'tab-text-active' : '']">健康档案</text>
        </view>
        <view
          :class="['tab', activeTab === 'sessions' ? 'tab-active' : '']"
          @tap="activeTab = 'sessions'"
        >
          <text :class="['tab-text', activeTab === 'sessions' ? 'tab-text-active' : '']">问诊记录</text>
        </view>
      </view>

      <scroll-view class="content-scroll" scroll-y>
        <!-- Health profile tab -->
        <template v-if="activeTab === 'profile'">
          <view v-if="!profile" class="empty-profile">
            <text class="empty-text">该患者尚未填写健康档案</text>
          </view>

          <template v-else>
            <!-- Basic info -->
            <view class="section">
              <text class="section-title">基本信息</text>
              <view class="info-card">
                <view class="info-row last">
                  <text class="info-label">性别</text>
                  <text class="info-value">{{ profile.gender || '--' }}</text>
                </view>
              </view>
            </view>

            <!-- Body metrics -->
            <view class="section">
              <text class="section-title">体型数据</text>
              <view class="info-card">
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
                  <text class="info-value">{{ formatBmi(profile) }}</text>
                </view>
                <view class="info-row last">
                  <text class="info-label">血型</text>
                  <text class="info-value">{{ profile.blood_type || '--' }}</text>
                </view>
              </view>
            </view>

            <!-- Health data -->
            <view class="section">
              <text class="section-title">健康数据</text>
              <view class="info-card">
                <view class="info-row">
                  <text class="info-label">慢性疾病</text>
                  <view v-if="parseDiseases(profile.chronic_diseases).length" class="tag-row">
                    <view v-for="d in parseDiseases(profile.chronic_diseases)" :key="d" class="disease-tag">
                      <text class="disease-tag-text">{{ d }}</text>
                    </view>
                  </view>
                  <text v-else class="info-value">--</text>
                </view>
                <view class="info-row">
                  <text class="info-label">过敏史</text>
                  <text class="info-value">{{ profile.allergies || '--' }}</text>
                </view>
                <view class="info-row last">
                  <text class="info-label">当前用药</text>
                  <text class="info-value">{{ profile.current_medications || '--' }}</text>
                </view>
              </view>
            </view>

            <!-- Medical history -->
            <view class="section">
              <text class="section-title">就医资料</text>
              <view class="info-card">
                <view class="info-row">
                  <text class="info-label">就医历史</text>
                  <text class="info-value">{{ profile.medical_history || '--' }}</text>
                </view>
                <view class="info-row last">
                  <text class="info-label">近期检查报告</text>
                  <text class="info-value">{{ profile.recent_reports || '--' }}</text>
                </view>
              </view>
            </view>

            <!-- Lifestyle -->
            <view class="section">
              <text class="section-title">生活信息</text>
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
                <view class="info-row">
                  <text class="info-label">饮酒</text>
                  <text class="info-value">{{ profile.drinking === true ? '是' : profile.drinking === false ? '否' : '--' }}</text>
                </view>
                <view class="info-row last">
                  <text class="info-label">其他备注</text>
                  <text class="info-value">{{ profile.notes || '--' }}</text>
                </view>
              </view>
            </view>
          </template>

          <view class="bottom-space" />
        </template>

        <!-- Sessions tab -->
        <template v-else>
          <view v-if="sessionsLoading" class="sessions-loading">
            <view class="loading-spinner" />
          </view>

          <view v-else-if="sessions.length === 0" class="sessions-empty">
            <text class="sessions-empty-text">暂无问诊记录</text>
          </view>

          <view v-else class="sessions-list">
            <view
              v-for="session in sessions"
              :key="session.session_uid"
              class="session-item"
              @tap="navigateToMessages(session)"
            >
              <view class="session-header">
                <text class="session-title">{{ session.title }}</text>
                <text class="session-time">{{ formatTime(session.last_message_at || session.created_at) }}</text>
              </view>
              <text class="session-preview">{{ session.last_message || '暂无消息' }}</text>
              <view class="session-footer">
                <text class="session-count">共 {{ session.message_count }} 条消息</text>
                <view class="session-arrow-wrap">
                  <text class="session-arrow">查看详情</text>
                  <SvgIcon name="chevron-right" :size="14" color="#21a675"  />
                </view>
              </view>
            </view>
          </view>

          <view class="bottom-space" />
        </template>
      </scroll-view>
    </template>
  </view>
</template>

<style scoped lang="scss">

.page {
  height: 100vh;
  background: $bg-color;
  display: flex;
  flex-direction: column;
}

.loading-state {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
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

.patient-header {
  background: $white;
  padding: 32rpx;
  display: flex;
  align-items: center;
  gap: 24rpx;
  border-bottom: 2rpx solid $border-color;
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

.patient-meta {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.patient-name {
  font-size: $font-size-xl;
  font-weight: bold;
  color: $text-primary;
}

.tabs {
  background: $white;
  display: flex;
  border-bottom: 2rpx solid $border-color;
}

.tab {
  flex: 1;
  padding: 24rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border-bottom: 4rpx solid transparent;
  box-sizing: border-box;
}

.tab-active {
  border-bottom-color: $primary-color;
}

.tab-text {
  font-size: $font-size-base;
  color: $text-secondary;
}

.tab-text-active {
  color: $primary-color;
  font-weight: bold;
}

.content-scroll {
  flex: 1;
}

.empty-profile {
  padding: 80rpx;
  text-align: center;
}

.empty-text {
  font-size: $font-size-base;
  color: $text-placeholder;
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
  gap: 16rpx;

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

.sessions-loading {
  display: flex;
  justify-content: center;
  padding: 80rpx;
}

.sessions-empty {
  padding: 80rpx;
  text-align: center;
}

.sessions-empty-text {
  font-size: $font-size-base;
  color: $text-placeholder;
}

.sessions-list {
  padding: 16rpx 24rpx;
}

.session-item {
  background: $white;
  border-radius: $radius-lg;
  padding: 24rpx;
  margin-bottom: 16rpx;
  box-shadow: $shadow-sm;

  &:active {
    background: #f8f8f8;
  }
}

.session-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8rpx;
}

.session-title {
  font-size: $font-size-base;
  font-weight: bold;
  color: $text-primary;
  flex: 1;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.session-time {
  font-size: $font-size-xs;
  color: $text-placeholder;
  flex-shrink: 0;
  margin-left: 16rpx;
}

.session-preview {
  font-size: $font-size-sm;
  color: $text-secondary;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  display: block;
  margin-bottom: 8rpx;
}

.session-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.session-count {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.session-arrow-wrap {
  display: flex;
  align-items: center;
  gap: 2rpx;
}

.session-arrow {
  font-size: $font-size-xs;
  color: $primary-color;
}

.bottom-space {
  height: 32rpx;
}
</style>
