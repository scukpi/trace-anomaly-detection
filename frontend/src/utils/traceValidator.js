/**
 * 客户端 Trace JSON 校验
 */
export function validateTraceJson(jsonStr) {
  const result = { valid: false, errors: [], warnings: [], traceId: null, spanCount: 0, services: [] }

  let data
  try {
    data = JSON.parse(jsonStr)
  } catch (e) {
    result.errors.push(`JSON 格式错误: ${e.message}`)
    return result
  }

  if (!data.spans || !Array.isArray(data.spans)) {
    result.errors.push('缺少 spans 数组')
    return result
  }

  result.traceId = data.traceId || null
  result.spanCount = data.spans.length

  if (data.spans.length < 2) {
    result.errors.push('spans 至少需要 2 个节点才能构建调用图')
  }

  const services = new Set()
  const spanIds = new Set()

  data.spans.forEach((span, i) => {
    if (!span.spanId) result.errors.push(`Span[${i}] 缺少 spanId`)
    if (!span.service) result.errors.push(`Span[${i}] 缺少 service`)
    else {
      if (services.has(span.service)) {
        result.warnings.push(`服务 "${span.service}" 重复出现，将自动聚合`)
      }
      services.add(span.service)
    }
    if (span.spanId) {
      if (spanIds.has(span.spanId)) result.errors.push(`spanId "${span.spanId}" 重复`)
      spanIds.add(span.spanId)
    }
    if (span.duration === undefined) result.warnings.push(`Span[${i}] 缺少 duration`)
    if (span.status === 'ERROR') result.warnings.push(`检测到 ERROR: ${span.service}`)
    if (span.duration > 200) result.warnings.push(`${span.service} 耗时 ${span.duration}ms 偏高`)
  })

  const hasRoot = data.spans.some((s) => !s.parentSpanId)
  if (!hasRoot) result.warnings.push('未找到根 Span（parentSpanId 为 null）')

  result.services = [...services]
  result.valid = result.errors.length === 0
  return result
}

export function downloadJson(data, filename) {
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}
