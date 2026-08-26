<script setup lang="ts">
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import SvgIcon from '@shared/components/SvgIcon.vue'
import { useUserStore } from '@shared/stores/user'
import { getMyMedicalRecords, type MedicalRecord } from '@shared/api/medical-record'

const userStore = useUserStore()
const records = ref<MedicalRecord[]>([])
const loading = ref(false)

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
    const res = await getMyMedicalRecords()
    records.value = res.items
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function goView(r: MedicalRecord) {
  uni.navigateTo({ url: `/pages/medical-record/view/view?recordId=${r.id}` })
}
</script>

<template>
  <view class="page">
    <text class="page-title">我的病历</text>

    <view v-for="r in records" :key="r.id" class="card" @tap="goView(r)">
      <view class="card-head">
        <text class="visit-date">{{ r.visit_date || r.created_at.slice(0, 10) }}</text>
        <text v-if="r.department" class="dept">{{ r.department }}</text>
      </view>
      <text v-if="r.diagnosis" class="diag">诊断：{{ r.diagnosis }}</text>
      <text v-else-if="r.chief_complaint" class="diag">主诉：{{ r.chief_complaint }}</text>
      <view class="card-foot">
        <text v-if="r.doctor_nickname" class="doctor">医师：{{ r.doctor_nickname }}</text>
        <text class="view-hint">查看详情 ›</text>
      </view>
    </view>

    <view v-if="!loading && !records.length" class="empty">
      <SvgIcon name="clipboard-list" :size="48" color="#cccccc" />
      <text class="empty-text">暂无病历记录</text>
    </view>
  </view>
</template>

<style lang="scss" scoped>
.page { min-height: 100vh; background: #f5f6fa; padding: 24rpx; }
.page-title { display: block; font-size: 32rpx; font-weight: 600; color: #333; margin-bottom: 20rpx; }

.card {
  background: #fff; border-radius: 16rpx; padding: 24rpx; margin-bottom: 16rpx;
  box-shadow: 0 2rpx 8rpx rgba(0,0,0,0.04);
}
.card-head { display: flex; align-items: center; gap: 16rpx; margin-bottom: 10rpx; }
.visit-date { font-size: 28rpx; font-weight: 600; color: #21a675; }
.dept { font-size: 22rpx; color: #666; background: #e7f6ef; padding: 2rpx 12rpx; border-radius: 12rpx; }
.diag { display: block; font-size: 26rpx; color: #333; margin-top: 6rpx; }
.card-foot { display: flex; justify-content: space-between; align-items: center; margin-top: 12rpx; }
.doctor { font-size: 24rpx; color: #999; }
.view-hint { font-size: 24rpx; color: #21a675; }

.empty { display: flex; flex-direction: column; align-items: center; padding: 120rpx 0; gap: 12rpx; }
.empty-text { font-size: 26rpx; color: #999; }
</style>
