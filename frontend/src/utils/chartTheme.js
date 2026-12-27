export const chartColors = {
  primary: '#00b4d8',
  accent: '#7b61ff',
  success: '#10b981',
  danger: '#ef4444',
  warning: '#f59e0b',
  grid: '#e2e8f0',
  text: '#64748b',
}

const darkColors = {
  ...chartColors,
  grid: '#334155',
  text: '#94a3b8',
}

export function isDarkTheme() {
  return document.documentElement.getAttribute('data-theme') === 'dark'
}

export function getChartColors() {
  return isDarkTheme() ? darkColors : chartColors
}

export function getCardBg() {
  return getComputedStyle(document.documentElement).getPropertyValue('--bg-card').trim() || '#fff'
}

export function baseChartOption() {
  return {
    textStyle: { fontFamily: 'Segoe UI, PingFang SC, Microsoft YaHei, sans-serif' },
    grid: { left: 48, right: 24, top: 48, bottom: 32, containLabel: true },
  }
}

export function gradientBar(color1, color2) {
  return {
    type: 'linear',
    x: 0, y: 0, x2: 0, y2: 1,
    colorStops: [
      { offset: 0, color: color1 },
      { offset: 1, color: color2 },
    ],
  }
}
