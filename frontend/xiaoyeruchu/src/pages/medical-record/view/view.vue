<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getMedicalRecord, type MedicalRecord } from '@shared/api/medical-record'

const record = ref<MedicalRecord | null>(null)
const loading = ref(true)

onMounted(async () => {
  const pages = getCurrentPages()
  const opts = (pages[pages.length - 1] as any)?.options || {}
  const id = opts.recordId ? Number(opts.recordId) : 0
  if (!id) {
    uni.showToast({ title: '缺少病历ID', icon: 'none' })
    return
  }
  try {
    record.value = await getMedicalRecord(id)
  } catch (e: any) {
    uni.showToast({ title: e?.message || '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <view class="page" v-if="record">
    <!-- 病历纸 —— 参考正规门诊病历样式，去掉医院抬头 -->
    <view class="paper">
      <view class="paper-title">门诊病历</view>

      <!-- 顶部基本信息，一行分格 -->
      <view class="info-row">
        <view class="info-cell"><text class="k">姓名：</text><text class="v">{{ record.patient_name || record.patient_nickname || '—' }}</text></view>
        <view class="info-cell"><text class="k">性别：</text><text class="v">{{ record.patient_gender || '—' }}</text></view>
        <view class="info-cell"><text class="k">年龄：</text><text class="v">{{ record.patient_age || '—' }}</text></view>
      </view>
      <view class="info-row">
        <view class="info-cell wide"><text class="k">卡号：</text><text class="v">{{ record.card_no || '—' }}</text></view>
      </view>
      <view class="info-row">
        <view class="info-cell"><text class="k">就诊科室：</text><text class="v">{{ record.department || '—' }}</text></view>
        <view class="info-cell"><text class="k">挂号日期：</text><text class="v">{{ record.visit_date || '—' }}</text></view>
      </view>

      <view class="divider"></view>

      <!-- 病历正文，字段名+内容，规整分段 -->
      <view v-if="record.chief_complaint" class="row">
        <text class="row-label">主诉：</text>
        <text class="row-content">{{ record.chief_complaint }}</text>
      </view>
      <view v-if="record.present_illness" class="row">
        <text class="row-label">现病史：</text>
        <text class="row-content">{{ record.present_illness }}</text>
      </view>
      <view v-if="record.past_history" class="row">
        <text class="row-label">既往史：</text>
        <text class="row-content">{{ record.past_history }}</text>
      </view>
      <view v-if="record.examination" class="row block">
        <text class="row-label">检查：</text>
        <text class="row-content">{{ record.examination }}</text>
      </view>
      <view v-if="record.diagnosis" class="row">
        <text class="row-label">诊断：</text>
        <text class="row-content">{{ record.diagnosis }}</text>
      </view>
      <view v-if="record.treatment_plan" class="row block">
        <text class="row-label">治疗计划：</text>
        <text class="row-content">{{ record.treatment_plan }}</text>
      </view>
      <view v-if="record.disposal" class="row block">
        <text class="row-label">处置：</text>
        <text class="row-content">{{ record.disposal }}</text>
      </view>
      <view v-if="record.advice" class="row">
        <text class="row-label">医嘱：</text>
        <text class="row-content">{{ record.advice }}</text>
      </view>

      <!-- 医师签名 -->
      <view class="signature">
        <text class="sig-label">医师签名：</text>
        <text class="sig-name">{{ record.doctor_signature || record.doctor_nickname || '' }}</text>
      </view>

      <!-- 页脚 -->
      <view class="paper-footer">
        <text class="footer-text">第 1 页</text>
      </view>
    </view>

    <view class="meta">
      <text class="meta-text">生成时间：{{ record.created_at.replace('T', ' ').slice(0, 16) }}</text>
      <text v-if="record.updated_at !== record.created_at" class="meta-text">最近修改：{{ record.updated_at.replace('T', ' ').slice(0, 16) }}</text>
    </view>
  </view>
</template>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  background: #eef4ef;
  padding: 24rpx;
}

/* 「病历纸」样式：接近打印表单的观感 */
.paper {
  background: #fff;
  border-radius: 12rpx;
  padding: 40rpx 32rpx 60rpx;
  box-shadow: 0 4rpx 16rpx rgba(0,0,0,0.06);
  border-top: 8rpx solid #21a675;
}
.paper-title {
  text-align: center;
  font-size: 36rpx;
  font-weight: 700;
  letter-spacing: 8rpx;
  color: #333;
  padding-bottom: 24rpx;
  border-bottom: 2rpx solid #333;
  margin-bottom: 24rpx;
}

.info-row {
  display: flex;
  padding: 12rpx 0;
  border-bottom: 1rpx dashed #ddd;
}
.info-cell {
  flex: 1;
  display: flex;
  align-items: baseline;
  padding-right: 12rpx;
}
.info-cell.wide { flex: 3; }
.k { font-size: 26rpx; color: #666; white-space: nowrap; }
.v { font-size: 26rpx; color: #333; font-weight: 500; }

.divider {
  height: 2rpx;
  background: #333;
  margin: 24rpx 0;
}

.row {
  display: flex;
  align-items: baseline;
  padding: 14rpx 0;
  border-bottom: 1rpx dashed #eee;
}
.row.block {
  flex-direction: column;
  align-items: flex-start;
  gap: 8rpx;
}
.row-label {
  font-size: 26rpx;
  color: #21a675;
  font-weight: 600;
  white-space: nowrap;
  margin-right: 8rpx;
}
.row-content {
  font-size: 26rpx;
  color: #333;
  line-height: 1.7;
  flex: 1;
  word-break: break-all;
}
.row.block .row-content {
  padding-left: 32rpx;
}

.signature {
  display: flex;
  justify-content: flex-end;
  align-items: baseline;
  margin-top: 40rpx;
  padding-right: 40rpx;
}
.sig-label { font-size: 26rpx; color: #666; }
.sig-name {
  font-size: 32rpx;
  color: #333;
  font-family: "STXingkai", "楷体", cursive;
  margin-left: 12rpx;
  padding-bottom: 4rpx;
  border-bottom: 2rpx solid #333;
  min-width: 120rpx;
  text-align: center;
}

.paper-footer {
  text-align: center;
  margin-top: 40rpx;
  padding-top: 20rpx;
}
.footer-text { font-size: 22rpx; color: #999; }

.meta {
  padding: 24rpx 12rpx 0;
  display: flex;
  flex-direction: column;
  gap: 6rpx;
}
.meta-text { font-size: 22rpx; color: #999; }
</style>
