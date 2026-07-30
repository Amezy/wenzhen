<script setup lang="ts">
import { onLaunch, onShow, onHide } from '@dcloudio/uni-app'
import { useUserStore } from '@shared/stores/user'

onLaunch(() => {
  const userStore = useUserStore()
  userStore.initFromStorage()
  // Refresh profile from API to keep avatar_url etc. up to date
  if (userStore.isLoggedIn) {
    userStore.loadProfile()
  }
})

onShow(() => {
  // App shown
})

onHide(() => {
  // App hidden
})
</script>

<style lang="scss">

/* 全局基础样式 */
page {
  background-color: $bg-color;
  font-size: $font-size-base;
  color: $text-primary;
  font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Helvetica Neue', sans-serif;
}

view, text, image, scroll-view, input, textarea, button {
  box-sizing: border-box;
}

.flex {
  display: flex;
}

.flex-col {
  flex-direction: column;
}

.flex-1 {
  flex: 1;
}

.items-center {
  align-items: center;
}

.justify-center {
  justify-content: center;
}

.justify-between {
  justify-content: space-between;
}

.text-center {
  text-align: center;
}

.text-right {
  text-align: right;
}

.text-primary {
  color: $primary-color;
}

.text-secondary {
  color: $text-secondary;
}

.text-placeholder {
  color: $text-placeholder;
}

.text-sm {
  font-size: $font-size-sm;
}

.text-xs {
  font-size: $font-size-xs;
}

.font-bold {
  font-weight: bold;
}

.mt-base {
  margin-top: $spacing-base;
}

.mb-base {
  margin-bottom: $spacing-base;
}


</style>
