<script setup lang="ts">
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import SvgIcon from '@shared/components/SvgIcon.vue'
import { useUserStore } from '@shared/stores/user'
import { API_BASE_URL } from '@shared/utils/constants'
import { getConsultations } from '@shared/api/doctor-portal'
import PerioChart from '@shared/components/PerioChart.vue'
import {
  createExamReminder,
  getDoctorExamReminders,
  deleteExamReminder,
  getFormTemplates,
  getFormTemplate,
  uploadExamScan,
  type ExamReminder,
  type FormTemplateSummary,
  type FormTemplateDetail,
} from '@shared/api/exam-reminder'

const userStore = useUserStore()
const reminders = ref<ExamReminder[]>([])
const patients = ref<{ id: number; nickname: string }[]>([])
const loading = ref(false)

// 表单
const showForm = ref(false)
const patientIndex = ref(-1)
const examName = ref('')
const examInfo = ref('')
const remindDate = ref('')
const remindTime = ref('09:00')
const submitting = ref(false)

// 检查表模板 / 填写数据 / 拍照存档
const templates = ref<FormTemplateSummary[]>([])
const templateIndex = ref(-1)
const activeTemplate = ref<FormTemplateDetail | null>(null)
const formData = ref<Record<string, any>>({})
const attachments = ref<string[]>([])

const patientLabels = computed(() => patients.value.map((p) => p.nickname || `患者#${p.id}`))
const templateLabels = computed(() => ['不使用检查表', ...templates.value.map((t) => t.name)])

let entered = false
onShow(async () => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  await Promise.all([loadReminders(), loadPatients(), loadTemplates()])

  // 从问诊详情带患者进来：自动打开表单并预选该患者
  if (entered) return
  entered = true
  const pages = getCurrentPages()
  const opts = (pages[pages.length - 1] as any)?.options || {}
  if (opts.patientId) {
    const pid = Number(opts.patientId)
    const idx = patients.value.findIndex((p) => p.id === pid)
    if (idx >= 0) {
      patientIndex.value = idx
    } else {
      // 该患者不在问诊列表（如仅有 AI 会话），临时补入下拉
      const name = opts.patientName ? decodeURIComponent(opts.patientName) : `患者#${pid}`
      patients.value.unshift({ id: pid, nickname: name })
      patientIndex.value = 0
    }
    showForm.value = true
  }
})

async function loadTemplates() {
  try {
    const res = await getFormTemplates()
    templates.value = res.items
  } catch {
    // 无模板不阻塞
  }
}

async function onTemplateChange(e: any) {
  const idx = Number(e.detail.value)
  templateIndex.value = idx
  formData.value = {}
  activeTemplate.value = null
  if (idx <= 0) return
  const tpl = templates.value[idx - 1]
  try {
    activeTemplate.value = await getFormTemplate(tpl.id)
    if (!examName.value.trim()) examName.value = tpl.name
  } catch {
    uni.showToast({ title: '加载模板失败', icon: 'none' })
  }
}

async function chooseScan() {
  uni.chooseImage({
    count: 9 - attachments.value.length,
    success: async (res) => {
      for (const p of res.tempFilePaths) {
        try {
          const r = await uploadExamScan(p)
          attachments.value.push(r.url)
        } catch (e: any) {
          uni.showToast({ title: e?.message || '上传失败', icon: 'none' })
        }
      }
    },
  })
}

function removeScan(i: number) {
  attachments.value.splice(i, 1)
}

function fullUrl(u: string): string {
  return u.startsWith('http') ? u : `${API_BASE_URL}${u}`
}

async function loadReminders() {
  loading.value = true
  try {
    const res = await getDoctorExamReminders()
    reminders.value = res.items
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

async function loadPatients() {
  try {
    const res = await getConsultations(1, 100)
    const map = new Map<number, string>()
    for (const c of res.items as any[]) {
      if (c.patient_id && !map.has(c.patient_id)) map.set(c.patient_id, c.patient_nickname)
    }
    patients.value = Array.from(map.entries()).map(([id, nickname]) => ({ id, nickname }))
  } catch {
    // 无问诊患者时列表为空
  }
}

function fmt(s: string): string {
  return s ? s.replace('T', ' ').slice(0, 16) : ''
}

function openForm() {
  if (!patients.value.length) {
    uni.showToast({ title: '暂无问诊患者，无法创建', icon: 'none' })
    return
  }
  showForm.value = true
}

async function submit() {
  if (patientIndex.value < 0) return uni.showToast({ title: '请选择患者', icon: 'none' })
  if (!examName.value.trim()) return uni.showToast({ title: '请填写检查项目', icon: 'none' })
  if (!remindDate.value) return uni.showToast({ title: '请选择提醒日期', icon: 'none' })

  submitting.value = true
  try {
    const tplId = templateIndex.value > 0 ? templates.value[templateIndex.value - 1].id : undefined
    await createExamReminder({
      patient_id: patients.value[patientIndex.value].id,
      exam_name: examName.value.trim(),
      exam_info: examInfo.value.trim() || undefined,
      remind_at: `${remindDate.value}T${remindTime.value}:00`,
      template_id: tplId,
      form_data: Object.keys(formData.value).length ? formData.value : undefined,
      attachments: attachments.value.length ? attachments.value : undefined,
    })
    uni.showToast({ title: '已创建提醒', icon: 'success' })
    showForm.value = false
    patientIndex.value = -1
    examName.value = ''
    examInfo.value = ''
    remindDate.value = ''
    remindTime.value = '09:00'
    templateIndex.value = -1
    activeTemplate.value = null
    formData.value = {}
    attachments.value = []
    await loadReminders()
  } catch (e: any) {
    uni.showToast({ title: e?.message || '创建失败', icon: 'none' })
  } finally {
    submitting.value = false
  }
}

function onDelete(r: ExamReminder) {
  uni.showModal({
    title: '删除',
    content: `删除「${r.exam_name}」的提醒？`,
    success: async (res) => {
      if (!res.confirm) return
      try {
        await deleteExamReminder(r.id)
        await loadReminders()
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
      <text class="title">检查提醒</text>
      <view class="add-btn" @click="openForm">
        <SvgIcon name="pen-line" :size="16" color="#fff" />
        <text class="add-btn-text">新建</text>
      </view>
    </view>

    <view v-for="r in reminders" :key="r.id" class="card">
      <view class="card-head">
        <text class="exam-name">{{ r.exam_name }}</text>
        <text class="badge" :class="'s-' + r.status">
          {{ r.status === 'done' ? '已完成' : (r.is_due ? '已到期' : '待检查') }}
        </text>
      </view>
      <text class="patient">患者：{{ r.patient_nickname || ('#' + r.patient_id) }}</text>
      <text v-if="r.exam_info" class="exam-info">{{ r.exam_info }}</text>
      <view class="card-foot">
        <text class="time">提醒时间：{{ fmt(r.remind_at) }}</text>
        <text class="del" @click="onDelete(r)">删除</text>
      </view>
    </view>

    <view v-if="!loading && !reminders.length" class="empty">
      <SvgIcon name="clipboard-list" :size="48" color="#cccccc" />
      <text class="empty-text">还没有检查提醒，点右上角新建</text>
    </view>

    <!-- 新建表单 -->
    <view v-if="showForm" class="mask" @click="showForm = false">
      <view class="sheet" @click.stop>
        <text class="sheet-title">新建检查提醒</text>

        <text class="label">患者</text>
        <picker :range="patientLabels" @change="(e:any) => patientIndex = Number(e.detail.value)">
          <view class="picker-val">{{ patientIndex >= 0 ? patientLabels[patientIndex] : '请选择患者' }}</view>
        </picker>

        <text class="label">检查项目</text>
        <input class="input" v-model="examName" placeholder="如：血常规复查" />

        <text class="label">检查信息 / 医嘱（选填）</text>
        <textarea class="textarea" v-model="examInfo" placeholder="上次结果、注意事项等" />

        <text class="label">检查表（选填）</text>
        <picker :range="templateLabels" @change="onTemplateChange">
          <view class="picker-val">{{ templateIndex >= 0 ? templateLabels[templateIndex] : '选择检查表' }}</view>
        </picker>

        <!-- 通用字段表单 -->
        <block v-if="activeTemplate && activeTemplate.render_type === 'fields'">
          <view v-for="f in (activeTemplate.schema.fields || [])" :key="f.key" class="tpl-field">
            <text class="label">{{ f.label }}{{ f.required ? ' *' : '' }}</text>
            <textarea v-if="f.type === 'textarea'" class="textarea" v-model="formData[f.key]" :placeholder="f.label" />
            <input v-else class="input" :type="f.type === 'number' ? 'number' : 'text'" v-model="formData[f.key]" :placeholder="f.label" />
          </view>
        </block>

        <!-- 牙周组织网格 -->
        <view v-if="activeTemplate && activeTemplate.render_type === 'perio'" class="perio-wrap">
          <PerioChart :schema="activeTemplate.schema" v-model="formData" />
        </view>

        <text class="label">拍照存档（选填）</text>
        <view class="scan-list">
          <view v-for="(u, i) in attachments" :key="i" class="scan-item">
            <image class="scan-img" :src="fullUrl(u)" mode="aspectFill" />
            <text class="scan-del" @click="removeScan(i)">×</text>
          </view>
          <view v-if="attachments.length < 9" class="scan-add" @click="chooseScan">
            <SvgIcon name="camera" :size="28" color="#21a675" />
            <text class="scan-add-text">拍照/相册</text>
          </view>
        </view>

        <text class="label">提醒时间</text>
        <view class="row">
          <picker mode="date" :value="remindDate" @change="(e:any) => remindDate = e.detail.value">
            <view class="picker-val small">{{ remindDate || '选择日期' }}</view>
          </picker>
          <picker mode="time" :value="remindTime" @change="(e:any) => remindTime = e.detail.value">
            <view class="picker-val small">{{ remindTime }}</view>
          </picker>
        </view>

        <view class="submit" :class="{ disabled: submitting }" @click="submit">
          <text class="submit-text">{{ submitting ? '提交中...' : '创建提醒' }}</text>
        </view>
      </view>
    </view>
  </view>
</template>

<style lang="scss" scoped>
@use '../../../styles/care-mode' as care;

.page { min-height: 100vh; background: #f5f6fa; padding: 24rpx; }
.header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20rpx; }
.title { font-size: 34rpx; font-weight: 600; color: #333; }
.add-btn { display: flex; align-items: center; gap: 6rpx; background: #21a675; padding: 12rpx 24rpx; border-radius: 32rpx; }
.add-btn-text { color: #fff; font-size: 26rpx; }

.card { background: #fff; border-radius: 16rpx; padding: 24rpx; margin-bottom: 16rpx; box-shadow: 0 2rpx 8rpx rgba(0,0,0,0.05); }
.card-head { display: flex; align-items: center; justify-content: space-between; }
.exam-name { font-size: 30rpx; font-weight: 600; color: #333; }
.patient { display: block; font-size: 26rpx; color: #21a675; margin-top: 10rpx; }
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
.sheet { width: 100%; background: #fff; border-radius: 24rpx 24rpx 0 0; padding: 32rpx; }
.sheet-title { font-size: 32rpx; font-weight: 600; color: #333; }
.label { display: block; font-size: 26rpx; color: #666; margin: 24rpx 0 12rpx; }
.picker-val { background: #f5f6fa; border-radius: 12rpx; padding: 20rpx; font-size: 28rpx; color: #333; }
.picker-val.small { min-width: 200rpx; text-align: center; }
.row { display: flex; gap: 20rpx; }
.input { background: #f5f6fa; border-radius: 12rpx; padding: 20rpx; font-size: 28rpx; }
.textarea { background: #f5f6fa; border-radius: 12rpx; padding: 20rpx; font-size: 28rpx; width: 100%; height: 140rpx; box-sizing: border-box; }
.tpl-field { }
.perio-wrap { margin-top: 16rpx; padding: 20rpx; background: #fafbfc; border-radius: 12rpx; }
.scan-list { display: flex; flex-wrap: wrap; gap: 16rpx; margin-top: 8rpx; }
.scan-item { position: relative; width: 140rpx; height: 140rpx; }
.scan-img { width: 140rpx; height: 140rpx; border-radius: 12rpx; }
.scan-del { position: absolute; top: -10rpx; right: -10rpx; width: 36rpx; height: 36rpx; line-height: 32rpx; text-align: center; background: #ee0a24; color: #fff; border-radius: 50%; font-size: 28rpx; }
.scan-add { width: 140rpx; height: 140rpx; border: 2rpx dashed #21a675; border-radius: 12rpx; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.scan-add-text { font-size: 22rpx; color: #21a675; margin-top: 6rpx; }
.sheet { max-height: 85vh; overflow-y: auto; }
.submit { margin-top: 32rpx; height: 88rpx; border-radius: 44rpx; background: #21a675; display: flex; align-items: center; justify-content: center; }
.submit.disabled { opacity: 0.6; }
.submit-text { color: #fff; font-size: 30rpx; }
</style>
