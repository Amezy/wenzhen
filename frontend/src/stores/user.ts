import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as apiLogin, getProfile, updateProfile as apiUpdateProfile, uploadAvatar as apiUploadAvatar } from '../api/auth'
import { adminLogin as apiAdminLogin } from '../api/admin'
import { getToken, setToken, removeToken, getUserInfo, setUserInfo, removeUserInfo } from '../utils/storage'
import type { UserInfo } from '../types/user'

export const useUserStore = defineStore('user', () => {
  const token = ref<string>('')
  const userInfo = ref<UserInfo | null>(null)
  const loading = ref(false)

  const isLoggedIn = computed(() => !!token.value)
  const role = computed(() => userInfo.value?.role ?? 'patient')
  const isDoctor = computed(() => userInfo.value?.role === 'doctor')
  const isAdmin = computed(() => userInfo.value?.role === 'admin')
  const isSuperAdmin = computed(() => userInfo.value?.role === 'admin' && userInfo.value?.is_super_admin === true)

  function initFromStorage() {
    const storedToken = getToken()
    const storedUser = getUserInfo()
    if (storedToken) {
      token.value = storedToken
    }
    if (storedUser) {
      userInfo.value = storedUser
    }
  }

  async function login(code: string) {
    loading.value = true
    try {
      const res = await apiLogin(code)
      token.value = res.token
      userInfo.value = res.user
      setToken(res.token)
      setUserInfo(res.user)
      return res
    } finally {
      loading.value = false
    }
  }

  async function adminLogin(username: string, password: string) {
    loading.value = true
    try {
      const res = await apiAdminLogin(username, password)
      token.value = res.token
      userInfo.value = res.user
      setToken(res.token)
      setUserInfo(res.user)
      uni.reLaunch({ url: '/pages/admin/patients/patients' })
      return res
    } finally {
      loading.value = false
    }
  }

  async function loadProfile() {
    if (!token.value) return
    try {
      const profile = await getProfile()
      userInfo.value = profile
      setUserInfo(profile)
    } catch {
      // Profile load failed silently
    }
  }

  async function updateNickname(nickname: string) {
    const profile = await apiUpdateProfile({ nickname })
    userInfo.value = profile
    setUserInfo(profile)
  }

  async function uploadAvatar(filePath: string) {
    const { avatar_url } = await apiUploadAvatar(filePath)
    const profile = await apiUpdateProfile({ avatar_url })
    userInfo.value = profile
    setUserInfo(profile)
  }

  function logout() {
    token.value = ''
    userInfo.value = null
    removeToken()
    removeUserInfo()
    uni.reLaunch({ url: '/pages/login/login' })
  }

  return {
    token,
    userInfo,
    loading,
    isLoggedIn,
    role,
    isDoctor,
    isAdmin,
    isSuperAdmin,
    initFromStorage,
    login,
    adminLogin,
    loadProfile,
    updateNickname,
    uploadAvatar,
    logout,
  }
})
