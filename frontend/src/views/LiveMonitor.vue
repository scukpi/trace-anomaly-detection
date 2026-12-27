<template>
  <div class="live-page">
    <PageHeader title="实时动态监测" subtitle="AIOps Trace 分批灌入 · 自动/手动推进 · 调用图实时绘制">
      <template #extra>
        <el-tag v-if="running && mode === 'auto'" type="danger" effect="dark" class="live-tag">
          <span class="live-dot" /> LIVE
        </el-tag>
        <el-tag v-else-if="sessionActive && mode === 'manual'" type="warning">手动模式</el-tag>
        <el-tag v-else-if="paused" type="warning">已暂停</el-tag>
        <el-tag v-else type="info">待命</el-tag>
      </template>
    </PageHeader>

    <el-alert
      v-if="!healthReady"
      title="AI 服务未就绪，请先启动 Python 推理服务（需加载 AIOps 模型）"
      type="warning"
      show-icon
      :closable="false"
      style="margin-bottom: 16px"
    />

    <!-- 控制台 -->
    <div class="control-panel">
      <div class="control-row">
        <div class="control-field">
          <label>推进模式</label>
          <el-radio-group v-model="mode" :disabled="sessionActive" size="default">
            <el-radio-button value="auto">自动推送</el-radio-button>
            <el-radio-button value="manual">手动推进</el-radio-button>
          </el-radio-group>
        </div>
        <div class="control-field">
          <label>每批条数</label>
          <el-input-number v-model="batchSize" :min="1" :max="10" :disabled="sessionActive" />
        </div>
        <div v-if="mode === 'auto'" class="control-field">
          <label>间隔（秒）</label>
          <el-input-number v-model="intervalSec" :min="1" :max="30" :disabled="sessionActive && !paused" />
        </div>
        <div class="control-field">
          <label>数据源</label>
          <el-select v-model="source" :disabled="sessionActive" style="width: 120px">
            <el-option label="测试集" value="test" />
            <el-option label="全集" value="all" />
            <el-option label="训练集" value="train" />
          </el-select>
        </div>
        <div class="control-field">
          <label>目标总量</label>
          <el-input-number v-model="targetTotal" :min="batchSize" :max="500" :step="10" :disabled="sessionActive" />
        </div>
      </div>

      <div class="control-actions">
        <template v-if="mode === 'auto'">
          <el-button type="danger" size="large" :disabled="!healthReady || running" :loading="busy" @click="startAuto">
            ▶ 开始自动监测
          </el-button>
          <el-button v-if="running" size="large" @click="pause">⏸ 暂停</el-button>
          <el-button v-if="paused" type="primary" size="large" @click="resume">▶ 继续</el-button>
          <el-button
            v-if="paused || (!running && sessionActive)"
            type="warning"
            size="large"
            :loading="busy"
            :disabled="!healthReady || finished"
            @click="stepOnce"
          >
            ⏭ 手动推一批
          </el-button>
        </template>
        <template v-else>
          <el-button
            v-if="!sessionActive"
            type="primary"
            size="large"
            :disabled="!healthReady"
            @click="prepareManual"
          >
            🎬 准备手动监测
          </el-button>
          <el-button
            v-else
            type="warning"
            size="large"
            :loading="busy"
            :disabled="!healthReady || finished"
            @click="stepOnce"
          >
            ⏭ 推进下一批
          </el-button>
        </template>
        <el-button size="large" :disabled="!sessionActive" @click="stop">⏹ 结束</el-button>
        <el-button size="large" :disabled="sessionActive || feed.length === 0" @click="clearFeed">清空</el-button>
      </div>

      <div class="progress-row">
        <el-progress
          :percentage="progressPct"
          :stroke-width="10"
          :status="finished ? 'success' : undefined"
        />
        <span class="progress-text">
          已导入 {{ counters.uploaded }} / {{ displayTarget }}
          · 第 {{ batchNo }} 批
          · {{ mode === 'auto' ? '自动' : '手动' }}模式
        </span>
      </div>
    </div>

    <!-- 实时指标 -->
    <el-row :gutter="16" class="metric-row">
      <el-col :xs="12" :sm="6">
        <div class="metric-card" :class="{ 'is-live': running }">
          <div class="metric-card__label">本场已检测</div>
          <div class="metric-card__value">{{ counters.detected }}</div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="metric-card metric-card--danger">
          <div class="metric-card__label">异常</div>
          <div class="metric-card__value">{{ counters.anomaly }}</div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="metric-card metric-card--success">
          <div class="metric-card__label">正常</div>
          <div class="metric-card__value">{{ counters.normal }}</div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="metric-card">
          <div class="metric-card__label">异常率</div>
          <div class="metric-card__value">{{ anomalyRate }}<span>%</span></div>
        </div>
      </el-col>
    </el-row>

    <!-- 调用图 + 趋势图 -->
    <el-row :gutter="20">
      <el-col :xs="24" :lg="14">
        <div class="graph-panel">
          <div class="graph-panel__header">
            <h3>🕸 调用图（实时）</h3>
            <span v-if="selected" class="graph-panel__sub">
              #{{ selected.traceRecordId }} ·
              {{ selected.result === 'anomaly' ? '异常' : '正常' }} ·
              根因 {{ selected.rootCause || '—' }}
            </span>
            <span v-else class="graph-panel__sub">点击左侧检测流中的条目，或等待自动选中最新一条</span>
          </div>
          <div v-if="graphLoading" class="graph-empty">加载调用图…</div>
          <TraceGraph
            v-else-if="graphData.nodes?.length"
            :graph="graphData"
            :propagation-path="propagationPath"
            :height="380"
          />
          <div v-else class="graph-empty">暂无图数据，推进一批检测后将在此绘制服务调用图</div>
        </div>
      </el-col>
      <el-col :xs="24" :lg="10">
        <div class="chart-panel">
          <div class="chart-panel__header"><h3>📈 批次异常趋势</h3></div>
          <div ref="barChartRef" class="trend-chart" />
        </div>
        <div class="chart-panel">
          <div class="chart-panel__header"><h3>📉 异常置信度曲线</h3></div>
          <div ref="lineChartRef" class="trend-chart trend-chart--sm" />
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <el-col :xs="24" :lg="14">
        <div class="feed-panel">
          <div class="feed-panel__header">
            <h3>📡 实时检测流</h3>
            <span class="feed-panel__sub">点击条目可切换调用图 · 双击进详情</span>
          </div>
          <div v-if="!feed.length" class="feed-empty">
            {{ mode === 'auto' ? '点击「开始自动监测」后数据会自动灌入' : '点击「准备手动监测」，再按「推进下一批」' }}
          </div>
          <div v-else class="feed-list">
            <TransitionGroup name="feed">
              <div
                v-for="item in feed"
                :key="item.uid"
                class="feed-item"
                :class="[
                  item.result === 'anomaly' ? 'feed-item--danger' : 'feed-item--ok',
                  selected?.uid === item.uid ? 'feed-item--active' : '',
                ]"
                @click="selectItem(item)"
                @dblclick="goDetail(item)"
              >
                <div class="feed-item__left">
                  <span class="feed-item__badge">{{ item.result === 'anomaly' ? '异常' : '正常' }}</span>
                  <div>
                    <div class="feed-item__title">
                      #{{ item.traceRecordId }} · {{ item.traceId }}
                    </div>
                    <div class="feed-item__meta">
                      第 {{ item.batchIndex }} 批 · {{ item.rootCause || '—' }} · {{ formatTime(item.time) }}
                    </div>
                  </div>
                </div>
                <div class="feed-item__right">
                  <div class="feed-item__score">
                    {{ item.traceScore != null ? (item.traceScore * 100).toFixed(0) + '%' : '—' }}
                  </div>
                  <div class="feed-item__score-label">置信度</div>
                </div>
              </div>
            </TransitionGroup>
          </div>
        </div>
      </el-col>

      <el-col :xs="24" :lg="10">
        <div class="log-panel">
          <div class="log-panel__header"><h3>🖥 监测日志</h3></div>
          <div class="log-lines">
            <div v-for="(line, i) in logs" :key="i" class="log-line">{{ line }}</div>
            <div v-if="!logs.length" class="log-line log-line--muted">等待启动...</div>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import PageHeader from '../components/PageHeader.vue'
import TraceGraph from '../components/TraceGraph.vue'
import { traceApi, resultApi } from '../api'
import { useSystemHealth } from '../composables/useSystemHealth'
import { getChartColors, baseChartOption } from '../utils/chartTheme'
import { useChartResize } from '../composables/useChartResize'

const router = useRouter()
const { health } = useSystemHealth()
const healthReady = computed(() => health.value?.ready)

const mode = ref('auto') // auto | manual
const batchSize = ref(3)
const intervalSec = ref(3)
const source = ref('test')
const targetTotal = ref(30)

const sessionActive = ref(false)
const running = ref(false)
const paused = ref(false)
const busy = ref(false)
const finished = ref(false)
const offset = ref(0)
const batchNo = ref(0)
const feed = ref([])
const logs = ref([])
const batchSeries = ref([])
const scoreSeries = ref([]) // { idx, score, anomaly }

const counters = ref({ uploaded: 0, detected: 0, anomaly: 0, normal: 0 })
const selected = ref(null)
const graphData = ref({ nodes: [], edges: [] })
const propagationPath = ref([])
const graphLoading = ref(false)

const barChartRef = ref(null)
const lineChartRef = ref(null)
let barChart = null
let lineChart = null
let timer = null
let uidSeq = 0

const displayTarget = computed(() => targetTotal.value)
const progressPct = computed(() => {
  if (!displayTarget.value) return 0
  return Math.min(100, Math.round((counters.value.uploaded / displayTarget.value) * 100))
})
const anomalyRate = computed(() => {
  const d = counters.value.detected
  if (!d) return '0.0'
  return ((counters.value.anomaly / d) * 100).toFixed(1)
})

function formatTime(t) {
  if (!t) return ''
  return new Date(t).toLocaleTimeString('zh-CN')
}

function pushLog(msg) {
  const ts = new Date().toLocaleTimeString('zh-CN')
  logs.value.unshift(`[${ts}] ${msg}`)
  if (logs.value.length > 50) logs.value.pop()
}

function resetSessionState() {
  offset.value = 0
  batchNo.value = 0
  feed.value = []
  logs.value = []
  batchSeries.value = []
  scoreSeries.value = []
  counters.value = { uploaded: 0, detected: 0, anomaly: 0, normal: 0 }
  finished.value = false
  paused.value = false
  selected.value = null
  graphData.value = { nodes: [], edges: [] }
  propagationPath.value = []
}

function renderCharts() {
  const colors = getChartColors()

  if (barChartRef.value) {
    if (!barChart) barChart = echarts.init(barChartRef.value)
    const xs = batchSeries.value.map((b) => `B${b.batch}`)
    barChart.setOption({
      ...baseChartOption(),
      tooltip: { trigger: 'axis' },
      legend: { data: ['异常', '正常'], bottom: 0, textStyle: { color: colors.text } },
      grid: { left: 40, right: 16, top: 24, bottom: 40 },
      xAxis: { type: 'category', data: xs, axisLabel: { color: colors.text } },
      yAxis: {
        type: 'value', minInterval: 1,
        axisLabel: { color: colors.text },
        splitLine: { lineStyle: { color: colors.grid, type: 'dashed' } },
      },
      series: [
        {
          name: '异常', type: 'bar', stack: 't',
          itemStyle: { color: colors.danger, borderRadius: [4, 4, 0, 0] },
          data: batchSeries.value.map((b) => b.anomaly),
          animationDuration: 400,
        },
        {
          name: '正常', type: 'bar', stack: 't',
          itemStyle: { color: colors.success, borderRadius: [4, 4, 0, 0] },
          data: batchSeries.value.map((b) => b.normal),
          animationDuration: 400,
        },
      ],
    })
  }

  if (lineChartRef.value) {
    if (!lineChart) lineChart = echarts.init(lineChartRef.value)
    lineChart.setOption({
      ...baseChartOption(),
      tooltip: {
        trigger: 'axis',
        formatter: (params) => {
          const p = params[0]
          const row = scoreSeries.value[p.dataIndex]
          if (!row) return ''
          return `#${row.id}<br/>置信度 ${(row.score * 100).toFixed(1)}%<br/>${row.anomaly ? '异常' : '正常'}`
        },
      },
      grid: { left: 44, right: 16, top: 20, bottom: 28 },
      xAxis: {
        type: 'category',
        data: scoreSeries.value.map((_, i) => String(i + 1)),
        axisLabel: { color: colors.text, interval: 'auto' },
      },
      yAxis: {
        type: 'value', min: 0, max: 1,
        axisLabel: { color: colors.text, formatter: (v) => `${(v * 100).toFixed(0)}%` },
        splitLine: { lineStyle: { color: colors.grid, type: 'dashed' } },
      },
      series: [{
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 7,
        data: scoreSeries.value.map((r) => r.score),
        lineStyle: { width: 2, color: colors.primary },
        itemStyle: {
          color: (p) => (scoreSeries.value[p.dataIndex]?.anomaly ? colors.danger : colors.success),
        },
        areaStyle: {
          color: {
            type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(0,180,216,0.25)' },
              { offset: 1, color: 'rgba(0,180,216,0.02)' },
            ],
          },
        },
        animationDuration: 350,
      }],
    })
  }
}

useChartResize(() => [barChart, lineChart])

async function loadGraph(item) {
  if (!item?.traceRecordId) return
  graphLoading.value = true
  try {
    const res = await resultApi.getByTrace(item.traceRecordId)
    const data = res.data || {}
    if (data.graphJson) {
      graphData.value = typeof data.graphJson === 'string' ? JSON.parse(data.graphJson) : data.graphJson
    } else {
      graphData.value = { nodes: [], edges: [] }
    }
    if (data.propagationPathJson) {
      propagationPath.value = typeof data.propagationPathJson === 'string'
        ? JSON.parse(data.propagationPathJson)
        : (data.propagationPathJson || [])
    } else {
      propagationPath.value = []
    }
  } catch {
    graphData.value = { nodes: [], edges: [] }
    propagationPath.value = []
  } finally {
    graphLoading.value = false
  }
}

async function selectItem(item) {
  selected.value = item
  await loadGraph(item)
}

async function fetchBatch() {
  if (finished.value) return false
  if (counters.value.uploaded >= targetTotal.value) {
    finish('已达目标总量，监测结束')
    return false
  }

  const remain = targetTotal.value - counters.value.uploaded
  const limit = Math.min(batchSize.value, remain)
  busy.value = true

  try {
    const res = await traceApi.importAiops(limit, true, source.value, offset.value)
    const data = res.data || {}
    batchNo.value = data.batchIndex || batchNo.value + 1
    offset.value = data.nextOffset ?? (offset.value + limit)

    const results = data.results || []
    let batchAnom = 0
    let batchNorm = 0
    let latestOk = null

    for (const r of results) {
      if (r.error) {
        pushLog(`失败 #${r.traceRecordId || '?'}: ${r.error}`)
        continue
      }
      uidSeq += 1
      const item = {
        ...r,
        uid: `${r.traceRecordId}-${uidSeq}`,
        batchIndex: batchNo.value,
      }
      feed.value.unshift(item)
      if (feed.value.length > 80) feed.value.pop()

      counters.value.uploaded += 1
      if (r.result) {
        counters.value.detected += 1
        scoreSeries.value.push({
          id: r.traceRecordId,
          score: Number(r.traceScore) || 0,
          anomaly: r.result === 'anomaly',
        })
        if (r.result === 'anomaly') {
          counters.value.anomaly += 1
          batchAnom += 1
        } else {
          counters.value.normal += 1
          batchNorm += 1
        }
      }
      latestOk = item
      await sleep(140)
    }

    batchSeries.value.push({
      batch: batchNo.value,
      anomaly: batchAnom,
      normal: batchNorm,
      total: results.length,
    })
    renderCharts()

    if (latestOk) {
      await selectItem(latestOk)
    }

    pushLog(`第 ${batchNo.value} 批完成：+${results.length} 条（异常 ${batchAnom} / 正常 ${batchNorm}）`)

    if (data.finished || !data.hasMore || counters.value.uploaded >= targetTotal.value) {
      finish(data.finished || !data.hasMore ? '数据集已全部灌入' : '已达目标总量，监测结束')
      return false
    }
    return true
  } catch (e) {
    pushLog(`批次错误: ${e}`)
    ElMessage.error(e || '本批导入失败')
    if (mode.value === 'auto') pause()
    return false
  } finally {
    busy.value = false
  }
}

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms))
}

function scheduleNext() {
  clearTimer()
  if (!running.value || paused.value || mode.value !== 'auto') return
  timer = setTimeout(async () => {
    const more = await fetchBatch()
    if (more && running.value && !paused.value) scheduleNext()
  }, intervalSec.value * 1000)
}

function clearTimer() {
  if (timer) {
    clearTimeout(timer)
    timer = null
  }
}

async function startAuto() {
  if (!healthReady.value) return ElMessage.warning('AI 服务未就绪')
  resetSessionState()
  sessionActive.value = true
  running.value = true
  mode.value = 'auto'
  pushLog(`开始自动监测：每批 ${batchSize.value} 条 / 间隔 ${intervalSec.value}s / 源 ${source.value}`)
  const more = await fetchBatch()
  if (more && running.value && !paused.value) scheduleNext()
}

function prepareManual() {
  if (!healthReady.value) return ElMessage.warning('AI 服务未就绪')
  resetSessionState()
  sessionActive.value = true
  running.value = false
  mode.value = 'manual'
  pushLog(`手动监测已准备：每批 ${batchSize.value} 条，点击「推进下一批」灌入数据`)
  ElMessage.success('已进入手动模式，点击「推进下一批」')
  nextTick(renderCharts)
}

async function stepOnce() {
  if (!sessionActive.value || finished.value || busy.value) return
  // 暂停自动时也可手动推一批
  if (mode.value === 'auto' && running.value && !paused.value) {
    pause()
  }
  await fetchBatch()
}

function pause() {
  paused.value = true
  clearTimer()
  pushLog('自动监测已暂停（可用「手动推一批」）')
}

function resume() {
  if (!sessionActive.value || mode.value !== 'auto') return
  paused.value = false
  running.value = true
  pushLog('自动监测继续')
  scheduleNext()
}

function stop() {
  running.value = false
  paused.value = false
  sessionActive.value = false
  clearTimer()
  pushLog('监测已结束')
}

function finish(msg) {
  running.value = false
  paused.value = false
  finished.value = true
  clearTimer()
  pushLog(msg)
  ElMessage.success(msg)
  renderCharts()
}

function clearFeed() {
  if (sessionActive.value) return
  resetSessionState()
  renderCharts()
}

function goDetail(item) {
  if (item.traceRecordId) router.push(`/detail/${item.traceRecordId}`)
}

onMounted(() => nextTick(renderCharts))

onBeforeUnmount(() => {
  clearTimer()
  barChart?.dispose()
  lineChart?.dispose()
})
</script>

<style scoped>
.live-page { max-width: 1480px; }

.live-tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.live-dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: #fff;
  animation: blink 1s infinite;
}
@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.3; }
}

.control-panel {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 20px 24px;
  margin-bottom: 20px;
  box-shadow: var(--shadow-sm);
}
.control-row {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  align-items: flex-end;
}
.control-field { display: flex; flex-direction: column; gap: 6px; }
.control-field label { font-size: 12px; color: var(--text-muted); }
.control-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 16px;
}
.progress-row { margin-top: 16px; }
.progress-text { display: block; margin-top: 8px; font-size: 12px; color: var(--text-muted); }

.metric-row { margin-bottom: 8px; }
.metric-row .el-col { margin-bottom: 12px; }
.metric-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  padding: 16px 18px;
  box-shadow: var(--shadow-sm);
}
.metric-card.is-live {
  box-shadow: 0 0 0 1px rgba(239,68,68,0.35), 0 0 20px rgba(239,68,68,0.15);
}
.metric-card__label { font-size: 12px; color: var(--text-muted); margin-bottom: 4px; }
.metric-card__value { font-size: 28px; font-weight: 700; color: var(--text-primary); }
.metric-card__value span { font-size: 14px; color: var(--text-secondary); margin-left: 2px; }
.metric-card--danger .metric-card__value { color: var(--color-danger); }
.metric-card--success .metric-card__value { color: var(--color-success); }

.feed-panel, .chart-panel, .log-panel, .graph-panel {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 20px;
  box-shadow: var(--shadow-sm);
  margin-bottom: 20px;
}
.feed-panel__header, .chart-panel__header, .log-panel__header, .graph-panel__header {
  display: flex; align-items: baseline; gap: 10px; margin-bottom: 14px; flex-wrap: wrap;
}
.feed-panel__header h3, .chart-panel__header h3, .log-panel__header h3, .graph-panel__header h3 {
  font-size: 15px; font-weight: 600;
}
.feed-panel__sub, .graph-panel__sub { font-size: 12px; color: var(--text-muted); }

.graph-empty {
  text-align: center;
  padding: 80px 16px;
  color: var(--text-muted);
  font-size: 14px;
  background: var(--surface-muted);
  border-radius: var(--radius-md);
  min-height: 380px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.feed-empty {
  text-align: center;
  padding: 48px 16px;
  color: var(--text-muted);
  font-size: 14px;
}
.feed-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 420px;
  overflow-y: auto;
}
.feed-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 14px 16px;
  border-radius: var(--radius-md);
  border: 1px solid var(--border-color);
  background: var(--surface-muted);
  cursor: pointer;
  transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.2s;
}
.feed-item:hover { transform: translateX(4px); }
.feed-item--active {
  border-color: var(--color-primary, #00b4d8) !important;
  box-shadow: 0 0 0 1px rgba(0,180,216,0.35);
}
.feed-item--danger {
  border-color: rgba(239,68,68,0.35);
  background: rgba(239,68,68,0.06);
}
.feed-item--ok { border-color: rgba(16,185,129,0.25); }
.feed-item__left { display: flex; align-items: center; gap: 12px; min-width: 0; }
.feed-item__badge {
  flex-shrink: 0;
  padding: 4px 10px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 700;
}
.feed-item--danger .feed-item__badge {
  background: rgba(239,68,68,0.15);
  color: var(--color-danger);
}
.feed-item--ok .feed-item__badge {
  background: rgba(16,185,129,0.15);
  color: var(--color-success);
}
.feed-item__title {
  font-size: 13px; font-weight: 600;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 360px;
}
.feed-item__meta { font-size: 12px; color: var(--text-muted); margin-top: 2px; }
.feed-item__right { text-align: right; flex-shrink: 0; }
.feed-item__score { font-size: 20px; font-weight: 700; }
.feed-item--danger .feed-item__score { color: var(--color-danger); }
.feed-item--ok .feed-item__score { color: var(--color-success); }
.feed-item__score-label { font-size: 11px; color: var(--text-muted); }

.feed-enter-active { transition: all 0.45s ease; }
.feed-leave-active { transition: all 0.25s ease; }
.feed-enter-from { opacity: 0; transform: translateY(-16px); }
.feed-leave-to { opacity: 0; transform: translateX(20px); }

.trend-chart { height: 220px; }
.trend-chart--sm { height: 200px; }
.log-lines {
  max-height: 360px;
  overflow-y: auto;
  font-family: 'Cascadia Code', Consolas, monospace;
  font-size: 12px;
  line-height: 1.7;
  background: #0f172a;
  color: #94a3b8;
  border-radius: 8px;
  padding: 12px 14px;
}
.log-line--muted { color: #64748b; }

@media (max-width: 768px) {
  .feed-item__title { max-width: 180px; }
}
</style>
