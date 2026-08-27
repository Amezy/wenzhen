<script setup lang="ts">
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import SvgIcon from '@shared/components/SvgIcon.vue'
import { useUserStore } from '@shared/stores/user'
import {
  createExamReminder,
  getDoctorExamReminders,
  deleteExamReminder,
  type ExamReminder,
} from '@shared/api/exam-reminder'

const userStore = useUserStore()
const reminders = ref<ExamReminder[]>([])
const patientId = ref(0)
const patientName = ref('')
const loading = ref(false)

const showForm = ref(false)
const examName = ref('')
const examInfo = ref('')
const remindDate = ref('')
const remindTime = ref('09:00')
const submitting = ref(false)

onShow(async () => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  const pages = getCurrentPages()
  const opts = (pages[pages.length - 1] as any)?.options || {}
  patientId.value = opts.patientId ? Number(opts.patientId) : 0
  patientName.value = opts.patientName ? decodeURIComponent(opts.patientName) : ''
  if (patientName.value) uni.setNavigationBarTitle({ title: `${patientName.value}的复诊提醒` })
  await load()
})

async function load() {
  loading.value = true
  try {
    const res = await getDoctorExamReminders(patientId.value || undefined)
    reminders.value = res.items
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function fmt(s: string): string { return s ? s.replace('T', ' ').slice(0, 16) : '' }

function openForm() {
  if (!patientId.value) {
    uni.showToast({ title: '请从患者工作台进入', icon: 'none' })
    return
  }
  showForm.value = true
}

async function submit() {
  if (!examName.value.trim()) return uni.showToast({ title: '请填写复诊事由', icon: 'none' })
  if (!remindDate.value) return uni.showToast({ title: '请选择提醒日期', icon: 'none' })
  submitting.value = true
  try {
    await createExamReminder({
      patient_id: patientId.value,
      exam_name: examName.value.trim(),
      exam_info: examInfo.value.trim() || undefined,
      remind_at: `${remindDate.value}T${remindTime.value}:00`,
    })
    uni.showToast({ title: '提醒已设置', icon: 'success' })
    showForm.value = false
    examName.value = ''; examInfo.value = ''; remindDate.value = ''; remindTime.value = '09:00'
    await load()
  } catch (e: any) {
    uni.showToast({ title: e?.message || '设置失败', icon: 'none' })
  } finally {
    submitting.value = false
  }
}

function onDelete(r: ExamReminder) {
  uni.showModal({
    title: '删除', content: `删除「${r.exam_name}」提醒？`,
    success: async (res) => {
      if (!res.confirm) return
      try { await deleteExamReminder(r.id); await load() }
      catch { uni.showToast({ title: '删除失败', icon: 'none' }) }
    },
  })
}
</script>

<template>
  <view class="page">
    <view class="header">
      <text class="title">复诊提醒</text>
      <view class="add-btn" @tap="openForm">
        <SvgIcon name="alert-triangle" :size="16" color="#fff" />
        <text class="add-btn-text">设提醒</text>
      </view>
    </view>

    <view v-for="r in reminders" :key="r.id" class="card">
      <view class="card-head">
        <text class="exam-name">{{ r.exam_name }}</text>
        <text class="badge" :class="'s-' + r.status">
          {{ r.status === 'done' ? '已完成' : (r.is_due ? '已到期' : '待复诊') }}
        </text>
      </view>
      <text v-if="r.exam_info" class="exam-info">{{ r.exam_info }}</text>
      <view class="card-foot">
        <text class="time">提醒时间：{{ fmt(r.remind_at) }}</text>
        <text class="del" @tap="onDelete(r)">删除</text>
      </view>
    </view>

    <view v-if="!loading && !reminders.length" class="empty">
      <SvgIcon name="alert-triangle" :size="48" color="#cccccc" />
      <text class="empty-text">还没有复诊提醒，点右上角设置</text>
    </view>

    <!-- 设提醒表单 -->
    <view v-if="showForm" class="mask" @click="showForm = false">
      <view class="sheet" @click.stop>
        <text class="sheet-title">设置复诊提醒</text>

        <text class="label">复诊事由</text>
        <input class="input" v-model="examName" placeholder="如：牙周复查 / 复诊拆线" />

        <text class="label">说明（选填）</text>
        <textarea class="textarea" v-model="examInfo" placeholder="给患者的复诊说明" />

        <text class="label">提醒时间</text>
        <view class="row">
          <picker mode="date" :value="remindDate" @change="(e:any) => remindDate = e.detail.value">
            <view class="picker-val small">{{ remindDate || '选择日期' }}</view>
          </picker>
          <picker mode="time" :value="remindTime" @change="(e:any) => remindTime = e.detail.value">
            <view class="picker-val small">{{ remindTime }}</view>
          </picker>
        </view>

        <view class="submit" :class="{ disabled: submitting }" @tap="submit">
          <text class="submit-text">{{ submitting ? '提交中...' : '设置提醒' }}</text>
        </view>
      </view>
    </view>
  </view>
</template>

<style lang="scss" scoped>
.page { min-height: 100vh; background: #f5f6fa; padding: 24rpx; }
.header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20rpx; }
.title { font-size: 30rpx; font-weight: 600; color: #333; }
.add-btn { display: flex; align-items: center; gap: 6rpx; background: #21a675; padding: 12rpx 24rpx; border-radius: 32rpx; }
.add-btn-text { color: #fff; font-size: 26rpx; }

.card { background: #fff; border-radius: 16rpx; padding: 24rpx; margin-bottom: 16rpx; box-shadow: 0 2rpx 8rpx rgba(0,0,0,0.05); }
.card-head { display: flex; align-items: center; justify-content: space-between; }
.exam-name { font-size: 30rpx; font-weight: 600; color: #333; }
.exam-info { display: block; font-size: 26rpx; color: #666; margin-top: 10rpx; line-height: 1.5; }
.card-foot { display: flex; align-items: center; justify-content: space-between; margin-top: 16rpx; }
.time { font-size: 24rpx; color: #999; }
.del { font-size: 24rpx; color: #ee0a24; }
.badge { font-size: 22rpx; padding: 4rpx 16rpx; border-radius: 20rpx; }
.s-pending { color: #21a675; background: #e7f6ef; }
.s-done { color: #94a3b8; background: #f0f0f0; }

.empty { display: flex; flex-direction: column; align-items: center; padding: 120rpx 0; }
.empty-text { margin-top: 24rpx; font-size: 26rpx; color: #999; }

.mask { position: fixed; inset: 0; background: rgba(0,0,0,0.4); display: flex; align-items: flex-end; z-index: 100; }
.sheet { width: 100%; background: #fff; border-radius: 24rpx 24rpx 0 0; padding: 32rpx; max-height: 85vh; overflow-y: auto; }
.sheet-title { font-size: 32rpx; font-weight: 600; color: #333; }
.label { display: block; font-size: 26rpx; color: #666; margin: 24rpx 0 12rpx; }
.picker-val { background: #f5f6fa; border-radius: 12rpx; padding: 20rpx; font-size: 28rpx; color: #333; }
.picker-val.small { min-width: 200rpx; text-align: center; }
.row { display: flex; gap: 20rpx; }
.input { background: #f5f6fa; border-radius: 12rpx; padding: 20rpx; font-size: 28rpx; width: 100%; box-sizing: border-box; }
.textarea { background: #f5f6fa; border-radius: 12rpx; padding: 20rpx; font-size: 28rpx; width: 100%; height: 140rpx; box-sizing: border-box; }
.submit { margin-top: 32rpx; height: 88rpx; border-radius: 44rpx; background: #21a675; display: flex; align-items: center; justify-content: center; }
.submit.disabled { opacity: 0.6; }
.submit-text { color: #fff; font-size: 30rpx; }
</style>
