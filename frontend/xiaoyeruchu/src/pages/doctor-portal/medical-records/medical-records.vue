<script setup lang="ts">
import { ref, onMounted } from 'vue'
import SvgIcon from '@shared/components/SvgIcon.vue'
import {
  getDoctorMedicalRecords,
  deleteMedicalRecord,
  type MedicalRecord,
} from '@shared/api/medical-record'

const records = ref<MedicalRecord[]>([])
const patientId = ref(0)
const patientName = ref('')
const loading = ref(false)

onMounted(async () => {
  const pages = getCurrentPages()
  const opts = (pages[pages.length - 1] as any)?.options || {}
  patientId.value = opts.patientId ? Number(opts.patientId) : 0
  patientName.value = opts.patientName ? decodeURIComponent(opts.patientName) : ''
  if (patientName.value) uni.setNavigationBarTitle({ title: `${patientName.value}的病历` })
  await load()
})

async function load() {
  loading.value = true
  try {
    const res = await getDoctorMedicalRecords(patientId.value || undefined)
    records.value = res.items
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function goCreate() {
  if (!patientId.value) {
    uni.showToast({ title: '请先在患者工作台点击「写病历」进入', icon: 'none' })
    return
  }
  uni.navigateTo({
    url: `/pages/doctor-portal/medical-record-edit/medical-record-edit?patientId=${patientId.value}&patientName=${encodeURIComponent(patientName.value)}`,
  })
}

function goEdit(r: MedicalRecord) {
  uni.navigateTo({
    url: `/pages/doctor-portal/medical-record-edit/medical-record-edit?recordId=${r.id}`,
  })
}

function goView(r: MedicalRecord) {
  uni.navigateTo({
    url: `/pages/medical-record/view/view?recordId=${r.id}`,
  })
}

function onDelete(r: MedicalRecord) {
  uni.showModal({
    title: '删除',
    content: '确认删除这份病历？删除后不可恢复',
    success: async (res) => {
      if (!res.confirm) return
      try {
        await deleteMedicalRecord(r.id)
        await load()
      } catch {
        uni.showToast({ title: '删除失败', icon: 'none' })
      }
    },
  })
}
</script>

<template>
  <view class="page">
    <view class="header">
      <text class="title">{{ patientName ? patientName + '的病历' : '我写的病历' }}</text>
      <view v-if="patientId" class="add-btn" @tap="goCreate">
        <SvgIcon name="pen-line" :size="14" color="#fff" />
        <text class="add-btn-text">写病历</text>
      </view>
    </view>

    <view v-for="r in records" :key="r.id" class="card" @tap="goView(r)">
      <view class="card-head">
        <text class="visit-date">{{ r.visit_date || r.created_at.slice(0, 10) }}</text>
        <text v-if="r.department" class="dept">{{ r.department }}</text>
      </view>
      <text v-if="r.diagnosis" class="diag">诊断：{{ r.diagnosis }}</text>
      <text v-else-if="r.chief_complaint" class="diag">主诉：{{ r.chief_complaint }}</text>
      <text v-if="!patientId && r.patient_nickname" class="patient">患者：{{ r.patient_nickname }}</text>
      <view class="card-actions" @tap.stop>
        <text class="action edit" @tap="goEdit(r)">编辑</text>
        <text class="action del" @tap="onDelete(r)">删除</text>
      </view>
    </view>

    <view v-if="!loading && !records.length" class="empty">
      <SvgIcon name="clipboard-list" :size="48" color="#cccccc" />
      <text class="empty-text">还没有病历记录</text>
      <text v-if="patientId" class="empty-hint">点右上角「写病历」新建</text>
    </view>
  </view>
</template>

<style lang="scss" scoped>
.page { min-height: 100vh; background: #f5f6fa; padding: 24rpx; }
.header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20rpx; }
.title { font-size: 30rpx; font-weight: 600; color: #333; }
.add-btn { display: flex; align-items: center; gap: 6rpx; background: #21a675; padding: 12rpx 20rpx; border-radius: 28rpx; }
.add-btn-text { color: #fff; font-size: 24rpx; }

.card {
  background: #fff; border-radius: 16rpx; padding: 24rpx; margin-bottom: 16rpx;
  box-shadow: 0 2rpx 8rpx rgba(0,0,0,0.04);
  position: relative;
}
.card-head { display: flex; align-items: center; gap: 16rpx; margin-bottom: 10rpx; }
.visit-date { font-size: 28rpx; font-weight: 600; color: #21a675; }
.dept { font-size: 22rpx; color: #666; background: #e7f6ef; padding: 2rpx 12rpx; border-radius: 12rpx; }
.diag { display: block; font-size: 26rpx; color: #333; margin-top: 6rpx; }
.patient { display: block; font-size: 24rpx; color: #999; margin-top: 6rpx; }
.card-actions { display: flex; gap: 24rpx; margin-top: 16rpx; }
.action { font-size: 26rpx; }
.action.edit { color: #21a675; }
.action.del { color: #ee0a24; }

.empty { display: flex; flex-direction: column; align-items: center; padding: 120rpx 0; gap: 12rpx; }
.empty-text { font-size: 26rpx; color: #999; }
.empty-hint { font-size: 22rpx; color: #bbb; }
</style>
