<template>
  <div class="not-found">
    <div class="not-found__code">404</div>
    <h2>页面不存在</h2>
    <p>您访问的地址有误或页面已被移除</p>
    <el-button type="primary" @click="$router.push('/dashboard')">返回仪表盘</el-button>
  </div>
</template>

<style scoped>
.not-found {
  text-align: center;
  padding: 80px 20px;
}
.not-found__code {
  font-size: 72px;
  font-weight: 800;
  background: linear-gradient(135deg, var(--color-primary), var(--color-accent));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin-bottom: 16px;
}
.not-found h2 { margin-bottom: 8px; }
.not-found p { color: var(--text-muted); margin-bottom: 24px; }
</style>
