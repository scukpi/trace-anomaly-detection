<template>

  <div class="compare-page">

    <PageHeader title="Trace 对比分析" subtitle="选择两条检测记录，对比异常结果与根因差异">

      <template #extra>

        <el-button type="primary" :disabled="!id1 || !id2" :loading="loading" @click="loadCompare">

          开始对比

        </el-button>

      </template>

    </PageHeader>



    <el-row :gutter="20">

      <el-col :xs="24" :lg="12">

        <div class="select-panel">

          <h4>Trace A</h4>

          <el-select v-model="id1" placeholder="选择第一条记录" filterable style="width:100%">

            <el-option

              v-for="r in records"

              :key="r.traceRecordId"

              :label="`#${r.traceRecordId} - ${r.rootCause || r.result} (${(r.traceScore*100).toFixed(0)}%)`"

              :value="r.traceRecordId"

            />

          </el-select>

          <CompareCard v-if="compareData?.trace1" :data="compareData.trace1" label="A" />

        </div>

      </el-col>

      <el-col :xs="24" :lg="12">

        <div class="select-panel">

          <h4>Trace B</h4>

          <el-select v-model="id2" placeholder="选择第二条记录" filterable style="width:100%">

            <el-option

              v-for="r in records"

              :key="'b'+r.traceRecordId"

              :label="`#${r.traceRecordId} - ${r.rootCause || r.result} (${(r.traceScore*100).toFixed(0)}%)`"

              :value="r.traceRecordId"

            />

          </el-select>

          <CompareCard v-if="compareData?.trace2" :data="compareData.trace2" label="B" />

        </div>

      </el-col>

    </el-row>



    <div v-if="compareData?.summary" class="summary-panel">

      <h3>对比结论</h3>

      <div class="summary-tags">

        <el-tag :type="compareData.summary.bothAnomaly ? 'danger' : 'success'">

          {{ compareData.summary.bothAnomaly ? '两条均为异常' : '不全是异常' }}

        </el-tag>

        <el-tag :type="compareData.summary.sameRootCause ? 'warning' : 'info'">

          {{ compareData.summary.sameRootCause ? '根因相同' : '根因不同' }}

        </el-tag>

        <el-tag type="primary">

          置信度差 {{ (compareData.summary.scoreDelta * 100).toFixed(1) }}%

        </el-tag>

        <el-tag type="danger">

          更异常: #{{ compareData.summary.moreAnomalous }}

        </el-tag>

      </div>



      <div v-if="compareData.nodeScoreDiff?.length" class="diff-table">

        <h4>节点异常分数差异</h4>

        <el-table :data="compareData.nodeScoreDiff" size="small" stripe>

          <el-table-column prop="service" label="服务" />

          <el-table-column label="Trace A" width="100">

            <template #default="{ row }">{{ (row.scoreA * 100).toFixed(1) }}%</template>

          </el-table-column>

          <el-table-column label="Trace B" width="100">

            <template #default="{ row }">{{ (row.scoreB * 100).toFixed(1) }}%</template>

          </el-table-column>

          <el-table-column label="差值" width="100">

            <template #default="{ row }">

              <span :class="{ 'text-danger': row.delta >= 0.3 }">{{ (row.delta * 100).toFixed(1) }}%</span>

            </template>

          </el-table-column>

        </el-table>

      </div>

    </div>

  </div>

</template>



<script setup>

import { ref, onMounted } from 'vue'

import { useRoute } from 'vue-router'

import { ElMessage } from 'element-plus'

import { resultApi } from '../api'

import PageHeader from '../components/PageHeader.vue'

import CompareCard from '../components/CompareCard.vue'



const route = useRoute()

const records = ref([])

const id1 = ref(null)

const id2 = ref(null)

const compareData = ref(null)

const loading = ref(false)



async function loadRecords() {

  const res = await resultApi.list()

  records.value = res.data || []

}



async function loadCompare() {

  if (id1.value === id2.value) return ElMessage.warning('请选择两条不同的记录')

  loading.value = true

  try {

    const res = await resultApi.compare(id1.value, id2.value)

    compareData.value = res.data

  } catch (e) {

    ElMessage.error(e || '对比失败')

  } finally {

    loading.value = false

  }

}



onMounted(async () => {

  await loadRecords()

  if (route.query.id1) id1.value = Number(route.query.id1)

  if (route.query.id2) id2.value = Number(route.query.id2)

  if (id1.value && id2.value) loadCompare()

})

</script>



<style scoped>

.select-panel {

  background: var(--bg-card);

  border: 1px solid var(--border-color);

  border-radius: var(--radius-lg);

  padding: 24px;

  margin-bottom: 20px;

}

.select-panel h4 { margin-bottom: 12px; font-weight: 600; }

.summary-panel {

  background: var(--bg-card);

  border: 1px solid var(--border-color);

  border-radius: var(--radius-lg);

  padding: 24px;

}

.summary-tags { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 12px; }

.diff-table { margin-top: 24px; }

.diff-table h4 { margin-bottom: 12px; font-size: 14px; font-weight: 600; }

.text-danger { color: var(--color-danger); font-weight: 600; }

</style>


