<script setup lang="ts">
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import AdminLayout from '../../../components/AdminLayout.vue'
import { useUserStore } from '../../../stores/user'
import { getDoctors, authorizeDoctor, revokeDoctor, uploadDoctorPhoto } from '../../../api/admin'
import { API_BASE_URL } from '../../../utils/constants'

const userStore = useUserStore()

interface DoctorItem {
  id: number
  user_id: number
  nickname: string
  avatar_url?: string
  specialty?: string
  introduction?: string
  is_active: boolean
  created_at: string
}

const doctors = ref<DoctorItem[]>([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const hasMore = ref(true)
const PAGE_SIZE = 20

const showAddModal = ref(false)
const addForm = ref({ openid: '', nickname: '', specialty: '', introduction: '', photoPath: '' })
const addLoading = ref(false)

onShow(async () => {
  if (!userStore.isLoggedIn || !userStore.isAdmin) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  await loadDoctors(true)
})

async function loadDoctors(reset = true) {
  if (reset) {
    page.value = 1
    hasMore.value = true
  }
  if (!hasMore.value) return

  loading.value = true
  try {
    const res = await getDoctors(page.value, PAGE_SIZE)
    if (reset) {
      doctors.value = res.items
    } else {
      doctors.value = [...doctors.value, ...res.items]
    }
    total.value = res.total
    hasMore.value = doctors.value.length < res.total
    page.value++
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

async function loadMore() {
  await loadDoctors(false)
}

function openAddModal() {
  addForm.value = { openid: '', nickname: '', specialty: '', introduction: '', photoPath: '' }
  showAddModal.value = true
}

function chooseAddPhoto() {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album', 'camera'],
    success: (res) => {
      addForm.value.photoPath = res.tempFilePaths[0]
    },
  })
}

function chooseDoctorPhoto(doctor: DoctorItem) {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album', 'camera'],
    success: async (res) => {
      try {
        const { avatar_url } = await uploadDoctorPhoto(doctor.id, res.tempFilePaths[0])
        doctor.avatar_url = API_BASE_URL + avatar_url
        uni.showToast({ title: '照片已更新', icon: 'success' })
      } catch {
        uni.showToast({ title: '上传失败', icon: 'none' })
      }
    },
  })
}

function getPhotoUrl(url?: string) {
  if (!url) return ''
  if (url.startsWith('http')) return url
  return API_BASE_URL + url
}

function closeAddModal() {
  showAddModal.value = false
}

async function handleAddDoctor() {
  if (!addForm.value.openid.trim() || !addForm.value.nickname.trim()) {
    uni.showToast({ title: '请填写OpenID和昵称', icon: 'none' })
    return
  }
  if (addLoading.value) return
  addLoading.value = true
  try {
    const result = await authorizeDoctor({
      openid: addForm.value.openid.trim(),
      nickname: addForm.value.nickname.trim(),
      specialty: addForm.value.specialty.trim() || undefined,
      introduction: addForm.value.introduction.trim() || undefined,
    })
    // Upload photo if selected
    if (addForm.value.photoPath && result.id) {
      try {
        await uploadDoctorPhoto(result.id, addForm.value.photoPath)
      } catch {
        // Photo upload failed but doctor was created
      }
    }
    uni.showToast({ title: '授权成功', icon: 'success' })
    closeAddModal()
    await loadDoctors(true)
  } catch (err: any) {
    uni.showToast({ title: err.message || '授权失败', icon: 'none' })
  } finally {
    addLoading.value = false
  }
}

function confirmRevoke(doctor: DoctorItem) {
  uni.showModal({
    title: '撤销授权',
    content: `确定要撤销 ${doctor.nickname} 的医生权限吗？`,
    confirmText: '撤销',
    confirmColor: '#ee0a24',
    success: async (res) => {
      if (res.confirm) {
        await handleRevoke(doctor)
      }
    },
  })
}

async function handleRevoke(doctor: DoctorItem) {
  try {
    await revokeDoctor(doctor.id)
    uni.showToast({ title: '已撤销', icon: 'success' })
    await loadDoctors(true)
  } catch (err: any) {
    uni.showToast({ title: err.message || '操作失败', icon: 'none' })
  }
}

function formatTime(timeStr?: string) {
  if (!timeStr) return '--'
  const normalized = /[Zz]$/.test(timeStr) || /[+-]\d{2}:\d{2}$/.test(timeStr) ? timeStr : timeStr + 'Z'
  const d = new Date(normalized)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

function getInitial(name: string) {
  return name ? name.slice(0, 1) : '医'
}
</script>

<template>
  <AdminLayout active="doctors" title="医生管理">
    <view class="page">
    <!-- Header bar -->
    <view class="header-bar">
      <text class="header-title">医生列表</text>
      <view class="add-btn" @tap="openAddModal">
        <text class="add-btn-text">+ 授权医生</text>
      </view>
    </view>

    <!-- Loading -->
    <view v-if="loading && doctors.length === 0" class="loading-state">
      <view class="loading-wrap">
        <view class="loading-spinner" />
        <text class="loading-text">加载中...</text>
      </view>
    </view>

    <!-- Empty state -->
    <view v-else-if="!loading && doctors.length === 0" class="empty-state">
      <text class="empty-icon">&#x1F468;&#x200D;&#x2695;&#xFE0F;</text>
      <text class="empty-title">暂无授权医生</text>
      <text class="empty-desc">点击右上角"授权医生"添加</text>
    </view>

    <!-- Doctor list -->
    <scroll-view
      v-else
      class="doctor-list"
      scroll-y
      @scrolltolower="loadMore"
    >
      <view class="list-header">
        <text class="list-header-text">共 {{ total }} 位医生</text>
      </view>

      <view
        v-for="doctor in doctors"
        :key="doctor.id"
        class="doctor-card"
      >
        <!-- Avatar (clickable to change photo) -->
        <view class="avatar-wrap" @tap="chooseDoctorPhoto(doctor)">
          <image
            v-if="doctor.avatar_url"
            class="avatar-img"
            :src="getPhotoUrl(doctor.avatar_url)"
            mode="aspectFill"
          />
          <view v-else class="avatar-placeholder">
            <text class="avatar-text">{{ getInitial(doctor.nickname) }}</text>
          </view>
          <view class="avatar-edit-badge">
            <text class="avatar-edit-icon">&#x1F4F7;</text>
          </view>
        </view>

        <!-- Info -->
        <view class="doctor-info">
          <view class="doctor-name-row">
            <text class="doctor-name">{{ doctor.nickname }}</text>
            <view :class="['status-badge', doctor.is_active ? 'status-active' : 'status-inactive']">
              <text class="status-text">{{ doctor.is_active ? '已授权' : '已停用' }}</text>
            </view>
          </view>
          <text v-if="doctor.specialty" class="doctor-specialty">{{ doctor.specialty }}</text>
          <text class="doctor-time">授权于 {{ formatTime(doctor.created_at) }}</text>
        </view>

        <!-- Revoke button -->
        <view class="revoke-btn" @tap="confirmRevoke(doctor)">
          <text class="revoke-text">撤销</text>
        </view>
      </view>

      <view v-if="!hasMore && doctors.length > 0" class="no-more">
        <text class="no-more-text">没有更多了</text>
      </view>

      <view class="bottom-space" />
    </scroll-view>

    <!-- Add doctor modal -->
    <view v-if="showAddModal" class="modal-mask" @tap.self="closeAddModal">
      <view class="modal-card">
        <text class="modal-title">授权医生账号</text>

        <view class="form-group">
          <text class="form-label">微信 OpenID</text>
          <input
            class="form-input"
            v-model="addForm.openid"
            placeholder="请输入医生的微信OpenID"
            placeholder-class="input-placeholder"
          />
        </view>

        <view class="form-group">
          <text class="form-label">昵称</text>
          <input
            class="form-input"
            v-model="addForm.nickname"
            placeholder="请输入医生昵称"
            placeholder-class="input-placeholder"
          />
        </view>

        <view class="form-group">
          <text class="form-label">专科（选填）</text>
          <input
            class="form-input"
            v-model="addForm.specialty"
            placeholder="如：心内科、内分泌科"
            placeholder-class="input-placeholder"
          />
        </view>

        <view class="form-group">
          <text class="form-label">简介（选填）</text>
          <input
            class="form-input"
            v-model="addForm.introduction"
            placeholder="医生简介"
            placeholder-class="input-placeholder"
          />
        </view>

        <view class="form-group">
          <text class="form-label">照片（选填）</text>
          <view class="photo-picker" @tap="chooseAddPhoto">
            <image
              v-if="addForm.photoPath"
              class="photo-preview"
              :src="addForm.photoPath"
              mode="aspectFill"
            />
            <view v-else class="photo-placeholder">
              <text class="photo-plus">+</text>
              <text class="photo-tip">选择照片</text>
            </view>
          </view>
        </view>

        <view class="modal-actions">
          <view class="cancel-btn" @tap="closeAddModal">
            <text class="cancel-text">取消</text>
          </view>
          <view
            :class="['confirm-btn', addLoading ? 'confirm-btn-disabled' : '']"
            @tap="handleAddDoctor"
          >
            <text class="confirm-text">{{ addLoading ? '授权中...' : '确认授权' }}</text>
          </view>
        </view>
      </view>
    </view>

    </view>
  </AdminLayout>
</template>

<style scoped lang="scss">
@import '../../../uni.scss';

.page {
  height: 100%;
  background: $bg-color;
  display: flex;
  flex-direction: column;
}

.header-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24rpx 32rpx;
  background: $white;
  border-bottom: 2rpx solid $border-color;
}

.header-title {
  font-size: $font-size-lg;
  font-weight: bold;
  color: $text-primary;
}

.add-btn {
  background: $primary-color;
  border-radius: 32rpx;
  padding: 12rpx 28rpx;

  &:active {
    opacity: 0.85;
  }
}

.add-btn-text {
  font-size: $font-size-sm;
  color: $white;
  font-weight: bold;
}

.loading-state {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

.loading-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20rpx;
}

.loading-spinner {
  width: 60rpx;
  height: 60rpx;
  border: 6rpx solid $border-color;
  border-top-color: $primary-color;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.loading-text {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.empty-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16rpx;
}

.empty-icon {
  font-size: 96rpx;
}

.empty-title {
  font-size: $font-size-lg;
  color: $text-secondary;
}

.empty-desc {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

.doctor-list {
  flex: 1;
}

.list-header {
  padding: 20rpx 32rpx;
  background: $bg-color;
}

.list-header-text {
  font-size: $font-size-sm;
  color: $text-placeholder;
}

.doctor-card {
  display: flex;
  align-items: center;
  padding: 24rpx 32rpx;
  background: $white;
  margin-bottom: 2rpx;
  gap: 24rpx;
}

.avatar-wrap {
  flex-shrink: 0;
  position: relative;
  cursor: pointer;
}

.avatar-img {
  width: 96rpx;
  height: 96rpx;
  border-radius: 48rpx;
}

.avatar-placeholder {
  width: 96rpx;
  height: 96rpx;
  border-radius: 48rpx;
  background: #e8f5e9;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-edit-badge {
  position: absolute;
  right: -4rpx;
  bottom: -4rpx;
  width: 36rpx;
  height: 36rpx;
  background: $primary-color;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 3rpx solid $white;
}

.avatar-edit-icon {
  font-size: 18rpx;
  line-height: 1;
}

.avatar-text {
  font-size: 40rpx;
  font-weight: bold;
  color: #4caf50;
}

.doctor-info {
  flex: 1;
  overflow: hidden;
}

.doctor-name-row {
  display: flex;
  align-items: center;
  gap: 16rpx;
  margin-bottom: 8rpx;
}

.doctor-name {
  font-size: $font-size-md;
  font-weight: bold;
  color: $text-primary;
}

.status-badge {
  border-radius: 20rpx;
  padding: 4rpx 16rpx;
}

.status-active {
  background: #e8f5e9;
}

.status-inactive {
  background: #f5f5f5;
}

.status-text {
  font-size: $font-size-xs;
  color: inherit;
}

.status-active .status-text {
  color: #4caf50;
}

.status-inactive .status-text {
  color: $text-placeholder;
}

.doctor-specialty {
  font-size: $font-size-sm;
  color: $text-secondary;
  margin-bottom: 4rpx;
  display: block;
}

.doctor-time {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.revoke-btn {
  flex-shrink: 0;
  border: 2rpx solid $danger-color;
  border-radius: 24rpx;
  padding: 10rpx 24rpx;

  &:active {
    background: #fff0f0;
  }
}

.revoke-text {
  font-size: $font-size-sm;
  color: $danger-color;
}

.no-more {
  padding: 32rpx;
  text-align: center;
}

.no-more-text {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

.bottom-space {
  height: 32rpx;
}

/* Photo picker */
.photo-picker {
  width: 160rpx;
  height: 160rpx;
  border-radius: $radius-base;
  overflow: hidden;
  cursor: pointer;
}

.photo-preview {
  width: 160rpx;
  height: 160rpx;
}

.photo-placeholder {
  width: 160rpx;
  height: 160rpx;
  background: $bg-color;
  border: 2rpx dashed $border-color;
  border-radius: $radius-base;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
}

.photo-plus {
  font-size: 48rpx;
  color: $text-placeholder;
  line-height: 1;
}

.photo-tip {
  font-size: $font-size-xs;
  color: $text-placeholder;
}

/* Modal */
.modal-mask {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 999;
}

.modal-card {
  width: 640rpx;
  background: $white;
  border-radius: 32rpx;
  padding: 48rpx 40rpx;
}

.modal-title {
  font-size: 36rpx;
  font-weight: bold;
  color: $text-primary;
  display: block;
  margin-bottom: 40rpx;
  text-align: center;
}

.form-group {
  margin-bottom: 28rpx;
}

.form-label {
  font-size: $font-size-sm;
  color: $text-secondary;
  display: block;
  margin-bottom: 12rpx;
}

.form-input {
  width: 100%;
  height: 80rpx;
  background: $bg-color;
  border-radius: $radius-base;
  padding: 0 24rpx;
  font-size: $font-size-base;
  color: $text-primary;
  box-sizing: border-box;
}

.input-placeholder {
  color: $text-placeholder;
}

.modal-actions {
  display: flex;
  gap: 24rpx;
  margin-top: 40rpx;
}

.cancel-btn {
  flex: 1;
  height: 88rpx;
  border-radius: 44rpx;
  background: $bg-color;
  display: flex;
  align-items: center;
  justify-content: center;

  &:active {
    background: #ebebeb;
  }
}

.cancel-text {
  font-size: $font-size-base;
  color: $text-secondary;
}

.confirm-btn {
  flex: 1;
  height: 88rpx;
  border-radius: 44rpx;
  background: $primary-color;
  display: flex;
  align-items: center;
  justify-content: center;

  &:active {
    opacity: 0.85;
  }
}

.confirm-btn-disabled {
  opacity: 0.6;
}

.confirm-text {
  font-size: $font-size-base;
  font-weight: bold;
  color: $white;
}
</style>
