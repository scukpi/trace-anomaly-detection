<template>
  <div class="model-panel" v-loading="loading">
    <div class="panel__header">
      <h3>🧠 AI 模型信息</h3>
      <div class="panel__actions">
        <el-button link type="primary" @click="load">刷新</el-button>
        <el-tag :type="model.loaded ? 'success' : 'danger'" size="small">
          {{ model.loaded ? '已加载' : '未加载' }}
        </el-tag>
      </div>
    </div>
    <div class="model-grid">
      <div class="model-item"><span>模型</span><strong>{{ model.name || 'GAT' }}</strong></div>
      <div class="model-item"><span>版本</span><strong>{{ model.version || 'GAT-AIOps-v1' }}</strong></div>
      <div class="model-item"><span>架构</span><strong>{{ model.architecture || 'GAT' }}</strong></div>
      <div class="model-item"><span>服务数</span><strong>{{ model.numServices || '—' }}</strong></div>
      <div class="model-item"><span>数据</span><strong>{{ model.dataset ? 'AIOps 真实' : 'AIOps' }}</strong></div>
    </div>
    <div v-if="metrics" class="metrics-row">
      <div class="metric"><span>Trace F1</span><strong>{{ fmt(metrics.test?.trace_f1) }}</strong></div>
      <div class="metric"><span>Root@1</span><strong>{{ fmt(metrics.test?.root_cause_at_1) }}</strong></div>
      <div class="metric"><span>AUC</span><strong>{{ fmt(metrics.test?.trace_auc) }}</strong></div>
    </div>
    <div v-if="hasComparison" class="comparison-row">
      <div class="comparison-item">
        <span>GAT F1</span>
        <strong>{{ fmt(gatF1) }}</strong>
      </div>
      <div class="comparison-item">
        <span>GCN F1</span>
        <strong>{{ fmt(gcnF1) }}</strong>
      </div>
      <div class="comparison-item">
        <span>GAT Root@1</span>
        <strong>{{ fmt(gatRoot1) }}</strong>
      </div>
      <div class="comparison-item">
        <span>GCN Root@1</span>
        <strong>{{ fmt(gcnRoot1) }}</strong>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { resultApi } from '../api'

const model = ref({})
const metrics = ref(null)
const comparison = ref(null)
const loading = ref(false)

function fmt(v) { return v != null ? (v * 100).toFixed(1) + '%' : '—' }

const hasComparison = computed(() => !!(comparison.value?.gat || comparison.value?.gcn))
const gatF1 = computed(() => comparison.value?.gat?.test?.trace_f1 ?? comparison.value?.gat?.trace_f1)
const gcnF1 = computed(() => comparison.value?.gcn?.test?.trace_f1 ?? comparison.value?.gcn?.trace_f1)
const gatRoot1 = computed(() => comparison.value?.gat?.test?.root_cause_at_1)
const gcnRoot1 = computed(() => comparison.value?.gcn?.test?.root_cause_at_1)

async function load() {
  loading.value = true
  try {
    const res = await resultApi.modelInfo()
    model.value = res.data || {}
    metrics.value = res.data?.metrics || null
    comparison.value = res.data?.comparison || null
  } finally { loading.value = false }
}

onMounted(load)
</script>

<style scoped>
.model-panel {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 24px;
  box-shadow: var(--shadow-sm);
  margin-bottom: 20px;
}
.panel__header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.panel__actions { display: flex; align-items: center; gap: 8px; }
.panel__header h3 { font-size: 16px; font-weight: 600; }
.model-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 16px; }
.model-item { padding: 10px; background: var(--surface-muted); border-radius: 8px; font-size: 13px; }
.model-item span { display: block; color: var(--text-muted); margin-bottom: 2px; }
.metrics-row { display: flex; gap: 12px; }
.metric {
  flex: 1; text-align: center; padding: 12px;
  background: linear-gradient(135deg, rgba(0,180,216,0.08), rgba(123,97,255,0.08));
  border-radius: 8px;
}
.metric span { display: block; font-size: 11px; color: var(--text-muted); }
.metric strong { font-size: 18px; color: var(--color-primary); }
.comparison-row { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 12px; padding-top: 12px; border-top: 1px dashed var(--border-color); }
.comparison-item {
  flex: 1; text-align: center; padding: 10px; background: var(--surface-muted); border-radius: 8px; font-size: 13px;
}
.comparison-item span { display: block; color: var(--text-muted); margin-bottom: 4px; }
.comparison-item strong { color: var(--text-primary); }
</style>
