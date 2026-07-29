<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '../../../stores/user'
import AdminLayout from '../../../components/AdminLayout.vue'
import {
  getLLMConfigs,
  createLLMConfig,
  updateLLMConfig,
  deleteLLMConfig,
  activateLLMConfig,
  testLLMConfig,
  getLLMUsageStats,
  getLLMUsageLogs,
  type LLMConfig,
  type LLMUsageLog,
  type UsageStats,
} from '../../../api/llm-config'

const userStore = useUserStore()

// Tab state
const activeTab = ref<'config' | 'usage'>('config')

// ── Config tab state ──
const configs = ref<LLMConfig[]>([])
const configTotal = ref(0)
const configLoading = ref(false)
const configPage = ref(1)

// Form modal
const showFormModal = ref(false)
const editingId = ref<number | null>(null)
const formData = ref({
  name: '',
  provider: 'qwen',
  api_base: 'https://dashscope.aliyuncs.com/compatible-mode/v1',
  api_key: '',
  model: '',
  vision_model: '',
})
const formSubmitting = ref(false)
const testing = ref(false)

// ── Usage tab state ──
const usageStats = ref<UsageStats | null>(null)
const usageLogs = ref<LLMUsageLog[]>([])
const usageLogTotal = ref(0)
const usageLoading = ref(false)
const usageLogPage = ref(1)

// Computed
const activeConfig = computed(() => configs.value.find((c) => c.is_active))

const chartMax = computed(() => {
  if (!usageStats.value?.daily_usage.length) return 1
  return Math.max(...usageStats.value.daily_usage.map((d) => d.total_tokens), 1)
})

onMounted(() => {
  if (!userStore.isSuperAdmin) {
    uni.reLaunch({ url: '/pages/admin/patients/patients' })
    return
  }
  fetchConfigs()
})

// ── Config methods ──
async function fetchConfigs() {
  configLoading.value = true
  try {
    const res = await getLLMConfigs(configPage.value)
    configs.value = res.items
    configTotal.value = res.total
  } catch (err: any) {
    uni.showToast({ title: err.message || '加载失败', icon: 'none' })
  } finally {
    configLoading.value = false
  }
}

function openAddModal() {
  editingId.value = null
  formData.value = {
    name: '',
    provider: 'qwen',
    api_base: 'https://dashscope.aliyuncs.com/compatible-mode/v1',
    api_key: '',
    model: '',
    vision_model: '',
  }
  showFormModal.value = true
}

function openEditModal(config: LLMConfig) {
  editingId.value = config.id
  formData.value = {
    name: config.name,
    provider: config.provider,
    api_base: config.api_base,
    api_key: '',
    model: config.model,
    vision_model: config.vision_model || '',
  }
  showFormModal.value = true
}

async function handleSubmitForm() {
  if (!formData.value.name.trim() || !formData.value.api_base.trim() || !formData.value.model.trim()) {
    uni.showToast({ title: '请填写必要字段', icon: 'none' })
    return
  }
  if (!editingId.value && !formData.value.api_key.trim()) {
    uni.showToast({ title: '请输入 API Key', icon: 'none' })
    return
  }

  formSubmitting.value = true
  try {
    const data: any = { ...formData.value }
    if (!data.vision_model) delete data.vision_model
    if (editingId.value && !data.api_key) delete data.api_key

    if (editingId.value) {
      await updateLLMConfig(editingId.value, data)
      uni.showToast({ title: '更新成功', icon: 'success' })
    } else {
      await createLLMConfig(data)
      uni.showToast({ title: '添加成功', icon: 'success' })
    }
    showFormModal.value = false
    fetchConfigs()
  } catch (err: any) {
    uni.showToast({ title: err.message || '操作失败', icon: 'none' })
  } finally {
    formSubmitting.value = false
  }
}

async function handleTestConnection() {
  if (!formData.value.api_base.trim() || !formData.value.api_key.trim() || !formData.value.model.trim()) {
    uni.showToast({ title: '请先填写 API 地址、密钥和模型', icon: 'none' })
    return
  }
  testing.value = true
  try {
    const res = await testLLMConfig({
      api_base: formData.value.api_base,
      api_key: formData.value.api_key,
      model: formData.value.model,
    })
    uni.showToast({ title: res.message, icon: res.success ? 'success' : 'none', duration: 3000 })
  } catch (err: any) {
    uni.showToast({ title: err.message || '测试失败', icon: 'none' })
  } finally {
    testing.value = false
  }
}

function handleActivate(config: LLMConfig) {
  if (config.is_active) return
  uni.showModal({
    title: '确认激活',
    content: `确定要激活「${config.name}」吗？当前激活的配置将被停用。`,
    success: async (res) => {
      if (res.confirm) {
        try {
          await activateLLMConfig(config.id)
          uni.showToast({ title: '已激活', icon: 'success' })
          fetchConfigs()
        } catch (err: any) {
          uni.showToast({ title: err.message || '激活失败', icon: 'none' })
        }
      }
    },
  })
}

function handleDelete(config: LLMConfig) {
  if (config.is_active) {
    uni.showToast({ title: '不能删除激活中的配置', icon: 'none' })
    return
  }
  uni.showModal({
    title: '确认删除',
    content: `确定要删除「${config.name}」吗？`,
    success: async (res) => {
      if (res.confirm) {
        try {
          await deleteLLMConfig(config.id)
          uni.showToast({ title: '已删除', icon: 'success' })
          fetchConfigs()
        } catch (err: any) {
          uni.showToast({ title: err.message || '删除失败', icon: 'none' })
        }
      }
    },
  })
}

// ── Usage methods ──
async function fetchUsageData() {
  usageLoading.value = true
  try {
    const [stats, logs] = await Promise.all([
      getLLMUsageStats(),
      getLLMUsageLogs({ page: usageLogPage.value }),
    ])
    usageStats.value = stats
    usageLogs.value = logs.items
    usageLogTotal.value = logs.total
  } catch (err: any) {
    uni.showToast({ title: err.message || '加载失败', icon: 'none' })
  } finally {
    usageLoading.value = false
  }
}

async function fetchUsageLogs() {
  try {
    const logs = await getLLMUsageLogs({ page: usageLogPage.value })
    usageLogs.value = logs.items
    usageLogTotal.value = logs.total
  } catch {}
}

function switchTab(tab: 'config' | 'usage') {
  activeTab.value = tab
  if (tab === 'usage' && !usageStats.value) {
    fetchUsageData()
  }
}

function formatTokens(n: number): string {
  if (n >= 1000000) return (n / 1000000).toFixed(1) + 'M'
  if (n >= 1000) return (n / 1000).toFixed(1) + 'K'
  return String(n)
}

function formatDate(dt: string): string {
  if (!dt) return '-'
  const d = new Date(dt)
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

function barHeight(tokens: number): string {
  const pct = Math.max((tokens / chartMax.value) * 100, 2)
  return pct + '%'
}

// Pagination helpers
const usageLogTotalPages = computed(() => Math.ceil(usageLogTotal.value / 20) || 1)

function prevUsagePage() {
  if (usageLogPage.value > 1) {
    usageLogPage.value--
    fetchUsageLogs()
  }
}

function nextUsagePage() {
  if (usageLogPage.value < usageLogTotalPages.value) {
    usageLogPage.value++
    fetchUsageLogs()
  }
}

const requestTypeMap: Record<string, string> = {
  chat: 'AI 对话',
  report_analysis: '报告分析',
  question_generation: '问题生成',
}
</script>

<template>
  <AdminLayout active="llm-config" title="模型配置">
    <view class="page">
      <!-- Tabs -->
      <view class="tabs">
        <view
          :class="['tab', activeTab === 'config' ? 'tab--active' : '']"
          @tap="switchTab('config')"
        >
          <text class="tab-text">模型配置</text>
        </view>
        <view
          :class="['tab', activeTab === 'usage' ? 'tab--active' : '']"
          @tap="switchTab('usage')"
        >
          <text class="tab-text">用量监控</text>
        </view>
      </view>

      <!-- ═══ Config Tab ═══ -->
      <view v-if="activeTab === 'config'">
        <!-- Stats cards -->
        <view class="stats-row">
          <view class="stat-card">
            <text class="stat-label">激活模型</text>
            <text class="stat-value">{{ activeConfig?.name || '无' }}</text>
          </view>
          <view class="stat-card">
            <text class="stat-label">配置总数</text>
            <text class="stat-value">{{ configTotal }}</text>
          </view>
        </view>

        <!-- Config header -->
        <view class="section-header">
          <text class="section-title">配置列表</text>
          <view class="add-btn" @tap="openAddModal">
            <text class="add-btn-text">+ 新增配置</text>
          </view>
        </view>

        <!-- Config list -->
        <view v-if="configLoading && configs.length === 0" class="loading-text">
          <text>加载中...</text>
        </view>
        <view v-for="config in configs" :key="config.id" class="config-card">
          <view class="config-main">
            <view class="config-name-row">
              <text class="config-name">{{ config.name }}</text>
              <view :class="['badge', config.is_active ? 'badge-active' : 'badge-inactive']">
                <text class="badge-text">{{ config.is_active ? '激活' : '未激活' }}</text>
              </view>
            </view>
            <view class="config-details">
              <text class="config-detail">供应商: {{ config.provider }}</text>
              <text class="config-detail">模型: {{ config.model }}</text>
              <text v-if="config.vision_model" class="config-detail">视觉模型: {{ config.vision_model }}</text>
              <text class="config-detail">密钥: {{ config.api_key_masked }}</text>
            </view>
          </view>
          <view class="config-actions">
            <view class="action-btn action-edit" @tap="openEditModal(config)">
              <text class="action-btn-text">编辑</text>
            </view>
            <view v-if="!config.is_active" class="action-btn action-activate" @tap="handleActivate(config)">
              <text class="action-btn-text">激活</text>
            </view>
            <view v-if="!config.is_active" class="action-btn action-delete" @tap="handleDelete(config)">
              <text class="action-btn-text">删除</text>
            </view>
          </view>
        </view>
        <view v-if="!configLoading && configs.length === 0" class="empty">
          <text class="empty-text">暂无配置，请添加</text>
        </view>
      </view>

      <!-- ═══ Usage Tab ═══ -->
      <view v-if="activeTab === 'usage'">
        <view v-if="usageLoading && !usageStats" class="loading-text">
          <text>加载中...</text>
        </view>
        <template v-if="usageStats">
          <!-- Stats cards -->
          <view class="stats-row stats-row-3">
            <view class="stat-card">
              <text class="stat-label">今日 Token</text>
              <text class="stat-value">{{ formatTokens(usageStats.today_tokens) }}</text>
              <text class="stat-sub">{{ usageStats.today_requests }} 次请求</text>
            </view>
            <view class="stat-card">
              <text class="stat-label">本月 Token</text>
              <text class="stat-value">{{ formatTokens(usageStats.month_tokens) }}</text>
              <text class="stat-sub">{{ usageStats.month_requests }} 次请求</text>
            </view>
            <view class="stat-card">
              <text class="stat-label">累计 Token</text>
              <text class="stat-value">{{ formatTokens(usageStats.all_time_tokens) }}</text>
            </view>
          </view>

          <!-- Daily chart -->
          <view v-if="usageStats.daily_usage.length > 0" class="chart-section">
            <text class="section-title">近30天 Token 用量</text>
            <view class="chart-container">
              <view class="chart-bars">
                <view
                  v-for="(day, idx) in usageStats.daily_usage"
                  :key="idx"
                  class="chart-bar-wrapper"
                >
                  <view class="chart-bar" :style="{ height: barHeight(day.total_tokens) }">
                    <view class="chart-bar-tooltip">
                      <text class="chart-bar-tooltip-text">{{ formatTokens(day.total_tokens) }}</text>
                    </view>
                  </view>
                  <text class="chart-bar-label">{{ day.date.slice(5) }}</text>
                </view>
              </view>
            </view>
          </view>

          <!-- Model usage table -->
          <view v-if="usageStats.model_usage.length > 0" class="table-section">
            <text class="section-title">模型维度统计</text>
            <view class="table">
              <view class="table-header">
                <text class="th th-model">模型</text>
                <text class="th th-num">总 Token</text>
                <text class="th th-num">输入</text>
                <text class="th th-num">输出</text>
                <text class="th th-num">请求数</text>
              </view>
              <view v-for="(m, idx) in usageStats.model_usage" :key="idx" class="table-row">
                <text class="td td-model">{{ m.model_name }}</text>
                <text class="td td-num">{{ formatTokens(m.total_tokens) }}</text>
                <text class="td td-num">{{ formatTokens(m.prompt_tokens) }}</text>
                <text class="td td-num">{{ formatTokens(m.completion_tokens) }}</text>
                <text class="td td-num">{{ m.request_count }}</text>
              </view>
            </view>
          </view>

          <!-- Usage logs -->
          <view class="table-section">
            <text class="section-title">用量日志</text>
            <view class="table">
              <view class="table-header">
                <text class="th th-time">时间</text>
                <text class="th th-model">模型</text>
                <text class="th th-num">输入</text>
                <text class="th th-num">输出</text>
                <text class="th th-num">总计</text>
                <text class="th th-type">类型</text>
              </view>
              <view v-for="log in usageLogs" :key="log.id" class="table-row">
                <text class="td td-time">{{ formatDate(log.created_at) }}</text>
                <text class="td td-model">{{ log.model_name }}</text>
                <text class="td td-num">{{ log.prompt_tokens }}</text>
                <text class="td td-num">{{ log.completion_tokens }}</text>
                <text class="td td-num">{{ log.total_tokens }}</text>
                <text class="td td-type">{{ requestTypeMap[log.request_type] || log.request_type }}</text>
              </view>
              <view v-if="usageLogs.length === 0" class="table-empty">
                <text class="empty-text">暂无日志</text>
              </view>
            </view>
            <!-- Pagination -->
            <view v-if="usageLogTotal > 20" class="pagination">
              <view :class="['page-btn', usageLogPage <= 1 ? 'page-btn-disabled' : '']" @tap="prevUsagePage">
                <text class="page-btn-text">&lt; 上一页</text>
              </view>
              <text class="page-info">{{ usageLogPage }} / {{ usageLogTotalPages }}</text>
              <view :class="['page-btn', usageLogPage >= usageLogTotalPages ? 'page-btn-disabled' : '']" @tap="nextUsagePage">
                <text class="page-btn-text">下一页 &gt;</text>
              </view>
            </view>
          </view>
        </template>
      </view>

      <!-- ═══ Form Modal ═══ -->
      <view v-if="showFormModal" class="modal-mask" @tap.self="showFormModal = false">
        <view class="modal-card">
          <view class="modal-header">
            <text class="modal-title">{{ editingId ? '编辑配置' : '新增配置' }}</text>
            <view class="modal-close" @tap="showFormModal = false">
              <text class="modal-close-icon">&times;</text>
            </view>
          </view>
          <scroll-view scroll-y class="modal-body">
            <view class="form-group">
              <text class="form-label">名称 *</text>
              <input class="form-input" v-model="formData.name" placeholder="如：通义千问 Plus" placeholder-class="input-placeholder" />
            </view>
            <view class="form-group">
              <text class="form-label">供应商</text>
              <input class="form-input" v-model="formData.provider" placeholder="qwen" placeholder-class="input-placeholder" />
            </view>
            <view class="form-group">
              <text class="form-label">API 地址 *</text>
              <input class="form-input" v-model="formData.api_base" placeholder="https://..." placeholder-class="input-placeholder" />
            </view>
            <view class="form-group">
              <text class="form-label">API Key {{ editingId ? '(留空保持原值)' : '*' }}</text>
              <input class="form-input" v-model="formData.api_key" password placeholder="sk-..." placeholder-class="input-placeholder" />
            </view>
            <view class="form-group">
              <text class="form-label">文本模型 *</text>
              <input class="form-input" v-model="formData.model" placeholder="qwen-plus" placeholder-class="input-placeholder" />
            </view>
            <view class="form-group">
              <text class="form-label">视觉模型（可选）</text>
              <input class="form-input" v-model="formData.vision_model" placeholder="qwen-vl-plus" placeholder-class="input-placeholder" />
            </view>
            <view class="test-btn" @tap="handleTestConnection">
              <text class="test-btn-text">{{ testing ? '测试中...' : '测试连接' }}</text>
            </view>
          </scroll-view>
          <view class="modal-footer">
            <view class="modal-cancel" @tap="showFormModal = false">
              <text class="modal-cancel-text">取消</text>
            </view>
            <view
              :class="['modal-confirm', formSubmitting ? 'modal-confirm-disabled' : '']"
              @tap="handleSubmitForm"
            >
              <text class="modal-confirm-text">{{ formSubmitting ? '提交中...' : '确认' }}</text>
            </view>
          </view>
        </view>
      </view>
    </view>
  </AdminLayout>
</template>

<style scoped lang="scss">

.page {
  min-height: 100%;
  background: $bg-color;
}

/* ── Tabs ── */
.tabs {
  display: flex;
  gap: 0;
  background: $white;
  border-radius: 12px;
  padding: 4px;
  margin-bottom: 20px;
  box-shadow: $shadow-sm;
}

.tab {
  flex: 1;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.tab--active {
  background: $primary-color;

  .tab-text {
    color: $white;
    font-weight: 600;
  }
}

.tab-text {
  font-size: 14px;
  color: $text-secondary;
}

/* ── Stats ── */
.stats-row {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
}

.stats-row-3 {
  .stat-card {
    flex: 1;
  }
}

.stat-card {
  flex: 1;
  background: $white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: $shadow-sm;
  display: flex;
  flex-direction: column;
}

.stat-label {
  font-size: 12px;
  color: $text-secondary;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 22px;
  font-weight: 700;
  color: $text-primary;
}

.stat-sub {
  font-size: 11px;
  color: $text-placeholder;
  margin-top: 4px;
}

/* ── Section ── */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: $text-primary;
  margin-bottom: 12px;
}

.add-btn {
  background: $primary-color;
  padding: 8px 16px;
  border-radius: 8px;
  cursor: pointer;
  transition: opacity 0.15s;

  &:hover { opacity: 0.9; }
}

.add-btn-text {
  font-size: 13px;
  color: $white;
  font-weight: 500;
}

/* ── Config card ── */
.config-card {
  background: $white;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 12px;
  box-shadow: $shadow-sm;
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
}

.config-main {
  flex: 1;
  min-width: 0;
}

.config-name-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.config-name {
  font-size: 15px;
  font-weight: 600;
  color: $text-primary;
}

.badge {
  padding: 2px 10px;
  border-radius: 12px;
  flex-shrink: 0;
}

.badge-active {
  background: #dcfce7;
  .badge-text { color: #16a34a; }
}

.badge-inactive {
  background: #f1f5f9;
  .badge-text { color: #64748b; }
}

.badge-text {
  font-size: 11px;
  font-weight: 500;
}

.config-details {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 20px;
}

.config-detail {
  font-size: 12px;
  color: $text-secondary;
}

.config-actions {
  display: flex;
  flex-direction: column;
  gap: 6px;
  flex-shrink: 0;
}

.action-btn {
  padding: 6px 14px;
  border-radius: 6px;
  cursor: pointer;
  text-align: center;
  transition: opacity 0.15s;

  &:hover { opacity: 0.85; }
}

.action-edit {
  background: #eff6ff;
  .action-btn-text { color: #2563eb; }
}

.action-activate {
  background: #f0fdf4;
  .action-btn-text { color: #16a34a; }
}

.action-delete {
  background: #fef2f2;
  .action-btn-text { color: #dc2626; }
}

.action-btn-text {
  font-size: 12px;
  font-weight: 500;
}

/* ── Chart ── */
.chart-section {
  background: $white;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: $shadow-sm;
}

.chart-container {
  overflow-x: auto;
  padding-top: 8px;
}

.chart-bars {
  display: flex;
  align-items: flex-end;
  height: 180px;
  gap: 4px;
  min-width: fit-content;
}

.chart-bar-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
  min-width: 24px;
  max-width: 36px;
  height: 100%;
  justify-content: flex-end;
}

.chart-bar {
  width: 100%;
  background: linear-gradient(180deg, #3b82f6 0%, #93c5fd 100%);
  border-radius: 4px 4px 0 0;
  min-height: 4px;
  position: relative;
  transition: height 0.3s ease;
}

.chart-bar-tooltip {
  display: none;
  position: absolute;
  top: -24px;
  left: 50%;
  transform: translateX(-50%);
  background: #1e293b;
  padding: 2px 6px;
  border-radius: 4px;
  white-space: nowrap;
}

.chart-bar:hover .chart-bar-tooltip {
  display: block;
}

.chart-bar-tooltip-text {
  font-size: 10px;
  color: #fff;
}

.chart-bar-label {
  font-size: 9px;
  color: $text-placeholder;
  margin-top: 6px;
  white-space: nowrap;
}

/* ── Table ── */
.table-section {
  background: $white;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: $shadow-sm;
}

.table {
  width: 100%;
  overflow-x: auto;
}

.table-header {
  display: flex;
  border-bottom: 2px solid #e2e8f0;
  padding-bottom: 10px;
  margin-bottom: 4px;
}

.th {
  font-size: 12px;
  font-weight: 600;
  color: $text-secondary;
  text-transform: uppercase;
  letter-spacing: 0.3px;
}

.table-row {
  display: flex;
  padding: 10px 0;
  border-bottom: 1px solid #f1f5f9;

  &:last-child {
    border-bottom: none;
  }
}

.td {
  font-size: 13px;
  color: $text-primary;
}

.th-model, .td-model { flex: 2; min-width: 100px; }
.th-num, .td-num { flex: 1; min-width: 60px; text-align: right; }
.th-time, .td-time { flex: 2; min-width: 120px; }
.th-type, .td-type { flex: 1; min-width: 70px; text-align: center; }

.table-empty {
  padding: 40px 0;
  text-align: center;
}

/* ── Pagination ── */
.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #f1f5f9;
}

.page-btn {
  padding: 6px 14px;
  border-radius: 6px;
  background: #f8fafc;
  cursor: pointer;

  &:hover { background: #e2e8f0; }
}

.page-btn-disabled {
  opacity: 0.4;
  pointer-events: none;
}

.page-btn-text {
  font-size: 13px;
  color: $text-secondary;
}

.page-info {
  font-size: 13px;
  color: $text-secondary;
}

/* ── Common ── */
.loading-text {
  padding: 80px 0;
  text-align: center;
  color: $text-secondary;
}

.empty {
  padding: 80px 0;
  text-align: center;
}

.empty-text {
  font-size: 14px;
  color: $text-placeholder;
}

/* ── Modal ── */
.modal-mask {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 999;
  backdrop-filter: blur(4px);
}

.modal-card {
  width: 520px;
  max-height: 85vh;
  background: $white;
  border-radius: 16px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px;
  border-bottom: 1px solid $border-color;
  flex-shrink: 0;
}

.modal-title {
  font-size: 17px;
  font-weight: 700;
  color: $text-primary;
}

.modal-close {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;

  &:hover { background: $bg-color; }
}

.modal-close-icon {
  font-size: 20px;
  color: #999;
  line-height: 1;
}

.modal-body {
  padding: 24px;
  overflow-y: auto;
  flex: 1;
}

.form-group {
  margin-bottom: 18px;

  &:last-child { margin-bottom: 0; }
}

.form-label {
  font-size: 13px;
  font-weight: 600;
  color: $text-secondary;
  display: block;
  margin-bottom: 8px;
}

.form-input {
  width: 100%;
  height: 42px;
  background: #f8fafc;
  border: 1.5px solid transparent;
  border-radius: 10px;
  padding: 0 14px;
  font-size: 14px;
  color: $text-primary;
  box-sizing: border-box;
  transition: border-color 0.15s;

  &:focus {
    border-color: $primary-color;
    background: $white;
  }
}

.input-placeholder {
  color: $text-placeholder;
}

.test-btn {
  margin-top: 12px;
  padding: 10px;
  border-radius: 8px;
  border: 1.5px solid $primary-color;
  text-align: center;
  cursor: pointer;
  transition: background 0.15s;

  &:hover { background: #eff6ff; }
}

.test-btn-text {
  font-size: 13px;
  color: $primary-color;
  font-weight: 500;
}

.modal-footer {
  display: flex;
  gap: 12px;
  padding: 16px 24px;
  border-top: 1px solid $border-color;
  flex-shrink: 0;
}

.modal-cancel {
  flex: 1;
  height: 42px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  background: $bg-color;
  cursor: pointer;

  &:hover { background: #e8eaed; }
}

.modal-cancel-text {
  font-size: 14px;
  color: $text-secondary;
  font-weight: 500;
}

.modal-confirm {
  flex: 1.5;
  height: 42px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  background: $primary-color;
  cursor: pointer;

  &:hover { opacity: 0.9; }
}

.modal-confirm-disabled {
  opacity: 0.5;
  pointer-events: none;
}

.modal-confirm-text {
  font-size: 14px;
  color: $white;
  font-weight: 600;
}
</style>
