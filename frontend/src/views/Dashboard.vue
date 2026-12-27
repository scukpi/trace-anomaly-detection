<template>
  <div class="dashboard">
    <PageHeader title="运维仪表盘" subtitle="实时监控微服务调用链健康状态与异常趋势">
      <template #extra>
        <el-button @click="loadStats" :loading="loading">刷新</el-button>
        <el-button type="primary" size="large" :loading="loading" :disabled="!healthReady" @click="quickDetect">
          ⚡ 一键检测
        </el-button>
      </template>
    </PageHeader>

    <el-alert
      v-if="!healthReady"
      title="AI 服务未就绪。请启动 Python 服务并确认已加载 gat_aiops_model.pt。"
      type="warning"
      show-icon
      :closable="false"
      style="margin-bottom: 20px"
    />

    <el-row :gutter="20" class="stats-row">
      <el-col :xs="24" :sm="12" :lg="6">
        <StatCard label="Trace 总数" :value="stats.total" icon="🔗" type="primary" trend="累计上传请求" />
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <StatCard label="已检测" :value="stats.detected" icon="🔬" type="primary" trend="完成 GNN 分析" />
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <StatCard label="异常 Trace" :value="stats.anomaly" icon="🚨" type="danger" trend="需关注的调用链" />
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <StatCard label="异常率" :value="stats.rate" suffix="%" :precision="1" icon="📉" type="warning" trend="整体异常占比" />
      </el-col>
    </el-row>

    <el-row :gutter="20" class="content-row">
      <el-col :xs="24" :lg="10">
        <ModelInfo />

        <div class="panel">
          <div class="panel__header">
            <h3>快速操作</h3>
            <span class="panel__badge">AIOps · GAT</span>
          </div>
          <div class="quick-actions">
            <button class="action-card action-card--primary" @click="quickDetect" :disabled="loading || !healthReady">
              <span class="action-card__icon">🔬</span>
              <span class="action-card__title">一键检测</span>
              <span class="action-card__desc">随机取 1 条 AIOps Trace 并检测</span>
            </button>
            <button class="action-card" @click="batchDetect" :disabled="batchLoading || !healthReady">
              <span class="action-card__icon">📦</span>
              <span class="action-card__title">批量检测 x5</span>
              <span class="action-card__desc">随机导入 5 条 AIOps 并检测</span>
            </button>
            <button class="action-card action-card--aiops" @click="importAiops" :disabled="importLoading || !healthReady">
              <span class="action-card__icon">🌐</span>
              <span class="action-card__title">导入 AIOps 数据</span>
              <span class="action-card__desc">导入测试集 30 条并检测</span>
            </button>
            <button class="action-card action-card--live" @click="$router.push('/live')">
              <span class="action-card__icon">📡</span>
              <span class="action-card__title">实时动态监测</span>
              <span class="action-card__desc">分批灌入数据，滚动实时展示</span>
            </button>
            <button class="action-card" @click="$router.push('/upload')">
              <span class="action-card__icon">📤</span>
              <span class="action-card__title">上传 Trace</span>
              <span class="action-card__desc">粘贴或导入 AIOps JSON</span>
            </button>
            <button class="action-card" @click="$router.push('/compare')">
              <span class="action-card__icon">⚖️</span>
              <span class="action-card__title">对比分析</span>
              <span class="action-card__desc">对比两条 Trace 检测结果</span>
            </button>
          </div>
        </div>

        <div class="panel panel--mini-chart">
          <div class="panel__header"><h3>检测概览</h3></div>
          <div ref="miniChartRef" class="mini-chart" />
        </div>

        <ActivityLog ref="activityLogRef" />
      </el-col>

      <el-col :xs="24" :lg="14">
        <div class="panel">
          <div class="panel__header">
            <h3>最近异常</h3>
            <el-button link type="primary" @click="$router.push('/history')">查看全部 →</el-button>
          </div>

          <div v-if="recentAnomalies.length === 0" class="empty-state">
            <div class="empty-state__icon">🎉</div>
            <p>暂无异常记录，系统运行良好</p>
            <el-button type="primary" plain :disabled="!healthReady" @click="quickDetect">开始第一次检测</el-button>
          </div>

          <div v-else class="anomaly-list">
            <div
              v-for="item in recentAnomalies"
              :key="item.traceRecordId"
              class="anomaly-item"
              @click="$router.push(`/detail/${item.traceRecordId}`)"
            >
              <div class="anomaly-item__left">
                <div class="anomaly-item__status" />
                <div>
                  <div class="anomaly-item__service">{{ item.rootCause || '未知服务' }}</div>
                  <div class="anomaly-item__meta">Trace #{{ item.traceRecordId }} · {{ formatTime(item.detectTime) }}</div>
                </div>
              </div>
              <div class="anomaly-item__right">
                <div class="anomaly-item__score">{{ (item.traceScore * 100).toFixed(0) }}%</div>
                <div class="anomaly-item__label">异常置信度</div>
              </div>
              <span class="anomaly-item__arrow">→</span>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { traceApi, statsApi } from '../api'
import PageHeader from '../components/PageHeader.vue'
import StatCard from '../components/StatCard.vue'
import ModelInfo from '../components/ModelInfo.vue'
import ActivityLog from '../components/ActivityLog.vue'
import { getChartColors, getCardBg, baseChartOption } from '../utils/chartTheme'
import { useSystemHealth } from '../composables/useSystemHealth'
import { useChartResize } from '../composables/useChartResize'

const router = useRouter()
const { health } = useSystemHealth()
const healthReady = computed(() => health.value?.ready)

const loading = ref(false)
const batchLoading = ref(false)
const importLoading = ref(false)
const activityLogRef = ref(null)
const stats = ref({ total: 0, detected: 0, anomaly: 0, normal: 0, rate: 0 })
const recentAnomalies = ref([])
const miniChartRef = ref(null)
let miniChart = null
let refreshTimer = null

function formatTime(t) {
  if (!t) return '-'
  return new Date(t).toLocaleString('zh-CN', { month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
}

function renderMiniChart() {
  if (!miniChartRef.value) return
  const colors = getChartColors()
  if (!miniChart) miniChart = echarts.init(miniChartRef.value)
  miniChart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0, textStyle: { color: colors.text } },
    series: [{
      type: 'pie',
      radius: ['45%', '70%'],
      center: ['50%', '45%'],
      itemStyle: { borderRadius: 8, borderColor: getCardBg(), borderWidth: 2 },
      label: { show: false },
      data: [
        { value: stats.value.normal || 0, name: '正常', itemStyle: { color: colors.success } },
        { value: stats.value.anomaly || 0, name: '异常', itemStyle: { color: colors.danger } },
      ],
    }],
  })
}

useChartResize(() => [miniChart])

async function loadStats() {
  loading.value = true
  try {
    const [traces, summary] = await Promise.all([
      traceApi.list(),
      statsApi.dashboard(),
    ])
    const traceList = traces.data || []
    const s = summary.data || {}
    stats.value = {
      total: traceList.length,
      detected: s.totalDetections || 0,
      anomaly: s.anomalyCount || 0,
      normal: s.normalCount || 0,
      rate: (s.anomalyRate || 0) * 100,
    }
    recentAnomalies.value = s.recentAnomalies || []
    renderMiniChart()
  } catch (e) {
    ElMessage.error(e || '加载统计数据失败')
  } finally {
    loading.value = false
  }
}

async function quickDetect() {
  loading.value = true
  try {
    const res = await traceApi.batchDetect(1)
    const data = res.data || {}
    const first = (data.results || []).find((r) => r.traceRecordId && !r.error)
    if (!first) throw new Error(data.results?.[0]?.error || '检测失败')
    ElMessage.success('AIOps 检测完成！正在跳转详情...')
    await loadStats()
    activityLogRef.value?.load()
    router.push(`/detail/${first.traceRecordId}`)
  } catch (e) {
    ElMessage.error(e || '检测失败')
  } finally {
    loading.value = false
  }
}

async function batchDetect() {
  batchLoading.value = true
  try {
    const res = await traceApi.batchDetect(5)
    const data = res.data || {}
    ElMessage.success(`批量检测完成：成功 ${data.success}/${data.total}，异常 ${data.anomaly} 条`)
    await loadStats()
    activityLogRef.value?.load()
  } catch (e) {
    ElMessage.error(e || '批量检测失败')
    await loadStats()
  } finally {
    batchLoading.value = false
  }
}

async function importAiops() {
  importLoading.value = true
  try {
    const res = await traceApi.importAiops(30, true, 'test')
    const data = res.data || {}
    ElMessage.success(
      `AIOps 导入完成：上传 ${data.uploaded} 条，检测 ${data.detected} 条，异常 ${data.anomaly} 条`
    )
    await loadStats()
    activityLogRef.value?.load()
    const first = (data.results || []).find((r) => r.traceRecordId && !r.error)
    if (first) {
      router.push(`/detail/${first.traceRecordId}`)
    } else {
      router.push('/history')
    }
  } catch (e) {
    ElMessage.error(e || 'AIOps 导入失败，请确认数据集与 AI 服务已就绪')
  } finally {
    importLoading.value = false
  }
}

onMounted(() => {
  loadStats()
  refreshTimer = setInterval(loadStats, 30000)
})
onBeforeUnmount(() => {
  if (miniChart) miniChart.dispose()
  if (refreshTimer) clearInterval(refreshTimer)
})
</script>

<style scoped>
.dashboard { max-width: 1400px; }
.stats-row .el-col, .content-row .el-col { margin-bottom: 20px; }
.panel {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 24px;
  box-shadow: var(--shadow-sm);
  margin-bottom: 20px;
}
.panel__header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; }
.panel__header h3 { font-size: 16px; font-weight: 600; }
.panel__badge { padding: 4px 10px; background: rgba(0,180,216,0.1); color: var(--color-primary); border-radius: 6px; font-size: 11px; font-weight: 600; }
.quick-actions { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.action-card { display: flex; flex-direction: column; align-items: flex-start; padding: 18px; background: var(--surface-muted); border: 1px solid var(--border-color); border-radius: var(--radius-md); cursor: pointer; transition: all var(--transition); text-align: left; }
.action-card:hover:not(:disabled) { background: var(--bg-card); border-color: var(--color-primary); box-shadow: var(--shadow-glow); transform: translateY(-2px); }
.action-card--primary { background: linear-gradient(135deg, rgba(0,180,216,0.08), rgba(123,97,255,0.08)); border-color: rgba(0,180,216,0.25); }
.action-card--aiops { background: linear-gradient(135deg, rgba(16,185,129,0.08), rgba(0,180,216,0.08)); border-color: rgba(16,185,129,0.3); }
.action-card--live { background: linear-gradient(135deg, rgba(239,68,68,0.08), rgba(249,115,22,0.08)); border-color: rgba(239,68,68,0.3); }
.action-card:disabled { opacity: 0.5; cursor: not-allowed; }
.action-card__icon { font-size: 24px; margin-bottom: 8px; }
.action-card__title { font-size: 14px; font-weight: 600; margin-bottom: 4px; }
.action-card__desc { font-size: 12px; color: var(--text-muted); }
.mini-chart { height: 200px; }
.empty-state { text-align: center; padding: 48px 20px; color: var(--text-secondary); }
.empty-state__icon { font-size: 48px; margin-bottom: 12px; }
.empty-state p { margin-bottom: 16px; }
.anomaly-list { display: flex; flex-direction: column; gap: 8px; }
.anomaly-item { display: flex; align-items: center; padding: 16px 20px; background: var(--surface-muted); border: 1px solid var(--border-color); border-radius: var(--radius-md); cursor: pointer; transition: all var(--transition); }
.anomaly-item:hover { background: var(--bg-card); border-color: rgba(239,68,68,0.3); box-shadow: 0 4px 16px rgba(239,68,68,0.08); }
.anomaly-item__left { display: flex; align-items: center; gap: 14px; flex: 1; }
.anomaly-item__status { width: 10px; height: 10px; background: var(--color-danger); border-radius: 50%; box-shadow: 0 0 8px rgba(239,68,68,0.5); animation: pulse 2s infinite; }
.anomaly-item__service { font-size: 15px; font-weight: 600; }
.anomaly-item__meta { font-size: 12px; color: var(--text-muted); margin-top: 2px; }
.anomaly-item__right { text-align: right; margin-right: 16px; }
.anomaly-item__score { font-size: 20px; font-weight: 700; color: var(--color-danger); }
.anomaly-item__label { font-size: 11px; color: var(--text-muted); }
.anomaly-item__arrow { color: var(--text-muted); font-size: 18px; }
</style>
