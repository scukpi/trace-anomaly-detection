<template>
  <div class="login-page">
    <div class="login-page__bg">
      <div class="orb orb--1" />
      <div class="orb orb--2" />
      <div class="orb orb--3" />
      <div class="grid-overlay" />
    </div>

    <div class="login-page__content">
      <div class="login-hero">
        <div class="login-hero__badge">基于 GNN 的智能运维</div>
        <h1 class="login-hero__title">
          Trace<span>Guard</span>
        </h1>
        <p class="login-hero__desc">
          微服务调用链异常检测与根因定位平台<br />
          图神经网络 · 实时分析 · 可视化追踪
        </p>
        <div class="login-hero__features">
          <div v-for="f in features" :key="f" class="feature-item">
            <span class="feature-item__check">✓</span>
            {{ f }}
          </div>
        </div>
        <div class="login-hero__stats">
          <div class="hero-stat">
            <div class="hero-stat__val">GAT</div>
            <div class="hero-stat__label">图注意力网络</div>
          </div>
          <div class="hero-stat">
            <div class="hero-stat__val">97%+</div>
            <div class="hero-stat__label">根因定位率</div>
          </div>
          <div class="hero-stat">
            <div class="hero-stat__val">实时</div>
            <div class="hero-stat__label">异常检测</div>
          </div>
        </div>
      </div>

      <div class="login-form-wrap">
        <div class="login-card">
          <div class="auth-tabs">
            <button :class="{ active: mode === 'login' }" @click="mode = 'login'">登录</button>
            <button :class="{ active: mode === 'register' }" @click="mode = 'register'">注册</button>
          </div>

          <div class="login-card__header">
            <h2>{{ mode === 'login' ? '欢迎回来' : '创建账号' }}</h2>
            <p>{{ mode === 'login' ? '登录以访问异常检测控制台' : '注册后即可使用 Trace 检测功能' }}</p>
          </div>

          <el-form @submit.prevent="mode === 'login' ? handleLogin() : handleRegister()" class="login-form">
            <el-form-item>
              <label class="form-label">用户名</label>
              <el-input v-model="username" placeholder="至少 3 个字符" size="large" :prefix-icon="User" />
            </el-form-item>
            <el-form-item>
              <label class="form-label">密码</label>
              <el-input v-model="password" type="password" placeholder="至少 6 个字符" size="large" show-password :prefix-icon="Lock" />
            </el-form-item>
            <el-form-item v-if="mode === 'register'">
              <label class="form-label">确认密码</label>
              <el-input v-model="confirmPassword" type="password" placeholder="再次输入密码" size="large" show-password :prefix-icon="Lock" @keyup.enter="handleRegister" />
            </el-form-item>
            <el-button type="primary" size="large" class="login-btn" :loading="loading" @click="mode === 'login' ? handleLogin() : handleRegister()">
              {{ loading ? '处理中...' : (mode === 'login' ? '登 录' : '注 册') }}
            </el-button>
          </el-form>

          <div v-if="mode === 'login'" class="login-card__hint">
            <span>演示账号</span>
            <code>admin / admin123</code>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'
import { authApi } from '../api'
import { useAuth } from '../composables/useAuth'

const router = useRouter()
const { setAuth } = useAuth()
const mode = ref('login')
const username = ref('admin')
const password = ref('admin123')
const confirmPassword = ref('')
const loading = ref(false)

const features = [
  'Service 级调用图构建',
  'GAT 双任务异常检测',
  '异常传播路径可视化',
  '多维度运维统计分析',
]

async function handleLogin() {
  loading.value = true
  try {
    const res = await authApi.login(username.value, password.value)
    setAuth(res.data)
    ElMessage.success(`欢迎回来，${res.data.username}！`)
    router.push('/dashboard')
  } catch (e) {
    ElMessage.error(e || '登录失败')
  } finally {
    loading.value = false
  }
}

async function handleRegister() {
  loading.value = true
  try {
    const res = await authApi.register({
      username: username.value,
      password: password.value,
      confirmPassword: confirmPassword.value,
    })
    setAuth(res.data)
    ElMessage.success('注册成功，欢迎使用 TraceGuard！')
    router.push('/dashboard')
  } catch (e) {
    ElMessage.error(e || '注册失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  position: relative;
  overflow: hidden;
}

.login-page__bg {
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, #0c1222 0%, #1a1f3a 40%, #0f172a 100%);
}

.orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.5;
  animation: float 8s ease-in-out infinite;
}

.orb--1 {
  width: 500px;
  height: 500px;
  background: #00b4d8;
  top: -150px;
  left: -100px;
}

.orb--2 {
  width: 400px;
  height: 400px;
  background: #7b61ff;
  bottom: -100px;
  right: 20%;
  animation-delay: -3s;
}

.orb--3 {
  width: 300px;
  height: 300px;
  background: #10b981;
  top: 40%;
  left: 40%;
  opacity: 0.25;
  animation-delay: -5s;
}

@keyframes float {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(20px, -20px) scale(1.05); }
}

.grid-overlay {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px);
  background-size: 60px 60px;
}

.login-page__content {
  position: relative;
  z-index: 1;
  min-height: 100vh;
  display: grid;
  grid-template-columns: 1fr 480px;
  max-width: 1200px;
  margin: 0 auto;
  padding: 40px;
  align-items: center;
  gap: 60px;
}

.login-hero__badge {
  display: inline-block;
  padding: 6px 14px;
  background: rgba(0, 180, 216, 0.15);
  border: 1px solid rgba(0, 180, 216, 0.3);
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  color: var(--color-primary-light);
  letter-spacing: 0.05em;
  margin-bottom: 24px;
}

.login-hero__title {
  font-size: 56px;
  font-weight: 800;
  color: #fff;
  letter-spacing: -0.04em;
  line-height: 1.1;
  margin-bottom: 20px;
}

.login-hero__title span {
  background: linear-gradient(135deg, var(--color-primary-light), var(--color-accent));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.login-hero__desc {
  font-size: 16px;
  color: #94a3b8;
  line-height: 1.8;
  margin-bottom: 32px;
}

.login-hero__features {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 40px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #cbd5e1;
}

.feature-item__check {
  color: var(--color-success);
  font-weight: 700;
}

.login-hero__stats {
  display: flex;
  gap: 32px;
}

.hero-stat__val {
  font-size: 24px;
  font-weight: 700;
  color: #fff;
}

.hero-stat__label {
  font-size: 12px;
  color: #64748b;
  margin-top: 4px;
}

.auth-tabs {
  display: flex;
  gap: 4px;
  margin-bottom: 24px;
  background: rgba(255,255,255,0.06);
  border-radius: var(--radius-md);
  padding: 4px;
}

.auth-tabs button {
  flex: 1;
  padding: 10px;
  border: none;
  background: transparent;
  color: #94a3b8;
  font-size: 14px;
  font-weight: 600;
  border-radius: 8px;
  cursor: pointer;
  transition: all var(--transition);
}

.auth-tabs button.active {
  background: rgba(0, 180, 216, 0.2);
  color: #fff;
}

.login-form-wrap {
  display: flex;
  justify-content: center;
}

.login-card {
  width: 100%;
  max-width: 420px;
  padding: 40px;
  background: rgba(255, 255, 255, 0.06);
  backdrop-filter: blur(24px);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: var(--radius-xl);
  box-shadow: 0 24px 64px rgba(0, 0, 0, 0.4);
}

.login-card__header h2 {
  font-size: 26px;
  font-weight: 700;
  color: #fff;
  margin-bottom: 8px;
}

.login-card__header p {
  font-size: 14px;
  color: #94a3b8;
  margin-bottom: 32px;
}

.form-label {
  display: block;
  font-size: 13px;
  font-weight: 500;
  color: #cbd5e1;
  margin-bottom: 8px;
}

.login-form :deep(.el-input__wrapper) {
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.12);
  box-shadow: none !important;
  border-radius: var(--radius-md);
}

.login-form :deep(.el-input__inner) {
  color: #fff;
}

.login-form :deep(.el-input__inner::placeholder) {
  color: #64748b;
}

.login-btn {
  width: 100%;
  height: 48px;
  font-size: 15px;
  font-weight: 600;
  margin-top: 8px;
  border-radius: var(--radius-md) !important;
  background: linear-gradient(135deg, var(--color-primary), var(--color-accent)) !important;
  border: none !important;
}

.login-card__hint {
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 13px;
  color: #64748b;
}

.login-card__hint code {
  padding: 4px 10px;
  background: rgba(0, 180, 216, 0.15);
  border-radius: 6px;
  color: var(--color-primary-light);
  font-family: 'Cascadia Code', monospace;
}

@media (max-width: 900px) {
  .login-page__content {
    grid-template-columns: 1fr;
    padding: 24px;
  }
  .login-hero { display: none; }
}
</style>
