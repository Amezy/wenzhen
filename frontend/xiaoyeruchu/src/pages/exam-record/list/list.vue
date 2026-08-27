<script setup lang="ts">
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import SvgIcon from '@shared/components/SvgIcon.vue'
import { useUserStore } from '@shared/stores/user'
import { getMyExamRecords, type ExamRecord } from '@shared/api/exam-record'

const userStore = useUserStore()
const records = ref<ExamRecord[]>([])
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
    const res = await getMyExamRecords()
    records.value = res.items
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function goView(r: ExamRecord) {
  uni.navigateTo({ url: `/pages/exam-record/view/view?recordId=${r.id}` })
}
</script>

<template>
  <view class="page">
    <text class="page-title">检查记录</text>

    <view v-for="r in records" :key="r.id" class="card" @tap="goView(r)">
      <view class="card-head">
        <text class="exam-name">{{ r.exam_name }}</text>
        <text class="date">{{ r.exam_date || r.created_at.slice(0, 10) }}</text>
      </view>
      <text v-if="r.result_summary" class="summary">{{ r.result_summary }}</text>
      <view class="card-foot">
        <text v-if="r.doctor_nickname" class="doctor">医师：{{ r.doctor_nickname }}</text>
        <text v-if="r.attachments && r.attachments.length" class="tag">📎 {{ r.attachments.length }}</text>
        <text class="view-hint">查看详情 ›</text>
      </view>
    </view>

    <view v-if="!loading && !records.length" class="empty">
      <SvgIcon name="clipboard-list" :size="48" color="#cccccc" />
      <text class="empty-text">暂无检查记录</text>
    </view>
  </view>
</template>

<style lang="scss" scoped>
.page { min-height: 100vh; background: #f5f6fa; padding: 24rpx; }
.page-title { display: block; font-size: 32rpx; font-weight: 600; color: #333; margin-bottom: 20rpx; }
.card { background: #fff; border-radius: 16rpx; padding: 24rpx; margin-bottom: 16rpx; box-shadow: 0 2rpx 8rpx rgba(0,0,0,0.04); }
.card-head { display: flex; align-items: center; justify-content: space-between; }
.exam-name { font-size: 30rpx; font-weight: 600; color: #333; }
.date { font-size: 24rpx; color: #21a675; }
.summary { display: block; font-size: 26rpx; color: #666; margin-top: 10rpx; line-height: 1.5; }
.card-foot { display: flex; align-items: center; gap: 20rpx; margin-top: 12rpx; }
.doctor { font-size: 24rpx; color: #999; }
.tag { font-size: 22rpx; color: #21a675; background: #e7f6ef; padding: 2rpx 12rpx; border-radius: 12rpx; }
.view-hint { font-size: 24rpx; color: #21a675; margin-left: auto; }
.empty { display: flex; flex-direction: column; align-items: center; padding: 120rpx 0; gap: 12rpx; }
.empty-text { font-size: 26rpx; color: #999; }
</style>
