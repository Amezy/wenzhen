<script setup lang="ts">
import { uploadReport } from '../../api/report'

function goBack() {
  uni.navigateBack()
}

function pickFromAlbum() {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album'],
    success: (res) => doUpload(res.tempFilePaths[0]),
  })
}

function takePhoto() {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['camera'],
    success: (res) => doUpload(res.tempFilePaths[0]),
  })
}

function pickFile() {
  // @ts-ignore - wx.chooseMessageFile for WeChat, fallback to chooseImage for H5
  const chooseFn = typeof wx !== 'undefined' ? wx.chooseMessageFile : null
  if (chooseFn) {
    chooseFn({
      count: 1,
      type: 'all',
      extension: ['jpg', 'jpeg', 'png', 'pdf'],
      success: (res: any) => doUpload(res.tempFiles[0].path),
      fail: () => uni.showToast({ title: '选择文件失败', icon: 'none' }),
    })
  } else {
    // H5 fallback: use chooseImage with album
    uni.chooseImage({
      count: 1,
      sizeType: ['compressed'],
      sourceType: ['album'],
      success: (res) => doUpload(res.tempFilePaths[0]),
      fail: () => uni.showToast({ title: '选择文件失败', icon: 'none' }),
    })
  }
}

function pickWechatFile() {
  // @ts-ignore
  const chooseFn = typeof wx !== 'undefined' ? wx.chooseMessageFile : null
  if (chooseFn) {
    chooseFn({
      count: 1,
      type: 'all',
      extension: ['jpg', 'jpeg', 'png', 'pdf'],
      success: (res: any) => doUpload(res.tempFiles[0].path),
      fail: () => uni.showToast({ title: '选择文件失败', icon: 'none' }),
    })
  } else {
    uni.showToast({ title: '仅微信端支持此功能', icon: 'none' })
  }
}

async function doUpload(filePath: string) {
  uni.showLoading({ title: '上传中...' })
  try {
    const result = await uploadReport(filePath)
    uni.hideLoading()
    uni.navigateTo({
      url: `/pages/chat/chat?sessionId=${result.session_uid}&title=${encodeURIComponent('报告分析')}&autoAnalyze=true`,
    })
  } catch {
    uni.hideLoading()
    uni.showToast({ title: '上传失败，请重试', icon: 'none' })
  }
}
</script>

<template>
  <view class="page">
    <scroll-view class="scroll" scroll-y>
      <!-- Banner -->
      <view class="banner">
        <view class="banner-content">
          <text class="banner-title">看报告 ✨</text>
          <text class="banner-subtitle">解读 » 分析 » 总结 » 归档</text>
        </view>
        <view class="banner-deco">
          <view class="clipboard">
            <view class="clipboard-top" />
            <view class="clipboard-body">
              <view class="clipboard-line" />
              <view class="clipboard-line clipboard-line-short" />
              <view class="clipboard-line" />
            </view>
          </view>
        </view>
      </view>

      <!-- Info card -->
      <view class="info-card">
        <text class="info-title">报告看不懂？上传智慢康，享专业解读！</text>
        <view class="info-body">
          <view class="report-example">
            <view class="report-tag">
              <text class="report-tag-text">报告单示例</text>
            </view>
            <view class="report-box">
              <view class="report-lines">
                <view class="report-row">
                  <text class="report-label">谷丙转氨酶</text>
                  <text class="report-value report-abnormal">999 ↑</text>
                </view>
                <view class="report-row">
                  <text class="report-label">尿酸</text>
                  <text class="report-value report-abnormal">459 ↑</text>
                </view>
                <view class="report-row">
                  <text class="report-label">直接胆红素</text>
                  <text class="report-value report-abnormal">15.9 ↑</text>
                </view>
              </view>
            </view>
          </view>
          <view class="arrow-icon">
            <text class="arrow-text">»</text>
          </view>
          <view class="features">
            <view class="feature-item">
              <view class="feature-check" />
              <text class="feature-text">数值解读</text>
            </view>
            <view class="feature-item">
              <view class="feature-check" />
              <text class="feature-text">原因分析</text>
            </view>
            <view class="feature-item">
              <view class="feature-check" />
              <text class="feature-text">风险评估</text>
            </view>
            <view class="feature-item">
              <view class="feature-check" />
              <text class="feature-text">诊疗建议</text>
            </view>
          </view>
        </view>
      </view>

      <!-- Upload section -->
      <view class="upload-section">
        <text class="upload-title">选择你的上传方式：</text>
        <text class="upload-subtitle">支持上传病历 | 检查检验报告单 | 体检报告等文件</text>
        <view class="upload-options">
          <view class="upload-option" @tap="pickFromAlbum">
            <view class="upload-icon-wrap">
              <view class="css-icon icon-album">
                <view class="album-frame" />
                <view class="album-mountain" />
                <view class="album-sun" />
              </view>
            </view>
            <text class="upload-label">相册</text>
          </view>
          <view class="upload-option" @tap="takePhoto">
            <view class="upload-icon-wrap">
              <view class="css-icon icon-camera">
                <view class="camera-top" />
                <view class="camera-body" />
                <view class="camera-lens" />
              </view>
            </view>
            <text class="upload-label">拍照</text>
          </view>
          <view class="upload-option" @tap="pickFile">
            <view class="upload-icon-wrap">
              <view class="css-icon icon-folder">
                <view class="folder-tab" />
                <view class="folder-body" />
              </view>
            </view>
            <text class="upload-label">本机文件</text>
          </view>
          <view class="upload-option" @tap="pickWechatFile">
            <view class="upload-icon-wrap">
              <view class="css-icon icon-wechat">
                <view class="wechat-bubble" />
                <view class="wechat-bubble2" />
              </view>
            </view>
            <text class="upload-label">微信文件</text>
          </view>
        </view>
      </view>
    </scroll-view>

    <!-- Bottom panel -->
    <view class="bottom-panel">
      <view class="bottom-header">
        <view class="bottom-header-left">
          <text class="bottom-icon">+</text>
          <text class="bottom-title">看报告</text>
        </view>
        <text class="bottom-close" @tap="goBack">×</text>
      </view>
      <view class="bottom-input-wrap">
        <view class="input-container">
          <text class="bottom-hint-text">请上传【本人】的报告~</text>
        </view>
        <view class="send-btn send-btn-disabled">
          <image class="send-icon-img" src="/static/icon-send.png" mode="aspectFit" />
        </view>
      </view>
    </view>
  </view>
</template>

<style scoped lang="scss">
@import '../../uni.scss';

.page {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: $bg-color;
}

.scroll {
  flex: 1;
  overflow: hidden;
}

/* Banner */
.banner {
  background: linear-gradient(135deg, #1a6dfa 0%, #4facfe 100%);
  padding: 40rpx 32rpx 48rpx;
  position: relative;
  overflow: hidden;
  border-bottom-left-radius: 32rpx;
  border-bottom-right-radius: 32rpx;
}

.banner-content {
  position: relative;
  z-index: 1;
}

.banner-title {
  font-size: 48rpx;
  font-weight: bold;
  color: $white;
  display: block;
  margin-bottom: 12rpx;
}

.banner-subtitle {
  font-size: $font-size-sm;
  color: rgba(255, 255, 255, 0.8);
}

.banner-deco {
  position: absolute;
  right: 32rpx;
  top: 16rpx;
  width: 160rpx;
  height: 140rpx;
}

/* Clipboard decoration */
.clipboard {
  position: absolute;
  right: 10rpx;
  top: 10rpx;
  width: 100rpx;
  height: 120rpx;
}

.clipboard-top {
  width: 40rpx;
  height: 12rpx;
  background: rgba(255, 255, 255, 0.5);
  border-radius: 6rpx;
  margin: 0 auto 0;
  position: relative;
  top: 6rpx;
  z-index: 1;
}

.clipboard-body {
  width: 80rpx;
  height: 96rpx;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 8rpx;
  margin: 0 auto;
  padding: 20rpx 12rpx;
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}

.clipboard-line {
  height: 4rpx;
  background: rgba(255, 255, 255, 0.5);
  border-radius: 2rpx;
}

.clipboard-line-short {
  width: 60%;
}

/* Info card */
.info-card {
  margin: -24rpx 24rpx 24rpx;
  background: $white;
  border-radius: $radius-lg;
  padding: 32rpx;
  box-shadow: $shadow-base;
  position: relative;
  z-index: 2;
}

.info-title {
  font-size: $font-size-md;
  font-weight: bold;
  color: $text-primary;
  display: block;
  margin-bottom: 24rpx;
  text-align: center;
}

.info-body {
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.report-example {
  flex: 1;
  position: relative;
}

.report-tag {
  position: absolute;
  top: 0;
  left: 0;
  background: $text-primary;
  border-radius: 8rpx 0 8rpx 0;
  padding: 4rpx 16rpx;
  z-index: 1;
}

.report-tag-text {
  font-size: 20rpx;
  color: $white;
}

.report-box {
  background: #f0f5ff;
  border-radius: $radius-base;
  padding: 40rpx 16rpx 16rpx;
  min-height: 160rpx;
}

.report-lines {
  display: flex;
  flex-direction: column;
  gap: 12rpx;
}

.report-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 4rpx 8rpx;
  background: rgba(255, 255, 255, 0.7);
  border-radius: 6rpx;
}

.report-label {
  font-size: 20rpx;
  color: $text-secondary;
}

.report-value {
  font-size: 20rpx;
  font-weight: bold;
}

.report-abnormal {
  color: #ee0a24;
}

.arrow-icon {
  flex-shrink: 0;
  width: 48rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.arrow-text {
  font-size: 40rpx;
  color: $primary-color;
  font-weight: 300;
}

.features {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.feature-check {
  width: 32rpx;
  height: 32rpx;
  border-radius: 50%;
  background: linear-gradient(135deg, #4facfe 0%, #1989fa 100%);
  position: relative;

  &::after {
    content: '';
    position: absolute;
    left: 10rpx;
    top: 6rpx;
    width: 10rpx;
    height: 16rpx;
    border: solid $white;
    border-width: 0 3rpx 3rpx 0;
    transform: rotate(45deg);
  }
}

.feature-text {
  font-size: $font-size-base;
  color: $text-primary;
  font-weight: 500;
}

/* Upload section */
.upload-section {
  padding: 8rpx 24rpx 32rpx;
}

.upload-title {
  font-size: $font-size-md;
  font-weight: bold;
  color: $text-primary;
  display: block;
  margin-bottom: 8rpx;
}

.upload-subtitle {
  font-size: $font-size-xs;
  color: $text-secondary;
  display: block;
  margin-bottom: 24rpx;
}

.upload-options {
  display: flex;
  gap: 20rpx;
}

.upload-option {
  flex: 1;
  background: #edf4ff;
  border-radius: $radius-lg;
  padding: 28rpx 12rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12rpx;
  transition: all 0.2s ease;

  &:active {
    background: #dbe9ff;
  }
}

.upload-icon-wrap {
  width: 64rpx;
  height: 64rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.upload-label {
  font-size: $font-size-sm;
  color: $text-primary;
}

/* CSS Icons */
$icon-color: #5b8def;

.css-icon {
  position: relative;
}

/* Album icon */
.icon-album {
  width: 44rpx;
  height: 36rpx;
}

.album-frame {
  width: 44rpx;
  height: 36rpx;
  border: 3rpx solid $icon-color;
  border-radius: 6rpx;
  position: absolute;
  top: 0;
  left: 0;
}

.album-mountain {
  position: absolute;
  bottom: 6rpx;
  left: 8rpx;
  width: 0;
  height: 0;
  border-left: 12rpx solid transparent;
  border-right: 12rpx solid transparent;
  border-bottom: 14rpx solid $icon-color;
  transform: rotate(180deg);
}

.album-sun {
  position: absolute;
  top: 8rpx;
  right: 8rpx;
  width: 10rpx;
  height: 10rpx;
  border-radius: 50%;
  background: $icon-color;
}

/* Camera icon */
.icon-camera {
  width: 44rpx;
  height: 38rpx;
}

.camera-top {
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 18rpx;
  height: 8rpx;
  background: $icon-color;
  border-radius: 4rpx 4rpx 0 0;
}

.camera-body {
  position: absolute;
  bottom: 0;
  left: 0;
  width: 44rpx;
  height: 30rpx;
  border: 3rpx solid $icon-color;
  border-radius: 6rpx;
}

.camera-lens {
  position: absolute;
  bottom: 7rpx;
  left: 50%;
  transform: translateX(-50%);
  width: 16rpx;
  height: 16rpx;
  border: 3rpx solid $icon-color;
  border-radius: 50%;
}

/* Folder icon */
.icon-folder {
  width: 44rpx;
  height: 36rpx;
}

.folder-tab {
  position: absolute;
  top: 0;
  left: 0;
  width: 20rpx;
  height: 10rpx;
  background: $icon-color;
  border-radius: 4rpx 4rpx 0 0;
}

.folder-body {
  position: absolute;
  top: 8rpx;
  left: 0;
  width: 44rpx;
  height: 28rpx;
  border: 3rpx solid $icon-color;
  border-radius: 4rpx 6rpx 6rpx 6rpx;
}

/* WeChat icon */
.icon-wechat {
  width: 44rpx;
  height: 38rpx;
}

.wechat-bubble {
  position: absolute;
  top: 0;
  left: 0;
  width: 28rpx;
  height: 22rpx;
  border: 3rpx solid $icon-color;
  border-radius: 12rpx 12rpx 12rpx 2rpx;
}

.wechat-bubble2 {
  position: absolute;
  bottom: 0;
  right: 0;
  width: 24rpx;
  height: 18rpx;
  border: 3rpx solid $icon-color;
  border-radius: 12rpx 12rpx 2rpx 12rpx;
}

/* Bottom panel */
.bottom-panel {
  flex-shrink: 0;
  background: $white;
  border-top-left-radius: 32rpx;
  border-top-right-radius: 32rpx;
  box-shadow: 0 -4rpx 24rpx rgba(0, 0, 0, 0.08);
  padding: 24rpx 32rpx;
  padding-bottom: calc(24rpx + env(safe-area-inset-bottom));
}

.bottom-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16rpx;
}

.bottom-header-left {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.bottom-icon {
  font-size: 28rpx;
  font-weight: bold;
  color: $primary-color;
}

.bottom-title {
  font-size: $font-size-lg;
  font-weight: bold;
  color: $text-primary;
}

.bottom-close {
  font-size: 48rpx;
  color: $text-placeholder;
  font-weight: 300;
  line-height: 1;
  padding: 0 8rpx;
}

.bottom-input-wrap {
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.input-container {
  flex: 1;
  background: $bg-color;
  border-radius: 38rpx;
  height: 76rpx;
  padding: 0 28rpx;
  display: flex;
  align-items: center;
}

.bottom-hint-text {
  flex: 1;
  font-size: $font-size-base;
  color: $text-placeholder;
  line-height: 76rpx;
}

.send-btn {
  width: 76rpx;
  height: 76rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.send-btn-active {
  background: $primary-color;
  box-shadow: 0 4rpx 16rpx rgba(25, 137, 250, 0.35);
}

.send-btn-disabled {
  background: #d0d0d0;
}

.send-icon-img {
  width: 38rpx;
  height: 38rpx;
  margin-left: 4rpx;
  margin-top: -4rpx;
}
</style>
