<template>
  <div class="graph-wrap">
    <div ref="containerRef" class="graph-container" :style="{ height: height + 'px' }" />
    <div class="graph-legend">
      <span class="legend-item"><i class="dot dot--normal" />正常</span>
      <span class="legend-item"><i class="dot dot--anomaly" />异常</span>
      <span class="legend-item"><i class="dot dot--path" />传播路径</span>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import G6 from '@antv/g6'

const props = defineProps({
  graph: { type: Object, default: () => ({ nodes: [], edges: [] }) },
  propagationPath: { type: Array, default: () => [] },
  height: { type: Number, default: 440 },
})

const emit = defineEmits(['nodeClick'])
const containerRef = ref(null)
let graphInstance = null

function renderGraph() {
  if (!containerRef.value || !props.graph?.nodes?.length) return

  if (graphInstance) {
    graphInstance.destroy()
    graphInstance = null
  }

  const pathSet = new Set(props.propagationPath || [])

  const data = {
    nodes: props.graph.nodes.map((n) => {
      const isAnomaly = n.anomaly || (n.score >= 0.5)
      const onPath = pathSet.has(n.id)
      return {
        id: n.id,
        label: n.label || n.id,
        duration: n.duration,
        status: n.status,
        score: n.score,
        style: {
          fill: isAnomaly ? '#ef4444' : '#10b981',
          stroke: onPath ? '#f59e0b' : (isAnomaly ? '#dc2626' : '#059669'),
          lineWidth: onPath ? 3 : 2,
          shadowColor: isAnomaly ? 'rgba(239,68,68,0.4)' : 'rgba(16,185,129,0.3)',
          shadowBlur: onPath ? 16 : 8,
          radius: 10,
        },
        labelCfg: {
          style: {
            fill: '#fff',
            fontSize: 13,
            fontWeight: 600,
          },
        },
      }
    }),
    edges: (props.graph.edges || []).map((e) => ({
      source: e.source,
      target: e.target,
      style: {
        stroke: '#94a3b8',
        lineWidth: 2,
        endArrow: {
          path: G6.Arrow.triangle(10, 12, 0),
          fill: '#94a3b8',
        },
      },
    })),
  }

  const width = containerRef.value.clientWidth || 600
  const height = props.height || 440

  graphInstance = new G6.Graph({
    container: containerRef.value,
    width,
    height,
    fitView: true,
    fitViewPadding: 40,
    layout: {
      type: 'dagre',
      rankdir: 'TB',
      nodesep: 50,
      ranksep: 70,
    },
    defaultNode: {
      type: 'rect',
      size: [120, 44],
      anchorPoints: [[0.5, 0], [0.5, 1]],
    },
    defaultEdge: {
      type: 'cubic-vertical',
    },
    modes: {
      default: ['drag-canvas', 'zoom-canvas', 'drag-node'],
    },
    nodeStateStyles: {
      hover: {
        shadowBlur: 20,
        shadowColor: 'rgba(0, 180, 216, 0.5)',
        lineWidth: 3,
      },
    },
  })

  graphInstance.data(data)
  graphInstance.render()

  graphInstance.on('node:mouseenter', (evt) => {
    graphInstance.setItemState(evt.item, 'hover', true)
  })
  graphInstance.on('node:mouseleave', (evt) => {
    graphInstance.setItemState(evt.item, 'hover', false)
  })
  graphInstance.on('node:click', (evt) => {
    emit('nodeClick', evt.item.getModel())
  })
}

onMounted(renderGraph)
onBeforeUnmount(() => { if (graphInstance) graphInstance.destroy() })
watch(() => [props.graph, props.propagationPath, props.height], renderGraph, { deep: true })
</script>

<style scoped>
.graph-wrap {
  position: relative;
}

.graph-container {
  width: 100%;
  border-radius: var(--radius-md);
  background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
  border: 1px solid #334155;
}

.graph-legend {
  display: flex;
  gap: 20px;
  justify-content: center;
  margin-top: 12px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--text-secondary);
}

.dot {
  display: inline-block;
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.dot--normal { background: #10b981; }
.dot--anomaly { background: #ef4444; }
.dot--path { background: #f59e0b; }
</style>
