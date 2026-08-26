<script setup lang="ts">
import { ref, computed, watch } from 'vue'

// 牙周组织表录入组件：按牙位逐颗录入，避免手机上填上千格子。
// modelValue 形如： { "MAX-8": { MOB, FURC, B: [{PD,GR,CAL,BOP,BI,PLQ}x3], L:[...] }, ... }

interface Metric { key: string; label: string; type: string }
interface Arch { key: string; label: string; teeth: number[] }
interface Side { key: string; label: string }

const props = defineProps<{
  schema: {
    arches: Arch[]
    sides: Side[]
    sites_per_side: number
    metrics: Metric[]
    tooth_metrics: Metric[]
  }
  modelValue?: Record<string, any>
}>()
const emit = defineEmits<{ (e: 'update:modelValue', v: Record<string, any>): void }>()

const data = ref<Record<string, any>>(props.modelValue ? JSON.parse(JSON.stringify(props.modelValue)) : {})
watch(() => props.modelValue, (v) => { if (v) data.value = JSON.parse(JSON.stringify(v)) })

const activeArch = ref(0)
const activeToothKey = ref('')

function toothKey(archKey: string, idx: number, tooth: number) {
  // idx 区分左右同号牙（如两个 8）
  return `${archKey}-${idx}-${tooth}`
}

function ensureTooth(key: string) {
  if (!data.value[key]) {
    const rec: any = {}
    for (const tm of props.schema.tooth_metrics) rec[tm.key] = ''
    for (const s of props.schema.sides) {
      rec[s.key] = Array.from({ length: props.schema.sites_per_side }, () => {
        const site: any = {}
        for (const m of props.schema.metrics) site[m.key] = m.type === 'bool' ? false : ''
        return site
      })
    }
    data.value[key] = rec
  }
  return data.value[key]
}

const currentArch = computed(() => props.schema.arches[activeArch.value])

function isFilled(key: string): boolean {
  const r = data.value[key]
  if (!r) return false
  for (const s of props.schema.sides) {
    for (const site of r[s.key] || []) {
      for (const m of props.schema.metrics) {
        const v = site[m.key]
        if (m.type === 'bool' ? v : (v !== '' && v != null)) return true
      }
    }
  }
  for (const tm of props.schema.tooth_metrics) if (r[tm.key] !== '' && r[tm.key] != null) return true
  return false
}

function openTooth(key: string) {
  ensureTooth(key)
  activeToothKey.value = key
}

function closeTooth() {
  activeToothKey.value = ''
  emit('update:modelValue', data.value)
}

const activeRec = computed(() => (activeToothKey.value ? data.value[activeToothKey.value] : null))

// 总览取值
function getToothMetric(idx: number, tooth: number, key: string): string {
  const r = data.value[toothKey(currentArch.value.key, idx, tooth)]
  const v = r?.[key]
  return v === '' || v == null ? '—' : String(v)
}
function getSiteMetric(idx: number, tooth: number, sideKey: string, siteIdx: number, metricKey: string, asBool = false): any {
  const r = data.value[toothKey(currentArch.value.key, idx, tooth)]
  const v = r?.[sideKey]?.[siteIdx]?.[metricKey]
  if (asBool) return !!v
  return v === '' || v == null ? '' : String(v)
}
</script>

<template>
  <view class="perio">
    <!-- 上/下颌切换 -->
    <view class="arch-tabs">
      <view
        v-for="(a, i) in schema.arches" :key="a.key"
        class="arch-tab" :class="{ active: activeArch === i }"
        @click="activeArch = i"
      >{{ a.label }}</view>
    </view>

    <!-- 牙位图 -->
    <view class="teeth-grid">
      <view
        v-for="(tooth, idx) in currentArch.teeth" :key="idx"
        class="tooth" :class="{ filled: isFilled(toothKey(currentArch.key, idx, tooth)) }"
        @click="openTooth(toothKey(currentArch.key, idx, tooth))"
      >
        <text class="tooth-num">{{ tooth }}</text>
      </view>
    </view>
    <text class="hint">点击牙位录入探诊数据（绿色=已填）</text>

    <!-- 完整表格总览：牙位为列，指标为行，横向滚动 -->
    <view class="summary">
      <view class="summary-head">
        <text class="summary-title">{{ currentArch.label }} 总览</text>
        <text class="summary-sub">左右滑动查看全口</text>
      </view>
      <scroll-view scroll-x class="summary-scroll">
        <view class="summary-table">
          <!-- 表头：牙位号 -->
          <view class="sum-row">
            <view class="sum-label">牙位</view>
            <view v-for="(tooth, idx) in currentArch.teeth" :key="'h'+idx" class="sum-cell head">{{ tooth }}</view>
          </view>
          <!-- 全牙指标（MOB/FURC） -->
          <view v-for="tm in schema.tooth_metrics" :key="tm.key" class="sum-row">
            <view class="sum-label">{{ tm.key }}</view>
            <view v-for="(tooth, idx) in currentArch.teeth" :key="tm.key+idx" class="sum-cell">
              {{ getToothMetric(idx, tooth, tm.key) }}
            </view>
          </view>
          <!-- 各侧×各位点×各指标 -->
          <block v-for="s in schema.sides" :key="s.key">
            <view v-for="siteIdx in schema.sites_per_side" :key="s.key+siteIdx" class="sum-row side-sep">
              <view class="sum-label side">{{ s.label[0] }}{{ siteIdx }}</view>
              <view v-for="(tooth, idx) in currentArch.teeth" :key="s.key+siteIdx+idx" class="sum-cell tiny">
                <text class="tiny-pd">{{ getSiteMetric(idx, tooth, s.key, siteIdx - 1, 'PD') }}</text>
                <text class="tiny-bop" :class="{ active: getSiteMetric(idx, tooth, s.key, siteIdx - 1, 'BOP', true) }">·</text>
              </view>
            </view>
          </block>
        </view>
      </scroll-view>
      <text class="legend">格子内=PD 值 · 红点=BOP 阳性 · 点上方牙位编辑详细</text>
    </view>

    <!-- 单颗牙录入面板 -->
    <view v-if="activeToothKey" class="mask" @click="closeTooth">
      <view class="panel" @click.stop>
        <view class="panel-head">
          <text class="panel-title">{{ currentArch.label }} · 牙位 {{ activeToothKey.split('-')[2] }}</text>
          <text class="panel-close" @click="closeTooth">完成</text>
        </view>
        <scroll-view scroll-y class="panel-body">
          <!-- 全牙指标 -->
          <view class="tooth-metrics">
            <view v-for="tm in schema.tooth_metrics" :key="tm.key" class="tm-item">
              <text class="tm-label">{{ tm.label }}</text>
              <input class="tm-input" type="number" v-model="activeRec[tm.key]" placeholder="—" />
            </view>
          </view>
          <!-- 颊侧/舌侧 各位点 -->
          <view v-for="s in schema.sides" :key="s.key" class="side-block">
            <text class="side-title">{{ s.label }}</text>
            <view v-for="(site, si) in activeRec[s.key]" :key="si" class="site-row">
              <text class="site-idx">位点{{ si + 1 }}</text>
              <view class="metric-cells">
                <view v-for="m in schema.metrics" :key="m.key" class="metric-cell">
                  <text class="metric-label">{{ m.key }}</text>
                  <switch v-if="m.type === 'bool'" :checked="site[m.key]" style="transform:scale(0.6)"
                    @change="(e:any) => site[m.key] = e.detail.value" />
                  <input v-else class="metric-input" type="number" v-model="site[m.key]" placeholder="—" />
                </view>
              </view>
            </view>
          </view>
        </scroll-view>
      </view>
    </view>
  </view>
</template>

<style lang="scss" scoped>
.perio { }
.arch-tabs { display: flex; gap: 16rpx; margin-bottom: 20rpx; }
.arch-tab { flex: 1; text-align: center; padding: 16rpx; border-radius: 12rpx; background: #f0f0f0; font-size: 28rpx; color: #666; }
.arch-tab.active { background: #21a675; color: #fff; }

.teeth-grid { display: flex; flex-wrap: wrap; gap: 10rpx; }
.tooth {
  width: calc((100% - 70rpx) / 8); height: 72rpx; border-radius: 10rpx;
  background: #f5f6fa; border: 2rpx solid #e5e5e5;
  display: flex; align-items: center; justify-content: center;
}
.tooth.filled { background: #e7f6ef; border-color: #21a675; }
.tooth-num { font-size: 26rpx; color: #333; }
.hint { display: block; margin-top: 16rpx; font-size: 22rpx; color: #999; }

.summary { margin-top: 28rpx; }
.summary-head { display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 12rpx; }
.summary-title { font-size: 26rpx; font-weight: 600; color: #333; }
.summary-sub { font-size: 20rpx; color: #999; }
.summary-scroll { width: 100%; border: 2rpx solid #eee; border-radius: 8rpx; }
.summary-table { display: inline-block; }
.sum-row { display: flex; }
.sum-row.side-sep { border-top: 2rpx dashed #f0f0f0; }
.sum-label { width: 72rpx; min-width: 72rpx; padding: 8rpx 0; text-align: center; font-size: 20rpx; color: #666; background: #fafafa; border-right: 2rpx solid #eee; }
.sum-label.side { color: #21a675; }
.sum-cell { width: 56rpx; min-width: 56rpx; padding: 8rpx 0; text-align: center; font-size: 20rpx; color: #333; border-right: 2rpx solid #f5f5f5; }
.sum-cell.head { font-weight: 600; background: #f5f6fa; }
.sum-cell.tiny { display: flex; align-items: center; justify-content: center; gap: 2rpx; }
.tiny-pd { font-size: 20rpx; color: #333; }
.tiny-bop { font-size: 20rpx; color: transparent; }
.tiny-bop.active { color: #ee0a24; font-weight: 700; }
.legend { display: block; margin-top: 10rpx; font-size: 20rpx; color: #999; }

.mask { position: fixed; inset: 0; background: rgba(0,0,0,0.4); display: flex; align-items: flex-end; z-index: 200; }
.panel { width: 100%; max-height: 80vh; background: #fff; border-radius: 24rpx 24rpx 0 0; display: flex; flex-direction: column; }
.panel-head { display: flex; align-items: center; justify-content: space-between; padding: 28rpx 32rpx; border-bottom: 2rpx solid #f0f0f0; }
.panel-title { font-size: 30rpx; font-weight: 600; color: #333; }
.panel-close { font-size: 28rpx; color: #21a675; }
.panel-body { padding: 24rpx 32rpx; }

.tooth-metrics { display: flex; gap: 24rpx; margin-bottom: 24rpx; }
.tm-item { flex: 1; }
.tm-label { display: block; font-size: 24rpx; color: #666; margin-bottom: 8rpx; }
.tm-input { background: #f5f6fa; border-radius: 10rpx; padding: 14rpx; font-size: 26rpx; text-align: center; }

.side-block { margin-bottom: 24rpx; }
.side-title { display: block; font-size: 26rpx; font-weight: 600; color: #21a675; margin-bottom: 12rpx; }
.site-row { margin-bottom: 16rpx; }
.site-idx { font-size: 24rpx; color: #999; }
.metric-cells { display: flex; flex-wrap: wrap; gap: 12rpx; margin-top: 8rpx; }
.metric-cell { display: flex; flex-direction: column; align-items: center; width: calc((100% - 60rpx) / 6); }
.metric-label { font-size: 20rpx; color: #999; margin-bottom: 4rpx; }
.metric-input { width: 100%; background: #f5f6fa; border-radius: 8rpx; padding: 10rpx 0; font-size: 24rpx; text-align: center; }
</style>
