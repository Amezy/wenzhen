<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useUserStore } from '@shared/stores/user'
import {
  createMedicalRecord,
  getMedicalRecord,
  updateMedicalRecord,
  type MedicalRecord,
} from '@shared/api/medical-record'
import { aiGenerate } from '@shared/api/ai-assist'

const aiLoading = ref(false)

// AI 生成病历初稿：把已填的主诉/现病史/检查/既往史发给 AI，回填现病史+诊断+治疗计划+医嘱
async function aiFillRecord() {
  const ctx = [
    form.value.patient_gender && form.value.patient_age ? `患者：${form.value.patient_gender} ${form.value.patient_age}` : '',
    form.value.chief_complaint ? `主诉：${form.value.chief_complaint}` : '',
    form.value.present_illness ? `现病史：${form.value.present_illness}` : '',
    form.value.past_history ? `既往史：${form.value.past_history}` : '',
    form.value.examination ? `检查：${form.value.examination}` : '',
  ].filter(Boolean).join('\n')
  if (!ctx.trim()) {
    uni.showToast({ title: '请先填写主诉或检查', icon: 'none' })
    return
  }
  aiLoading.value = true
  uni.showLoading({ title: 'AI 生成中...' })
  try {
    const res = await aiGenerate('medical_record', ctx)
    // 生成的是整段草稿，放到诊断字段供医生拆分编辑（不覆盖已填内容，追加）
    const draft = res.content
    uni.hideLoading()
    uni.showModal({
      title: 'AI 病历草稿',
      content: draft.length > 300 ? draft.slice(0, 300) + '…（完整内容已填入诊断栏）' : draft,
      confirmText: '填入',
      success: (r) => {
        if (r.confirm) {
          form.value.diagnosis = (form.value.diagnosis ? form.value.diagnosis + '\n' : '') + draft
          uni.showToast({ title: '已填入诊断栏，请核对编辑', icon: 'none' })
        }
      },
    })
  } catch (e: any) {
    uni.hideLoading()
    uni.showToast({ title: e?.message || 'AI 生成失败', icon: 'none' })
  } finally {
    aiLoading.value = false
  }
}

const userStore = useUserStore()
const patientId = ref(0)
const patientName = ref('')
const recordId = ref(0)  // 0 = 新建；>0 = 编辑

const form = ref<Partial<MedicalRecord>>({
  patient_name: '',
  patient_gender: '',
  patient_age: '',
  card_no: '',
  department: '',
  visit_date: '',
  chief_complaint: '',
  present_illness: '',
  past_history: '',
  examination: '',
  diagnosis: '',
  treatment_plan: '',
  disposal: '',
  advice: '',
  doctor_signature: '',
})

const submitting = ref(false)
const genderOptions = ['', '男', '女']
const genderIdx = ref(0)

onMounted(async () => {
  const pages = getCurrentPages()
  const opts = (pages[pages.length - 1] as any)?.options || {}
  patientId.value = opts.patientId ? Number(opts.patientId) : 0
  patientName.value = opts.patientName ? decodeURIComponent(opts.patientName) : ''
  recordId.value = opts.recordId ? Number(opts.recordId) : 0

  if (recordId.value) {
    // 编辑：拉取现有病历
    try {
      const r = await getMedicalRecord(recordId.value)
      Object.assign(form.value, r)
      patientId.value = r.patient_id
      patientName.value = r.patient_nickname || r.patient_name || ''
      genderIdx.value = genderOptions.indexOf(r.patient_gender || '')
      if (genderIdx.value < 0) genderIdx.value = 0
      uni.setNavigationBarTitle({ title: '编辑病历' })
    } catch {
      uni.showToast({ title: '加载失败', icon: 'none' })
    }
  } else {
    // 新建：预填患者名 + 医生签名 + 今日日期
    if (patientName.value) form.value.patient_name = patientName.value
    form.value.doctor_signature = userStore.userInfo?.nickname || ''
    const now = new Date()
    form.value.visit_date = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`
    uni.setNavigationBarTitle({ title: patientName.value ? `${patientName.value}的病历` : '新建病历' })
  }
})

function onGenderChange(e: any) {
  genderIdx.value = Number(e.detail.value)
  form.value.patient_gender = genderOptions[genderIdx.value] || ''
}

async function submit() {
  if (!patientId.value && !recordId.value) {
    uni.showToast({ title: '缺少患者信息', icon: 'none' })
    return
  }
  if (!form.value.chief_complaint?.trim() && !form.value.diagnosis?.trim()) {
    uni.showToast({ title: '请至少填写主诉或诊断', icon: 'none' })
    return
  }
  submitting.value = true
  try {
    if (recordId.value) {
      await updateMedicalRecord(recordId.value, form.value)
      uni.showToast({ title: '已保存', icon: 'success' })
    } else {
      await createMedicalRecord({ ...(form.value as any), patient_id: patientId.value })
      uni.showToast({ title: '病历已创建', icon: 'success' })
    }
    setTimeout(() => uni.navigateBack(), 800)
  } catch (e: any) {
    uni.showToast({ title: e?.message || '保存失败', icon: 'none' })
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <view class="page">
    <!-- 基本信息 -->
    <view class="section">
      <text class="section-title">基本信息</text>
      <view class="row-2">
        <view class="field">
          <text class="label">姓名</text>
          <input class="input" v-model="form.patient_name" placeholder="患者姓名" />
        </view>
        <view class="field">
          <text class="label">性别</text>
          <picker :range="['未填', '男', '女']" :value="genderIdx" @change="onGenderChange">
            <view class="picker-val">{{ form.patient_gender || '选择' }}</view>
          </picker>
        </view>
      </view>
      <view class="row-2">
        <view class="field">
          <text class="label">年龄</text>
          <input class="input" v-model="form.patient_age" placeholder="如 32岁" />
        </view>
        <view class="field">
          <text class="label">卡号</text>
          <input class="input" v-model="form.card_no" placeholder="选填" />
        </view>
      </view>
      <view class="row-2">
        <view class="field">
          <text class="label">就诊科室</text>
          <input class="input" v-model="form.department" placeholder="如 牙周黏膜科" />
        </view>
        <view class="field">
          <text class="label">就诊日期</text>
          <picker mode="date" :value="form.visit_date" @change="(e:any) => form.visit_date = e.detail.value">
            <view class="picker-val">{{ form.visit_date || '选择日期' }}</view>
          </picker>
        </view>
      </view>
    </view>

    <!-- 病历正文 -->
    <view class="section">
      <view class="section-title-row">
        <text class="section-title">病历</text>
        <view class="ai-btn" :class="{ disabled: aiLoading }" @tap="aiFillRecord">
          <text class="ai-btn-text">✨ AI 生成草稿</text>
        </view>
      </view>
      <view class="field">
        <text class="label">主诉</text>
        <textarea class="textarea" v-model="form.chief_complaint" placeholder="患者主要主诉症状" />
      </view>
      <view class="field">
        <text class="label">现病史</text>
        <textarea class="textarea" v-model="form.present_illness" placeholder="现病史" />
      </view>
      <view class="field">
        <text class="label">既往史</text>
        <textarea class="textarea" v-model="form.past_history" placeholder="如：无特殊 / 高血压 / 糖尿病..." />
      </view>
      <view class="field">
        <text class="label">检查</text>
        <textarea class="textarea tall" v-model="form.examination" placeholder="口腔检查、影像所见等" />
      </view>
      <view class="field">
        <text class="label">诊断</text>
        <textarea class="textarea" v-model="form.diagnosis" placeholder="如：慢性牙周炎（K05.300）" />
      </view>
      <view class="field">
        <text class="label">治疗计划</text>
        <textarea class="textarea tall" v-model="form.treatment_plan" placeholder="治疗计划" />
      </view>
      <view class="field">
        <text class="label">处置</text>
        <textarea class="textarea" v-model="form.disposal" placeholder="本次处置" />
      </view>
      <view class="field">
        <text class="label">医嘱</text>
        <textarea class="textarea" v-model="form.advice" placeholder="如：不适随诊" />
      </view>
      <view class="field">
        <text class="label">医师签名</text>
        <input class="input" v-model="form.doctor_signature" placeholder="医师姓名" />
      </view>
    </view>

    <view class="submit" :class="{ disabled: submitting }" @tap="submit">
      <text class="submit-text">{{ submitting ? '保存中...' : (recordId ? '保存修改' : '创建病历') }}</text>
    </view>
  </view>
</template>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  background: #f5f6fa;
  padding: 24rpx 24rpx 120rpx;
}

.section {
  background: #fff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 2rpx 8rpx rgba(0,0,0,0.04);
}
.section-title-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-bottom: 12rpx;
}
.ai-btn {
  background: linear-gradient(135deg, #21a675, #5fd0a0);
  padding: 10rpx 22rpx;
  border-radius: 28rpx;
}
.ai-btn.disabled { opacity: 0.6; }
.ai-btn-text { color: #fff; font-size: 24rpx; }
.section-title {
  display: block;
  font-size: 30rpx;
  font-weight: 600;
  color: #333;
  padding-bottom: 12rpx;
  border-bottom: 2rpx solid #f0f0f0;
  margin-bottom: 20rpx;
}

.row-2 {
  display: flex;
  gap: 20rpx;
  margin-bottom: 16rpx;
}
.row-2 .field { flex: 1; }
.field { margin-bottom: 16rpx; }
.label {
  display: block;
  font-size: 24rpx;
  color: #666;
  margin-bottom: 8rpx;
}
.input {
  background: #f5f6fa;
  border-radius: 10rpx;
  padding: 16rpx 20rpx;
  font-size: 28rpx;
}
.picker-val {
  background: #f5f6fa;
  border-radius: 10rpx;
  padding: 16rpx 20rpx;
  font-size: 28rpx;
  color: #333;
}
.textarea {
  background: #f5f6fa;
  border-radius: 10rpx;
  padding: 16rpx 20rpx;
  font-size: 28rpx;
  width: 100%;
  height: 120rpx;
  box-sizing: border-box;
}
.textarea.tall { height: 180rpx; }

.submit {
  height: 88rpx;
  border-radius: 44rpx;
  background: #21a675;
  display: flex; align-items: center; justify-content: center;
  margin-top: 8rpx;
}
.submit.disabled { opacity: 0.6; }
.submit-text { color: #fff; font-size: 30rpx; }
</style>
