<template>

  <div class="stats-page" v-loading="loading">

    <PageHeader title="统计分析" subtitle="各微服务异常率分布与每日检测趋势" />



    <ModelInfo />



    <el-empty v-if="!loading && isEmpty" description="暂无检测数据，请先在仪表盘执行检测">

      <el-button type="primary" @click="$router.push('/dashboard')">去检测</el-button>

    </el-empty>



    <el-row v-else :gutter="20">

      <el-col :xs="24" :lg="12">

        <div class="chart-panel">

          <div class="chart-panel__header">

            <h3>🔥 服务异常率排行</h3>

            <span class="chart-panel__sub">按异常概率降序</span>

          </div>

          <div ref="barRef" class="chart" />

        </div>

      </el-col>

      <el-col :xs="24" :lg="12">

        <div class="chart-panel">

          <div class="chart-panel__header">

            <h3>📅 每日检测趋势</h3>

            <span class="chart-panel__sub">总量 vs 异常数</span>

          </div>

          <div ref="lineRef" class="chart" />

        </div>

      </el-col>

    </el-row>

  </div>

</template>



<script setup>

import { ref, computed, onMounted, onBeforeUnmount } from 'vue'

import * as echarts from 'echarts'

import { ElMessage } from 'element-plus'

import { statsApi } from '../api'

import PageHeader from '../components/PageHeader.vue'

import ModelInfo from '../components/ModelInfo.vue'

import { getChartColors, baseChartOption, gradientBar } from '../utils/chartTheme'

import { useChartResize } from '../composables/useChartResize'



const barRef = ref(null)

const lineRef = ref(null)

const loading = ref(false)

const serviceCount = ref(0)

const dailyCount = ref(0)

let barChart = null

let lineChart = null



const isEmpty = computed(() => serviceCount.value === 0 && dailyCount.value === 0)



async function load() {

  loading.value = true

  try {

    const [serviceRes, dailyRes] = await Promise.all([

      statsApi.serviceAnomaly(),

      statsApi.daily(),

    ])



    const services = serviceRes.data?.services || []

    serviceCount.value = services.length

    const colors = getChartColors()



    if (barRef.value) {

      if (!barChart) barChart = echarts.init(barRef.value)

      barChart.setOption({

        ...baseChartOption(),

        tooltip: {

          trigger: 'axis',

          formatter: (p) => `${p[0].name}<br/>异常率: <b>${(p[0].value * 100).toFixed(1)}%</b>`,

        },

        xAxis: {

          type: 'category',

          data: services.map((s) => s.service),

          axisLabel: { rotate: 30, color: colors.text },

          axisLine: { lineStyle: { color: colors.grid } },

        },

        yAxis: {

          type: 'value',

          max: 1,

          axisLabel: { formatter: (v) => `${(v * 100).toFixed(0)}%`, color: colors.text },

          splitLine: { lineStyle: { color: colors.grid, type: 'dashed' } },

        },

        series: [{

          type: 'bar',

          barWidth: '50%',

          itemStyle: { borderRadius: [6, 6, 0, 0] },

          data: services.map((s) => ({

            value: s.anomalyRate,

            itemStyle: {

              color: s.anomalyRate > 0.5

                ? gradientBar('#ef4444', '#f97316')

                : gradientBar(colors.primary, colors.accent),

            },

          })),

        }],

      })

    }



    const daily = dailyRes.data || {}

    dailyCount.value = (daily.totals || []).reduce((a, b) => a + b, 0)



    if (lineRef.value) {

      if (!lineChart) lineChart = echarts.init(lineRef.value)

      lineChart.setOption({

        ...baseChartOption(),

        tooltip: { trigger: 'axis' },

        legend: { data: ['总检测数', '异常数'], bottom: 0, textStyle: { color: colors.text } },

        xAxis: {

          type: 'category',

          data: daily.dates || [],

          axisLabel: { color: colors.text },

          axisLine: { lineStyle: { color: colors.grid } },

        },

        yAxis: {

          type: 'value',

          axisLabel: { color: colors.text },

          splitLine: { lineStyle: { color: colors.grid, type: 'dashed' } },

        },

        series: [

          {

            name: '总检测数',

            type: 'line',

            smooth: true,

            symbol: 'circle',

            symbolSize: 8,

            lineStyle: { width: 3, color: colors.primary },

            itemStyle: { color: colors.primary },

            areaStyle: {

              color: {

                type: 'linear', x: 0, y: 0, x2: 0, y2: 1,

                colorStops: [

                  { offset: 0, color: 'rgba(0, 180, 216, 0.25)' },

                  { offset: 1, color: 'rgba(0, 180, 216, 0)' },

                ],

              },

            },

            data: daily.totals || [],

          },

          {

            name: '异常数',

            type: 'line',

            smooth: true,

            symbol: 'circle',

            symbolSize: 8,

            lineStyle: { width: 3, color: colors.danger },

            itemStyle: { color: colors.danger },

            areaStyle: {

              color: {

                type: 'linear', x: 0, y: 0, x2: 0, y2: 1,

                colorStops: [

                  { offset: 0, color: 'rgba(239, 68, 68, 0.2)' },

                  { offset: 1, color: 'rgba(239, 68, 68, 0)' },

                ],

              },

            },

            data: daily.anomalies || [],

          },

        ],

      })

    }

  } catch (e) {

    ElMessage.error(e || '加载统计数据失败')

  } finally {

    loading.value = false

  }

}



useChartResize(() => [barChart, lineChart])



onMounted(load)

onBeforeUnmount(() => {

  if (barChart) barChart.dispose()

  if (lineChart) lineChart.dispose()

})

</script>



<style scoped>

.chart-panel {

  background: var(--bg-card);

  border: 1px solid var(--border-color);

  border-radius: var(--radius-lg);

  padding: 24px;

  box-shadow: var(--shadow-sm);

  margin-bottom: 20px;

}



.chart-panel__header {

  display: flex;

  align-items: baseline;

  gap: 12px;

  margin-bottom: 16px;

}



.chart-panel__header h3 {

  font-size: 16px;

  font-weight: 600;

}



.chart-panel__sub {

  font-size: 12px;

  color: var(--text-muted);

}



.chart { width: 100%; height: 380px; }

</style>


