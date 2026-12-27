<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import * as echarts from 'echarts'
import { getChartColors, baseChartOption, gradientBar } from '../utils/chartTheme'
import { useChartResize } from '../composables/useChartResize'

const props = defineProps({
  nodes: { type: Array, default: () => [] },
  title: { type: String, default: '' },
})

const chartRef = ref(null)
let chart = null

function render() {
  if (!chartRef.value || !props.nodes.length) return
  if (!chart) chart = echarts.init(chartRef.value)

  const services = props.nodes.map((n) => n.label || n.id)
  const durations = props.nodes.map((n) => n.duration || 0)

  const colors = getChartColors()
  chart.setOption({
    ...baseChartOption(),
    tooltip: {
      trigger: 'axis',
      formatter: (p) => `${p[0].name}<br/>耗时: <b>${p[0].value} ms</b>`,
    },
    xAxis: {
      type: 'category',
      data: services,
      axisLabel: { color: colors.text },
      axisLine: { lineStyle: { color: colors.grid } },
    },
    yAxis: {
      type: 'value',
      name: 'ms',
      nameTextStyle: { color: colors.text },
      axisLabel: { color: colors.text },
      splitLine: { lineStyle: { color: colors.grid, type: 'dashed' } },
    },
    series: [{
      type: 'bar',
      barWidth: '45%',
      itemStyle: { borderRadius: [6, 6, 0, 0] },
      data: durations.map((v, i) => ({
        value: v,
        itemStyle: {
          color: props.nodes[i].anomaly || props.nodes[i].score >= 0.5
            ? gradientBar('#ef4444', '#f97316')
            : gradientBar(colors.primary, colors.accent),
        },
      })),
    }],
  })
}

useChartResize(() => [chart])

onMounted(render)
onBeforeUnmount(() => { if (chart) chart.dispose() })
watch(() => props.nodes, render, { deep: true })
</script>

<style scoped>
.chart-container { width: 100%; height: 300px; }
</style>
