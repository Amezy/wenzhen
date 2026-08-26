<script setup lang="ts">
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import SvgIcon from '@shared/components/SvgIcon.vue'
import { useUserStore } from '@shared/stores/user'
import { API_BASE_URL } from '@shared/utils/constants'
import { getMyExamReminders, markExamReminderDone, type ExamReminder } from '@shared/api/exam-reminder'

const userStore = useUserStore()
const reminders = ref<ExamReminder[]>([])
const loading = ref(false)

const dueList = computed(() => reminders.value.filter((r) => r.is_due))
const upcomingList = computed(() => reminders.value.filter((r) => r.status === 'pending' && !r.is_due))
const doneList = computed(() => reminders.value.filter((r) => r.status === 'done'))

onShow(async () => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  await load()
})

async function load() {
  loading.value = true
  try {
    const res = await getMyExamReminders()
    reminders.value = res.items
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function fmt(s: string): string {
  if (!s) return ''
  return s.replace('T', ' ').slice(0, 16)
}

function fullUrl(u: string): string {
  return u.startsWith('http') ? u : `${API_BASE_URL}${u}`
}

function previewScans(r: ExamReminder) {
  if (!r.attachments || !r.attachments.length) return
  const urls = r.attachments.map(fullUrl)
  uni.previewImage({ urls, current: urls[0] })
}

async function onDone(r: ExamReminder) {
  uni.showModal({
    title: '确认',
    content: `已完成「${r.exam_name}」检查？`,
    success: async (res) => {
      if (!res.confirm) return
      try {
        await markExamReminderDone(r.id)
        uni.showToast({ title: '已标记完成', icon: 'success' })
        await load()
      } catch {
        uni.showToast({ title: '操作失败', icon: 'none' })
      }
    },
  })
}
</script>

<template>
  <view class="page">
    <view v-if="dueList.length" class="section">
      <view class="section-title due">
        <SvgIcon name="alert-triangle" :size="18" color="#ee0a24" />
        <text class="section-title-text">到期待检查</text>
      </view>
      <view v-for="r in dueList" :key="r.id" class="card due-card">
        <view class="card-head">
          <text class="exam-name">{{ r.exam_name }}</text>
          <text class="badge badge-due">已到期</text>
        </view>
        <text v-if="r.exam_info" class="exam-info">{{ r.exam_info }}</text>
        <view v-if="r.attachments && r.attachments.length" class="scan-tip" @click="previewScans(r)">
          <SvgIcon name="image" :size="16" color="#21a675" />
          <text class="scan-tip-text">查看检查表（{{ r.attachments.length }}张）</text>
        </view>
        <view class="card-foot">
          <text class="time">提醒时间：{{ fmt(r.remind_at) }}</text>
          <text v-if="r.doctor_nickname" class="doctor">医生：{{ r.doctor_nickname }}</text>
        </view>
        <view class="done-btn" @click="onDone(r)">
          <text class="done-btn-text">标记已完成</text>
        </view>
      </view>
    </view>

    <view v-if="upcomingList.length" class="section">
      <view class="section-title"><text class="section-title-text">未来提醒</text></view>
      <view v-for="r in upcomingList" :key="r.id" class="card">
        <view class="card-head">
          <text class="exam-name">{{ r.exam_name }}</text>
          <text class="badge badge-upcoming">待检查</text>
        </view>
        <text v-if="r.exam_info" class="exam-info">{{ r.exam_info }}</text>
        <view v-if="r.attachments && r.attachments.length" class="scan-tip" @click="previewScans(r)">
          <SvgIcon name="image" :size="16" color="#21a675" />
          <text class="scan-tip-text">查看检查表（{{ r.attachments.length }}张）</text>
        </view>
        <view class="card-foot">
          <text class="time">提醒时间：{{ fmt(r.remind_at) }}</text>
          <text v-if="r.doctor_nickname" class="doctor">医生：{{ r.doctor_nickname }}</text>
        </view>
        <view class="done-btn ghost" @click="onDone(r)"><text class="done-btn-text ghost">提前完成</text></view>
      </view>
    </view>

    <view v-if="doneList.length" class="section">
      <view class="section-title"><text class="section-title-text">已完成</text></view>
      <view v-for="r in doneList" :key="r.id" class="card done">
        <view class="card-head">
          <text class="exam-name">{{ r.exam_name }}</text>
          <text class="badge badge-done">已完成</text>
        </view>
        <view class="card-foot"><text class="time">提醒时间：{{ fmt(r.remind_at) }}</text></view>
      </view>
    </view>

    <view v-if="!loading && !reminders.length" class="empty">
      <SvgIcon name="clipboard-list" :size="48" color="#cccccc" />
      <text class="empty-text">暂无检查提醒</text>
    </view>
  </view>
</template>

<style lang="scss" scoped>
@use '../../../styles/care-mode' as care;

.page { min-height: 100vh; background: #f5f6fa; padding: 24rpx; }
.section { margin-bottom: 32rpx; }
.section-title { display: flex; align-items: center; gap: 8rpx; margin: 8rpx 0 16rpx; }
.section-title-text { font-size: 28rpx; font-weight: 600; color: #333; }
.section-title.due .section-title-text { color: #ee0a24; }

.card {
  background: #fff; border-radius: 16rpx; padding: 24rpx; margin-bottom: 16rpx;
  box-shadow: 0 2rpx 8rpx rgba(0,0,0,0.05);
}
.due-card { border-left: 6rpx solid #ee0a24; }
.card.done { opacity: 0.7; }
.card-head { display: flex; align-items: center; justify-content: space-between; }
.exam-name { font-size: 30rpx; font-weight: 600; color: #333; }
.exam-info { display: block; font-size: 26rpx; color: #666; margin-top: 12rpx; line-height: 1.5; }
.card-foot { display: flex; flex-wrap: wrap; gap: 24rpx; margin-top: 16rpx; }
.time, .doctor { font-size: 24rpx; color: #999; }
.scan-tip { display: flex; align-items: center; gap: 8rpx; margin-top: 14rpx; }
.scan-tip-text { font-size: 24rpx; color: #21a675; }

.badge { font-size: 22rpx; padding: 4rpx 16rpx; border-radius: 20rpx; }
.badge-due { color: #fff; background: #ee0a24; }
.badge-upcoming { color: #21a675; background: #e7f6ef; }
.badge-done { color: #94a3b8; background: #f0f0f0; }

.done-btn {
  margin-top: 20rpx; height: 64rpx; border-radius: 32rpx; background: #21a675;
  display: flex; align-items: center; justify-content: center;
}
.done-btn.ghost { background: #e7f6ef; }
.done-btn-text { color: #fff; font-size: 26rpx; }
.done-btn-text.ghost { color: #21a675; }

.empty { display: flex; flex-direction: column; align-items: center; padding: 120rpx 0; }
.empty-text { margin-top: 24rpx; font-size: 26rpx; color: #999; }
</style>
