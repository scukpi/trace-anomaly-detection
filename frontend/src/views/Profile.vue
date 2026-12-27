<template>
  <div class="profile-page">
    <PageHeader title="个人中心" subtitle="管理账号信息与安全设置" />

    <el-row :gutter="20">
      <el-col :xs="24" :lg="8">
        <div class="profile-card">
          <div class="profile-card__avatar">{{ profile.username?.charAt(0).toUpperCase() }}</div>
          <h2>{{ profile.username }}</h2>
          <el-tag :type="profile.role === 'ADMIN' ? 'danger' : 'primary'" size="large">
            {{ profile.role === 'ADMIN' ? '管理员' : '普通用户' }}
          </el-tag>
          <p class="profile-card__time">注册于 {{ formatTime(profile.createdAt) }}</p>

          <div class="profile-stats">
            <div class="profile-stat">
              <div class="profile-stat__val">{{ profile.traceCount || 0 }}</div>
              <div class="profile-stat__label">上传 Trace</div>
            </div>
            <div class="profile-stat">
              <div class="profile-stat__val">{{ profile.detectionCount || 0 }}</div>
              <div class="profile-stat__label">完成检测</div>
            </div>
          </div>
        </div>
      </el-col>

      <el-col :xs="24" :lg="16">
        <div class="panel">
          <h3>🔐 修改密码</h3>
          <el-form label-position="top" class="pwd-form">
            <el-form-item label="原密码">
              <el-input v-model="pwdForm.oldPassword" type="password" show-password placeholder="请输入原密码" />
            </el-form-item>
            <el-form-item label="新密码">
              <el-input v-model="pwdForm.newPassword" type="password" show-password placeholder="至少 6 位" />
            </el-form-item>
            <el-form-item label="确认新密码">
              <el-input v-model="pwdForm.confirmPassword" type="password" show-password placeholder="再次输入新密码" />
            </el-form-item>
            <el-button type="primary" :loading="pwdLoading" @click="changePassword">保存新密码</el-button>
          </el-form>
        </div>

        <div v-if="isAdmin" class="panel">
          <div class="panel__header">
            <h3>👥 用户管理</h3>
            <el-button link type="primary" @click="loadUsers">刷新</el-button>
          </div>
          <el-table :data="users" stripe size="small">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="username" label="用户名" />
            <el-table-column prop="role" label="角色" width="100">
              <template #default="{ row }">
                <el-tag :type="row.role === 'ADMIN' ? 'danger' : 'info'" size="small">
                  {{ row.role }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="traceCount" label="Trace 数" width="90" />
            <el-table-column prop="createdAt" label="注册时间" width="170">
              <template #default="{ row }">{{ formatTime(row.createdAt) }}</template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { authApi } from '../api'
import PageHeader from '../components/PageHeader.vue'
import { useAuth } from '../composables/useAuth'

const router = useRouter()
const { isAdmin, clearAuth } = useAuth()
const profile = ref({})
const users = ref([])
const pwdLoading = ref(false)
const pwdForm = ref({ oldPassword: '', newPassword: '', confirmPassword: '' })

function formatTime(t) {
  if (!t) return '-'
  return new Date(t).toLocaleString('zh-CN')
}

async function loadProfile() {
  const res = await authApi.profile()
  profile.value = res.data || {}
}

async function loadUsers() {
  if (!isAdmin.value) return
  const res = await authApi.listUsers()
  users.value = res.data || []
}

async function changePassword() {
  pwdLoading.value = true
  try {
    await authApi.changePassword(pwdForm.value)
    ElMessage.success('密码修改成功，请重新登录')
    pwdForm.value = { oldPassword: '', newPassword: '', confirmPassword: '' }
    try { await authApi.logout() } catch { /* ignore */ }
    clearAuth()
    router.push('/login')
  } catch (e) {
    ElMessage.error(e || '修改失败')
  } finally {
    pwdLoading.value = false
  }
}

onMounted(async () => {
  await loadProfile()
  await loadUsers()
})
</script>

<style scoped>
.profile-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 32px 24px;
  text-align: center;
  box-shadow: var(--shadow-sm);
  margin-bottom: 20px;
}

.profile-card__avatar {
  width: 72px;
  height: 72px;
  margin: 0 auto 16px;
  background: linear-gradient(135deg, var(--color-primary), var(--color-accent));
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 28px;
  font-weight: 700;
}

.profile-card h2 { font-size: 22px; margin-bottom: 10px; }
.profile-card__time { margin-top: 12px; font-size: 13px; color: var(--text-muted); }

.profile-stats {
  display: flex;
  gap: 24px;
  justify-content: center;
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid var(--border-color);
}

.profile-stat__val { font-size: 24px; font-weight: 700; color: var(--color-primary); }
.profile-stat__label { font-size: 12px; color: var(--text-muted); margin-top: 4px; }

.panel {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 24px;
  box-shadow: var(--shadow-sm);
  margin-bottom: 20px;
}

.panel h3 { font-size: 16px; font-weight: 600; margin-bottom: 20px; }
.panel__header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.panel__header h3 { margin-bottom: 0; }

.pwd-form { max-width: 400px; }
</style>
