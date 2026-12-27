<template>
  <div
    class="status-pill"
    :class="pillClass"
    :title="tooltip"
    @click="$emit('click')"
  >
    <span class="status-pill__dot" />
    {{ label }}
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  health: { type: Object, default: () => ({}) },
})

defineEmits(['click'])

const ready = computed(() => props.health?.ready)
const aiDown = computed(() => props.health?.ai?.status === 'down')
const modelLoaded = computed(() => props.health?.ai?.modelLoaded)

const pillClass = computed(() => {
  if (ready.value) return 'status-pill--ok'
  if (aiDown.value) return 'status-pill--danger'
  return 'status-pill--warn'
})

const label = computed(() => {
  if (ready.value) return '系统就绪'
  if (aiDown.value) return 'AI 服务离线'
  if (!modelLoaded.value) return '模型未加载'
  return '检测中...'
})

const tooltip = computed(() => {
  if (ready.value) return 'Spring Boot + AIOps GAT 模型均正常'
  if (aiDown.value) return '请启动: python -m uvicorn api.main:app --port 8000'
  return '请确认 data/processed/gat_aiops_model.pt 存在并重启 AI 服务'
})
</script>

<style scoped>
.status-pill {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition);
}

.status-pill__dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  animation: pulse 2s infinite;
}

.status-pill--ok {
  background: rgba(16, 185, 129, 0.1);
  color: var(--color-success);
}
.status-pill--ok .status-pill__dot { background: var(--color-success); }

.status-pill--warn {
  background: rgba(245, 158, 11, 0.1);
  color: var(--color-warning);
}
.status-pill--warn .status-pill__dot { background: var(--color-warning); }

.status-pill--danger {
  background: rgba(239, 68, 68, 0.1);
  color: var(--color-danger);
}
.status-pill--danger .status-pill__dot { background: var(--color-danger); }

.status-pill:hover { filter: brightness(0.95); }
</style>
