<script setup lang="ts">
import { onMounted } from 'vue'
import { useUserStore } from '../../../stores/user'

const userStore = useUserStore()

onMounted(() => {
  if (!userStore.isLoggedIn) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }
  if (!userStore.isDoctor) {
    uni.reLaunch({ url: '/pages/patient-home/patient-home' })
    return
  }
  uni.reLaunch({ url: '/pages/doctor/patients/patients' })
})
</script>

<template>
  <view />
</template>
