<script setup lang="ts">
import { computed } from 'vue'
import { useUserStore } from '../stores/user'
import SvgIcon from './SvgIcon.vue'

const props = defineProps<{
  active: string
}>()

const userStore = useUserStore()

const patientTabs = [
  { key: 'home', text: '首页', icon: 'house' },
  { key: 'sessions', text: 'AI助理', icon: 'message-square' },
  { key: 'profile', text: '我的', icon: 'user' },
]

const doctorPortalTabs = [
  { key: 'doctor-consultations', text: '问诊列表', icon: 'message-circle' },
  { key: 'doctor-articles', text: '科普文章', icon: 'file-text' },
  { key: 'doctor-profile', text: '我的', icon: 'user' },
]

const tabs = computed(() => {
  if (props.active.startsWith('doctor-')) return doctorPortalTabs
  return patientTabs
})

const urlMap: Record<string, string> = {
  home: '/pages/patient-home/patient-home',
  sessions: '/pages/sessions/sessions',
  profile: '/pages/profile/profile',
  'doctor-consultations': '/pages/doctor-portal/consultations/consultations',
  'doctor-articles': '/pages/doctor-portal/articles/articles',
  'doctor-profile': '/pages/doctor-portal/profile/profile',
}

function handleTabTap(key: string) {
  if (key === props.active) return
  const url = urlMap[key] || '/pages/profile/profile'
  uni.reLaunch({ url })
}

const isPatientCare = computed(() => {
  return userStore.careMode && !props.active.startsWith('doctor-')
})

function getIconColor(key: string) {
  return props.active === key ? '#1a6dfa' : '#b0b0b0'
}
</script>

<template>
  <view :class="['tabbar', { 'tabbar-care': isPatientCare }]">
    <view
      v-for="tab in tabs"
      :key="tab.key"
      :class="['tabbar-item', active === tab.key ? 'tabbar-item-active' : '']"
      @tap="handleTabTap(tab.key)"
    >
      <SvgIcon :name="tab.icon" :size="isPatientCare ? 28 : 22" :color="getIconColor(tab.key)" />
      <text :class="['tabbar-text', active === tab.key ? 'tabbar-text-active' : '']">{{ tab.text }}</text>
    </view>
  </view>
</template>

<style scoped lang="scss">

.tabbar {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  height: calc(100rpx + env(safe-area-inset-bottom));
  padding-bottom: env(safe-area-inset-bottom);
  background: $white;
  border-top: 2rpx solid $border-color;
  display: flex;
  flex-direction: row;
  align-items: stretch;
  z-index: 1000;
  box-shadow: 0 -2rpx 12rpx rgba(0, 0, 0, 0.05);
}

.tabbar-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6rpx;
  padding-top: 10rpx;
}

.tabbar-text {
  font-size: 20rpx;
  color: #b0b0b0;
  line-height: 1;
  font-weight: 400;
}

.tabbar-text-active {
  color: $primary-color;
  font-weight: 600;
}

.tabbar-care {
  .tabbar-text {
    font-size: 28rpx;
  }
}
</style>
