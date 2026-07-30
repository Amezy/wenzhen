/**
 * Parse article content with embedded image markers.
 * Image markers use the format: ![image](/uploads/articles/xxx.jpg) on a standalone line.
 */

export interface ContentSegment {
  type: 'text' | 'image'
  value: string
}

const IMAGE_LINE_RE = /^!\[image\]\((.+?)\)$/

/** Validate that a URL is safe (relative /uploads/ path or http/https) */
function isSafeImageUrl(url: string): boolean {
  return /^(\/uploads\/|https?:\/\/)/.test(url)
}

/**
 * Parse article content into text and image segments.
 */
export function parseArticleContent(content: string): ContentSegment[] {
  if (!content) return []

  const lines = content.split('\n')
  const segments: ContentSegment[] = []
  let textBuffer: string[] = []

  function flushText() {
    if (textBuffer.length > 0) {
      segments.push({ type: 'text', value: textBuffer.join('\n') })
      textBuffer = []
    }
  }

  for (const line of lines) {
    const match = line.match(IMAGE_LINE_RE)
    if (match && isSafeImageUrl(match[1])) {
      flushText()
      segments.push({ type: 'image', value: match[1] })
    } else {
      textBuffer.push(line)
    }
  }
  flushText()

  return segments
}

/**
 * Extract the first image URL from article content, or null if none found.
 */
export function extractFirstImage(content: string): string | null {
  if (!content) return null
  const lines = content.split('\n')
  for (const line of lines) {
    const match = line.match(IMAGE_LINE_RE)
    if (match && isSafeImageUrl(match[1])) return match[1]
  }
  return null
}
