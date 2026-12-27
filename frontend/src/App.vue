<template>
  <el-container class="layout">
    <el-aside v-if="isLoggedIn" :width="sidebarCollapsed ? '72px' : 'var(--sidebar-width)'" class="sidebar">
      <div class="sidebar__brand">
        <div class="sidebar__logo">⚡</div>
        <transition name="fade">
          <div v-if="!sidebarCollapsed" class="sidebar__title">
            <span class="sidebar__name">TraceGuard</span>
            <span class="sidebar__tag">AIOps</span>
          </div>
        </transition>
      </div>

      <nav class="sidebar__nav">
        <router-link
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          :class="{ 'nav-item--active': route.path === item.path || route.path.startsWith(item.path + '/') }"
        >
          <span class="nav-item__icon">{{ item.icon }}</span>
          <span v-if="!sidebarCollapsed" class="nav-item__label">{{ item.label }}</span>
        </router-link>
      </nav>

      <div class="sidebar__footer">
        <button class="collapse-btn" @click="sidebarCollapsed = !sidebarCollapsed">
          {{ sidebarCollapsed ? '→' : '←' }}
        </button>
      </div>
    </el-aside>

    <el-container class="main-wrap">
      <el-header v-if="isLoggedIn" class="header">
        <div class="header__left">
          <div class="header__breadcrumb">
            <span class="header__dot" />
            基于调用链的微服务系统异常检测
          </div>
        </div>
        <div class="header__right">
          <button class="theme-btn" :title="isDark ? '切换浅色' : '切换深色'" @click="toggleTheme">
            {{ isDark ? '☀️' : '🌙' }}
          </button>
          <ServiceStatus :health="health" @click="checkHealth" />
          <el-dropdown trigger="click" @command="handleUserCommand">
            <div class="user-chip user-chip--clickable">
              <div class="user-chip__avatar">{{ username.charAt(0).toUpperCase() }}</div>
              <span class="user-chip__name">{{ username }}</span>
              <span class="user-chip__arrow">▾</span>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item disabled>
                  <span class="role-badge" :class="role === 'ADMIN' ? 'role-badge--admin' : ''">
                    {{ role === 'ADMIN' ? '管理员' : '普通用户' }}
                  </span>
                </el-dropdown-item>
                <el-dropdown-item command="profile">👤 个人中心</el-dropdown-item>
                <el-dropdown-item divided command="logout">🚪 退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import ServiceStatus from './components/ServiceStatus.vue'
import { useSystemHealth, startHealthPolling, stopHealthPolling } from './composables/useSystemHealth'
import { useAuth } from './composables/useAuth'
import { useTheme } from './composables/useTheme'
import { authApi } from './api'

const route = useRoute()
const router = useRouter()
const sidebarCollapsed = ref(false)
const { health, check: checkHealth } = useSystemHealth()
const { username, role, isLoggedIn, clearAuth } = useAuth()
const { isDark, toggleTheme } = useTheme()

onMounted(() => startHealthPolling(15000))
onUnmounted(() => stopHealthPolling())

const navItems = [
  { path: '/dashboard', label: '仪表盘', icon: '📊' },
  { path: '/live', label: '实时监测', icon: '📡' },
  { path: '/upload', label: 'Trace 检测', icon: '🔍' },
  { path: '/history', label: '历史记录', icon: '📋' },
  { path: '/compare', label: '对比分析', icon: '⚖️' },
  { path: '/stats', label: '统计分析', icon: '📈' },
]

async function handleUserCommand(cmd) {
  if (cmd === 'profile') {
    router.push('/profile')
  } else if (cmd === 'logout') {
    try { await authApi.logout() } catch { /* ignore */ }
    clearAuth()
    ElMessage.success('已退出登录')
    router.push('/login')
  }
}
</script>

<style scoped>
.layout {
  min-height: 100vh;
  background: var(--bg-app);
}

/* Sidebar */
.sidebar {
  background: var(--bg-sidebar);
  display: flex;
  flex-direction: column;
  transition: width var(--transition);
  border-right: 1px solid rgba(255, 255, 255, 0.06);
  overflow: hidden;
}

.sidebar__brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 24px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.sidebar__logo {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, var(--color-primary), var(--color-accent));
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  flex-shrink: 0;
  box-shadow: 0 4px 16px rgba(0, 180, 216, 0.35);
}

.sidebar__name {
  display: block;
  font-size: 18px;
  font-weight: 700;
  color: #fff;
  letter-spacing: -0.02em;
}

.sidebar__tag {
  display: inline-block;
  margin-top: 2px;
  padding: 2px 8px;
  font-size: 10px;
  font-weight: 600;
  color: var(--color-primary-light);
  background: rgba(0, 180, 216, 0.15);
  border-radius: 4px;
  letter-spacing: 0.05em;
}

.sidebar__nav {
  flex: 1;
  padding: 16px 12px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-radius: var(--radius-md);
  color: #94a3b8;
  text-decoration: none;
  font-size: 14px;
  font-weight: 500;
  transition: all var(--transition);
}

.nav-item:hover {
  background: var(--bg-sidebar-hover);
  color: #e2e8f0;
}

.nav-item--active {
  background: linear-gradient(135deg, rgba(0, 180, 216, 0.2), rgba(123, 97, 255, 0.15));
  color: #fff;
  box-shadow: inset 0 0 0 1px rgba(0, 180, 216, 0.25);
}

.nav-item__icon {
  font-size: 18px;
  width: 24px;
  text-align: center;
  flex-shrink: 0;
}

.sidebar__footer {
  padding: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
}

.collapse-btn {
  width: 100%;
  padding: 8px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: var(--radius-sm);
  color: #94a3b8;
  cursor: pointer;
  transition: all var(--transition);
}

.collapse-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
}

/* Header */
.main-wrap {
  flex-direction: column;
}

.header {
  height: var(--header-height) !important;
  background: var(--header-bg);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28px !important;
  position: sticky;
  top: 0;
  z-index: 100;
}

.header__breadcrumb {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
}

.header__dot {
  width: 8px;
  height: 8px;
  background: var(--color-primary);
  border-radius: 50%;
  box-shadow: 0 0 8px var(--color-primary);
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.header__right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.status-pill {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background: rgba(16, 185, 129, 0.1);
  border-radius: 20px;
  font-size: 12px;
  color: var(--color-success);
  font-weight: 500;
}

.status-pill__dot {
  width: 6px;
  height: 6px;
  background: var(--color-success);
  border-radius: 50%;
  animation: pulse 2s infinite;
}

.user-chip {
  display: flex;
  align-items: center;
  gap: 8px;
}

.user-chip--clickable {
  cursor: pointer;
  padding: 4px 8px 4px 4px;
  border-radius: 20px;
  transition: background var(--transition);
}

.user-chip--clickable:hover {
  background: var(--bg-card-hover);
}

.theme-btn {
  width: 36px;
  height: 36px;
  border: 1px solid var(--border-color);
  border-radius: 50%;
  background: var(--bg-card);
  cursor: pointer;
  font-size: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition);
}

.theme-btn:hover {
  border-color: var(--color-primary);
  box-shadow: var(--shadow-glow);
}

.user-chip__arrow {
  font-size: 10px;
  color: var(--text-muted);
}

.role-badge {
  font-size: 12px;
  color: var(--text-secondary);
}

.role-badge--admin {
  color: var(--color-danger);
  font-weight: 600;
}

.user-chip__avatar {
  width: 32px;
  height: 32px;
  background: linear-gradient(135deg, var(--color-primary), var(--color-accent));
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 13px;
  font-weight: 600;
}

.user-chip__name {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
}

.logout-btn {
  --el-button-bg-color: transparent;
  --el-button-border-color: var(--border-color);
  --el-button-text-color: var(--text-secondary);
  --el-button-hover-bg-color: #fef2f2;
  --el-button-hover-border-color: #fecaca;
  --el-button-hover-text-color: var(--color-danger);
}

.main-content {
  padding: 28px !important;
  min-height: calc(100vh - var(--header-height));
}
</style>
