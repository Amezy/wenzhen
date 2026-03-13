<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useHealthProfileStore } from '../../stores/health-profile'
import type { HealthProfileUpdateRequest } from '../../types/health-profile'

const healthStore = useHealthProfileStore()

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
const height = ref('')
const weight = ref('')
const bloodType = ref('')
const selectedDiseases = ref<string[]>([])
const allergies = ref('')
const currentMedications = ref('')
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
    height.value = p.height ? String(p.height) : ''
    weight.value = p.weight ? String(p.weight) : ''
    bloodType.value = p.blood_type || ''
    selectedDiseases.value = parseDiseases(p.chronic_diseases)
    allergies.value = p.allergies || ''
    currentMedications.value = p.current_medications || ''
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
  if (height.value) data.height = parseFloat(height.value)
  if (weight.value) data.weight = parseFloat(weight.value)
  if (bloodType.value) data.blood_type = bloodType.value
  if (selectedDiseases.value.length) data.chronic_diseases = JSON.stringify(selectedDiseases.value)
  if (allergies.value) data.allergies = allergies.value
  if (currentMedications.value) data.current_medications = currentMedications.value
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
  <view class="page">
    <scroll-view class="scroll" scroll-y>
      <!-- Gender section -->
      <view class="section">
        <text class="section-title">基本信息</text>
        <view class="form-card">
          <view class="form-row last">
            <text class="form-label">性别</text>
            <view class="option-chips">
              <view
                v-for="opt in GENDER_OPTIONS"
                :key="opt"
                :class="['option-chip', gender === opt ? 'option-chip-active' : '']"
                @tap="gender = opt"
              >
                <text :class="['option-chip-text', gender === opt ? 'option-chip-text-active' : '']">{{ opt }}</text>
              </view>
            </view>
          </view>
        </view>
      </view>

      <!-- Body metrics section -->
      <view class="section">
        <text class="section-title">体型数据</text>
        <view class="form-card">
          <view class="form-row">
            <text class="form-label">身高 (cm)</text>
            <input
              class="form-input"
              v-model="height"
              type="digit"
              placeholder="如：170"
              placeholder-class="input-placeholder"
            />
          </view>
          <view class="form-row">
            <text class="form-label">体重 (kg)</text>
            <input
              class="form-input"
              v-model="weight"
              type="digit"
              placeholder="如：65"
              placeholder-class="input-placeholder"
            />
          </view>
          <view class="form-row">
            <text class="form-label">BMI（自动计算）</text>
            <text class="form-value-computed">{{ bmi || '--' }}</text>
          </view>
          <view class="form-row last">
            <text class="form-label">血型</text>
            <view class="option-chips">
              <view
                v-for="opt in BLOOD_TYPE_OPTIONS"
                :key="opt"
                :class="['option-chip', bloodType === opt ? 'option-chip-active' : '']"
                @tap="bloodType = opt"
              >
                <text :class="['option-chip-text', bloodType === opt ? 'option-chip-text-active' : '']">{{ opt }}</text>
              </view>
            </view>
          </view>
        </view>
      </view>

      <!-- Chronic diseases -->
      <view class="section">
        <text class="section-title">慢性疾病（可多选）</text>
        <view class="disease-grid">
          <view
            v-for="disease in CHRONIC_DISEASE_OPTIONS"
            :key="disease"
            :class="['disease-chip', selectedDiseases.includes(disease) ? 'disease-chip-active' : '']"
            @tap="toggleDisease(disease)"
          >
            <text :class="['disease-chip-text', selectedDiseases.includes(disease) ? 'disease-chip-text-active' : '']">
              {{ disease }}
            </text>
          </view>
        </view>
      </view>

      <!-- Medical info section -->
      <view class="section">
        <text class="section-title">健康与就医资料</text>
        <view class="form-card">
          <view class="form-row">
            <text class="form-label">过敏史</text>
            <input
              class="form-input"
              v-model="allergies"
              placeholder="如：青霉素过敏"
              placeholder-class="input-placeholder"
            />
          </view>
          <view class="form-row">
            <text class="form-label">当前用药</text>
            <input
              class="form-input"
              v-model="currentMedications"
              placeholder="如：二甲双胍、硝苯地平"
              placeholder-class="input-placeholder"
            />
          </view>
          <view class="form-row textarea-row">
            <text class="form-label">就医历史</text>
            <textarea
              class="form-textarea"
              v-model="medicalHistory"
              placeholder="如：2023年住院治疗高血压"
              placeholder-class="input-placeholder"
              :auto-height="true"
              :maxlength="500"
            />
          </view>
          <view class="form-row textarea-row last">
            <text class="form-label">近期检查报告</text>
            <textarea
              class="form-textarea"
              v-model="recentReports"
              placeholder="如：血常规正常，血糖偏高"
              placeholder-class="input-placeholder"
              :auto-height="true"
              :maxlength="500"
            />
          </view>
        </view>
      </view>

      <!-- Lifestyle -->
      <view class="section">
        <text class="section-title">生活信息</text>
        <view class="form-card">
          <view class="form-row exercise-row">
            <text class="form-label">运动频率</text>
            <view class="option-chips">
              <view
                v-for="opt in EXERCISE_OPTIONS"
                :key="opt"
                :class="['option-chip', exerciseFrequency === opt ? 'option-chip-active' : '']"
                @tap="exerciseFrequency = opt"
              >
                <text :class="['option-chip-text', exerciseFrequency === opt ? 'option-chip-text-active' : '']">{{ opt }}</text>
              </view>
            </view>
          </view>
          <view class="form-row exercise-row">
            <text class="form-label">睡眠质量</text>
            <view class="option-chips">
              <view
                v-for="opt in SLEEP_OPTIONS"
                :key="opt"
                :class="['option-chip', sleepQuality === opt ? 'option-chip-active' : '']"
                @tap="sleepQuality = opt"
              >
                <text :class="['option-chip-text', sleepQuality === opt ? 'option-chip-text-active' : '']">{{ opt }}</text>
              </view>
            </view>
          </view>
          <view class="form-row">
            <text class="form-label">饮食习惯</text>
            <input
              class="form-input"
              v-model="dietHabits"
              placeholder="如：低盐低脂饮食"
              placeholder-class="input-placeholder"
            />
          </view>
          <view class="form-row">
            <text class="form-label">吸烟</text>
            <view class="bool-chips">
              <view :class="['bool-chip', smoking === true ? 'bool-chip-active' : '']" @tap="smoking = true">
                <text :class="smoking === true ? 'bool-chip-text-active' : 'bool-chip-text'">是</text>
              </view>
              <view :class="['bool-chip', smoking === false ? 'bool-chip-active' : '']" @tap="smoking = false">
                <text :class="smoking === false ? 'bool-chip-text-active' : 'bool-chip-text'">否</text>
              </view>
            </view>
          </view>
          <view class="form-row">
            <text class="form-label">饮酒</text>
            <view class="bool-chips">
              <view :class="['bool-chip', drinking === true ? 'bool-chip-active' : '']" @tap="drinking = true">
                <text :class="drinking === true ? 'bool-chip-text-active' : 'bool-chip-text'">是</text>
              </view>
              <view :class="['bool-chip', drinking === false ? 'bool-chip-active' : '']" @tap="drinking = false">
                <text :class="drinking === false ? 'bool-chip-text-active' : 'bool-chip-text'">否</text>
              </view>
            </view>
          </view>
          <view class="form-row textarea-row last">
            <text class="form-label">其他备注</text>
            <textarea
              class="form-textarea"
              v-model="notes"
              placeholder="其他需要说明的健康信息"
              placeholder-class="input-placeholder"
              :auto-height="true"
              :maxlength="500"
            />
          </view>
        </view>
      </view>

      <!-- Save button -->
      <view class="section">
        <button
          class="save-btn"
          :loading="saving"
          :disabled="saving"
          @tap="handleSave"
        >
          <text class="save-btn-text">{{ saving ? '保存中...' : '保存' }}</text>
        </button>
      </view>

      <view class="bottom-space" />
    </scroll-view>
  </view>
</template>

<style scoped lang="scss">
@import '../../uni.scss';

.page {
  min-height: 100vh;
  background: $bg-color;
}

.scroll {
  height: 100vh;
}

.section {
  padding: 0 24rpx;
  margin-bottom: 16rpx;
}

.section-title {
  font-size: $font-size-sm;
  color: $text-placeholder;
  padding: 16rpx 8rpx 12rpx;
  display: block;
}

.form-card {
  background: $white;
  border-radius: $radius-lg;
  overflow: hidden;
  box-shadow: $shadow-sm;
}

.form-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24rpx 28rpx;
  border-bottom: 2rpx solid $border-color;
  gap: 16rpx;

  &.last {
    border-bottom: none;
  }

  &.exercise-row, &.textarea-row {
    flex-direction: column;
    align-items: flex-start;
    gap: 12rpx;
  }
}

.form-label {
  font-size: $font-size-base;
  color: $text-secondary;
  flex-shrink: 0;
  min-width: 160rpx;
}

.form-input {
  flex: 1;
  font-size: $font-size-base;
  color: $text-primary;
  text-align: right;
  min-height: 40rpx;
}

.form-textarea {
  width: 100%;
  font-size: $font-size-base;
  color: $text-primary;
  min-height: 80rpx;
  line-height: 1.6;
}

.input-placeholder {
  color: $text-placeholder;
  font-size: $font-size-sm;
}

.form-value-computed {
  font-size: $font-size-base;
  color: $primary-color;
  font-weight: bold;
}

.disease-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
  background: $white;
  border-radius: $radius-lg;
  padding: 24rpx;
  box-shadow: $shadow-sm;
}

.disease-chip {
  padding: 12rpx 24rpx;
  border-radius: 32rpx;
  background: $bg-color;
  border: 2rpx solid $border-color;
}

.disease-chip-active {
  background: #e8f3ff;
  border-color: $primary-color;
}

.disease-chip-text {
  font-size: $font-size-sm;
  color: $text-secondary;
}

.disease-chip-text-active {
  color: $primary-color;
}

.option-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
  width: 100%;
}

.option-chip {
  padding: 10rpx 20rpx;
  border-radius: 24rpx;
  background: $bg-color;
  border: 2rpx solid $border-color;
}

.option-chip-active {
  background: #e8f3ff;
  border-color: $primary-color;
}

.option-chip-text {
  font-size: $font-size-sm;
  color: $text-secondary;
}

.option-chip-text-active {
  color: $primary-color;
}

.bool-chips {
  display: flex;
  gap: 16rpx;
}

.bool-chip {
  width: 80rpx;
  height: 56rpx;
  border-radius: 28rpx;
  background: $bg-color;
  border: 2rpx solid $border-color;
  display: flex;
  align-items: center;
  justify-content: center;
}

.bool-chip-active {
  background: #e8f3ff;
  border-color: $primary-color;
}

.bool-chip-text {
  font-size: $font-size-base;
  color: $text-secondary;
}

.bool-chip-text-active {
  font-size: $font-size-base;
  color: $primary-color;
  font-weight: bold;
}

.save-btn {
  width: 100%;
  height: 96rpx;
  border-radius: 48rpx;
  background: $primary-color;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
  box-shadow: $shadow-base;
  margin-top: 16rpx;
}

.save-btn::after {
  border: none;
}

.save-btn-text {
  font-size: $font-size-lg;
  font-weight: bold;
  color: $white;
}

.bottom-space {
  height: 80rpx;
}
</style>
