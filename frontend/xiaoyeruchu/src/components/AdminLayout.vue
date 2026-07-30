<script setup lang="ts">
import { computed } from 'vue'
import { useUserStore } from '../stores/user'

const props = defineProps<{
  active?: string
  title?: string
}>()

const userStore = useUserStore()

const navItems = computed(() => {
  const items = [
    { key: 'dashboard', label: '数据概览' },
    { key: 'patients', label: '患者管理' },
    { key: 'doctors', label: '医生管理' },
    { key: 'articles', label: '文章管理' },
    { key: 'questions', label: '推荐问题' },
    { key: 'feedback', label: '问题反馈' },
  ]
  if (userStore.isSuperAdmin) {
    items.push({ key: 'llm-config', label: '模型配置' })
    items.push({ key: 'admins', label: '管理员管理' })
  }
  return items
})

const urlMap: Record<string, string> = {
  dashboard: '/pages/admin/dashboard/dashboard',
  patients: '/pages/admin/patients/patients',
  doctors: '/pages/admin/doctors/doctors',
  articles: '/pages/admin/articles/articles',
  questions: '/pages/admin/questions/questions',
  feedback: '/pages/admin/feedback/feedback',
  'llm-config': '/pages/admin/llm-config/llm-config',
  admins: '/pages/admin/admins/admins',
}

function handleNavTap(key: string) {
  if (key === props.active) return
  uni.reLaunch({ url: urlMap[key] })
}

function handleLogout() {
  uni.showModal({
    title: '确认退出',
    content: '确定要退出登录吗？',
    success: (res) => {
      if (res.confirm) {
        userStore.logout()
      }
    },
  })
}
</script>

<template>
  <view class="admin-layout">
    <!-- Sidebar -->
    <view class="sidebar">
      <view class="sidebar-logo">
        <text class="sidebar-logo-text">智益康管理端</text>
      </view>

      <view class="sidebar-nav">
        <view
          v-for="item in navItems"
          :key="item.key"
          class="nav-item"
          :class="{ 'nav-item--active': active === item.key }"
          @tap="handleNavTap(item.key)"
        >
          <view class="nav-item-indicator" />
          <text class="nav-item-label">{{ item.label }}</text>
        </view>
      </view>

      <view class="sidebar-footer">
        <view class="logout-btn" @tap="handleLogout">
          <text class="logout-btn-text">退出登录</text>
        </view>
      </view>
    </view>

    <!-- Main area: header + content -->
    <view class="main">
      <view class="header">
        <text class="header-title">{{ title }}</text>
        <view class="header-user">
          <view class="header-user-avatar">
            <text class="header-user-avatar-text">
              {{ userStore.userInfo?.nickname?.charAt(0) || userStore.userInfo?.username?.charAt(0) || 'A' }}
            </text>
          </view>
          <text class="header-user-name">
            {{ userStore.userInfo?.nickname || userStore.userInfo?.username || '管理员' }}
          </text>
        </view>
      </view>

      <view class="content">
        <slot />
      </view>
    </view>
  </view>
</template>

<style scoped lang="scss">

.admin-layout {
  display: flex;
  flex-direction: row;
  width: 100%;
  min-height: 100vh;
  background-color: $bg-color;
}

/* ── Sidebar ───────────────────────────────────────── */
.sidebar {
  position: fixed;
  top: 0;
  left: 0;
  width: 220px;
  height: 100vh;
  background-color: #1e293b;
  display: flex;
  flex-direction: column;
  z-index: 100;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.15);
}

.sidebar-logo {
  padding: 24px 20px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.sidebar-logo-text {
  font-size: 16px;
  font-weight: 700;
  color: #f1f5f9;
  letter-spacing: 0.5px;
}

.sidebar-nav {
  flex: 1;
  padding: 12px 0;
  overflow-y: auto;
}

.nav-item {
  display: flex;
  flex-direction: row;
  align-items: center;
  padding: 0 20px;
  height: 48px;
  cursor: pointer;
  position: relative;
  transition: background-color 0.15s ease;

  &:active {
    background-color: rgba(255, 255, 255, 0.06);
  }
}

.nav-item--active {
  background-color: rgba(59, 130, 246, 0.15);

  .nav-item-indicator {
    background-color: #3b82f6;
  }

  .nav-item-label {
    color: #93c5fd;
    font-weight: 600;
  }

  &::before {
    content: '';
    position: absolute;
    left: 0;
    top: 50%;
    transform: translateY(-50%);
    width: 3px;
    height: 28px;
    background-color: #3b82f6;
    border-radius: 0 2px 2px 0;
  }
}

.nav-item-indicator {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background-color: #475569;
  margin-right: 12px;
  flex-shrink: 0;
  transition: background-color 0.15s ease;
}

.nav-item-label {
  font-size: 14px;
  color: #94a3b8;
  transition: color 0.15s ease;
}

.nav-item:not(.nav-item--active):hover {
  background-color: rgba(255, 255, 255, 0.04);

  .nav-item-label {
    color: #cbd5e1;
  }
}

.sidebar-footer {
  padding: 16px 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.logout-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 40px;
  border-radius: 8px;
  border: 1px solid rgba(239, 68, 68, 0.4);
  cursor: pointer;
  transition: background-color 0.15s ease, border-color 0.15s ease;

  &:active {
    background-color: rgba(239, 68, 68, 0.15);
    border-color: rgba(239, 68, 68, 0.7);
  }
}

.logout-btn-text {
  font-size: 13px;
  color: #f87171;
}

/* ── Main area ─────────────────────────────────────── */
.main {
  margin-left: 220px;
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

/* ── Header ────────────────────────────────────────── */
.header {
  height: 56px;
  background-color: #ffffff;
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
  position: sticky;
  top: 0;
  z-index: 50;
}

.header-title {
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
}

.header-user {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 10px;
}

.header-user-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background-color: #3b82f6;
  display: flex;
  align-items: center;
  justify-content: center;
}

.header-user-avatar-text {
  font-size: 13px;
  font-weight: 600;
  color: #ffffff;
  text-transform: uppercase;
}

.header-user-name {
  font-size: 14px;
  color: #475569;
}

/* ── Content ───────────────────────────────────────── */
.content {
  flex: 1;
  background-color: $bg-color;
  padding: 24px;
  min-height: calc(100vh - 56px);
}
</style>
