import { onMounted, onBeforeUnmount } from 'vue'

export function useChartResize(getCharts) {
  let observer = null

  function resize() {
    const charts = typeof getCharts === 'function' ? getCharts() : getCharts
    ;(charts || []).forEach((c) => c?.resize?.())
  }

  onMounted(() => {
    window.addEventListener('resize', resize)
    observer = new MutationObserver(resize)
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] })
  })

  onBeforeUnmount(() => {
    window.removeEventListener('resize', resize)
    observer?.disconnect()
  })

  return { resize }
}
