import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import Dashboard from '../views/Dashboard.vue'
import Upload from '../views/Upload.vue'
import History from '../views/History.vue'
import Stats from '../views/Stats.vue'
import Detail from '../views/Detail.vue'

import Profile from '../views/Profile.vue'
import Compare from '../views/Compare.vue'
import LiveMonitor from '../views/LiveMonitor.vue'
import NotFound from '../views/NotFound.vue'

const routes = [
  { path: '/', redirect: '/dashboard' },
  { path: '/login', component: Login, meta: { guest: true } },
  { path: '/dashboard', component: Dashboard, meta: { auth: true } },
  { path: '/live', component: LiveMonitor, meta: { auth: true } },
  { path: '/upload', component: Upload, meta: { auth: true } },
  { path: '/history', component: History, meta: { auth: true } },
  { path: '/compare', component: Compare, meta: { auth: true } },
  { path: '/stats', component: Stats, meta: { auth: true } },
  { path: '/profile', component: Profile, meta: { auth: true } },
  { path: '/detail/:id', component: Detail, meta: { auth: true } },
  { path: '/:pathMatch(.*)*', component: NotFound },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (to.meta.auth && !token) {
    next('/login')
  } else if (to.meta.guest && token) {
    next('/dashboard')
  } else {
    next()
  }
})

export default router
