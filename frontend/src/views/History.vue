<template>
  <div class="history-page">
    <PageHeader title="检测历史" subtitle="查看、搜索、管理所有 Trace 异常检测结果" />

    <!-- 筛选工具栏 -->
    <div class="toolbar">
      <div class="toolbar__filters">
        <el-radio-group v-model="filter" @change="load">
          <el-radio-button value="all">全部</el-radio-button>
          <el-radio-button value="anomaly">仅异常</el-radio-button>
          <el-radio-button value="normal">仅正常</el-radio-button>
        </el-radio-group>
        <el-input
          v-model="keyword"
          placeholder="搜索根因服务 / Trace ID..."
          clearable
          class="toolbar__search"
          @clear="load"
          @keyup.enter="load"
        >
          <template #prefix>
            <span class="search-icon">🔍</span>
          </template>
        </el-input>
        <el-button type="primary" plain @click="load">搜索</el-button>
        <el-button @click="resetFilters">重置</el-button>
      </div>
      <div class="toolbar__actions">
        <el-button :disabled="!records.length" @click="exportAll">导出 JSON</el-button>
        <el-button
          type="danger"
          plain
          :disabled="!selectedIds.length"
          :loading="batchDeleting"
          @click="handleBatchDelete"
        >
          批量删除 ({{ selectedIds.length }})
        </el-button>
        <el-button
          type="primary"
          :disabled="selectedIds.length !== 2"
          @click="goCompare"
        >
          对比选中 ({{ selectedIds.length }}/2)
        </el-button>
      </div>
    </div>

    <!-- 统计摘要 -->
    <div v-if="records.length" class="summary-bar">
      <span class="summary-item">共 <strong>{{ records.length }}</strong> 条</span>
      <span class="summary-item summary-item--danger">异常 <strong>{{ anomalyCount }}</strong></span>
      <span class="summary-item summary-item--success">正常 <strong>{{ normalCount }}</strong></span>
      <span v-if="selectedIds.length" class="summary-item summary-item--hint">
        已选 {{ selectedIds.length }} 条
        <template v-if="selectedIds.length === 2">，可对比</template>
        <template v-else-if="selectedIds.length > 2">，可批量删除（对比需恰好 2 条）</template>
        <template v-else>，再选 1 条可对比，或批量删除</template>
        <el-button link type="primary" size="small" @click="clearSelection">清空</el-button>
      </span>
    </div>

    <div class="table-panel" v-loading="loading">
      <!-- 空状态 -->
      <div v-if="!loading && !records.length" class="empty-state">
        <div class="empty-state__icon">📋</div>
        <h3>暂无检测记录</h3>
        <p>{{ hasFilters ? '没有符合筛选条件的记录，试试调整筛选' : '上传或生成 Trace 并完成检测后，记录会显示在这里' }}</p>
        <div class="empty-state__actions">
          <el-button v-if="hasFilters" @click="resetFilters">清除筛选</el-button>
          <el-button type="primary" @click="$router.push('/upload')">去检测</el-button>
        </div>
      </div>

      <template v-else>
        <el-table
          ref="tableRef"
          :data="pagedRecords"
          row-key="traceRecordId"
          stripe
          class="history-table"
          highlight-current-row
          @selection-change="onSelect"
          @row-click="onRowClick"
        >
          <el-table-column type="selection" width="46" :reserve-selection="true" />
          <el-table-column prop="traceRecordId" label="ID" width="72" sortable>
            <template #default="{ row }">
              <span class="id-badge">#{{ row.traceRecordId }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="result" label="结果" width="100">
            <template #default="{ row }">
              <span class="result-tag" :class="row.result === 'anomaly' ? 'result-tag--danger' : 'result-tag--success'">
                {{ row.result === 'anomaly' ? '异常' : '正常' }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="rootCause" label="根因服务" min-width="110">
            <template #default="{ row }">
              <span v-if="row.rootCause" class="service-name">{{ row.rootCause }}</span>
              <span v-else class="text-muted">—</span>
            </template>
          </el-table-column>
          <el-table-column prop="traceScore" label="异常置信度" width="150" sortable :sort-method="sortByScore">
            <template #default="{ row }">
              <div class="score-cell">
                <div class="score-bar">
                  <div
                    class="score-bar__fill"
                    :style="{ width: scorePercent(row) + '%', background: scoreColor(row.traceScore) }"
                  />
                </div>
                <span class="score-text">{{ scorePercent(row).toFixed(1) }}%</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="modelVersion" label="模型" width="90" class-name="hide-sm">
            <template #default="{ row }">
              <span class="model-tag">{{ row.modelVersion || 'GAT-AIOps-v1' }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="detectTime" label="检测时间" width="168" sortable>
            <template #default="{ row }">
              <span class="time-text">{{ formatTime(row.detectTime) }}</span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="168" align="right">
            <template #default="{ row }">
              <div class="row-actions" @click.stop>
                <el-button type="primary" link @click="goDetail(row)">详情</el-button>
                <el-button type="warning" link @click="compareWith(row)">对比</el-button>
                <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>

        <div class="table-footer">
          <span class="table-footer__hint">点击行查看详情 · 多选可批量删除 · 恰好 2 条可对比</span>
          <el-pagination
            v-if="records.length > 0"
            v-model:current-page="currentPage"
            v-model:page-size="pageSize"
            :page-sizes="[10, 20, 50]"
            :total="records.length"
            layout="total, sizes, prev, pager, next"
            background
            small
          />
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { resultApi, traceApi } from '../api'
import PageHeader from '../components/PageHeader.vue'
import { downloadJson } from '../utils/traceValidator'

const router = useRouter()
const tableRef = ref(null)
const records = ref([])
const loading = ref(false)
const filter = ref('all')
const keyword = ref('')
const currentPage = ref(1)
const selectedIds = ref([])
const pageSize = ref(10)
const batchDeleting = ref(false)

const pagedRecords = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  return records.value.slice(start, start + pageSize.value)
})

const anomalyCount = computed(() => records.value.filter((r) => r.result === 'anomaly').length)
const normalCount = computed(() => records.value.filter((r) => r.result === 'normal').length)
const hasFilters = computed(() => filter.value !== 'all' || !!keyword.value.trim())

function scorePercent(row) {
  const s = row.traceScore
  return s != null && !Number.isNaN(s) ? Math.min(100, Math.max(0, s * 100)) : 0
}

function sortByScore(a, b) {
  return (a.traceScore || 0) - (b.traceScore || 0)
}

function formatTime(t) {
  if (!t) return '-'
  return new Date(t).toLocaleString('zh-CN', {
    year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit',
  })
}

function scoreColor(score) {
  const s = score ?? 0
  if (s >= 0.7) return 'linear-gradient(90deg, #ef4444, #f97316)'
  if (s >= 0.4) return 'linear-gradient(90deg, #f59e0b, #eab308)'
  return 'linear-gradient(90deg, #10b981, #34d399)'
}

function onSelect(rows) {
  selectedIds.value = rows.map((r) => r.traceRecordId)
}

function clearSelection() {
  tableRef.value?.clearSelection()
  selectedIds.value = []
}

function goDetail(row) {
  router.push(`/detail/${row.traceRecordId}`)
}

function onRowClick(row) {
  goDetail(row)
}

function exportAll() {
  if (!records.value.length) return ElMessage.warning('暂无数据可导出')
  downloadJson(records.value, `trace-history-${Date.now()}.json`)
  ElMessage.success('导出成功')
}

function goCompare() {
  if (selectedIds.value.length !== 2) return
  router.push({
    path: '/compare',
    query: { id1: selectedIds.value[0], id2: selectedIds.value[1] },
  })
}

function compareWith(row) {
  router.push({ path: '/compare', query: { id1: row.traceRecordId } })
}

function resetFilters() {
  filter.value = 'all'
  keyword.value = ''
  load()
}

async function load() {
  loading.value = true
  currentPage.value = 1
  clearSelection()
  try {
    const params = {}
    if (filter.value === 'anomaly') params.result = 'anomaly'
    if (filter.value === 'normal') params.result = 'normal'
    if (keyword.value.trim()) params.keyword = keyword.value.trim()
    const res = await resultApi.list(params)
    records.value = res.data || []
  } catch (e) {
    ElMessage.error(e || '加载失败')
    records.value = []
  } finally {
    loading.value = false
  }
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(
      `确定删除 Trace #${row.traceRecordId} 及其检测结果？此操作不可恢复。`,
      '确认删除',
      { type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消' }
    )
    await traceApi.delete(row.traceRecordId)
    ElMessage.success('删除成功')
    await load()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e || '删除失败')
  }
}

async function handleBatchDelete() {
  if (!selectedIds.value.length) return
  try {
    await ElMessageBox.confirm(
      `确定删除选中的 ${selectedIds.value.length} 条 Trace 及其检测结果？此操作不可恢复。`,
      '批量删除',
      { type: 'warning', confirmButtonText: '全部删除', cancelButtonText: '取消' }
    )
    batchDeleting.value = true
    const res = await traceApi.batchDelete(selectedIds.value)
    const data = res.data || {}
    const failed = data.failed || []
    if (failed.length) {
      ElMessage.warning(`已删除 ${data.deleted} 条，失败 ${failed.length} 条：#${failed.join('、#')}`)
    } else {
      ElMessage.success(`已批量删除 ${data.deleted} 条`)
    }
    await load()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e || '批量删除失败')
  } finally {
    batchDeleting.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.history-page { max-width: 1400px; }

.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 16px;
  padding: 16px 20px;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
}

.toolbar__filters {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.toolbar__search {
  width: 240px;
}

.toolbar__actions {
  display: flex;
  gap: 8px;
  flex-shrink: 0;
}

.search-icon { font-size: 14px; opacity: 0.6; }

.summary-bar {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
  margin-bottom: 12px;
  padding: 10px 16px;
  background: var(--surface-muted);
  border-radius: var(--radius-md);
  font-size: 13px;
  color: var(--text-secondary);
}

.summary-item strong { color: var(--text-primary); margin: 0 2px; }
.summary-item--danger strong { color: var(--color-danger); }
.summary-item--success strong { color: var(--color-success); }
.summary-item--hint { color: var(--color-primary); }

.table-panel {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 16px;
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}

.history-table :deep(.el-table__row) { cursor: pointer; }

.table-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid var(--border-color);
}

.table-footer__hint {
  font-size: 12px;
  color: var(--text-muted);
}

.empty-state {
  text-align: center;
  padding: 56px 24px;
}

.empty-state__icon { font-size: 48px; margin-bottom: 12px; }
.empty-state h3 { font-size: 18px; margin-bottom: 8px; color: var(--text-primary); }
.empty-state p { font-size: 14px; color: var(--text-muted); margin-bottom: 20px; }
.empty-state__actions { display: flex; justify-content: center; gap: 12px; }

.id-badge { font-family: monospace; font-weight: 600; color: var(--color-primary); font-size: 13px; }

.result-tag {
  display: inline-flex;
  padding: 3px 10px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
}

.result-tag--danger { background: rgba(239,68,68,0.1); color: var(--color-danger); }
.result-tag--success { background: rgba(16,185,129,0.1); color: var(--color-success); }

.service-name { font-weight: 600; font-size: 13px; }
.text-muted { color: var(--text-muted); }

.model-tag {
  font-size: 11px;
  padding: 2px 8px;
  background: rgba(0,180,216,0.1);
  color: var(--color-primary);
  border-radius: 4px;
  font-weight: 600;
}

.score-cell { display: flex; align-items: center; gap: 8px; min-width: 0; }
.score-bar { flex: 1; height: 6px; background: var(--border-color); border-radius: 3px; overflow: hidden; min-width: 40px; }
.score-bar__fill { height: 100%; border-radius: 3px; transition: width 0.4s ease; }
.score-text { font-size: 12px; font-weight: 600; color: var(--text-secondary); min-width: 38px; text-align: right; }

.time-text { font-size: 12px; color: var(--text-secondary); white-space: nowrap; }

.row-actions { display: flex; justify-content: flex-end; gap: 2px; }

@media (max-width: 768px) {
  .toolbar__search { width: 100%; }
  .toolbar__filters, .toolbar__actions { width: 100%; }
  .toolbar__actions { justify-content: flex-end; }
  .history-table :deep(.hide-sm) { display: none; }
  .table-footer { flex-direction: column; align-items: stretch; }
  .table-footer__hint { text-align: center; }
}
</style>
