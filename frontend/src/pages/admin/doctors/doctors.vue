<script setup lang="ts">
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import AdminLayout from '../../../components/AdminLayout.vue'
import { useUserStore } from '../../../stores/user'
import { getDoctors, authorizeDoctor, updateDoctorProfile, revokeDoctor, unbindDoctor, uploadDoctorPhoto } from '../../../api/admin'
import { API_BASE_URL } from '../../../utils/constants'
import SvgIcon from '../../../components/SvgIcon.vue'

const userStore = useUserStore()

interface DoctorItem {
  id: number
  user_id?: number
  nickname: string
  avatar_url?: string
  phone?: string
  gender?: string
  birth_date?: string
  id_card?: string
  is_bound?: boolean
  title?: string
  specialty?: string
  hospital?: string
  department?: string
  introduction?: string
  is_active: boolean
  created_at: string
}

const doctors = ref<DoctorItem[]>([])
const loading = ref(false)
const total = ref(0)
const page = ref(1)
const PAGE_SIZE = 20
const totalPages = computed(() => Math.ceil(total.value / PAGE_SIZE))
const visiblePages = computed(() => {
  const tp = totalPages.value
  const cur = page.value
  if (tp <= 7) return Array.from({ length: tp }, (_, i) => i + 1)
  const pages: (number | string)[] = [1]
  const start = Math.max(2, cur - 1)
  const end = Math.min(tp - 1, cur + 1)
  if (start > 2) pages.push('...')
  for (let i = start; i <= end; i++) pages.push(i)
  if (end < tp - 1) pages.push('...')
  pages.push(tp)
  return pages
})

const titleOptions = ['主任医师', '副主任医师', '主治医师', '住院医师', '教授', '副教授', '硕士', '博士', '硕士生导师', '博士生导师']
const departmentOptions = ['心内科', '内分泌科', '神经内科', '呼吸内科', '消化内科', '肾内科', '风湿免疫科', '骨科', '普外科', '泌尿外科', '妇产科', '儿科', '眼科', '耳鼻喉科', '口腔科', '皮肤科', '肿瘤科', '康复医学科', '中医科', '全科医学', '其他']

const showAddModal = ref(false)
const genderOptions = ['男', '女']
const addForm = ref({ phone: '', nickname: '', gender: '', birthDate: '', idCard: '', titles: [] as string[], department: '', hospital: '', introduction: '', photoPath: '' })
const addLoading = ref(false)

onShow(async () => {
  if (!userStore.isLoggedIn || !userStore.isAdmin) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  await loadDoctors(1)
})

async function loadDoctors(p: number = 1) {
  page.value = p
  loading.value = true
  try {
    const res = await getDoctors(p, PAGE_SIZE)
    doctors.value = res.items
    total.value = res.total
  } catch {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function goPage(p: number) {
  if (p < 1 || p > totalPages.value || p === page.value) return
  loadDoctors(p)
}

function openAddModal() {
  addForm.value = { phone: '', nickname: '', gender: '', birthDate: '', idCard: '', titles: [], department: '', hospital: '', introduction: '', photoPath: '' }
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

// Edit doctor modal
const showEditModal = ref(false)
const editForm = ref({ id: 0, phone: '', nickname: '', gender: '', birthDate: '', idCard: '', titles: [] as string[], department: '', hospital: '', introduction: '' })
const editLoading = ref(false)
const editingDoctor = ref<DoctorItem | null>(null)

function parseTitles(title?: string): string[] {
  if (!title) return []
  return title.split(/[,，、]/).map(t => t.trim()).filter(Boolean)
}

function openEditModal(doctor: DoctorItem) {
  editingDoctor.value = doctor
  editForm.value = {
    id: doctor.id,
    phone: doctor.phone || '',
    nickname: doctor.nickname || '',
    gender: doctor.gender || '',
    birthDate: doctor.birth_date || '',
    idCard: doctor.id_card || '',
    titles: parseTitles(doctor.title),
    department: doctor.department || doctor.specialty || '',
    hospital: doctor.hospital || '',
    introduction: doctor.introduction || '',
  }
  showEditModal.value = true
}

function closeEditModal() {
  showEditModal.value = false
  editingDoctor.value = null
}

function chooseEditPhoto() {
  if (!editingDoctor.value) return
  const doctor = editingDoctor.value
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

async function handleEditDoctor() {
  if (editLoading.value) return
  editLoading.value = true
  try {
    const data: any = {}
    const dept = editForm.value.department.trim()
    if (editForm.value.phone.trim()) data.phone = editForm.value.phone.trim()
    if (editForm.value.nickname.trim()) data.nickname = editForm.value.nickname.trim()
    if (editForm.value.gender) data.gender = editForm.value.gender
    if (editForm.value.birthDate) data.birth_date = editForm.value.birthDate
    if (editForm.value.idCard.trim()) data.id_card = editForm.value.idCard.trim()
    const titleStr = editForm.value.titles.join('、')
    if (titleStr) data.title = titleStr
    if (dept) { data.specialty = dept; data.department = dept }
    if (editForm.value.hospital.trim()) data.hospital = editForm.value.hospital.trim()
    if (editForm.value.introduction.trim()) data.introduction = editForm.value.introduction.trim()
    await updateDoctorProfile(editForm.value.id, data)
    uni.showToast({ title: '保存成功', icon: 'success' })
    closeEditModal()
    await loadDoctors(1)
  } catch (err: any) {
    uni.showToast({ title: err.message || '保存失败', icon: 'none' })
  } finally {
    editLoading.value = false
  }
}

async function handleAddDoctor() {
  if (!addForm.value.phone.trim()) {
    uni.showToast({ title: '请输入手机号', icon: 'none' })
    return
  }
  if (addLoading.value) return
  addLoading.value = true
  try {
    const dept = addForm.value.department.trim() || undefined
    const result = await authorizeDoctor({
      phone: addForm.value.phone.trim(),
      nickname: addForm.value.nickname.trim() || undefined,
      gender: addForm.value.gender || undefined,
      birth_date: addForm.value.birthDate || undefined,
      id_card: addForm.value.idCard.trim() || undefined,
      title: addForm.value.titles.length ? addForm.value.titles.join('、') : undefined,
      specialty: dept,
      hospital: addForm.value.hospital.trim() || undefined,
      department: dept,
      introduction: addForm.value.introduction.trim() || undefined,
    })
    if (addForm.value.photoPath && result.id) {
      try {
        await uploadDoctorPhoto(result.id, addForm.value.photoPath)
      } catch {
        // Photo upload failed but doctor was created
      }
    }
    uni.showToast({ title: '创建成功', icon: 'success' })
    closeAddModal()
    await loadDoctors(1)
  } catch (err: any) {
    uni.showToast({ title: err.message || '创建失败', icon: 'none' })
  } finally {
    addLoading.value = false
  }
}

async function handleToggleActive(doctor: DoctorItem) {
  const newActive = !doctor.is_active
  try {
    await updateDoctorProfile(doctor.id, { is_active: newActive })
    doctor.is_active = newActive
    uni.showToast({ title: newActive ? '已激活' : '已停用', icon: 'success' })
  } catch (err: any) {
    uni.showToast({ title: err.message || '操作失败', icon: 'none' })
  }
}

function confirmUnbind(doctor: DoctorItem) {
  uni.showModal({
    title: '解除绑定',
    content: `确定要解除 ${doctor.nickname} 的微信绑定吗？解除后医生需重新绑定。`,
    confirmText: '解绑',
    confirmColor: '#f59e0b',
    success: async (res) => {
      if (res.confirm) {
        try {
          await unbindDoctor(doctor.id)
          uni.showToast({ title: '已解绑', icon: 'success' })
          await loadDoctors(page.value)
        } catch (err: any) {
          uni.showToast({ title: err.message || '操作失败', icon: 'none' })
        }
      }
    },
  })
}

function confirmRevoke(doctor: DoctorItem) {
  uni.showModal({
    title: '撤销授权',
    content: `确定要撤销 ${doctor.nickname} 的医生权限吗？撤销后将无法恢复。`,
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
    await loadDoctors(1)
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
      <!-- Header -->
      <view class="header-bar">
        <view class="header-left">
          <text class="header-title">医生列表</text>
          <text class="header-count">共 {{ total }} 位</text>
        </view>
        <view class="add-btn" @tap="openAddModal">
          <text class="add-btn-text">+ 新增医生</text>
        </view>
      </view>

      <!-- Loading -->
      <view v-if="loading && doctors.length === 0" class="loading-state">
        <view class="loading-wrap">
          <view class="loading-spinner" />
          <text class="loading-text">加载中...</text>
        </view>
      </view>

      <!-- Empty -->
      <view v-else-if="!loading && doctors.length === 0" class="empty-state">
        <SvgIcon name="stethoscope" :size="48" color="#999" />
        <text class="empty-title">暂无授权医生</text>
        <text class="empty-desc">点击右上角"新增医生"添加</text>
      </view>

      <!-- Table -->
      <template v-else>
        <view class="table-head">
          <text class="th th-name">医生</text>
          <text class="th th-phone">手机号</text>
          <text class="th th-dept">科室 / 医院</text>
          <text class="th th-status">状态</text>
          <text class="th th-actions">操作</text>
        </view>
        <view class="table-body">
          <view v-for="doctor in doctors" :key="doctor.id" class="table-row">
            <view class="td td-name">
              <view class="avatar-sm" @tap="chooseDoctorPhoto(doctor)">
                <image v-if="doctor.avatar_url" class="avatar-img" :src="getPhotoUrl(doctor.avatar_url)" mode="aspectFill" />
                <text v-else class="avatar-letter">{{ getInitial(doctor.nickname) }}</text>
                <view class="avatar-badge">
                  <SvgIcon name="camera" :size="8" color="#fff" />
                </view>
              </view>
              <view class="name-cell">
                <text class="name-text">{{ doctor.nickname }}</text>
                <text v-if="doctor.title" class="title-tag">{{ doctor.title }}</text>
              </view>
            </view>
            <text class="td td-phone">{{ doctor.phone || '--' }}</text>
            <view class="td td-dept">
              <text class="dept-text">{{ doctor.department || doctor.specialty || '--' }}</text>
              <text v-if="doctor.hospital" class="hospital-text">{{ doctor.hospital }}</text>
            </view>
            <view class="td td-status">
              <view :class="['badge', doctor.is_active ? 'badge-active' : 'badge-inactive']">
                <text class="badge-text">{{ doctor.is_active ? '已授权' : '已停用' }}</text>
              </view>
              <view v-if="doctor.is_bound !== undefined" :class="['badge', doctor.is_bound ? 'badge-bound' : 'badge-unbound']">
                <text class="badge-text">{{ doctor.is_bound ? '已绑定' : '待绑定' }}</text>
              </view>
            </view>
            <view class="td td-actions">
              <switch :checked="doctor.is_active" :color="'#4caf50'" class="mini-switch" @change="handleToggleActive(doctor)" />
              <text class="action-link" @tap="openEditModal(doctor)">编辑</text>
              <text v-if="doctor.is_bound" class="action-link action-warn" @tap="confirmUnbind(doctor)">解绑</text>
              <text class="action-link action-danger" @tap="confirmRevoke(doctor)">撤销</text>
            </view>
          </view>
        </view>
        <!-- Pagination -->
        <view v-if="totalPages > 1" class="pagination">
          <view :class="['page-btn', page <= 1 ? 'page-btn-disabled' : '']" @tap="goPage(page - 1)">
            <text class="page-btn-text">&lt;</text>
          </view>
          <template v-for="(p, idx) in visiblePages" :key="idx">
            <text v-if="p === '...'" class="page-ellipsis">...</text>
            <view v-else :class="['page-btn', p === page ? 'page-btn-active' : '']" @tap="goPage(p as number)">
              <text :class="['page-btn-text', p === page ? 'page-btn-text-active' : '']">{{ p }}</text>
            </view>
          </template>
          <view :class="['page-btn', page >= totalPages ? 'page-btn-disabled' : '']" @tap="goPage(page + 1)">
            <text class="page-btn-text">&gt;</text>
          </view>
          <text class="page-info">共 {{ total }} 位</text>
        </view>
      </template>

      <!-- ═══ Add doctor modal ═══ -->
      <view v-if="showAddModal" class="modal-mask" @tap.self="closeAddModal">
        <view class="modal-card">
          <view class="modal-header">
            <text class="modal-title">新增医生</text>
            <view class="modal-close" @tap="closeAddModal">
              <SvgIcon name="x" :size="18" color="#999" />
            </view>
          </view>
          <scroll-view class="modal-body" scroll-y>
            <text class="modal-tip">填写医生手机号和基本信息，医生可通过微信手机号验证完成绑定</text>

            <!-- 2-col grid -->
            <view class="form-grid">
              <view class="form-group">
                <text class="form-label">手机号 *</text>
                <input class="form-input" v-model="addForm.phone" type="number" placeholder="医生手机号" placeholder-class="input-placeholder" :maxlength="11" />
              </view>
              <view class="form-group">
                <text class="form-label">医生姓名</text>
                <input class="form-input" v-model="addForm.nickname" placeholder="真实姓名" placeholder-class="input-placeholder" />
              </view>
              <view class="form-group">
                <text class="form-label">性别</text>
                <view class="gender-group">
                  <view v-for="g in genderOptions" :key="g" :class="['gender-item', addForm.gender === g ? 'gender-selected' : '']" @tap="addForm.gender = addForm.gender === g ? '' : g">
                    <text class="gender-text">{{ g }}</text>
                  </view>
                </view>
              </view>
              <view class="form-group">
                <text class="form-label">出生日期</text>
                <picker mode="date" :value="addForm.birthDate" @change="(e: any) => addForm.birthDate = e.detail.value">
                  <view class="form-input picker-display">
                    <text :class="['picker-text', !addForm.birthDate ? 'picker-placeholder' : '']">{{ addForm.birthDate || '请选择' }}</text>
                    <text class="picker-arrow">&#9662;</text>
                  </view>
                </picker>
              </view>
              <view class="form-group">
                <text class="form-label">身份证号</text>
                <input class="form-input" v-model="addForm.idCard" type="idcard" placeholder="身份证号" placeholder-class="input-placeholder" :maxlength="18" />
              </view>
              <view class="form-group">
                <text class="form-label">科室</text>
                <picker :range="departmentOptions" @change="(e: any) => addForm.department = departmentOptions[e.detail.value]">
                  <view class="form-input picker-display">
                    <text :class="['picker-text', !addForm.department ? 'picker-placeholder' : '']">{{ addForm.department || '请选择科室' }}</text>
                    <text class="picker-arrow">&#9662;</text>
                  </view>
                </picker>
              </view>
              <view class="form-group grid-full">
                <text class="form-label">医院</text>
                <input class="form-input" v-model="addForm.hospital" placeholder="所属医院" placeholder-class="input-placeholder" />
              </view>
              <view class="form-group grid-full">
                <text class="form-label">职称（可多选）</text>
                <view class="checkbox-group">
                  <view
                    v-for="opt in titleOptions"
                    :key="opt"
                    :class="['checkbox-item', addForm.titles.includes(opt) ? 'checkbox-checked' : '']"
                    @tap="addForm.titles.includes(opt) ? addForm.titles.splice(addForm.titles.indexOf(opt), 1) : addForm.titles.push(opt)"
                  >
                    <text class="checkbox-text">{{ opt }}</text>
                  </view>
                </view>
              </view>
            </view>

            <!-- Bottom row: intro + photo side by side -->
            <view class="bottom-row">
              <view class="bottom-intro">
                <text class="form-label">简介</text>
                <textarea class="form-textarea" v-model="addForm.introduction" placeholder="医生简介（选填）" placeholder-class="input-placeholder" :maxlength="500" :auto-height="true" />
              </view>
              <view class="bottom-photo">
                <text class="form-label">照片</text>
                <view class="photo-picker" @tap="chooseAddPhoto">
                  <image v-if="addForm.photoPath" class="photo-preview" :src="addForm.photoPath" mode="aspectFill" />
                  <view v-else class="photo-placeholder">
                    <text class="photo-plus">+</text>
                    <text class="photo-tip">选择</text>
                  </view>
                </view>
              </view>
            </view>
          </scroll-view>
          <view class="modal-footer">
            <view class="cancel-btn" @tap="closeAddModal">
              <text class="cancel-text">取消</text>
            </view>
            <view :class="['confirm-btn', addLoading ? 'confirm-btn-disabled' : '']" @tap="handleAddDoctor">
              <text class="confirm-text">{{ addLoading ? '创建中...' : '确认创建' }}</text>
            </view>
          </view>
        </view>
      </view>

      <!-- ═══ Edit doctor modal ═══ -->
      <view v-if="showEditModal && editingDoctor" class="modal-mask" @tap.self="closeEditModal">
        <view class="modal-card">
          <view class="modal-header">
            <view class="modal-header-left">
              <!-- Inline photo in header -->
              <view class="header-avatar" @tap="chooseEditPhoto">
                <image v-if="editingDoctor.avatar_url" class="header-avatar-img" :src="getPhotoUrl(editingDoctor.avatar_url)" mode="aspectFill" />
                <view v-else class="header-avatar-placeholder">
                  <text class="header-avatar-letter">{{ getInitial(editingDoctor.nickname) }}</text>
                </view>
                <view class="header-avatar-edit">
                  <SvgIcon name="camera" :size="8" color="#fff" />
                </view>
              </view>
              <text class="modal-title">编辑医生信息</text>
            </view>
            <view class="modal-close" @tap="closeEditModal">
              <SvgIcon name="x" :size="18" color="#999" />
            </view>
          </view>
          <scroll-view class="modal-body" scroll-y>
            <view class="form-grid">
              <view class="form-group">
                <text class="form-label">手机号</text>
                <input class="form-input" v-model="editForm.phone" type="number" placeholder="医生手机号" placeholder-class="input-placeholder" :maxlength="11" />
              </view>
              <view class="form-group">
                <text class="form-label">医生姓名</text>
                <input class="form-input" v-model="editForm.nickname" placeholder="真实姓名" placeholder-class="input-placeholder" />
              </view>
              <view class="form-group">
                <text class="form-label">性别</text>
                <view class="gender-group">
                  <view v-for="g in genderOptions" :key="g" :class="['gender-item', editForm.gender === g ? 'gender-selected' : '']" @tap="editForm.gender = editForm.gender === g ? '' : g">
                    <text class="gender-text">{{ g }}</text>
                  </view>
                </view>
              </view>
              <view class="form-group">
                <text class="form-label">出生日期</text>
                <picker mode="date" :value="editForm.birthDate" @change="(e: any) => editForm.birthDate = e.detail.value">
                  <view class="form-input picker-display">
                    <text :class="['picker-text', !editForm.birthDate ? 'picker-placeholder' : '']">{{ editForm.birthDate || '请选择' }}</text>
                    <text class="picker-arrow">&#9662;</text>
                  </view>
                </picker>
              </view>
              <view class="form-group">
                <text class="form-label">身份证号</text>
                <input class="form-input" v-model="editForm.idCard" type="idcard" placeholder="身份证号" placeholder-class="input-placeholder" :maxlength="18" />
              </view>
              <view class="form-group">
                <text class="form-label">科室</text>
                <picker :range="departmentOptions" @change="(e: any) => editForm.department = departmentOptions[e.detail.value]">
                  <view class="form-input picker-display">
                    <text :class="['picker-text', !editForm.department ? 'picker-placeholder' : '']">{{ editForm.department || '请选择科室' }}</text>
                    <text class="picker-arrow">&#9662;</text>
                  </view>
                </picker>
              </view>
              <view class="form-group grid-full">
                <text class="form-label">医院</text>
                <input class="form-input" v-model="editForm.hospital" placeholder="所属医院" placeholder-class="input-placeholder" />
              </view>
              <view class="form-group grid-full">
                <text class="form-label">职称（可多选）</text>
                <view class="checkbox-group">
                  <view
                    v-for="opt in titleOptions"
                    :key="opt"
                    :class="['checkbox-item', editForm.titles.includes(opt) ? 'checkbox-checked' : '']"
                    @tap="editForm.titles.includes(opt) ? editForm.titles.splice(editForm.titles.indexOf(opt), 1) : editForm.titles.push(opt)"
                  >
                    <text class="checkbox-text">{{ opt }}</text>
                  </view>
                </view>
              </view>
              <view class="form-group grid-full">
                <text class="form-label">简介</text>
                <textarea class="form-textarea" v-model="editForm.introduction" placeholder="医生简介" placeholder-class="input-placeholder" :maxlength="500" :auto-height="true" />
              </view>
            </view>
          </scroll-view>
          <view class="modal-footer">
            <view class="cancel-btn" @tap="closeEditModal">
              <text class="cancel-text">取消</text>
            </view>
            <view :class="['confirm-btn', editLoading ? 'confirm-btn-disabled' : '']" @tap="handleEditDoctor">
              <text class="confirm-text">{{ editLoading ? '保存中...' : '保存' }}</text>
            </view>
          </view>
        </view>
      </view>
    </view>
  </AdminLayout>
</template>

<style scoped lang="scss">
.page {
  height: 100%;
  background: $bg-color;
  display: flex;
  flex-direction: column;
}

/* ── Header ── */
.header-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  background: $white;
  border-bottom: 1px solid $border-color;
}

.header-left {
  display: flex;
  align-items: baseline;
  gap: 10px;
}

.header-title {
  font-size: 16px;
  font-weight: 700;
  color: $text-primary;
}

.header-count {
  font-size: 13px;
  color: $text-placeholder;
}

.add-btn {
  background: $primary-color;
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;

  &:active { opacity: 0.85; }
}

.add-btn-text {
  font-size: 13px;
  color: $white;
  font-weight: 600;
}

/* ── Loading / Empty ── */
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
  gap: 12px;
}

.loading-spinner {
  width: 32px;
  height: 32px;
  border: 3px solid $border-color;
  border-top-color: $primary-color;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.loading-text {
  font-size: 13px;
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
  gap: 10px;
}

.empty-title {
  font-size: 16px;
  color: $text-secondary;
}

.empty-desc {
  font-size: 13px;
  color: $text-placeholder;
}

/* ── Table ── */
.table-head {
  display: flex;
  align-items: center;
  padding: 10px 20px;
  background: #f8fafc;
  border-bottom: 1px solid $border-color;
}

.th {
  font-size: 12px;
  font-weight: 600;
  color: $text-placeholder;
  text-transform: uppercase;
}

.th-name { width: 200px; }
.th-phone { width: 120px; }
.th-dept { flex: 1; }
.th-status { width: 120px; }
.th-actions { width: 180px; text-align: right; }

.table-body {
  flex: 1;
}

.table-row {
  display: flex;
  align-items: center;
  padding: 12px 20px;
  background: $white;
  border-bottom: 1px solid #f0f0f0;
  transition: background 0.1s;

  &:hover { background: #fafbfc; }
}

.td { font-size: 13px; color: $text-primary; }
.td-name { width: 200px; display: flex; align-items: center; gap: 10px; }
.td-phone { width: 120px; color: $text-secondary; }
.td-dept { flex: 1; }
.td-status { width: 120px; display: flex; flex-wrap: wrap; gap: 4px; }
.td-actions { width: 180px; display: flex; align-items: center; justify-content: flex-end; gap: 10px; }

/* Avatar in table */
.avatar-sm {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  flex-shrink: 0;
  position: relative;
  cursor: pointer;
}

.avatar-img {
  width: 36px;
  height: 36px;
  border-radius: 50%;
}

.avatar-letter {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #e8f5e9;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  font-weight: 600;
  color: #4caf50;
}

.avatar-badge {
  position: absolute;
  right: -2px;
  bottom: -2px;
  width: 16px;
  height: 16px;
  background: $primary-color;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1.5px solid $white;
}

.name-cell {
  overflow: hidden;
}

.name-text {
  font-size: 14px;
  font-weight: 600;
  color: $text-primary;
  display: block;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.title-tag {
  font-size: 11px;
  color: $primary-color;
  background: #eef4ff;
  border-radius: 4px;
  padding: 1px 6px;
  display: inline-block;
  margin-top: 2px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 140px;
}

.dept-text {
  font-size: 13px;
  color: $text-primary;
  display: block;
}

.hospital-text {
  font-size: 11px;
  color: $text-placeholder;
  display: block;
  margin-top: 2px;
}

/* Badges */
.badge {
  border-radius: 10px;
  padding: 2px 8px;
  display: inline-flex;
}

.badge-text {
  font-size: 11px;
  font-weight: 500;
}

.badge-active { background: #e8f5e9; }
.badge-active .badge-text { color: #4caf50; }
.badge-inactive { background: #f5f5f5; }
.badge-inactive .badge-text { color: $text-placeholder; }
.badge-bound { background: #e0f2fe; }
.badge-bound .badge-text { color: #0284c7; }
.badge-unbound { background: #fef3c7; }
.badge-unbound .badge-text { color: #d97706; }

/* Actions */
.mini-switch {
  transform: scale(0.7);
  flex-shrink: 0;
}

.action-link {
  font-size: 13px;
  color: $primary-color;
  cursor: pointer;
  white-space: nowrap;

  &:hover { text-decoration: underline; }
}

.action-warn {
  color: #d97706;
}

.action-danger {
  color: #e53935;
}

/* ── Pagination ── */
.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 16px 20px;
  background: $white;
  border-top: 1px solid $border-color;
  flex-shrink: 0;
}

.page-btn {
  min-width: 32px;
  height: 32px;
  border-radius: 6px;
  background: #f8fafc;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  padding: 0 6px;
  transition: all 0.15s;

  &:hover { background: #eef4ff; }
}

.page-btn-active {
  background: $primary-color;

  &:hover { background: $primary-color; }
}

.page-btn-disabled {
  opacity: 0.35;
  pointer-events: none;
}

.page-btn-text {
  font-size: 13px;
  color: $text-secondary;
}

.page-btn-text-active {
  color: $white;
  font-weight: 600;
}

.page-ellipsis {
  font-size: 13px;
  color: $text-placeholder;
  padding: 0 2px;
}

.page-info {
  font-size: 12px;
  color: $text-placeholder;
  margin-left: 10px;
}

/* ══════════════════════════════════════ */
/* ── Modal ── */
/* ══════════════════════════════════════ */
.modal-mask {
  position: fixed;
  top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(0, 0, 0, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 999;
  backdrop-filter: blur(4px);
}

.modal-card {
  width: 680px;
  max-height: 82vh;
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
  padding: 18px 24px;
  border-bottom: 1px solid $border-color;
  flex-shrink: 0;
}

.modal-header-left {
  display: flex;
  align-items: center;
  gap: 14px;
}

/* Header avatar (edit modal) */
.header-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  flex-shrink: 0;
  position: relative;
  cursor: pointer;
}

.header-avatar-img {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  border: 2px solid $primary-color;
}

.header-avatar-placeholder {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #e8f5e9;
  display: flex;
  align-items: center;
  justify-content: center;
}

.header-avatar-letter {
  font-size: 18px;
  font-weight: 600;
  color: #4caf50;
}

.header-avatar-edit {
  position: absolute;
  right: -2px;
  bottom: -2px;
  width: 16px;
  height: 16px;
  background: $primary-color;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1.5px solid $white;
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

  &:hover { background: $bg-color; }
}

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: 20px 24px;
}

.modal-tip {
  font-size: 12px;
  color: $text-placeholder;
  display: block;
  text-align: center;
  margin-bottom: 18px;
  line-height: 1.5;
}

/* 2-column grid layout */
.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px 16px;
}

.grid-full {
  grid-column: 1 / -1;
}

.form-group {
  min-width: 0;
}

.form-label {
  font-size: 12px;
  font-weight: 600;
  color: $text-secondary;
  display: block;
  margin-bottom: 6px;
}

.form-input {
  width: 100%;
  height: 38px;
  background: #f8fafc;
  border: 1.5px solid transparent;
  border-radius: 8px;
  padding: 0 12px;
  font-size: 13px;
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

/* Gender */
.gender-group {
  display: flex;
  gap: 8px;
}

.gender-item {
  flex: 1;
  height: 38px;
  background: #f8fafc;
  border-radius: 8px;
  border: 1.5px solid transparent;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.15s;

  &:hover { border-color: #d4d8e0; }
}

.gender-selected {
  border-color: $primary-color;
  background: #eef4ff;
}

.gender-text {
  font-size: 13px;
  color: $text-secondary;
}

.gender-selected .gender-text {
  color: $primary-color;
  font-weight: 600;
}

/* Checkbox tags */
.checkbox-group {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.checkbox-item {
  padding: 4px 12px;
  border-radius: 16px;
  border: 1.5px solid $border-color;
  background: #f8fafc;
  cursor: pointer;
  transition: all 0.15s;

  &:hover { border-color: #d4d8e0; }
}

.checkbox-checked {
  border-color: $primary-color;
  background: #eef4ff;
}

.checkbox-text {
  font-size: 12px;
  color: $text-secondary;
}

.checkbox-checked .checkbox-text {
  color: $primary-color;
  font-weight: 600;
}

/* Picker */
.picker-display {
  display: flex;
  align-items: center;
  justify-content: space-between;
  cursor: pointer;
}

.picker-text {
  font-size: 13px;
  color: $text-primary;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.picker-placeholder { color: $text-placeholder; }

.picker-arrow {
  font-size: 12px;
  color: $text-placeholder;
  margin-left: 4px;
}

/* Textarea */
.form-textarea {
  width: 100%;
  min-height: 64px;
  background: #f8fafc;
  border: 1.5px solid transparent;
  border-radius: 8px;
  padding: 10px 12px;
  font-size: 13px;
  color: $text-primary;
  box-sizing: border-box;
  line-height: 1.6;
  transition: border-color 0.15s;

  &:focus {
    border-color: $primary-color;
    background: $white;
  }
}

/* Bottom row: intro + photo */
.bottom-row {
  display: flex;
  gap: 16px;
  margin-top: 14px;
}

.bottom-intro {
  flex: 1;
}

.bottom-photo {
  flex-shrink: 0;
}

.photo-picker {
  width: 80px;
  height: 80px;
  border-radius: 10px;
  overflow: hidden;
  cursor: pointer;
  transition: opacity 0.15s;

  &:hover { opacity: 0.85; }
}

.photo-preview {
  width: 80px;
  height: 80px;
}

.photo-placeholder {
  width: 80px;
  height: 80px;
  background: #f8fafc;
  border: 1.5px dashed #d4d8e0;
  border-radius: 10px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
}

.photo-plus {
  font-size: 22px;
  color: $text-placeholder;
  line-height: 1;
}

.photo-tip {
  font-size: 10px;
  color: $text-placeholder;
}

/* Modal footer */
.modal-footer {
  display: flex;
  gap: 12px;
  padding: 14px 24px;
  border-top: 1px solid $border-color;
  flex-shrink: 0;
}

.cancel-btn {
  flex: 1;
  height: 40px;
  border-radius: 10px;
  background: $bg-color;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background 0.15s;

  &:hover { background: #e8eaed; }
}

.cancel-text {
  font-size: 14px;
  color: $text-secondary;
  font-weight: 500;
}

.confirm-btn {
  flex: 1.5;
  height: 40px;
  border-radius: 10px;
  background: $primary-color;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: opacity 0.15s;

  &:hover { opacity: 0.9; }
}

.confirm-btn-disabled {
  opacity: 0.5;
  pointer-events: none;
}

.confirm-text {
  font-size: 14px;
  font-weight: 600;
  color: $white;
}
</style>
