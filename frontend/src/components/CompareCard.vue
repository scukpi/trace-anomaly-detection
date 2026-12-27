<template>
  <div class="compare-card" v-if="data">
    <div class="compare-card__header">
      <span class="label-badge">{{ label }}</span>
      <el-tag :type="data.result === 'anomaly' ? 'danger' : 'success'" size="small">
        {{ data.result === 'anomaly' ? '异常' : '正常' }}
      </el-tag>
    </div>
    <div class="compare-card__metrics">
      <div><span>Trace ID</span><strong>#{{ data.traceRecordId }}</strong></div>
      <div><span>异常置信度</span><strong>{{ (data.traceScore * 100).toFixed(1) }}%</strong></div>
      <div><span>根因服务</span><strong>{{ data.rootCause || '—' }}</strong></div>
      <div><span>根因置信度</span><strong>{{ data.rootCauseScore ? (data.rootCauseScore * 100).toFixed(1) + '%' : '—' }}</strong></div>
    </div>
    <TraceGraph v-if="data.graph" :graph="data.graph" :propagation-path="data.propagationPath || []" />
  </div>
</template>

<script setup>
import TraceGraph from './TraceGraph.vue'

defineProps({
  data: Object,
  label: { type: String, default: 'A' },
})
</script>

<style scoped>
.compare-card { margin-top: 16px; }
.compare-card__header { display: flex; align-items: center; gap: 10px; margin-bottom: 16px; }
.label-badge {
  width: 28px; height: 28px; background: var(--color-primary); color: #fff;
  border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 700;
}
.compare-card__metrics {
  display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 16px;
}
.compare-card__metrics div {
  padding: 10px; background: var(--surface-muted); border-radius: 8px; font-size: 13px;
}
.compare-card__metrics span { display: block; color: var(--text-muted); margin-bottom: 4px; }
.compare-card__metrics strong { color: var(--text-primary); }
</style>
