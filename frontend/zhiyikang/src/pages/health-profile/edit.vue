<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useHealthProfileStore } from '@shared/stores/health-profile'
import { useUserStore } from '@shared/stores/user'
import type { HealthProfileUpdateRequest } from '@shared/types/health-profile'
import SvgIcon from '@shared/components/SvgIcon.vue'

const healthStore = useHealthProfileStore()
const userStore = useUserStore()

const CHRONIC_DISEASE_OPTIONS = [
  '高血压', '糖尿病', '冠心病', '慢性阻塞性肺病',
  '高脂血症', '慢性肾病', '骨质疏松', '痛风',
  '甲状腺疾病', '脑血管病', '心律失常', '慢性胃炎',
]

const GENDER_OPTIONS = ['男', '女']
const BLOOD_TYPE_OPTIONS = ['A', 'B', 'AB', 'O', '其他']
const EXERCISE_OPTIONS = ['每天', '每周3-5次', '每周1-2次', '很少运动', '几乎不运动']
const SLEEP_OPTIONS = ['很好', '良好', '一般', '较差', '很差']

// Form state
const gender = ref('')
const birthDate = ref('')
const height = ref('')
const weight = ref('')
const bloodType = ref('')
const selectedDiseases = ref<string[]>([])
const hasAllergies = ref<boolean | null>(null)
const allergies = ref('')
const currentMedications = ref('')
const hasSurgery = ref<boolean | null>(null)
const surgeryHistory = ref('')
const medicalHistory = ref('')
const recentReports = ref('')
const dietHabits = ref('')
const exerciseFrequency = ref('')
const sleepQuality = ref('')
const smoking = ref<boolean | null>(null)
const drinking = ref<boolean | null>(null)
const notes = ref('')

const saving = ref(false)

const bmi = computed(() => {
  const h = parseFloat(height.value)
  const w = parseFloat(weight.value)
  if (h > 0 && w > 0) {
    const hm = h / 100
    return (w / (hm * hm)).toFixed(1)
  }
  return null
})

const bmiStatus = computed(() => {
  if (!bmi.value) return ''
  const b = parseFloat(bmi.value)
  if (b < 18.5) return '偏瘦'
  if (b < 24) return '正常'
  if (b < 28) return '超重'
  return '肥胖'
})

function parseDiseases(raw: string | null | undefined): string[] {
  if (!raw) return []
  try {
    const arr = JSON.parse(raw)
    return Array.isArray(arr) ? arr : []
  } catch {
    return raw ? [raw] : []
  }
}

onMounted(() => {
  const p = healthStore.profile
  if (p) {
    gender.value = p.gender || ''
    birthDate.value = p.birth_date || ''
    height.value = p.height ? String(p.height) : ''
    weight.value = p.weight ? String(p.weight) : ''
    bloodType.value = p.blood_type || ''
    selectedDiseases.value = parseDiseases(p.chronic_diseases)
    hasAllergies.value = p.allergies ? true : null
    allergies.value = p.allergies || ''
    currentMedications.value = p.current_medications || ''
    hasSurgery.value = p.surgery_history ? true : null
    surgeryHistory.value = p.surgery_history || ''
    medicalHistory.value = p.medical_history || ''
    recentReports.value = p.recent_reports || ''
    dietHabits.value = p.diet_habits || ''
    exerciseFrequency.value = p.exercise_frequency || ''
    sleepQuality.value = p.sleep_quality || ''
    smoking.value = p.smoking ?? null
    drinking.value = p.drinking ?? null
    notes.value = p.notes || ''
  }
})

function onBirthDateChange(e: any) {
  birthDate.value = e.detail.value
}

function toggleDisease(disease: string) {
  const idx = selectedDiseases.value.indexOf(disease)
  if (idx >= 0) {
    selectedDiseases.value.splice(idx, 1)
  } else {
    selectedDiseases.value.push(disease)
  }
}

async function handleSave() {
  if (saving.value) return
  saving.value = true

  const data: HealthProfileUpdateRequest = {}
  if (gender.value) data.gender = gender.value
  if (birthDate.value) data.birth_date = birthDate.value
  if (height.value) data.height = parseFloat(height.value)
  if (weight.value) data.weight = parseFloat(weight.value)
  if (bloodType.value) data.blood_type = bloodType.value
  if (selectedDiseases.value.length) data.chronic_diseases = JSON.stringify(selectedDiseases.value)
  if (hasAllergies.value === false) data.allergies = ''
  else if (allergies.value) data.allergies = allergies.value
  if (currentMedications.value) data.current_medications = currentMedications.value
  if (hasSurgery.value === false) data.surgery_history = ''
  else if (surgeryHistory.value) data.surgery_history = surgeryHistory.value
  if (medicalHistory.value) data.medical_history = medicalHistory.value
  if (recentReports.value) data.recent_reports = recentReports.value
  if (dietHabits.value) data.diet_habits = dietHabits.value
  if (exerciseFrequency.value) data.exercise_frequency = exerciseFrequency.value
  if (sleepQuality.value) data.sleep_quality = sleepQuality.value
  if (smoking.value !== null) data.smoking = smoking.value
  if (drinking.value !== null) data.drinking = drinking.value
  if (notes.value) data.notes = notes.value

  try {
    await healthStore.updateProfile(data)
    uni.showToast({ title: '保存成功', icon: 'success' })
    setTimeout(() => {
      uni.navigateBack()
    }, 1000)
  } catch (err: any) {
    uni.showToast({ title: err.message || '保存失败', icon: 'none' })
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <view class="page" :class="{ 'care-mode': userStore.careMode }">
    <scroll-view class="scroll" scroll-y>

      <!-- ── 基本信息 ── -->
      <view class="section">
        <view class="section-header">
          <view class="section-dot dot-blue" />
          <text class="section-title">基本信息</text>
        </view>
        <view class="card">
          <view class="field">
            <text class="field-label">性别</text>
            <view class="chips">
              <view v-for="opt in GENDER_OPTIONS" :key="opt" :class="['chip', gender === opt ? 'chip-active' : '']" @tap="gender = opt">
                <text :class="['chip-text', gender === opt ? 'chip-text-active' : '']">{{ opt }}</text>
              </view>
            </view>
          </view>
          <view class="field">
            <text class="field-label">出生日期</text>
            <picker mode="date" :value="birthDate" start="1920-01-01" end="2026-01-01" @change="onBirthDateChange">
              <view class="picker-box">
                <text :class="birthDate ? 'picker-value' : 'picker-placeholder'">{{ birthDate || '请选择出生日期' }}</text>
                <text class="picker-arrow">&#9662;</text>
              </view>
            </picker>
          </view>
        </view>
      </view>

      <!-- ── 体型数据 ── -->
      <view class="section">
        <view class="section-header">
          <view class="section-dot dot-green" />
          <text class="section-title">体型数据</text>
        </view>
        <view class="card">
          <view class="metric-row">
            <view class="metric-field">
              <text class="field-label">身高</text>
              <view class="input-with-unit">
                <input class="num-input" v-model="height" type="digit" placeholder="170" placeholder-class="num-placeholder" />
                <text class="input-unit">cm</text>
              </view>
            </view>
            <view class="metric-field">
              <text class="field-label">体重</text>
              <view class="input-with-unit">
                <input class="num-input" v-model="weight" type="digit" placeholder="65" placeholder-class="num-placeholder" />
                <text class="input-unit">kg</text>
              </view>
            </view>
            <view class="metric-field metric-bmi">
              <text class="field-label">BMI</text>
              <view class="bmi-display">
                <text class="bmi-value">{{ bmi || '--' }}</text>
                <text v-if="bmiStatus" class="bmi-badge">{{ bmiStatus }}</text>
              </view>
            </view>
          </view>
          <view class="field">
            <text class="field-label">血型</text>
            <view class="chips">
              <view v-for="opt in BLOOD_TYPE_OPTIONS" :key="opt" :class="['chip', bloodType === opt ? 'chip-active' : '']" @tap="bloodType = opt">
                <text :class="['chip-text', bloodType === opt ? 'chip-text-active' : '']">{{ opt }}</text>
              </view>
            </view>
          </view>
        </view>
      </view>

      <!-- ── 慢性疾病 ── -->
      <view class="section">
        <view class="section-header">
          <view class="section-dot dot-orange" />
          <text class="section-title">慢性疾病</text>
          <text class="section-hint">可多选</text>
        </view>
        <view class="card disease-card">
          <view class="disease-grid">
            <view
              v-for="disease in CHRONIC_DISEASE_OPTIONS"
              :key="disease"
              :class="['disease-chip', selectedDiseases.includes(disease) ? 'disease-chip-active' : '']"
              @tap="toggleDisease(disease)"
            >
              <text :class="['disease-chip-text', selectedDiseases.includes(disease) ? 'disease-chip-text-active' : '']">{{ disease }}</text>
            </view>
          </view>
        </view>
      </view>

      <!-- ── 健康与就医 ── -->
      <view class="section">
        <view class="section-header">
          <view class="section-dot dot-red" />
          <text class="section-title">健康与就医资料</text>
        </view>
        <view class="card">
          <!-- 过敏 -->
          <view class="field">
            <text class="field-label">有无过敏史</text>
            <view class="bool-group">
              <view :class="['bool-btn', hasAllergies === true ? 'bool-active' : '']" @tap="hasAllergies = true">
                <text :class="hasAllergies === true ? 'bool-text-active' : 'bool-text'">有</text>
              </view>
              <view :class="['bool-btn', hasAllergies === false ? 'bool-active' : '']" @tap="hasAllergies = false; allergies = ''">
                <text :class="hasAllergies === false ? 'bool-text-active' : 'bool-text'">无</text>
              </view>
            </view>
          </view>
          <view v-if="hasAllergies === true" class="field sub-field">
            <input class="text-input" v-model="allergies" placeholder="如：青霉素过敏" placeholder-class="input-placeholder" />
          </view>
          <!-- 手术 -->
          <view class="field">
            <text class="field-label">有无手术史</text>
            <view class="bool-group">
              <view :class="['bool-btn', hasSurgery === true ? 'bool-active' : '']" @tap="hasSurgery = true">
                <text :class="hasSurgery === true ? 'bool-text-active' : 'bool-text'">有</text>
              </view>
              <view :class="['bool-btn', hasSurgery === false ? 'bool-active' : '']" @tap="hasSurgery = false; surgeryHistory = ''">
                <text :class="hasSurgery === false ? 'bool-text-active' : 'bool-text'">无</text>
              </view>
            </view>
          </view>
          <view v-if="hasSurgery === true" class="field sub-field">
            <input class="text-input" v-model="surgeryHistory" placeholder="如：2022年阑尾炎手术" placeholder-class="input-placeholder" />
          </view>
          <!-- 用药 -->
          <view class="field">
            <text class="field-label">当前用药</text>
            <input class="text-input" v-model="currentMedications" placeholder="如：二甲双胍、硝苯地平" placeholder-class="input-placeholder" />
          </view>
          <!-- 就医 -->
          <view class="field">
            <text class="field-label">就医历史</text>
            <textarea class="area-input" v-model="medicalHistory" placeholder="如：2023年住院治疗高血压" placeholder-class="input-placeholder" :auto-height="true" :maxlength="500" />
          </view>
          <!-- 报告 -->
          <view class="field">
            <text class="field-label">近期检查报告</text>
            <textarea class="area-input" v-model="recentReports" placeholder="如：血常规正常，血糖偏高" placeholder-class="input-placeholder" :auto-height="true" :maxlength="500" />
          </view>
        </view>
      </view>

      <!-- ── 生活信息 ── -->
      <view class="section">
        <view class="section-header">
          <view class="section-dot dot-purple" />
          <text class="section-title">生活信息</text>
        </view>
        <view class="card">
          <view class="field column-field">
            <text class="field-label">运动频率</text>
            <view class="chips wrap-chips">
              <view v-for="opt in EXERCISE_OPTIONS" :key="opt" :class="['chip', exerciseFrequency === opt ? 'chip-active' : '']" @tap="exerciseFrequency = opt">
                <text :class="['chip-text', exerciseFrequency === opt ? 'chip-text-active' : '']">{{ opt }}</text>
              </view>
            </view>
          </view>
          <view class="field column-field">
            <text class="field-label">睡眠质量</text>
            <view class="chips wrap-chips">
              <view v-for="opt in SLEEP_OPTIONS" :key="opt" :class="['chip', sleepQuality === opt ? 'chip-active' : '']" @tap="sleepQuality = opt">
                <text :class="['chip-text', sleepQuality === opt ? 'chip-text-active' : '']">{{ opt }}</text>
              </view>
            </view>
          </view>
          <view class="field">
            <text class="field-label">饮食习惯</text>
            <input class="text-input" v-model="dietHabits" placeholder="如：低盐低脂饮食" placeholder-class="input-placeholder" />
          </view>
          <view class="field inline-bool-row">
            <view class="inline-bool-item">
              <text class="field-label">吸烟</text>
              <view class="bool-group">
                <view :class="['bool-btn', smoking === true ? 'bool-active' : '']" @tap="smoking = true">
                  <text :class="smoking === true ? 'bool-text-active' : 'bool-text'">是</text>
                </view>
                <view :class="['bool-btn', smoking === false ? 'bool-active' : '']" @tap="smoking = false">
                  <text :class="smoking === false ? 'bool-text-active' : 'bool-text'">否</text>
                </view>
              </view>
            </view>
            <view class="inline-bool-item">
              <text class="field-label">饮酒</text>
              <view class="bool-group">
                <view :class="['bool-btn', drinking === true ? 'bool-active' : '']" @tap="drinking = true">
                  <text :class="drinking === true ? 'bool-text-active' : 'bool-text'">是</text>
                </view>
                <view :class="['bool-btn', drinking === false ? 'bool-active' : '']" @tap="drinking = false">
                  <text :class="drinking === false ? 'bool-text-active' : 'bool-text'">否</text>
                </view>
              </view>
            </view>
          </view>
          <view class="field">
            <text class="field-label">其他备注</text>
            <textarea class="area-input" v-model="notes" placeholder="其他需要说明的健康信息" placeholder-class="input-placeholder" :auto-height="true" :maxlength="500" />
          </view>
        </view>
      </view>

      <!-- Save -->
      <view class="save-area">
        <view :class="['save-btn', saving ? 'save-btn-disabled' : '']" @tap="handleSave">
          <text class="save-btn-text">{{ saving ? '保存中...' : '保存档案' }}</text>
        </view>
      </view>

      <view class="bottom-space" />
    </scroll-view>
  </view>
</template>

<style scoped lang="scss">
@use '../../styles/care-mode' as care;
.page {
  @include care.mode;
  min-height: 100vh;
  background: $bg-color;
}

.scroll {
  height: 100vh;
}

/* Sections */
.section {
  padding: 0 24rpx;
  margin-bottom: 12rpx;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 12rpx;
  padding: 24rpx 4rpx 16rpx;
}

.section-dot {
  width: 12rpx;
  height: 12rpx;
  border-radius: 6rpx;
}

.dot-blue { background: $primary-color; }
.dot-green { background: #10b981; }
.dot-orange { background: #f59e0b; }
.dot-red { background: #ef4444; }
.dot-purple { background: #8b5cf6; }

.section-title {
  font-size: 28rpx;
  font-weight: 700;
  color: $text-primary;
}

.section-hint {
  font-size: 22rpx;
  color: $text-placeholder;
  margin-left: 4rpx;
}

/* Card */
.card {
  background: $white;
  border-radius: 24rpx;
  padding: 8rpx 28rpx;
  box-shadow: 0 4rpx 16rpx rgba(0, 0, 0, 0.05);
}

/* Field */
.field {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24rpx 0;
  border-bottom: 2rpx solid #f5f5f5;
  gap: 16rpx;

  &:last-child { border-bottom: none; }
}

.column-field {
  flex-direction: column;
  align-items: flex-start;
  gap: 16rpx;
}

.sub-field {
  padding-top: 0;
  border-bottom: none;
  margin-top: -12rpx;
}

.field-label {
  font-size: 28rpx;
  color: $text-secondary;
  flex-shrink: 0;
}

/* Chips (single select) */
.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
}

.wrap-chips {
  width: 100%;
}

.chip {
  padding: 12rpx 28rpx;
  border-radius: 32rpx;
  background: #f4f6f8;
  border: 2rpx solid transparent;

  &:active { opacity: 0.8; }
}

.chip-active {
  background: #eef4ff;
  border-color: $primary-color;
}

.chip-text {
  font-size: 26rpx;
  color: $text-secondary;
}

.chip-text-active {
  color: $primary-color;
  font-weight: 600;
}

/* Bool buttons */
.bool-group {
  display: flex;
  gap: 12rpx;
}

.bool-btn {
  width: 76rpx;
  height: 56rpx;
  border-radius: 28rpx;
  background: #f4f6f8;
  border: 2rpx solid transparent;
  display: flex;
  align-items: center;
  justify-content: center;

  &:active { opacity: 0.8; }
}

.bool-active {
  background: #eef4ff;
  border-color: $primary-color;
}

.bool-text {
  font-size: 26rpx;
  color: $text-secondary;
}

.bool-text-active {
  font-size: 26rpx;
  color: $primary-color;
  font-weight: 600;
}

/* Inline bool row (smoking + drinking side by side) */
.inline-bool-row {
  display: flex;
  gap: 32rpx;
}

.inline-bool-item {
  display: flex;
  align-items: center;
  gap: 16rpx;
}

/* Text input */
.text-input {
  flex: 1;
  height: 64rpx;
  background: #f8fafc;
  border: 2rpx solid transparent;
  border-radius: 16rpx;
  padding: 0 20rpx;
  font-size: 28rpx;
  color: $text-primary;
  box-sizing: border-box;

  &:focus {
    border-color: $primary-color;
    background: $white;
  }
}

/* Textarea input */
.area-input {
  width: 100%;
  min-height: 80rpx;
  background: #f8fafc;
  border: 2rpx solid transparent;
  border-radius: 16rpx;
  padding: 16rpx 20rpx;
  font-size: 28rpx;
  color: $text-primary;
  box-sizing: border-box;
  line-height: 1.6;

  &:focus {
    border-color: $primary-color;
    background: $white;
  }
}

.input-placeholder {
  color: $text-placeholder;
  font-size: 26rpx;
}

/* Picker */
.picker-box {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8rpx;
}

.picker-value {
  font-size: 28rpx;
  color: $text-primary;
}

.picker-placeholder {
  font-size: 26rpx;
  color: $text-placeholder;
}

.picker-arrow {
  font-size: 24rpx;
  color: $text-placeholder;
}

/* Metric row (height/weight/bmi) */
.metric-row {
  display: flex;
  gap: 16rpx;
  padding: 24rpx 0;
  border-bottom: 2rpx solid #f5f5f5;
}

.metric-field {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 12rpx;
}

.metric-bmi {
  flex: 0.8;
}

.input-with-unit {
  display: flex;
  align-items: center;
  height: 72rpx;
  background: #f8fafc;
  border-radius: 16rpx;
  border: 2rpx solid transparent;
  padding: 0 16rpx;

  &:focus-within {
    border-color: $primary-color;
    background: $white;
  }
}

.num-input {
  flex: 1;
  font-size: 32rpx;
  font-weight: 700;
  color: $text-primary;
  text-align: center;
}

.num-placeholder {
  color: $text-placeholder;
  font-weight: 400;
  font-size: 28rpx;
}

.input-unit {
  font-size: 22rpx;
  color: $text-placeholder;
  margin-left: 4rpx;
}

.bmi-display {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
  height: 72rpx;
  background: #f0fdf4;
  border-radius: 16rpx;
}

.bmi-value {
  font-size: 32rpx;
  font-weight: 800;
  color: #10b981;
}

.bmi-badge {
  font-size: 20rpx;
  color: #10b981;
  background: #d1fae5;
  border-radius: 12rpx;
  padding: 2rpx 12rpx;
  font-weight: 600;
}

/* Disease grid */
.disease-card {
  padding: 24rpx 28rpx;
}

.disease-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.disease-chip {
  padding: 14rpx 28rpx;
  border-radius: 32rpx;
  background: #f4f6f8;
  border: 2rpx solid transparent;

  &:active { opacity: 0.8; }
}

.disease-chip-active {
  background: #fef3c7;
  border-color: #f59e0b;
}

.disease-chip-text {
  font-size: 26rpx;
  color: $text-secondary;
}

.disease-chip-text-active {
  color: #b45309;
  font-weight: 600;
}

/* Save */
.save-area {
  padding: 24rpx 24rpx 0;
}

.save-btn {
  height: 96rpx;
  border-radius: 48rpx;
  background: linear-gradient(135deg, #1a6dfa, #4d8ffc);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8rpx 24rpx rgba(26, 109, 250, 0.3);

  &:active { opacity: 0.85; }
}

.save-btn-disabled {
  opacity: 0.5;
  pointer-events: none;
}

.save-btn-text {
  font-size: 32rpx;
  font-weight: 700;
  color: $white;
}

.bottom-space {
  height: 80rpx;
}
</style>
