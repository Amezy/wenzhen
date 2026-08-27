<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { API_BASE_URL } from '@shared/utils/constants'
import { getExamRecord, type ExamRecord } from '@shared/api/exam-record'

const record = ref<ExamRecord | null>(null)
const loading = ref(true)

onMounted(async () => {
  const pages = getCurrentPages()
  const opts = (pages[pages.length - 1] as any)?.options || {}
  const id = opts.recordId ? Number(opts.recordId) : 0
  if (!id) { uni.showToast({ title: '缺少ID', icon: 'none' }); return }
  try {
    record.value = await getExamRecord(id)
  } catch (e: any) {
    uni.showToast({ title: e?.message || '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
})

function fullUrl(u: string): string { return u.startsWith('http') ? u : `${API_BASE_URL}${u}` }
function preview(i: number) {
  const urls = (record.value?.attachments || []).map(fullUrl)
  uni.previewImage({ urls, current: urls[i] })
}
</script>

<template>
  <view class="page" v-if="record">
    <view class="card">
      <text class="exam-name">{{ record.exam_name }}</text>
      <view class="meta-row">
        <text class="meta">检查日期：{{ record.exam_date || record.created_at.slice(0, 10) }}</text>
        <text v-if="record.doctor_nickname" class="meta">医师：{{ record.doctor_nickname }}</text>
      </view>
    </view>

    <view v-if="record.result_summary" class="card">
      <text class="sec-title">检查结果 / 结论</text>
      <text class="sec-body">{{ record.result_summary }}</text>
    </view>

    <!-- 拍照存档 -->
    <view v-if="record.attachments && record.attachments.length" class="card">
      <text class="sec-title">检查表 / 影像（{{ record.attachments.length }}）</text>
      <view class="img-grid">
        <image
          v-for="(u, i) in record.attachments" :key="i"
          class="scan-img" :src="fullUrl(u)" mode="aspectFill"
          @tap="preview(i)"
        />
      </view>
    </view>

    <!-- 表单数据（牙周表等，简单展示 JSON 概要） -->
    <view v-if="record.form_data" class="card">
      <text class="sec-title">检查表数据</text>
      <text class="sec-body small">已记录结构化检查数据（详见医生端）</text>
    </view>
  </view>
</template>

<style lang="scss" scoped>
.page { min-height: 100vh; background: #eef4ef; padding: 24rpx; }
.card {
  background: #fff; border-radius: 16rpx; padding: 28rpx; margin-bottom: 16rpx;
  box-shadow: 0 2rpx 8rpx rgba(0,0,0,0.05);
}
.exam-name { font-size: 34rpx; font-weight: 700; color: #333; }
.meta-row { display: flex; gap: 24rpx; margin-top: 14rpx; }
.meta { font-size: 24rpx; color: #999; }
.sec-title { display: block; font-size: 26rpx; font-weight: 600; color: #21a675; margin-bottom: 12rpx; }
.sec-body { font-size: 27rpx; color: #333; line-height: 1.7; }
.sec-body.small { color: #999; font-size: 24rpx; }
.img-grid { display: flex; flex-wrap: wrap; gap: 16rpx; }
.scan-img { width: 200rpx; height: 200rpx; border-radius: 12rpx; }
</style>
