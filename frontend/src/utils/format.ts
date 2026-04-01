/**
 * Normalize timestamp: backend returns UTC without timezone marker,
 * append 'Z' so JavaScript correctly interprets it as UTC.
 */
function normalizeTimestamp(dateStr: string): string {
  if (!dateStr) return dateStr
  if (/[Zz]$/.test(dateStr) || /[+-]\d{2}:\d{2}$/.test(dateStr)) return dateStr
  return dateStr + 'Z'
}

/**
 * Format date/time for display
 */
export function formatTime(dateStr: string): string {
  if (!dateStr) return ''
  const date = new Date(normalizeTimestamp(dateStr))
  const now = new Date()

  const diff = now.getTime() - date.getTime()
  const diffMinutes = Math.floor(diff / (1000 * 60))
  const diffHours = Math.floor(diff / (1000 * 60 * 60))
  const diffDays = Math.floor(diff / (1000 * 60 * 60 * 24))

  if (diffMinutes < 1) {
    return '刚刚'
  } else if (diffMinutes < 60) {
    return `${diffMinutes}分钟前`
  } else if (diffHours < 24) {
    return `${diffHours}小时前`
  } else if (diffDays < 7) {
    return `${diffDays}天前`
  } else {
    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const currentYear = now.getFullYear()
    if (year === currentYear) {
      return `${month}-${day}`
    }
    return `${year}-${month}-${day}`
  }
}

/**
 * Format time for message display (HH:mm)
 */
export function formatMessageTime(dateStr: string): string {
  if (!dateStr) return ''
  const date = new Date(normalizeTimestamp(dateStr))
  const y = date.getFullYear()
  const m = String(date.getMonth() + 1).padStart(2, '0')
  const d = String(date.getDate()).padStart(2, '0')
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  return `${y}-${m}-${d} ${hours}:${minutes}`
}

/**
 * Truncate text with ellipsis
 */
export function truncate(text: string, maxLength: number): string {
  if (!text) return ''
  if (text.length <= maxLength) return text
  return text.slice(0, maxLength) + '...'
}

/**
 * Generate a unique ID
 */
export function generateId(): string {
  return `local_${Date.now()}_${Math.random().toString(36).slice(2)}`
}

/**
 * Get current ISO time string
 */
export function nowISO(): string {
  return new Date().toISOString()
}
