<script setup lang="ts">
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import SvgIcon from '@shared/components/SvgIcon.vue'
import { useUserStore } from '@shared/stores/user'
import { API_BASE_URL } from '@shared/utils/constants'
import PerioChart from '@shared/components/PerioChart.vue'
import {
  createExamRecord,
  getDoctorExamRecords,
  deleteExamRecord,
  getFormTemplates,
  getFormTemplate,
  uploadExamScan,
  recognizeExamScan,
  type ExamRecord,
  type FormTemplateSummary,
  type FormTemplateDetail,
} from '@shared/api/exam-record'
import { aiGenerate } from '@shared/api/ai-assist'

const aiLoading = ref(false)

const userStore = useUserStore()
const records = ref<ExamRecord[]>([])
const patientId = ref(0)
const patientName = ref('')
const loading = ref(false)

// 表单
const showForm = ref(false)
const examName = ref('')
const examDate = ref('')
const resultSummary = ref('')
const submitting = ref(false)

// 检查表模板 / 填写数据 / 拍照
const templates = ref<FormTemplateSummary[]>([])
const templateIndex = ref(-1)
const activeTemplate = ref<FormTemplateDetail | null>(null)
const formData = ref<Record<string, any>>({})
const attachments = ref<string[]>([])

const templateLabels = computed(() => ['不使用检查表', ...templates.value.map((t) => t.name)])

onShow(async () => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  const pages = getCurrentPages()
  const opts = (pages[pages.length - 1] as any)?.options || {}
  patientId.value = opts.patientId ? Number(opts.patientId) : 0
  patientName.value = opts.patientName ? decodeURIComponent(opts.patientName) : ''
  if (patientName.value) uni.setNavigationBarTitle({ title: `${patientName.value}的检查` })
  await Promise.all([loadRecords(), loadTemplates()])
})

async function loadRecords() {
  loading.value = true
  try {
    const res = await getDoctorExamRecords(patientId.value || undefined)
    records.value = res.items
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

async function loadTemplates() {
  try {
    const res = await getFormTemplates()
    templates.value = res.items
  } catch { /* 无模板不阻塞 */ }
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

function chooseScan() {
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
function removeScan(i: number) { attachments.value.splice(i, 1) }
function fullUrl(u: string): string { return u.startsWith('http') ? u : `${API_BASE_URL}${u}` }

// L2 拍照识别：拍检查单 → 视觉模型提取 → 回填检查项目/结果（医生核对）
function scanRecognize() {
  uni.chooseImage({
    count: 1,
    success: async (res) => {
      const fp = res.tempFilePaths[0]
      if (!fp) return
      aiLoading.value = true
      uni.showLoading({ title: '识别中...' })
      try {
        const r = await recognizeExamScan(fp)
        uni.hideLoading()
        const preview = [
          r.exam_name ? `项目：${r.exam_name}` : '',
          r.result_summary ? `结果：${r.result_summary}` : '',
          r.items && r.items.length ? `指标：${r.items.length} 项` : '',
        ].filter(Boolean).join('\n') || (r.raw || '未识别到内容')
        uni.showModal({
          title: '识别结果（请核对）',
          content: preview.length > 300 ? preview.slice(0, 300) + '…' : preview,
          confirmText: '填入',
          success: (m) => {
            if (!m.confirm) return
            if (r.exam_name && !examName.value.trim()) examName.value = r.exam_name
            let summary = r.result_summary || ''
            if (r.items && r.items.length) {
              summary += (summary ? '\n' : '') + r.items.map(
                (it) => `${it.name || ''} ${it.value || ''}${it.unit || ''}${it.ref ? '（参考 ' + it.ref + '）' : ''}`.trim()
              ).join('\n')
            }
            if (summary) resultSummary.value = (resultSummary.value ? resultSummary.value + '\n' : '') + summary
            uni.showToast({ title: '已填入，请核对修正', icon: 'none' })
          },
        })
      } catch (e: any) {
        uni.hideLoading()
        uni.showToast({ title: e?.message || '识别失败', icon: 'none' })
      } finally {
        aiLoading.value = false
      }
    },
  })
}

// AI 解读检查：把检查项目+结果发给 AI，回填/追加到结果栏
async function aiInterpret() {
  const ctx = [
    examName.value ? `检查项目：${examName.value}` : '',
    resultSummary.value ? `检查所见：${resultSummary.value}` : '',
  ].filter(Boolean).join('\n')
  if (!ctx.trim()) {
    uni.showToast({ title: '请先填写检查项目或所见', icon: 'none' })
    return
  }
  aiLoading.value = true
  uni.showLoading({ title: 'AI 解读中...' })
  try {
    const res = await aiGenerate('exam_interpret', ctx)
    uni.hideLoading()
    uni.showModal({
      title: 'AI 检查解读',
      content: res.content.length > 300 ? res.content.slice(0, 300) + '…' : res.content,
      confirmText: '填入',
      success: (r) => {
        if (r.confirm) {
          resultSummary.value = (resultSummary.value ? resultSummary.value + '\n\n【AI解读】\n' : '') + res.content
          uni.showToast({ title: '已填入，请核对', icon: 'none' })
        }
      },
    })
  } catch (e: any) {
    uni.hideLoading()
    uni.showToast({ title: e?.message || 'AI 解读失败', icon: 'none' })
  } finally {
    aiLoading.value = false
  }
}

function openForm() {
  if (!patientId.value) {
    uni.showToast({ title: '请从患者工作台进入', icon: 'none' })
    return
  }
  showForm.value = true
  const now = new Date()
  if (!examDate.value) examDate.value = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`
}

async function submit() {
  if (!examName.value.trim()) return uni.showToast({ title: '请填写检查项目', icon: 'none' })
  submitting.value = true
  try {
    const tplId = templateIndex.value > 0 ? templates.value[templateIndex.value - 1].id : undefined
    await createExamRecord({
      patient_id: patientId.value,
      exam_name: examName.value.trim(),
      exam_date: examDate.value || undefined,
      result_summary: resultSummary.value.trim() || undefined,
      template_id: tplId,
      form_data: Object.keys(formData.value).length ? formData.value : undefined,
      attachments: attachments.value.length ? attachments.value : undefined,
    })
    uni.showToast({ title: '检查已记录', icon: 'success' })
    showForm.value = false
    examName.value = ''; examDate.value = ''; resultSummary.value = ''
    templateIndex.value = -1; activeTemplate.value = null; formData.value = {}; attachments.value = []
    await loadRecords()
  } catch (e: any) {
    uni.showToast({ title: e?.message || '保存失败', icon: 'none' })
  } finally {
    submitting.value = false
  }
}

function onView(r: ExamRecord) {
  uni.navigateTo({ url: `/pages/exam-record/view/view?recordId=${r.id}` })
}

function onDelete(r: ExamRecord) {
  uni.showModal({
    title: '删除', content: `删除「${r.exam_name}」检查记录？`,
    success: async (res) => {
      if (!res.confirm) return
      try { await deleteExamRecord(r.id); await loadRecords() }
      catch { uni.showToast({ title: '删除失败', icon: 'none' }) }
    },
  })
}
</script>

<template>
  <view class="page">
    <view class="header">
      <text class="title">检查记录</text>
      <view class="add-btn" @tap="openForm">
        <SvgIcon name="clipboard-list" :size="16" color="#fff" />
        <text class="add-btn-text">录入检查</text>
      </view>
    </view>

    <view v-for="r in records" :key="r.id" class="card" @tap="onView(r)">
      <view class="card-head">
        <text class="exam-name">{{ r.exam_name }}</text>
        <text class="date">{{ r.exam_date || r.created_at.slice(0, 10) }}</text>
      </view>
      <text v-if="r.result_summary" class="summary">{{ r.result_summary }}</text>
      <view class="card-foot">
        <text v-if="r.attachments && r.attachments.length" class="tag">📎 {{ r.attachments.length }} 张照片</text>
        <text v-if="r.template_id" class="tag">含检查表</text>
        <text class="del" @tap.stop="onDelete(r)">删除</text>
      </view>
    </view>

    <view v-if="!loading && !records.length" class="empty">
      <SvgIcon name="clipboard-list" :size="48" color="#cccccc" />
      <text class="empty-text">还没有检查记录，点右上角录入</text>
    </view>

    <!-- 录入表单 -->
    <view v-if="showForm" class="mask" @click="showForm = false">
      <view class="sheet" @click.stop>
        <view class="sheet-head">
          <text class="sheet-title">录入检查</text>
          <view class="scan-btn" :class="{ disabled: aiLoading }" @tap="scanRecognize">
            <SvgIcon name="camera" :size="16" color="#fff" />
            <text class="scan-btn-text">拍照识别</text>
          </view>
        </view>

        <text class="label">检查项目</text>
        <input class="input" v-model="examName" placeholder="如：牙周检查 / 血常规" />

        <text class="label">检查日期</text>
        <picker mode="date" :value="examDate" @change="(e:any) => examDate = e.detail.value">
          <view class="picker-val">{{ examDate || '选择日期' }}</view>
        </picker>

        <view class="label-row">
          <text class="label">检查结果 / 结论（选填）</text>
          <view class="ai-btn" :class="{ disabled: aiLoading }" @tap="aiInterpret">
            <text class="ai-btn-text">✨ AI 解读</text>
          </view>
        </view>
        <textarea class="textarea" v-model="resultSummary" placeholder="检查结果摘要、结论" />

        <text class="label">检查表（选填）</text>
        <picker :range="templateLabels" @change="onTemplateChange">
          <view class="picker-val">{{ templateIndex >= 0 ? templateLabels[templateIndex] : '选择检查表' }}</view>
        </picker>

        <block v-if="activeTemplate && activeTemplate.render_type === 'fields'">
          <view v-for="f in (activeTemplate.schema.fields || [])" :key="f.key" class="tpl-field">
            <text class="label">{{ f.label }}{{ f.required ? ' *' : '' }}</text>
            <textarea v-if="f.type === 'textarea'" class="textarea" v-model="formData[f.key]" :placeholder="f.label" />
            <input v-else class="input" :type="f.type === 'number' ? 'number' : 'text'" v-model="formData[f.key]" :placeholder="f.label" />
          </view>
        </block>
        <view v-if="activeTemplate && activeTemplate.render_type === 'perio'" class="perio-wrap">
          <PerioChart :schema="activeTemplate.schema" v-model="formData" />
        </view>

        <text class="label">拍照存档（选填）</text>
        <view class="scan-list">
          <view v-for="(u, i) in attachments" :key="i" class="scan-item">
            <image class="scan-img" :src="fullUrl(u)" mode="aspectFill" />
            <text class="scan-del" @tap="removeScan(i)">×</text>
          </view>
          <view v-if="attachments.length < 9" class="scan-add" @tap="chooseScan">
            <SvgIcon name="camera" :size="28" color="#21a675" />
            <text class="scan-add-text">拍照/相册</text>
          </view>
        </view>

        <view class="submit" :class="{ disabled: submitting }" @tap="submit">
          <text class="submit-text">{{ submitting ? '保存中...' : '保存检查' }}</text>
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
.date { font-size: 24rpx; color: #21a675; }
.summary { display: block; font-size: 26rpx; color: #666; margin-top: 10rpx; line-height: 1.5; }
.card-foot { display: flex; align-items: center; gap: 16rpx; margin-top: 16rpx; }
.tag { font-size: 22rpx; color: #21a675; background: #e7f6ef; padding: 2rpx 12rpx; border-radius: 12rpx; }
.del { font-size: 24rpx; color: #ee0a24; margin-left: auto; }
.empty { display: flex; flex-direction: column; align-items: center; padding: 120rpx 0; }
.empty-text { margin-top: 24rpx; font-size: 26rpx; color: #999; }
.mask { position: fixed; inset: 0; background: rgba(0,0,0,0.4); display: flex; align-items: flex-end; z-index: 100; }
.sheet { width: 100%; background: #fff; border-radius: 24rpx 24rpx 0 0; padding: 32rpx; max-height: 85vh; overflow-y: auto; }
.sheet-title { font-size: 32rpx; font-weight: 600; color: #333; }
.sheet-head { display: flex; align-items: center; justify-content: space-between; }
.scan-btn { display: flex; align-items: center; gap: 6rpx; background: linear-gradient(135deg, #3b82f6, #60a5fa); padding: 10rpx 22rpx; border-radius: 28rpx; }
.scan-btn.disabled { opacity: 0.6; }
.scan-btn-text { color: #fff; font-size: 24rpx; }
.label { display: block; font-size: 26rpx; color: #666; margin: 24rpx 0 12rpx; }
.label-row { display: flex; align-items: center; justify-content: space-between; }
.ai-btn { background: linear-gradient(135deg, #21a675, #5fd0a0); padding: 8rpx 20rpx; border-radius: 24rpx; }
.ai-btn.disabled { opacity: 0.6; }
.ai-btn-text { color: #fff; font-size: 22rpx; }
.picker-val { background: #f5f6fa; border-radius: 12rpx; padding: 20rpx; font-size: 28rpx; color: #333; }
.input { background: #f5f6fa; border-radius: 12rpx; padding: 20rpx; font-size: 28rpx; width: 100%; box-sizing: border-box; }
.textarea { background: #f5f6fa; border-radius: 12rpx; padding: 20rpx; font-size: 28rpx; width: 100%; height: 140rpx; box-sizing: border-box; }
.perio-wrap { margin-top: 16rpx; padding: 20rpx; background: #fafbfc; border-radius: 12rpx; }
.scan-list { display: flex; flex-wrap: wrap; gap: 16rpx; margin-top: 8rpx; }
.scan-item { position: relative; width: 140rpx; height: 140rpx; }
.scan-img { width: 140rpx; height: 140rpx; border-radius: 12rpx; }
.scan-del { position: absolute; top: -10rpx; right: -10rpx; width: 36rpx; height: 36rpx; line-height: 32rpx; text-align: center; background: #ee0a24; color: #fff; border-radius: 50%; font-size: 28rpx; }
.scan-add { width: 140rpx; height: 140rpx; border: 2rpx dashed #21a675; border-radius: 12rpx; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.scan-add-text { font-size: 22rpx; color: #21a675; margin-top: 6rpx; }
.submit { margin-top: 32rpx; height: 88rpx; border-radius: 44rpx; background: #21a675; display: flex; align-items: center; justify-content: center; }
.submit.disabled { opacity: 0.6; }
.submit-text { color: #fff; font-size: 30rpx; }
</style>
