<script setup lang="ts">
import { computed } from 'vue'
import { useUserStore } from '../stores/user'

const props = defineProps<{
  active: string
}>()

const userStore = useUserStore()

const patientTabs = [
  { key: 'home', text: '首页' },
  { key: 'sessions', text: '咨询' },
  { key: 'profile', text: '我的' },
]

const superAdminTabs = [
  { key: 'admin-patients', text: '患者管理' },
  { key: 'admin-doctors', text: '医生管理' },
  { key: 'admin-admins', text: '管理员' },
  { key: 'admin-profile', text: '我的' },
]

const adminTabs = [
  { key: 'admin-patients', text: '患者管理' },
  { key: 'admin-doctors', text: '医生管理' },
  { key: 'admin-profile', text: '我的' },
]

const doctorPortalTabs = [
  { key: 'doctor-consultations', text: '问诊列表' },
  { key: 'doctor-profile', text: '我的' },
]

const tabs = computed(() => {
  if (userStore.isAdmin) return userStore.isSuperAdmin ? superAdminTabs : adminTabs
  if (userStore.isDoctor) return doctorPortalTabs
  return patientTabs
})

const urlMap: Record<string, string> = {
  home: '/pages/patient-home/patient-home',
  sessions: '/pages/sessions/sessions',
  profile: '/pages/profile/profile',
  'admin-patients': '/pages/admin/patients/patients',
  'admin-doctors': '/pages/admin/doctors/doctors',
  'admin-admins': '/pages/admin/admins/admins',
  'admin-profile': '/pages/admin/profile/profile',
  'doctor-consultations': '/pages/doctor-portal/consultations/consultations',
  'doctor-profile': '/pages/doctor-portal/profile/profile',
}

function handleTabTap(key: string) {
  if (key === props.active) return
  const url = urlMap[key] || '/pages/profile/profile'
  uni.reLaunch({ url })
}
</script>

<template>
  <view class="tabbar">
    <view
      v-for="tab in tabs"
      :key="tab.key"
      :class="['tabbar-item', active === tab.key ? 'tabbar-item-active' : '']"
      @tap="handleTabTap(tab.key)"
    >
      <!-- Home icon -->
      <view v-if="tab.key === 'home'" class="tab-icon">
        <view :class="['icon-home', active === 'home' ? 'icon-active' : '']">
          <view class="home-roof" />
          <view class="home-body" />
        </view>
      </view>

      <!-- Sessions/Chat icon -->
      <view v-else-if="tab.key === 'sessions'" class="tab-icon">
        <view :class="['icon-chat', active === 'sessions' ? 'icon-active' : '']">
          <view class="chat-bubble" />
          <view class="chat-tail" />
        </view>
      </view>

      <!-- Doctor consultations icon (chat bubble) -->
      <view v-else-if="tab.key === 'doctor-consultations'" class="tab-icon">
        <view :class="['icon-chat', active === 'doctor-consultations' ? 'icon-active' : '']">
          <view class="chat-bubble" />
          <view class="chat-tail" />
        </view>
      </view>

      <!-- Doctor profile icon (same as profile) -->
      <view v-else-if="tab.key === 'doctor-profile'" class="tab-icon">
        <view :class="['icon-profile', active === 'doctor-profile' ? 'icon-active' : '']">
          <view class="profile-head" />
          <view class="profile-body" />
        </view>
      </view>

      <!-- Admin Patients icon (same as patients) -->
      <view v-else-if="tab.key === 'admin-patients'" class="tab-icon">
        <view :class="['icon-patients', active === 'admin-patients' ? 'icon-active' : '']">
          <view class="patient-head" />
          <view class="patient-body" />
          <view class="patient-head2" />
          <view class="patient-body2" />
        </view>
      </view>

      <!-- Admin Doctors icon -->
      <view v-else-if="tab.key === 'admin-doctors'" class="tab-icon">
        <view :class="['icon-doctor', active === 'admin-doctors' ? 'icon-active' : '']">
          <view class="doctor-head" />
          <view class="doctor-cross" />
        </view>
      </view>

      <!-- Admin Admins icon (shield/key shape) -->
      <view v-else-if="tab.key === 'admin-admins'" class="tab-icon">
        <view :class="['icon-admin', active === 'admin-admins' ? 'icon-active' : '']">
          <view class="admin-shield" />
          <view class="admin-check" />
        </view>
      </view>

      <!-- Admin Profile icon (same as profile) -->
      <view v-else-if="tab.key === 'admin-profile'" class="tab-icon">
        <view :class="['icon-profile', active === 'admin-profile' ? 'icon-active' : '']">
          <view class="profile-head" />
          <view class="profile-body" />
        </view>
      </view>

      <!-- Patients icon -->
      <view v-else-if="tab.key === 'patients'" class="tab-icon">
        <view :class="['icon-patients', active === 'patients' ? 'icon-active' : '']">
          <view class="patient-head" />
          <view class="patient-body" />
          <view class="patient-head2" />
          <view class="patient-body2" />
        </view>
      </view>

      <!-- Profile icon -->
      <view v-else-if="tab.key === 'profile'" class="tab-icon">
        <view :class="['icon-profile', active === 'profile' ? 'icon-active' : '']">
          <view class="profile-head" />
          <view class="profile-body" />
        </view>
      </view>

      <text :class="['tabbar-text', active === tab.key ? 'tabbar-text-active' : '']">{{ tab.text }}</text>
    </view>
  </view>
</template>

<style scoped lang="scss">
@import '../uni.scss';

$icon-inactive: #b0b0b0;
$icon-active: $primary-color;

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
  gap: 4rpx;
  padding-top: 10rpx;
}

.tab-icon {
  width: 48rpx;
  height: 48rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.tabbar-text {
  font-size: 20rpx;
  color: $icon-inactive;
  line-height: 1;
  font-weight: 400;
}

.tabbar-text-active {
  color: $icon-active;
  font-weight: 600;
}

/* ========== Home Icon ========== */
.icon-home {
  position: relative;
  width: 40rpx;
  height: 38rpx;
}

.home-roof {
  position: absolute;
  top: 2rpx;
  left: 50%;
  transform: translateX(-50%) rotate(45deg);
  width: 24rpx;
  height: 24rpx;
  border: 3rpx solid $icon-inactive;
  border-right: none;
  border-bottom: none;
}

.home-body {
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 30rpx;
  height: 18rpx;
  border: 3rpx solid $icon-inactive;
  border-top: none;
  border-radius: 0 0 4rpx 4rpx;
}

.icon-home.icon-active {
  .home-roof {
    border-color: $icon-active;
  }
  .home-body {
    border-color: $icon-active;
    background: rgba($icon-active, 0.1);
  }
}

/* ========== Chat Icon ========== */
.icon-chat {
  position: relative;
  width: 40rpx;
  height: 38rpx;
}

.chat-bubble {
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 36rpx;
  height: 28rpx;
  border: 3rpx solid $icon-inactive;
  border-radius: 16rpx 16rpx 16rpx 4rpx;
}

.chat-tail {
  display: none;
}

.icon-chat.icon-active {
  .chat-bubble {
    border-color: $icon-active;
    background: rgba($icon-active, 0.1);
  }
}

/* ========== Patients Icon ========== */
.icon-patients {
  position: relative;
  width: 44rpx;
  height: 36rpx;
}

.patient-head {
  position: absolute;
  top: 0;
  left: 10rpx;
  width: 14rpx;
  height: 14rpx;
  border: 3rpx solid $icon-inactive;
  border-radius: 50%;
}

.patient-body {
  position: absolute;
  bottom: 0;
  left: 4rpx;
  width: 26rpx;
  height: 14rpx;
  border: 3rpx solid $icon-inactive;
  border-radius: 14rpx 14rpx 0 0;
  border-bottom: none;
}

.patient-head2 {
  position: absolute;
  top: 2rpx;
  right: 6rpx;
  width: 12rpx;
  height: 12rpx;
  border: 3rpx solid $icon-inactive;
  border-radius: 50%;
}

.patient-body2 {
  position: absolute;
  bottom: 0;
  right: 2rpx;
  width: 22rpx;
  height: 12rpx;
  border: 3rpx solid $icon-inactive;
  border-radius: 12rpx 12rpx 0 0;
  border-bottom: none;
}

.icon-patients.icon-active {
  .patient-head, .patient-body, .patient-head2, .patient-body2 {
    border-color: $icon-active;
  }
  .patient-body, .patient-body2 {
    background: rgba($icon-active, 0.1);
  }
}

/* ========== Doctor Icon ========== */
.icon-doctor {
  position: relative;
  width: 40rpx;
  height: 40rpx;
}

.doctor-head {
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 16rpx;
  height: 16rpx;
  border: 3rpx solid $icon-inactive;
  border-radius: 50%;
}

.doctor-cross {
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 20rpx;
  height: 16rpx;
  border: 3rpx solid $icon-inactive;
  border-radius: 4rpx 4rpx 0 0;
  border-bottom: none;
}

.icon-doctor.icon-active {
  .doctor-head {
    border-color: $icon-active;
    background: rgba($icon-active, 0.15);
  }
  .doctor-cross {
    border-color: $icon-active;
    background: rgba($icon-active, 0.1);
  }
}

/* ========== Admin Icon (shield) ========== */
.icon-admin {
  position: relative;
  width: 36rpx;
  height: 40rpx;
}

.admin-shield {
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 28rpx;
  height: 34rpx;
  border: 3rpx solid $icon-inactive;
  border-radius: 4rpx 4rpx 14rpx 14rpx;
}

.admin-check {
  position: absolute;
  top: 12rpx;
  left: 50%;
  transform: translateX(-50%) rotate(45deg);
  width: 8rpx;
  height: 14rpx;
  border-bottom: 3rpx solid $icon-inactive;
  border-right: 3rpx solid $icon-inactive;
}

.icon-admin.icon-active {
  .admin-shield {
    border-color: $icon-active;
    background: rgba($icon-active, 0.1);
  }
  .admin-check {
    border-color: $icon-active;
  }
}

/* ========== Profile Icon ========== */
.icon-profile {
  position: relative;
  width: 36rpx;
  height: 38rpx;
}

.profile-head {
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 16rpx;
  height: 16rpx;
  border: 3rpx solid $icon-inactive;
  border-radius: 50%;
}

.profile-body {
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 32rpx;
  height: 16rpx;
  border: 3rpx solid $icon-inactive;
  border-radius: 16rpx 16rpx 0 0;
  border-bottom: none;
}

.icon-profile.icon-active {
  .profile-head {
    border-color: $icon-active;
    background: rgba($icon-active, 0.15);
  }
  .profile-body {
    border-color: $icon-active;
    background: rgba($icon-active, 0.1);
  }
}
</style>
