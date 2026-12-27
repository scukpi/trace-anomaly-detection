<template>
  <div class="stat-card" :class="[`stat-card--${type}`]">
    <div class="stat-card__icon">{{ icon }}</div>
    <div class="stat-card__body">
      <div class="stat-card__label">{{ label }}</div>
      <div class="stat-card__value">
        {{ formattedValue }}<span v-if="suffix" class="stat-card__suffix">{{ suffix }}</span>
      </div>
      <div v-if="trend" class="stat-card__trend">{{ trend }}</div>
    </div>
    <div class="stat-card__glow" />
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  label: String,
  value: { type: [Number, String], default: 0 },
  suffix: { type: String, default: '' },
  icon: { type: String, default: '📊' },
  type: { type: String, default: 'primary' },
  precision: { type: Number, default: 0 },
  trend: { type: String, default: '' },
})

const formattedValue = computed(() => {
  if (typeof props.value === 'number') {
    return props.precision > 0 ? props.value.toFixed(props.precision) : props.value
  }
  return props.value
})
</script>

<style scoped>
.stat-card {
  position: relative;
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 22px 24px;
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-color);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
  transition: transform var(--transition), box-shadow var(--transition);
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.stat-card__glow {
  position: absolute;
  top: -40px;
  right: -40px;
  width: 100px;
  height: 100px;
  border-radius: 50%;
  opacity: 0.12;
  pointer-events: none;
}

.stat-card--primary .stat-card__glow { background: var(--color-primary); }
.stat-card--danger .stat-card__glow { background: var(--color-danger); }
.stat-card--success .stat-card__glow { background: var(--color-success); }
.stat-card--warning .stat-card__glow { background: var(--color-warning); }

.stat-card__icon {
  width: 52px;
  height: 52px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  border-radius: var(--radius-md);
  flex-shrink: 0;
}

.stat-card--primary .stat-card__icon { background: rgba(0, 180, 216, 0.12); }
.stat-card--danger .stat-card__icon { background: rgba(239, 68, 68, 0.12); }
.stat-card--success .stat-card__icon { background: rgba(16, 185, 129, 0.12); }
.stat-card--warning .stat-card__icon { background: rgba(245, 158, 11, 0.12); }

.stat-card__label {
  font-size: 13px;
  color: var(--text-secondary);
  font-weight: 500;
  margin-bottom: 4px;
}

.stat-card__value {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.03em;
  line-height: 1.2;
}

.stat-card__suffix {
  font-size: 16px;
  font-weight: 500;
  color: var(--text-secondary);
  margin-left: 2px;
}

.stat-card__trend {
  margin-top: 4px;
  font-size: 12px;
  color: var(--text-muted);
}
</style>
