<script setup lang="ts">
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import AdminLayout from '../../../components/AdminLayout.vue'
import { getDashboardStats } from '../../../api/admin'

interface UsageItem {
  request_type: string
  request_count: number
  total_tokens: number
}

interface DailyItem {
  date: string
  count: number
}

interface DashboardData {
  patient_count: number
  doctor_count: number
  article_count: number
  session_count: number
  message_count: number
  feedback_count: number
  pending_feedback_count: number
  usage_today: UsageItem[]
  usage_month: UsageItem[]
  usage_year: UsageItem[]
  daily_requests: DailyItem[]
  recent_patients: DailyItem[]
}

const loading = ref(false)
const data = ref<DashboardData | null>(null)

const typeLabels: Record<string, string> = {
  chat: 'AI对话',
  report_analysis: '报告分析',
  question_generation: '问题生成',
}

function formatTokens(n: number): string {
  if (n >= 1000000) return (n / 1000000).toFixed(1) + 'M'
  if (n >= 1000) return (n / 1000).toFixed(1) + 'K'
  return String(n)
}

function barHeight(count: number, items: DailyItem[]): string {
  const max = Math.max(...items.map(i => i.count), 1)
  return Math.max((count / max) * 100, 2) + '%'
}

function shortDate(d: string): string {
  return d.slice(5) // "MM-DD"
}

async function loadData() {
  loading.value = true
  try {
    data.value = await getDashboardStats()
  } catch (e) {
    console.error('Dashboard load error', e)
  } finally {
    loading.value = false
  }
}

onShow(() => {
  loadData()
})
</script>

<template>
  <AdminLayout active="dashboard" title="数据概览">
    <view v-if="loading && !data" class="loading-state">
      <text class="loading-text">加载中...</text>
    </view>

    <view v-else-if="data" class="dashboard">
      <!-- Row 1: Core metrics -->
      <view class="section-title">核心指标</view>
      <view class="metrics-grid">
        <view class="metric-card metric-card--blue">
          <text class="metric-value">{{ data.patient_count }}</text>
          <text class="metric-label">患者总数</text>
        </view>
        <view class="metric-card metric-card--green">
          <text class="metric-value">{{ data.doctor_count }}</text>
          <text class="metric-label">医生总数</text>
        </view>
        <view class="metric-card metric-card--purple">
          <text class="metric-value">{{ data.article_count }}</text>
          <text class="metric-label">已发布文章</text>
        </view>
        <view class="metric-card metric-card--orange">
          <text class="metric-value">{{ data.session_count }}</text>
          <text class="metric-label">会话总数</text>
        </view>
        <view class="metric-card metric-card--cyan">
          <text class="metric-value">{{ data.message_count }}</text>
          <text class="metric-label">消息总数</text>
        </view>
        <view class="metric-card metric-card--red">
          <text class="metric-value">{{ data.pending_feedback_count }}</text>
          <text class="metric-label">待处理反馈</text>
        </view>
      </view>

      <!-- Row 2: Usage cards -->
      <view class="section-title">问答用量</view>
      <view class="usage-grid">
        <view class="usage-card" v-for="(period, idx) in [
          { label: '今日', items: data.usage_today },
          { label: '本月', items: data.usage_month },
          { label: '本年', items: data.usage_year },
        ]" :key="idx">
          <text class="usage-card-title">{{ period.label }}</text>
          <view v-if="period.items.length === 0" class="usage-empty">
            <text class="usage-empty-text">暂无数据</text>
          </view>
          <view v-else class="usage-rows">
            <view class="usage-row" v-for="item in period.items" :key="item.request_type">
              <text class="usage-row-type">{{ typeLabels[item.request_type] || item.request_type }}</text>
              <view class="usage-row-nums">
                <text class="usage-row-count">{{ item.request_count }} 次</text>
                <text class="usage-row-tokens">{{ formatTokens(item.total_tokens) }} tokens</text>
              </view>
            </view>
          </view>
        </view>
      </view>

      <!-- Row 3: Daily requests chart (30 days) -->
      <view class="section-title">近 30 天问答趋势</view>
      <view class="chart-card">
        <view class="bar-chart">
          <view
            class="bar-col"
            v-for="(item, idx) in data.daily_requests"
            :key="idx"
          >
            <text class="bar-value" v-if="item.count > 0">{{ item.count }}</text>
            <view class="bar" :style="{ height: barHeight(item.count, data.daily_requests) }" />
            <text class="bar-label" v-if="idx % 5 === 0">{{ shortDate(item.date) }}</text>
          </view>
        </view>
      </view>

      <!-- Row 4: Recent patients chart (7 days) -->
      <view class="section-title">近 7 天新增患者</view>
      <view class="chart-card chart-card--small">
        <view class="bar-chart bar-chart--sparse">
          <view
            class="bar-col bar-col--wide"
            v-for="(item, idx) in data.recent_patients"
            :key="idx"
          >
            <text class="bar-value">{{ item.count }}</text>
            <view class="bar bar--green" :style="{ height: barHeight(item.count, data.recent_patients) }" />
            <text class="bar-label">{{ shortDate(item.date) }}</text>
          </view>
        </view>
      </view>
    </view>
  </AdminLayout>
</template>

<style scoped lang="scss">
.loading-state {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 300px;
}
.loading-text {
  font-size: 14px;
  color: #94a3b8;
}

.dashboard {
  max-width: 960px;
}

.section-title {
  font-size: 15px;
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 12px;
  margin-top: 24px;
  &:first-child {
    margin-top: 0;
  }
}

/* ── Metrics Grid ── */
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.metric-card {
  background: #fff;
  border-radius: 10px;
  padding: 18px 16px;
  display: flex;
  flex-direction: column;
  border-left: 4px solid transparent;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
}
.metric-card--blue { border-left-color: #3b82f6; }
.metric-card--green { border-left-color: #22c55e; }
.metric-card--purple { border-left-color: #8b5cf6; }
.metric-card--orange { border-left-color: #f59e0b; }
.metric-card--cyan { border-left-color: #06b6d4; }
.metric-card--red { border-left-color: #ef4444; }

.metric-value {
  font-size: 26px;
  font-weight: 700;
  color: #0f172a;
  line-height: 1.2;
}
.metric-label {
  font-size: 13px;
  color: #64748b;
  margin-top: 4px;
}

/* ── Usage Grid ── */
.usage-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.usage-card {
  background: #fff;
  border-radius: 10px;
  padding: 16px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
}
.usage-card-title {
  font-size: 14px;
  font-weight: 600;
  color: #334155;
  margin-bottom: 12px;
}

.usage-empty {
  padding: 12px 0;
}
.usage-empty-text {
  font-size: 13px;
  color: #94a3b8;
}

.usage-rows {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.usage-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.usage-row-type {
  font-size: 13px;
  color: #475569;
}
.usage-row-nums {
  display: flex;
  gap: 10px;
  align-items: center;
}
.usage-row-count {
  font-size: 13px;
  font-weight: 600;
  color: #0f172a;
}
.usage-row-tokens {
  font-size: 12px;
  color: #94a3b8;
}

/* ── Chart Cards ── */
.chart-card {
  background: #fff;
  border-radius: 10px;
  padding: 16px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
  overflow-x: auto;
}
.chart-card--small {
  max-width: 480px;
}

.bar-chart {
  display: flex;
  align-items: flex-end;
  height: 160px;
  gap: 2px;
  min-width: 600px;
}
.bar-chart--sparse {
  min-width: unset;
  gap: 12px;
  justify-content: space-around;
}

.bar-col {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 0;
}
.bar-col--wide {
  min-width: 40px;
}

.bar-value {
  font-size: 10px;
  color: #64748b;
  margin-bottom: 2px;
  white-space: nowrap;
}
.bar {
  width: 100%;
  max-width: 18px;
  background: #3b82f6;
  border-radius: 3px 3px 0 0;
  transition: height 0.3s ease;
}
.bar--green {
  background: #22c55e;
}
.bar-label {
  font-size: 10px;
  color: #94a3b8;
  margin-top: 4px;
  white-space: nowrap;
}
</style>
