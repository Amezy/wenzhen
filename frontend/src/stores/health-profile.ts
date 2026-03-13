import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getHealthProfile, updateHealthProfile } from '../api/health-profile'
import type { HealthProfile, HealthProfileUpdateRequest } from '../types/health-profile'

export const useHealthProfileStore = defineStore('health-profile', () => {
  const profile = ref<HealthProfile | null>(null)
  const loading = ref(false)

  async function fetchProfile() {
    loading.value = true
    try {
      profile.value = await getHealthProfile()
    } catch {
      // Profile may not exist yet
      profile.value = null
    } finally {
      loading.value = false
    }
  }

  async function updateProfile(data: HealthProfileUpdateRequest) {
    loading.value = true
    try {
      profile.value = await updateHealthProfile(data)
      return profile.value
    } finally {
      loading.value = false
    }
  }

  return {
    profile,
    loading,
    fetchProfile,
    updateProfile,
  }
})
