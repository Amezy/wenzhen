<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useUserStore } from '../../../stores/user'
import { getAdmins, createAdmin, deleteAdmin } from '../../../api/admin'
import AdminLayout from '../../../components/AdminLayout.vue'

const userStore = useUserStore()
const admins = ref<any[]>([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const pageSize = 20

// Add admin modal
const showAddModal = ref(false)
const newUsername = ref('')
const newPassword = ref('')
const newNickname = ref('')
const submitting = ref(false)

onMounted(() => {
  if (!userStore.isSuperAdmin) {
    uni.reLaunch({ url: '/pages/admin/patients/patients' })
    return
  }
  fetchAdmins()
})

async function fetchAdmins(reset = true) {
  if (reset) page.value = 1
  loading.value = true
  try {
    const res = await getAdmins(page.value, pageSize)
    admins.value = res.items
    total.value = res.total
  } catch (err: any) {
    uni.showToast({ title: err.message || '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function openAddModal() {
  newUsername.value = ''
  newPassword.value = ''
  newNickname.value = ''
  showAddModal.value = true
}

async function handleCreateAdmin() {
  if (!newUsername.value.trim() || !newPassword.value.trim()) {
    uni.showToast({ title: '请输入用户名和密码', icon: 'none' })
    return
  }
  submitting.value = true
  try {
    await createAdmin({
      username: newUsername.value.trim(),
      password: newPassword.value.trim(),
      nickname: newNickname.value.trim() || undefined,
    })
    uni.showToast({ title: '添加成功', icon: 'success' })
    showAddModal.value = false
    fetchAdmins()
  } catch (err: any) {
    uni.showToast({ title: err.message || '添加失败', icon: 'none' })
  } finally {
    submitting.value = false
  }
}

function handleDeleteAdmin(admin: any) {
  if (admin.is_super_admin) {
    uni.showToast({ title: '不能删除超级管理员', icon: 'none' })
    return
  }
  uni.showModal({
    title: '确认删除',
    content: `确定要删除管理员「${admin.nickname}」吗？`,
    success: async (res) => {
      if (res.confirm) {
        try {
          await deleteAdmin(admin.id)
          uni.showToast({ title: '已删除', icon: 'success' })
          fetchAdmins()
        } catch (err: any) {
          uni.showToast({ title: err.message || '删除失败', icon: 'none' })
        }
      }
    },
  })
}
</script>

<template>
  <AdminLayout active="admins" title="管理员管理">
    <view class="page">
    <!-- Header -->
    <view class="header">
      <view class="header-row">
        <text class="header-title">管理员列表</text>
        <view class="add-btn" @tap="openAddModal">
          <text class="add-btn-text">+ 添加管理员</text>
        </view>
      </view>
      <text class="header-count">共 {{ total }} 位管理员</text>
    </view>

    <!-- Admin list -->
    <view class="list">
      <view v-if="loading && admins.length === 0" class="loading-text">
        <text>加载中...</text>
      </view>
      <view v-for="admin in admins" :key="admin.id" class="admin-card">
        <view class="admin-info">
          <view class="admin-name-row">
            <text class="admin-nickname">{{ admin.nickname }}</text>
            <view v-if="admin.is_super_admin" class="badge super-badge">
              <text class="badge-text">超级管理员</text>
            </view>
            <view v-else class="badge normal-badge">
              <text class="badge-text">普通管理员</text>
            </view>
          </view>
          <text class="admin-username">账号：{{ admin.username || '-' }}</text>
        </view>
        <view v-if="!admin.is_super_admin" class="delete-btn" @tap="handleDeleteAdmin(admin)">
          <text class="delete-btn-text">删除</text>
        </view>
      </view>
      <view v-if="!loading && admins.length === 0" class="empty">
        <text class="empty-text">暂无管理员</text>
      </view>
    </view>

    <!-- Add admin modal -->
    <view v-if="showAddModal" class="modal-mask" @tap.self="showAddModal = false">
      <view class="modal-card">
        <view class="modal-header">
          <text class="modal-title">添加管理员</text>
          <view class="modal-close" @tap="showAddModal = false">
            <text class="modal-close-icon">&times;</text>
          </view>
        </view>
        <view class="modal-body">
          <view class="form-group">
            <text class="form-label">用户名 *</text>
            <input
              class="form-input"
              v-model="newUsername"
              placeholder="请输入登录账号"
              placeholder-class="input-placeholder"
            />
          </view>
          <view class="form-group">
            <text class="form-label">登录密码 *</text>
            <input
              class="form-input"
              v-model="newPassword"
              password
              placeholder="请输入登录密码"
              placeholder-class="input-placeholder"
            />
          </view>
          <view class="form-group">
            <text class="form-label">昵称（可选）</text>
            <input
              class="form-input"
              v-model="newNickname"
              placeholder="请输入显示昵称"
              placeholder-class="input-placeholder"
            />
          </view>
        </view>
        <view class="modal-footer">
          <view class="modal-cancel" @tap="showAddModal = false">
            <text class="modal-cancel-text">取消</text>
          </view>
          <view
            :class="['modal-confirm', submitting ? 'modal-confirm-disabled' : '']"
            @tap="handleCreateAdmin"
          >
            <text class="modal-confirm-text">{{ submitting ? '添加中...' : '确认添加' }}</text>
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

.header {
  background: $white;
  padding: 32rpx;
  margin-bottom: 16rpx;
}

.header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8rpx;
}

.header-title {
  font-size: 36rpx;
  font-weight: bold;
  color: $text-primary;
}

.header-count {
  font-size: $font-size-sm;
  color: $text-secondary;
}

.add-btn {
  background: $primary-color;
  padding: 12rpx 24rpx;
  border-radius: $radius-base;
}

.add-btn-text {
  font-size: $font-size-sm;
  color: $white;
  font-weight: 500;
}

.list {
  padding: 0 24rpx;
}

.admin-card {
  background: $white;
  border-radius: $radius-lg;
  padding: 28rpx 32rpx;
  margin-bottom: 16rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: $shadow-sm;
}

.admin-info {
  flex: 1;
}

.admin-name-row {
  display: flex;
  align-items: center;
  gap: 12rpx;
  margin-bottom: 8rpx;
}

.admin-nickname {
  font-size: $font-size-lg;
  font-weight: 600;
  color: $text-primary;
}

.badge {
  padding: 4rpx 12rpx;
  border-radius: 20rpx;
}

.super-badge {
  background: #fff3e0;
}

.super-badge .badge-text {
  color: #e65100;
  font-size: $font-size-xs;
  font-weight: 500;
}

.normal-badge {
  background: #e3f2fd;
}

.normal-badge .badge-text {
  color: #1565c0;
  font-size: $font-size-xs;
  font-weight: 500;
}

.admin-username {
  font-size: $font-size-sm;
  color: $text-secondary;
}

.delete-btn {
  padding: 12rpx 24rpx;
  border-radius: $radius-base;
  background: #fff5f5;
}

.delete-btn-text {
  font-size: $font-size-sm;
  color: #e53935;
  font-weight: 500;
}

.empty {
  padding: 120rpx 0;
  text-align: center;
}

.empty-text {
  font-size: $font-size-base;
  color: $text-placeholder;
}

.loading-text {
  padding: 80rpx 0;
  text-align: center;
  color: $text-secondary;
}

/* Modal */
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
  width: 480px;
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
  transition: background 0.15s;

  &:hover {
    background: $bg-color;
  }
}

.modal-close-icon {
  font-size: 20px;
  color: #999;
  line-height: 1;
}

.modal-body {
  padding: 24px;
}

.form-group {
  margin-bottom: 20px;

  &:last-child {
    margin-bottom: 0;
  }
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
  transition: background 0.15s;

  &:hover {
    background: #e8eaed;
  }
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
  transition: opacity 0.15s;

  &:hover {
    opacity: 0.9;
  }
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
