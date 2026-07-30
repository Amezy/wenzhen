<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  content: string
}>()

const nodes = computed(() => {
  return parseMarkdown(props.content)
})

function parseMarkdown(text: string): any[] {
  if (!text) return []

  // Convert markdown to rich-text nodes
  const nodes: any[] = []
  const lines = text.split('\n')

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i]

    // Code block start
    if (line.startsWith('```')) {
      const codeLines: string[] = []
      i++
      while (i < lines.length && !lines[i].startsWith('```')) {
        codeLines.push(lines[i])
        i++
      }
      nodes.push({
        name: 'pre',
        attrs: { style: 'background:#f6f8fa;padding:8px;border-radius:4px;overflow-x:auto;font-size:12px;line-height:1.6;margin:4px 0;display:block;' },
        children: [{
          name: 'code',
          attrs: { style: 'font-family:monospace;white-space:pre-wrap;word-break:break-all;' },
          children: [{ type: 'text', text: codeLines.join('\n') }],
        }],
      })
      continue
    }

    // Heading
    if (line.startsWith('### ')) {
      nodes.push({
        name: 'p',
        attrs: { style: 'font-size:15px;font-weight:bold;margin:6px 0 3px;' },
        children: parseInline(line.slice(4)),
      })
      continue
    }
    if (line.startsWith('## ')) {
      nodes.push({
        name: 'p',
        attrs: { style: 'font-size:16px;font-weight:bold;margin:8px 0 4px;' },
        children: parseInline(line.slice(3)),
      })
      continue
    }
    if (line.startsWith('# ')) {
      nodes.push({
        name: 'p',
        attrs: { style: 'font-size:18px;font-weight:bold;margin:10px 0 5px;' },
        children: parseInline(line.slice(2)),
      })
      continue
    }

    // Unordered list
    if (line.startsWith('- ') || line.startsWith('* ')) {
      nodes.push({
        name: 'p',
        attrs: { style: 'margin:2px 0;padding-left:10px;' },
        children: [
          { name: 'span', attrs: { style: 'margin-right:4px;' }, children: [{ type: 'text', text: '•' }] },
          ...parseInline(line.slice(2)),
        ],
      })
      continue
    }

    // Ordered list
    const orderedMatch = line.match(/^(\d+)\.\s(.*)/)
    if (orderedMatch) {
      nodes.push({
        name: 'p',
        attrs: { style: 'margin:2px 0;padding-left:10px;' },
        children: [
          { name: 'span', attrs: { style: 'margin-right:4px;' }, children: [{ type: 'text', text: `${orderedMatch[1]}.` }] },
          ...parseInline(orderedMatch[2]),
        ],
      })
      continue
    }

    // Empty line
    if (line.trim() === '') {
      nodes.push({
        name: 'p',
        attrs: { style: 'margin:4px 0;' },
        children: [{ type: 'text', text: ' ' }],
      })
      continue
    }

    // Normal paragraph
    nodes.push({
      name: 'p',
      attrs: { style: 'margin:2px 0;line-height:1.7;' },
      children: parseInline(line),
    })
  }

  return nodes
}

function parseInline(text: string): any[] {
  const nodes: any[] = []
  let remaining = text

  while (remaining.length > 0) {
    // Bold: **text**
    const boldMatch = remaining.match(/\*\*([^*]+)\*\*/)
    // Inline code: `code`
    const codeMatch = remaining.match(/`([^`]+)`/)

    let nextBold = boldMatch ? remaining.indexOf(boldMatch[0]) : Infinity
    let nextCode = codeMatch ? remaining.indexOf(codeMatch[0]) : Infinity

    if (nextBold === Infinity && nextCode === Infinity) {
      // No more markdown
      nodes.push({ type: 'text', text: remaining })
      break
    }

    if (nextBold < nextCode) {
      // Text before bold
      if (nextBold > 0) {
        nodes.push({ type: 'text', text: remaining.slice(0, nextBold) })
      }
      // Bold text
      nodes.push({
        name: 'span',
        attrs: { style: 'font-weight:bold;' },
        children: [{ type: 'text', text: boldMatch![1] }],
      })
      remaining = remaining.slice(nextBold + boldMatch![0].length)
    } else {
      // Text before code
      if (nextCode > 0) {
        nodes.push({ type: 'text', text: remaining.slice(0, nextCode) })
      }
      // Inline code
      nodes.push({
        name: 'span',
        attrs: { style: 'background:#f0f0f0;padding:1px 4px;border-radius:2px;font-family:monospace;font-size:12px;' },
        children: [{ type: 'text', text: codeMatch![1] }],
      })
      remaining = remaining.slice(nextCode + codeMatch![0].length)
    }
  }

  return nodes
}
</script>

<template>
  <rich-text :nodes="nodes" class="markdown-content" />
</template>

<style scoped lang="scss">
.markdown-content {
  line-height: 1.7;
  font-size: 28rpx;
  color: #333333;
  word-break: break-word;
}
</style>
