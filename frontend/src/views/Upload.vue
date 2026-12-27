<template>
  <div class="upload-page">
    <PageHeader title="Trace 检测" subtitle="上传 AIOps 真实调用链 JSON，运行 GAT 异常检测">
      <template #extra>
        <el-button @click="loadSample('error')">异常样例</el-button>
        <el-button @click="loadSample('normal')">正常样例</el-button>
        <el-button type="primary" :loading="validating" @click="runValidate">校验格式</el-button>
      </template>
    </PageHeader>

    <el-row :gutter="20">
      <el-col :xs="24" :lg="16">
        <div class="editor-panel">
          <div class="editor-panel__toolbar">
            <div class="toolbar-left">
              <button class="tool-btn" @click="loadAiopsSample" :disabled="loading">🎲 随机 AIOps</button>
              <el-upload :auto-upload="false" :show-file-list="false" accept=".json" :on-change="handleFile">
                <button class="tool-btn">📁 导入文件</button>
              </el-upload>
              <button class="tool-btn" @click="formatJson">✨ 格式化</button>
            </div>
            <div class="toolbar-right">
              <span class="line-count">{{ lineCount }} 行 · {{ validation.services?.length || 0 }} 服务</span>
            </div>
          </div>
          <textarea
            v-model="traceJson"
            class="code-editor"
            spellcheck="false"
            @input="onInput"
          />
        </div>

        <!-- 实时校验反馈 -->
        <div v-if="validation.errors?.length" class="feedback feedback--error">
          <div v-for="(e, i) in validation.errors" :key="'e'+i">❌ {{ e }}</div>
        </div>
        <div v-if="validation.warnings?.length" class="feedback feedback--warn">
          <div v-for="(w, i) in validation.warnings" :key="'w'+i">⚠️ {{ w }}</div>
        </div>
        <div v-if="validation.valid" class="feedback feedback--ok">
          ✅ 格式校验通过，共 {{ validation.spanCount }} 个 Span，{{ validation.services.length }} 个服务
        </div>

        <div class="action-bar">
          <el-button size="large" :loading="loading" :disabled="!validation.valid" @click="upload">仅上传</el-button>
          <el-button type="primary" size="large" :loading="loading" :disabled="!validation.valid" @click="uploadAndDetect">
            🚀 上传并检测
          </el-button>
        </div>
      </el-col>

      <el-col :xs="24" :lg="8">
        <div class="help-panel">
          <h4>📖 数据格式说明</h4>
          <div class="help-item"><span class="help-item__key">traceId</span><span>调用链唯一标识</span></div>
          <div class="help-item"><span class="help-item__key">spans[]</span><span>Span 数组（≥2）</span></div>
          <div class="help-item"><span class="help-item__key">service</span><span>微服务名称</span></div>
          <div class="help-item"><span class="help-item__key">duration</span><span>耗时 (ms)</span></div>
          <div class="help-item"><span class="help-item__key">status</span><span>OK / ERROR</span></div>
          <div class="help-item"><span class="help-item__key">parentSpanId</span><span>父 Span ID</span></div>
          <div class="help-tip">💡 服务名需为 AIOps 节点（如 docker_001、db_003、os_022）</div>
        </div>

        <div v-if="validation.services?.length" class="services-panel">
          <h4>🔗 识别到的服务</h4>
          <div class="service-tags">
            <span v-for="s in validation.services" :key="s" class="service-tag">{{ s }}</span>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { traceApi } from '../api'
import PageHeader from '../components/PageHeader.vue'
import { validateTraceJson } from '../utils/traceValidator'

const router = useRouter()
const traceJson = ref('')
const loading = ref(false)
const validating = ref(false)
const validation = ref({ valid: false, errors: [], warnings: [], services: [], spanCount: 0 })

const samples = {
  error: {
    traceId: '512711c4e80652a2e050',
    spans: [
      { spanId: '51271445701652a2e050', parentSpanId: null, service: 'os_022', duration: 30614, status: 'OK' },
      { spanId: '51271f0a93365223e050', parentSpanId: '51271445701652a2e050', service: 'os_022', duration: 30598, status: 'OK' },
      { spanId: '51271a880420215d1850', parentSpanId: '51271f0a93365223e050', service: 'docker_001', duration: 385, status: 'OK' },
      { spanId: '51271974eb6021ad1850', parentSpanId: '51271a880420215d1850', service: 'docker_001', duration: 5, status: 'OK' },
      { spanId: '51271d69ff0121212850', parentSpanId: '51271a880420215d1850', service: 'docker_001', duration: 96, status: 'OK' },
      { spanId: '5127141d6c7977612850', parentSpanId: '51271d69ff0121212850', service: 'docker_006', duration: 33, status: 'OK' },
      { spanId: '512711169e2187b22850', parentSpanId: '5127141d6c7977612850', service: 'docker_006', duration: 7, status: 'OK' },
      { spanId: '512711169e2187b22850-ds', parentSpanId: '512711169e2187b22850', service: 'db_003', duration: 7, status: 'OK' },
    ],
  },
  normal: {
    traceId: 'fe171d5cea28275247dd',
    spans: [
      { spanId: 'fe171072c338275247dd', parentSpanId: null, service: 'os_021', duration: 3226, status: 'OK' },
      { spanId: 'fe1713ca719827e247dd', parentSpanId: 'fe171072c338275247dd', service: 'os_021', duration: 3198, status: 'OK' },
      { spanId: 'fe1710e1718489b847dd', parentSpanId: 'fe1713ca719827e247dd', service: 'docker_003', duration: 3102, status: 'OK' },
      { spanId: 'fe1710a0344589fe47dd', parentSpanId: 'fe1710e1718489b847dd', service: 'docker_003', duration: 4, status: 'OK' },
      { spanId: 'fe171fe22606896f47dd', parentSpanId: 'fe1710e1718489b847dd', service: 'docker_003', duration: 201, status: 'OK' },
      { spanId: 'fe171f1a3496817557dd', parentSpanId: 'fe171fe22606896f47dd', service: 'docker_005', duration: 39, status: 'OK' },
      { spanId: 'fe171d68a269811757dd', parentSpanId: 'fe171f1a3496817557dd', service: 'docker_005', duration: 7, status: 'OK' },
      { spanId: 'fe171d68a269811757dd-ds', parentSpanId: 'fe171d68a269811757dd', service: 'db_003', duration: 7, status: 'OK' },
    ],
  },
}

traceJson.value = JSON.stringify(samples.error, null, 2)
const lineCount = computed(() => traceJson.value.split('\n').length)

function onInput() {
  validation.value = validateTraceJson(traceJson.value)
}

watch(traceJson, onInput, { immediate: true })

function loadSample(type) {
  traceJson.value = JSON.stringify(samples[type], null, 2)
}

function formatJson() {
  try {
    traceJson.value = JSON.stringify(JSON.parse(traceJson.value), null, 2)
    ElMessage.success('格式化完成')
  } catch {
    ElMessage.error('JSON 格式错误，无法格式化')
  }
}

async function runValidate() {
  validating.value = true
  try {
    const res = await traceApi.validate(traceJson.value)
    const server = res.data
    if (server.valid) {
      ElMessage.success('服务端校验通过')
    } else {
      ElMessage.warning(server.errors?.join('; ') || '校验未通过')
    }
    validation.value = { ...validation.value, ...server }
  } catch (e) {
    ElMessage.error(e || '校验请求失败')
  } finally {
    validating.value = false
  }
}

async function loadAiopsSample() {
  loading.value = true
  try {
    const res = await traceApi.sampleAiops('test')
    const raw = res.data?.rawJson
    if (!raw) throw new Error('空样本')
    // 编辑器只保留检测所需字段
    const cleaned = {
      traceId: raw.traceId,
      spans: (raw.spans || []).map((s) => ({
        spanId: s.spanId,
        parentSpanId: s.parentSpanId ?? null,
        service: s.service,
        duration: s.duration,
        status: s.status || 'OK',
      })),
    }
    traceJson.value = JSON.stringify(cleaned, null, 2)
    ElMessage.success('已加载 AIOps 真实 Trace')
  } catch (e) {
    ElMessage.error(e || '加载失败')
  } finally {
    loading.value = false
  }
}

function handleFile(file) {
  const reader = new FileReader()
  reader.onload = (e) => { traceJson.value = e.target.result }
  reader.readAsText(file.raw)
}

async function upload() {
  if (!validation.value.valid) return ElMessage.error('请先修正 JSON 错误')
  loading.value = true
  try {
    const res = await traceApi.upload(traceJson.value)
    ElMessage.success(`上传成功: ${res.data.traceId}`)
    ElMessageBox.confirm('是否跳转到详情页？', '上传成功', {
      confirmButtonText: '查看详情',
      cancelButtonText: '继续编辑',
      type: 'success',
    }).then(() => router.push(`/detail/${res.data.id}`)).catch(() => {})
  } catch (e) {
    ElMessage.error(e || '上传失败')
  } finally {
    loading.value = false
  }
}

async function uploadAndDetect() {
  if (!validation.value.valid) return ElMessage.error('请先修正 JSON 错误')
  loading.value = true
  try {
    const res = await traceApi.upload(traceJson.value)
    await traceApi.detect(res.data.id)
    ElMessage.success('检测完成！')
    router.push(`/detail/${res.data.id}`)
  } catch (e) {
    ElMessage.error(e || '检测失败，请确认 AI 服务已启动')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.editor-panel { background: #1e293b; border-radius: var(--radius-lg); overflow: hidden; box-shadow: var(--shadow-lg); border: 1px solid #334155; }
.editor-panel__toolbar { display: flex; align-items: center; justify-content: space-between; padding: 12px 16px; background: #0f172a; border-bottom: 1px solid #334155; }
.toolbar-left { display: flex; gap: 8px; }
.tool-btn { padding: 6px 14px; background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.1); border-radius: 6px; color: #cbd5e1; font-size: 13px; cursor: pointer; }
.tool-btn:hover:not(:disabled) { background: rgba(0,180,216,0.15); color: #fff; }
.line-count { font-size: 12px; color: #64748b; font-family: monospace; }
.code-editor { width: 100%; min-height: 400px; padding: 20px; background: #1e293b; border: none; outline: none; color: #e2e8f0; font-family: 'Cascadia Code', Consolas, monospace; font-size: 13px; line-height: 1.7; resize: vertical; }
.feedback { margin-top: 12px; padding: 12px 16px; border-radius: var(--radius-md); font-size: 13px; line-height: 1.8; }
.feedback--error { background: rgba(239,68,68,0.08); border: 1px solid rgba(239,68,68,0.2); color: var(--color-danger); }
.feedback--warn { background: rgba(245,158,11,0.08); border: 1px solid rgba(245,158,11,0.2); color: #b45309; }
.feedback--ok { background: rgba(16,185,129,0.08); border: 1px solid rgba(16,185,129,0.2); color: var(--color-success); }
.action-bar { display: flex; gap: 12px; margin-top: 16px; }
.help-panel, .services-panel { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: var(--radius-lg); padding: 24px; box-shadow: var(--shadow-sm); margin-bottom: 16px; }
.help-panel h4, .services-panel h4 { font-size: 15px; font-weight: 600; margin-bottom: 16px; }
.help-item { display: flex; gap: 12px; padding: 10px 0; border-bottom: 1px solid var(--border-color); font-size: 13px; color: var(--text-secondary); }
.help-item__key { min-width: 110px; padding: 3px 8px; background: var(--surface-muted); border-radius: 4px; font-family: monospace; font-size: 12px; color: var(--color-primary-dark); font-weight: 600; }
.help-tip { margin-top: 16px; padding: 14px; background: rgba(0,180,216,0.06); border-radius: var(--radius-md); font-size: 13px; color: var(--text-secondary); }
.service-tags { display: flex; flex-wrap: wrap; gap: 8px; }
.service-tag { padding: 6px 12px; background: rgba(0,180,216,0.1); color: var(--color-primary-dark); border-radius: 6px; font-size: 13px; font-weight: 500; }
</style>
