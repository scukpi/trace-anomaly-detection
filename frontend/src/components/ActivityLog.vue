<template>
  <div class="activity-panel">
    <div class="panel__header">
      <h3>📜 操作日志</h3>
      <el-button link type="primary" @click="load">刷新</el-button>
    </div>
    <div v-if="!logs.length" class="empty">暂无操作记录</div>
    <div v-else class="log-list">
      <div v-for="log in logs" :key="log.id" class="log-item">
        <span class="log-action" :class="'log-action--' + log.action.toLowerCase()">{{ actionLabel(log.action) }}</span>
        <span class="log-detail">{{ log.detail }}</span>
        <span class="log-time">{{ formatTime(log.createdAt) }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { resultApi } from '../api'

const logs = ref([])

const labels = {
  UPLOAD: '上传', DETECT: '检测', DELETE: '删除', BATCH_DETECT: '批量',
  IMPORT_AIOPS: '导入', LOGIN: '登录', REGISTER: '注册',
}

function actionLabel(a) { return labels[a] || a }
function formatTime(t) {
  if (!t) return ''
  return new Date(t).toLocaleString('zh-CN', { month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
}

async function load() {
  try {
    const res = await resultApi.logs()
    logs.value = (res.data || []).slice(0, 8)
  } catch { logs.value = [] }
}

onMounted(load)
defineExpose({ load })
</script>

<style scoped>
.activity-panel {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 24px;
  box-shadow: var(--shadow-sm);
}
.panel__header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.panel__header h3 { font-size: 16px; font-weight: 600; }
.empty { text-align: center; color: var(--text-muted); padding: 24px; font-size: 13px; }
.log-list { display: flex; flex-direction: column; gap: 8px; max-height: 280px; overflow-y: auto; }
.log-item {
  display: grid;
  grid-template-columns: 60px 1fr auto;
  gap: 10px;
  align-items: center;
  padding: 10px 12px;
  background: var(--surface-muted);
  border-radius: 8px;
  font-size: 12px;
}
.log-action--login, .log-action--register { background: rgba(16,185,129,0.1); color: var(--color-success); }
.log-action {
  padding: 2px 8px;
  border-radius: 4px;
  font-weight: 600;
  text-align: center;
  background: rgba(0,180,216,0.1);
  color: var(--color-primary);
}
.log-action--detect, .log-action--batch_detect { background: rgba(239,68,68,0.1); color: var(--color-danger); }
.log-action--delete { background: rgba(245,158,11,0.1); color: var(--color-warning); }
.log-detail { color: var(--text-secondary); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.log-time { color: var(--text-muted); white-space: nowrap; }
</style>
