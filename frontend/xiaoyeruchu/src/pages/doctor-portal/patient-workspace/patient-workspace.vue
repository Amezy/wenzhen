<script setup lang="ts">
import { ref, onMounted } from 'vue'
import SvgIcon from '@shared/components/SvgIcon.vue'
import { API_BASE_URL } from '@shared/utils/constants'

const sessionUid = ref('')
const patientId = ref(0)
const nickname = ref('患者')
const patientAvatar = ref('')

onMounted(() => {
  const pages = getCurrentPages()
  const opts = (pages[pages.length - 1] as any)?.options || {}
  sessionUid.value = opts.sessionUid || ''
  patientId.value = opts.patientId ? Number(opts.patientId) : 0
  nickname.value = opts.nickname ? decodeURIComponent(opts.nickname) : '患者'
  const rawAvatar = opts.patientAvatar ? decodeURIComponent(opts.patientAvatar) : ''
  patientAvatar.value = rawAvatar
    ? (rawAvatar.startsWith('http') ? rawAvatar : `${API_BASE_URL}${rawAvatar}`)
    : ''
  uni.setNavigationBarTitle({ title: nickname.value })
})

function ensureSession(): boolean {
  if (!sessionUid.value) {
    uni.showToast({ title: '缺少会话信息', icon: 'none' })
    return false
  }
  return true
}
function ensurePatient(): boolean {
  if (!patientId.value) {
    uni.showToast({ title: '缺少患者信息', icon: 'none' })
    return false
  }
  return true
}

// 手工拼 query（小程序运行环境无 URLSearchParams）
function q(obj: Record<string, string | number | undefined | null>): string {
  return Object.entries(obj)
    .filter(([, v]) => v !== undefined && v !== null && v !== '')
    .map(([k, v]) => `${k}=${encodeURIComponent(String(v))}`)
    .join('&')
}

function goChat() {
  if (!ensureSession()) return
  const url = '/pages/doctor-portal/consultation-detail/consultation-detail?' + q({
    sessionUid: sessionUid.value,
    nickname: nickname.value,
    patientAvatar: patientAvatar.value,
    patientId: patientId.value || '',
  })
  uni.navigateTo({ url })
}

function goExam() {
  if (!ensurePatient()) return
  const url = '/pages/doctor-portal/exam-records/exam-records?' + q({
    patientId: patientId.value,
    patientName: nickname.value,
  })
  uni.navigateTo({ url })
}

function goReminderOnly() {
  if (!ensurePatient()) return
  const url = '/pages/doctor-portal/exam-reminders/exam-reminders?' + q({
    patientId: patientId.value,
    patientName: nickname.value,
  })
  uni.navigateTo({ url })
}

function goRecord() {
  if (!ensurePatient()) return
  const url = '/pages/doctor-portal/medical-records/medical-records?' + q({
    patientId: patientId.value,
    patientName: nickname.value,
  })
  uni.navigateTo({ url })
}

function goTimeline() {
  if (!ensurePatient()) return
  const url = '/pages/timeline/timeline?' + q({
    patientId: patientId.value,
    patientName: nickname.value,
  })
  uni.navigateTo({ url })
}
</script>

<template>
  <view class="page">
    <!-- 患者信息卡 -->
    <view class="patient-card">
      <view class="avatar-wrap">
        <image v-if="patientAvatar" :src="patientAvatar" class="avatar" mode="aspectFill" />
        <view v-else class="avatar-fallback">
          <text class="avatar-text">{{ nickname.slice(0, 1) }}</text>
        </view>
      </view>
      <view class="patient-info">
        <text class="patient-name">{{ nickname }}</text>
        <text v-if="patientId" class="patient-meta">ID · {{ patientId }}</text>
      </view>
    </view>

    <!-- 功能菜单 -->
    <view class="menu-grid">
      <view class="menu-card" @tap="goChat">
        <view class="icon-wrap green"><SvgIcon name="message-circle" :size="26" color="#21a675" /></view>
        <text class="menu-title">患者交流</text>
        <text class="menu-sub">继续问诊对话</text>
      </view>

      <view class="menu-card" @tap="goRecord">
        <view class="icon-wrap orange"><SvgIcon name="pen-line" :size="26" color="#f59e0b" /></view>
        <text class="menu-title">病历</text>
        <text class="menu-sub">书写 · 查看历史</text>
      </view>

      <view class="menu-card" @tap="goExam">
        <view class="icon-wrap blue"><SvgIcon name="clipboard-list" :size="26" color="#3b82f6" /></view>
        <text class="menu-title">录入检查</text>
        <text class="menu-sub">检查结果 · 检查表 · 拍照</text>
      </view>

      <view class="menu-card" @tap="goReminderOnly">
        <view class="icon-wrap purple"><SvgIcon name="alert-triangle" :size="26" color="#8b5cf6" /></view>
        <text class="menu-title">设置提醒</text>
        <text class="menu-sub">复诊时间提醒</text>
      </view>

      <view class="menu-card" @tap="goTimeline">
        <view class="icon-wrap green"><SvgIcon name="history" :size="26" color="#21a675" /></view>
        <text class="menu-title">就诊记录</text>
        <text class="menu-sub">病历/检查/提醒时间线</text>
      </view>
    </view>
  </view>
</template>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  background: #f5f6fa;
  padding: 24rpx;
}

.patient-card {
  background: linear-gradient(135deg, #21a675, #1a8a5f);
  border-radius: 20rpx;
  padding: 32rpx;
  display: flex;
  align-items: center;
  gap: 24rpx;
}
.avatar-wrap {
  width: 96rpx; height: 96rpx; border-radius: 50%;
  overflow: hidden; background: rgba(255,255,255,0.2);
  display: flex; align-items: center; justify-content: center;
}
.avatar { width: 100%; height: 100%; }
.avatar-fallback { width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; }
.avatar-text { color: #fff; font-size: 40rpx; font-weight: 600; }
.patient-info { flex: 1; display: flex; flex-direction: column; gap: 6rpx; }
.patient-name { color: #fff; font-size: 34rpx; font-weight: 600; }
.patient-meta { color: rgba(255,255,255,0.85); font-size: 24rpx; }

.menu-grid {
  margin-top: 24rpx;
  display: flex;
  flex-wrap: wrap;
  gap: 20rpx;
}
.menu-card {
  width: calc((100% - 20rpx) / 2);
  background: #fff;
  border-radius: 20rpx;
  padding: 32rpx 24rpx;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 12rpx;
  box-shadow: 0 2rpx 8rpx rgba(0,0,0,0.04);
}
.icon-wrap {
  width: 72rpx; height: 72rpx; border-radius: 18rpx;
  display: flex; align-items: center; justify-content: center;
}
.icon-wrap.green { background: #e7f6ef; }
.icon-wrap.orange { background: #fff3e0; }
.icon-wrap.blue { background: #eaf1ff; }
.icon-wrap.purple { background: #f3edff; }
.menu-title { font-size: 30rpx; font-weight: 600; color: #333; }
.menu-sub { font-size: 24rpx; color: #999; }
</style>
