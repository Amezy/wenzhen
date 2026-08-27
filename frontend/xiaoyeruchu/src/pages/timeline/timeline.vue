<script setup lang="ts">
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import SvgIcon from '@shared/components/SvgIcon.vue'
import { useUserStore } from '@shared/stores/user'
import { getMyTimeline, getPatientTimeline, type TimelineEvent } from '@shared/api/timeline'

const userStore = useUserStore()
const events = ref<TimelineEvent[]>([])
const loading = ref(false)
let patientId = 0  // 医生查看指定患者时传入

// 每种事件的图标/颜色/跳转
const META: Record<string, { icon: string; color: string; bg: string }> = {
  medical_record: { icon: 'pen-line', color: '#f59e0b', bg: '#fff3e0' },
  exam_record: { icon: 'clipboard-list', color: '#3b82f6', bg: '#eaf1ff' },
  exam_reminder: { icon: 'alert-triangle', color: '#8b5cf6', bg: '#f3edff' },
  consultation: { icon: 'message-circle', color: '#21a675', bg: '#e7f6ef' },
}

onShow(async () => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  const pages = getCurrentPages()
  const opts = (pages[pages.length - 1] as any)?.options || {}
  patientId = opts.patientId ? Number(opts.patientId) : 0
  if (patientId && opts.patientName) uni.setNavigationBarTitle({ title: decodeURIComponent(opts.patientName) + '的就诊记录' })
  await load()
})

async function load() {
  loading.value = true
  try {
    const res = patientId ? await getPatientTimeline(patientId) : await getMyTimeline()
    events.value = res.items
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function fmt(t: string | null): string {
  return t ? t.replace('T', ' ').slice(0, 16) : '待定'
}

function onTap(e: TimelineEvent) {
  if (e.type === 'medical_record') {
    uni.navigateTo({ url: `/pages/medical-record/view/view?recordId=${e.id}` })
  } else if (e.type === 'exam_record') {
    uni.navigateTo({ url: `/pages/exam-record/view/view?recordId=${e.id}` })
  }
  // exam_reminder / consultation 暂不跳（列表页已可查）
}
</script>

<template>
  <view class="page">
    <text class="page-title">就诊记录</text>

    <view class="timeline">
      <view v-for="(e, i) in events" :key="e.type + e.id" class="tl-item" @tap="onTap(e)">
        <!-- 左侧轴 -->
        <view class="tl-axis">
          <view class="dot" :style="{ background: META[e.type]?.color || '#ccc' }"></view>
          <view v-if="i < events.length - 1" class="line"></view>
        </view>
        <!-- 右侧卡 -->
        <view class="tl-card">
          <view class="card-head">
            <view class="icon-wrap" :style="{ background: META[e.type]?.bg }">
              <SvgIcon :name="META[e.type]?.icon || 'clipboard-list'" :size="18" :color="META[e.type]?.color" />
            </view>
            <text class="ev-title">{{ e.title }}</text>
          </view>
          <text v-if="e.subtitle" class="ev-sub">{{ e.subtitle }}</text>
          <view class="ev-foot">
            <text class="ev-time">{{ fmt(e.time) }}</text>
            <text v-if="e.extra && e.extra.doctor" class="ev-doctor">{{ e.extra.doctor }}</text>
          </view>
        </view>
      </view>
    </view>

    <view v-if="!loading && !events.length" class="empty">
      <SvgIcon name="history" :size="48" color="#cccccc" />
      <text class="empty-text">暂无就诊记录</text>
    </view>
  </view>
</template>

<style lang="scss" scoped>
.page { min-height: 100vh; background: #f5f6fa; padding: 24rpx; }
.page-title { display: block; font-size: 32rpx; font-weight: 600; color: #333; margin-bottom: 24rpx; }

.timeline { padding-left: 8rpx; }
.tl-item { display: flex; gap: 20rpx; }
.tl-axis { display: flex; flex-direction: column; align-items: center; width: 32rpx; padding-top: 8rpx; }
.dot { width: 20rpx; height: 20rpx; border-radius: 50%; flex-shrink: 0; }
.line { width: 2rpx; flex: 1; background: #e0e0e0; margin: 6rpx 0; }
.tl-card {
  flex: 1; background: #fff; border-radius: 16rpx; padding: 24rpx; margin-bottom: 20rpx;
  box-shadow: 0 2rpx 8rpx rgba(0,0,0,0.04);
}
.card-head { display: flex; align-items: center; gap: 12rpx; }
.icon-wrap { width: 48rpx; height: 48rpx; border-radius: 12rpx; display: flex; align-items: center; justify-content: center; }
.ev-title { font-size: 28rpx; font-weight: 600; color: #333; }
.ev-sub { display: block; font-size: 26rpx; color: #666; margin-top: 10rpx; line-height: 1.5; }
.ev-foot { display: flex; justify-content: space-between; margin-top: 12rpx; }
.ev-time { font-size: 24rpx; color: #999; }
.ev-doctor { font-size: 24rpx; color: #21a675; }

.empty { display: flex; flex-direction: column; align-items: center; padding: 120rpx 0; gap: 12rpx; }
.empty-text { font-size: 26rpx; color: #999; }
</style>
