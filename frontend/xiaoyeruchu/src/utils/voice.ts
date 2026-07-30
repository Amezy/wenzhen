import { ref } from 'vue'

export type VoiceState = 'idle' | 'listening' | 'thinking' | 'speaking'

// 获取微信同声传译插件（未在 manifest 声明/未授权的小程序会抛错，捕获后降级为不可用）
function getPlugin(): any {
  // #ifdef MP-WEIXIN
  try {
    // @ts-ignore
    return requirePlugin('WechatSI')
  } catch (e) {
    return null
  }
  // #endif
  // #ifndef MP-WEIXIN
  return null
  // #endif
}

/** 断句正则：在中文标点和换行后切分 */
const SPLIT_RE = /(?<=[。！？；\n])/

export function useVoiceService() {
  const state = ref<VoiceState>('idle')
  const recognizedText = ref('')
  const speakingText = ref('')

  let sentenceQueue: string[] = []
  let buffer = ''
  let interrupted = false
  let streamDone = false
  let playingResolve: (() => void) | null = null
  let audioCtx: any = null

  const plugin = getPlugin()
  const voiceManager = plugin?.getRecordRecognitionManager?.()

  // ============ ASR ============

  function startListening(): Promise<string> {
    if (!voiceManager) {
      return Promise.reject(new Error('语音插件不可用'))
    }

    return new Promise((resolve, reject) => {
      state.value = 'listening'
      recognizedText.value = ''
      let silenceTimer: ReturnType<typeof setTimeout> | null = null
      let lastRecognized = ''

      voiceManager.onRecognize = (res: any) => {
        const text = res.result || ''
        recognizedText.value = text
        // 只在文字实际变化时重置 3 秒静默计时
        if (text.trim() && text !== lastRecognized) {
          lastRecognized = text
          if (silenceTimer) clearTimeout(silenceTimer)
          silenceTimer = setTimeout(() => {
            voiceManager.stop()
          }, 3000)
        }
      }

      voiceManager.onStop = (res: any) => {
        if (silenceTimer) { clearTimeout(silenceTimer); silenceTimer = null }
        const finalResult = res.result || recognizedText.value
        recognizedText.value = finalResult
        if (finalResult.trim()) {
          resolve(finalResult.trim())
        } else {
          reject(new Error('未识别到语音'))
        }
      }

      voiceManager.onError = (err: any) => {
        if (silenceTimer) { clearTimeout(silenceTimer); silenceTimer = null }
        state.value = 'idle'
        reject(err)
      }

      voiceManager.start({ lang: 'zh_CN', duration: 30000 })
    })
  }

  function stopListening() {
    voiceManager?.stop()
  }

  // ============ TTS（使用 InnerAudioContext 播放）============

  function speak(text: string): Promise<void> {
    if (!plugin) return Promise.resolve()
    speakingText.value = text

    return new Promise((resolve) => {
      plugin.textToSpeech({
        lang: 'zh_CN',
        tts: true,
        content: text,
        success: (res: any) => {
          if (interrupted) { resolve(); return }
          // 销毁旧实例
          if (audioCtx) {
            try { audioCtx.destroy() } catch {}
          }
          // @ts-ignore
          audioCtx = wx.createInnerAudioContext()
          audioCtx.src = res.filename

          let resolved = false
          const done = () => {
            if (resolved) return
            resolved = true
            resolve()
          }

          audioCtx.onEnded(done)
          audioCtx.onError(done)
          audioCtx.play()
        },
        fail: () => {
          resolve()
        },
      })
    })
  }

  // ============ 断句 + TTS 队列 ============

  function feedChunk(chunk: string) {
    buffer += chunk
    const parts = buffer.split(SPLIT_RE)
    buffer = parts.pop() || ''
    for (const part of parts) {
      if (part.trim()) {
        sentenceQueue.push(part)
      }
    }
    if (state.value === 'thinking' && sentenceQueue.length > 0) {
      state.value = 'speaking'
      playQueue()
    }
  }

  function flushBuffer() {
    if (buffer.trim()) {
      sentenceQueue.push(buffer)
      buffer = ''
    }
    streamDone = true
    // 如果还没开始播放（比如全部内容不含断句标点），启动播放
    if (state.value === 'thinking' && sentenceQueue.length > 0) {
      state.value = 'speaking'
      playQueue()
    }
    notifyQueue()
  }

  async function playQueue() {
    while (!interrupted) {
      if (sentenceQueue.length > 0) {
        const sentence = sentenceQueue.shift()!
        await speak(sentence)
      } else if (streamDone) {
        break
      } else {
        await new Promise<void>((resolve) => {
          playingResolve = resolve
          setTimeout(resolve, 200)
        })
        playingResolve = null
      }
    }
    if (!interrupted) {
      speakingText.value = ''
      state.value = 'idle'
    }
  }

  function notifyQueue() {
    playingResolve?.()
  }

  function interrupt() {
    interrupted = true
    sentenceQueue = []
    buffer = ''
    speakingText.value = ''
    // 停止当前音频播放
    if (audioCtx) {
      try { audioCtx.stop(); audioCtx.destroy() } catch {}
      audioCtx = null
    }
    state.value = 'idle'
  }

  function reset() {
    interrupted = false
    streamDone = false
    sentenceQueue = []
    buffer = ''
    recognizedText.value = ''
    speakingText.value = ''
  }

  function prepareForResponse() {
    reset()
    state.value = 'thinking'
  }

  return {
    state,
    recognizedText,
    speakingText,
    startListening,
    stopListening,
    speak,
    feedChunk,
    flushBuffer,
    notifyQueue,
    interrupt,
    reset,
    prepareForResponse,
  }
}
