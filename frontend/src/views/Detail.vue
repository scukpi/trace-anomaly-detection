<template>
  <div v-loading="loading" class="detail-page">
    <el-empty v-if="loadError" :description="loadError">
      <el-button type="primary" @click="$router.push('/history')">返回历史</el-button>
    </el-empty>
    <template v-else>
    <div class="detail-header">
      <button class="back-btn" @click="$router.back()">← 返回</button>
      <div class="detail-header__info">
        <h1>检测详情</h1>
        <code class="trace-id">{{ traceId }}</code>
      </div>
      <div class="detail-header__actions" v-if="result">
        <el-button @click="showRawTrace = true">查看原始 Trace</el-button>
        <el-button @click="exportResult">导出报告</el-button>
        <el-button @click="goCompare">加入对比</el-button>
        <el-button type="primary" :loading="redetecting" @click="redetect">重新检测</el-button>
      </div>
      <div v-if="result" class="result-badge" :class="isAnomaly ? 'result-badge--danger' : 'result-badge--success'">
        {{ isAnomaly ? '⚠ 异常' : '✓ 正常' }}
      </div>
    </div>

    <template v-if="result">
      <el-row :gutter="20" class="top-row">
        <el-col :xs="24" :lg="8">
          <div class="metric-cards">
            <div class="metric-card">
              <div class="metric-card__label">异常置信度</div>
              <div class="metric-card__value" :class="{ 'text-danger': isAnomaly }">
                {{ (result.traceScore * 100).toFixed(1) }}<span>%</span>
              </div>
              <div class="metric-card__bar">
                <div class="metric-card__bar-fill" :style="{ width: (result.traceScore * 100) + '%' }" />
              </div>
            </div>
            <div class="metric-card">
              <div class="metric-card__label">根因服务</div>
              <div class="metric-card__value metric-card__value--sm">
                {{ result.rootCause || '—' }}
              </div>
            </div>
            <div class="metric-card">
              <div class="metric-card__label">根因置信度</div>
              <div class="metric-card__value">
                {{ result.rootCauseScore ? (result.rootCauseScore * 100).toFixed(1) + '%' : '—' }}
              </div>
            </div>
            <div class="metric-card">
              <div class="metric-card__label">模型版本</div>
              <div class="metric-card__value metric-card__value--sm">{{ result.modelVersion || 'GAT-AIOps-v1' }}</div>
            </div>
          </div>

          <div v-if="propagationPath.length" class="path-panel">
            <h3>🔗 异常传播路径</h3>
            <div class="path-flow">
              <template v-for="(node, idx) in propagationPath" :key="node">
                <div class="path-node" :class="{ 'path-node--root': idx === 0 }">
                  <span class="path-node__icon">{{ idx === 0 ? '🎯' : '⚙' }}</span>
                  <span class="path-node__name">{{ node }}</span>
                  <span v-if="idx === 0" class="path-node__tag">根因</span>
                </div>
                <div v-if="idx < propagationPath.length - 1" class="path-arrow">
                  <svg width="20" height="20" viewBox="0 0 20 20"><path d="M10 3v14M10 17l-4-4M10 17l4-4" stroke="currentColor" stroke-width="2" fill="none"/></svg>
                </div>
              </template>
            </div>
          </div>
        </el-col>

        <el-col :xs="24" :lg="16">
          <div class="graph-panel">
            <div class="graph-panel__header">
              <h3>调用链拓扑图</h3>
              <span class="graph-panel__hint">点击节点查看详情 · 红色为异常节点</span>
            </div>
            <TraceGraph
              :graph="graphData"
              :propagation-path="propagationPath"
              @node-click="onNodeClick"
            />
          </div>
        </el-col>
      </el-row>

      <el-row :gutter="20" v-if="graphData.nodes.length">
        <el-col :xs="24" :lg="12">
          <div class="chart-panel">
            <h3>⏱ 服务耗时分析</h3>
            <DurationChart :nodes="graphData.nodes" />
          </div>
        </el-col>
        <el-col :xs="24" :lg="12">
          <div class="chart-panel">
            <h3>🎯 节点异常分数</h3>
            <div ref="scoreChartRef" class="chart" />
          </div>
        </el-col>
      </el-row>
    </template>

    <el-drawer v-model="showRawTrace" title="原始 Trace 数据" size="500px">
      <pre class="raw-json">{{ rawTraceJson }}</pre>
    </el-drawer>

    <el-drawer v-model="drawerVisible" title="节点详情" size="360px" class="node-drawer">
      <div v-if="selectedNode" class="node-detail">
        <div class="node-detail__header">
          <div class="node-detail__avatar" :class="{ 'node-detail__avatar--danger': selectedNode.score >= 0.5 }">
            {{ (selectedNode.id || '').charAt(0).toUpperCase() }}
          </div>
          <div>
            <h3>{{ selectedNode.id }}</h3>
            <span class="node-detail__status" :class="selectedNode.status === 'ERROR' ? 'text-danger' : 'text-success'">
              {{ selectedNode.status }}
            </span>
          </div>
        </div>
        <div class="node-detail__metrics">
          <div class="node-metric">
            <span class="node-metric__label">耗时</span>
            <span class="node-metric__value">{{ selectedNode.duration }} ms</span>
          </div>
          <div class="node-metric">
            <span class="node-metric__label">异常分数</span>
            <span class="node-metric__value" :class="{ 'text-danger': selectedNode.score >= 0.5 }">
              {{ (selectedNode.score * 100).toFixed(1) }}%
            </span>
          </div>
        </div>
      </div>
    </el-drawer>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { traceApi, resultApi } from '../api'
import TraceGraph from '../components/TraceGraph.vue'
import DurationChart from '../components/DurationChart.vue'
import { getChartColors, baseChartOption, gradientBar } from '../utils/chartTheme'
import { useSystemHealth } from '../composables/useSystemHealth'
import { useChartResize } from '../composables/useChartResize'
import { downloadJson } from '../utils/traceValidator'

const route = useRoute()
const router = useRouter()
const { health } = useSystemHealth()
const loading = ref(false)
const loadError = ref('')
const redetecting = ref(false)
const traceId = ref('')
const result = ref(null)
const rawTraceJson = ref('')
const graphData = ref({ nodes: [], edges: [] })
const propagationPath = ref([])
const drawerVisible = ref(false)
const showRawTrace = ref(false)
const selectedNode = ref(null)
const scoreChartRef = ref(null)
let scoreChart = null
const recordId = computed(() => route.params.id)

const isAnomaly = computed(() => result.value?.result === 'anomaly')

function applyResult(data) {
  result.value = data
  if (data.graphJson) graphData.value = JSON.parse(data.graphJson)
  if (data.propagationPathJson) propagationPath.value = JSON.parse(data.propagationPathJson)
  if (data.nodeScoresJson) renderScoreChart(JSON.parse(data.nodeScoresJson))
}

function goCompare() {
  router.push({ path: '/compare', query: { id1: recordId.value } })
}

async function redetect() {
  redetecting.value = true
  try {
    const res = await traceApi.detect(recordId.value)
    applyResult(res.data)
    ElMessage.success('重新检测完成')
  } catch (e) {
    ElMessage.error(e || '重新检测失败')
  } finally {
    redetecting.value = false
  }
}

function exportResult() {
  if (!result.value) return
  const report = {
    traceId: traceId.value,
    detectTime: result.value.detectTime,
    result: result.value.result,
    traceScore: result.value.traceScore,
    rootCause: result.value.rootCause,
    rootCauseScore: result.value.rootCauseScore,
    nodeScores: result.value.nodeScoresJson ? JSON.parse(result.value.nodeScoresJson) : {},
    modelVersion: result.value.modelVersion,
    propagationPath: propagationPath.value,
    graph: graphData.value,
  }
  downloadJson(report, `trace-report-${traceId.value}.json`)
  ElMessage.success('报告已导出')
}

function onNodeClick(node) {
  selectedNode.value = node
  drawerVisible.value = true
}

function renderScoreChart(nodeScores) {
  if (!scoreChartRef.value || !nodeScores) return
  const colors = getChartColors()
  if (!scoreChart) scoreChart = echarts.init(scoreChartRef.value)
  const entries = Object.entries(nodeScores)
  scoreChart.setOption({
    ...baseChartOption(),
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: entries.map(([k]) => k),
      axisLabel: { color: colors.text },
    },
    yAxis: {
      type: 'value',
      max: 1,
      axisLabel: { formatter: (v) => `${(v * 100).toFixed(0)}%`, color: colors.text },
      splitLine: { lineStyle: { color: colors.grid, type: 'dashed' } },
    },
    series: [{
      type: 'bar',
      barWidth: '45%',
      itemStyle: { borderRadius: [6, 6, 0, 0] },
      data: entries.map(([, v]) => ({
        value: v,
        itemStyle: {
          color: v >= 0.5 ? gradientBar('#ef4444', '#f97316') : gradientBar('#10b981', '#34d399'),
        },
      })),
    }],
  })
}

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    const id = route.params.id
    const [traceRes, resultRes] = await Promise.all([
      traceApi.get(id),
      resultApi.getByTrace(id),
    ])
    traceId.value = traceRes.data?.traceId || id
    rawTraceJson.value = JSON.stringify(traceRes.data?.rawJson, null, 2)

    let data = resultRes.data
    if (!data) {
      if (!health.value?.ready) {
        loadError.value = 'AI 服务未就绪，无法自动检测。请先启动 Python 服务并训练模型。'
        return
      }
      await traceApi.detect(id)
      const newRes = await resultApi.getByTrace(id)
      data = newRes.data
    }

    if (data) applyResult(data)
    else loadError.value = '未找到检测结果'
  } catch (e) {
    loadError.value = e || '加载失败，请检查 Trace 是否存在'
  } finally {
    loading.value = false
  }
}

useChartResize(() => [scoreChart])

onMounted(load)
onBeforeUnmount(() => { if (scoreChart) scoreChart.dispose() })
</script>

<style scoped>
.detail-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 28px;
  flex-wrap: wrap;
}

.detail-header__actions {
  display: flex;
  gap: 8px;
  margin-left: auto;
}

.back-btn {
  padding: 8px 16px;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  cursor: pointer;
  font-size: 14px;
  transition: all var(--transition);
}

.back-btn:hover {
  border-color: var(--color-primary);
  color: var(--color-primary);
}

.detail-header__info h1 {
  font-size: 22px;
  font-weight: 700;
  margin-bottom: 4px;
}

.trace-id {
  font-size: 13px;
  color: var(--color-primary);
  background: rgba(0, 180, 216, 0.08);
  padding: 3px 10px;
  border-radius: 6px;
}

.result-badge {
  margin-left: auto;
  padding: 10px 20px;
  border-radius: var(--radius-md);
  font-size: 15px;
  font-weight: 700;
}

.result-badge--danger {
  background: rgba(239, 68, 68, 0.1);
  color: var(--color-danger);
  border: 1px solid rgba(239, 68, 68, 0.25);
}

.result-badge--success {
  background: rgba(16, 185, 129, 0.1);
  color: var(--color-success);
  border: 1px solid rgba(16, 185, 129, 0.25);
}

.metric-cards {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 20px;
}

.metric-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  padding: 18px;
  box-shadow: var(--shadow-sm);
}

.metric-card__label {
  font-size: 12px;
  color: var(--text-muted);
  margin-bottom: 6px;
  font-weight: 500;
}

.metric-card__value {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
}

.metric-card__value span { font-size: 16px; color: var(--text-secondary); }
.metric-card__value--sm { font-size: 18px; }

.text-danger { color: var(--color-danger) !important; }
.text-success { color: var(--color-success) !important; }

.metric-card__bar {
  margin-top: 10px;
  height: 4px;
  background: var(--border-color);
  border-radius: 2px;
  overflow: hidden;
}

.metric-card__bar-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--color-danger), #f97316);
  border-radius: 2px;
  transition: width 0.8s ease;
}

.path-panel {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 24px;
  box-shadow: var(--shadow-sm);
}

.path-panel h3 {
  font-size: 15px;
  font-weight: 600;
  margin-bottom: 20px;
}

.path-flow {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.path-node {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 24px;
  background: var(--surface-muted);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  width: 100%;
  max-width: 240px;
}

.path-node--root {
  background: rgba(239, 68, 68, 0.06);
  border-color: rgba(239, 68, 68, 0.25);
}

.path-node__name { font-weight: 600; flex: 1; }

.path-node__tag {
  padding: 2px 8px;
  background: var(--color-danger);
  color: #fff;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 600;
}

.path-arrow { color: var(--color-warning); }

.graph-panel, .chart-panel {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 24px;
  box-shadow: var(--shadow-sm);
  margin-bottom: 20px;
}

.graph-panel__header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 16px;
}

.graph-panel__header h3, .chart-panel h3 {
  font-size: 15px;
  font-weight: 600;
}

.graph-panel__hint {
  font-size: 12px;
  color: var(--text-muted);
}

.chart { height: 300px; }

.node-detail__header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}

.node-detail__avatar {
  width: 48px;
  height: 48px;
  background: linear-gradient(135deg, var(--color-success), #34d399);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 20px;
  font-weight: 700;
}

.node-detail__avatar--danger {
  background: linear-gradient(135deg, var(--color-danger), #f97316);
}

.node-detail__header h3 { font-size: 18px; font-weight: 600; }

.node-detail__metrics { display: flex; flex-direction: column; gap: 16px; }

.node-metric {
  display: flex;
  justify-content: space-between;
  padding: 14px;
  background: var(--surface-muted);
  border-radius: var(--radius-md);
}

.node-metric__label { color: var(--text-secondary); font-size: 14px; }
.node-metric__value { font-weight: 700; font-size: 16px; }

.top-row .el-col { margin-bottom: 20px; }

.raw-json {
  background: #1e293b;
  color: #e2e8f0;
  padding: 16px;
  border-radius: var(--radius-md);
  font-size: 12px;
  line-height: 1.6;
  overflow: auto;
  max-height: 70vh;
  font-family: 'Cascadia Code', Consolas, monospace;
}
</style>
