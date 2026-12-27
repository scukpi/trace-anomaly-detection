import axios from 'axios'
import router from '../router'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (res) => res.data,
  (err) => {
    const status = err.response?.status
    const msg = err.response?.data?.message || err.message || '请求失败'
    if (status === 401 && !err.config?.url?.includes('/auth/login')) {
      localStorage.clear()
      router.push('/login')
    }
    return Promise.reject(msg)
  }
)

export const authApi = {
  login: (username, password) => api.post('/auth/login', { username, password }),
  register: (data) => api.post('/auth/register', data),
  logout: () => api.post('/auth/logout'),
  profile: () => api.get('/auth/profile'),
  changePassword: (data) => api.put('/auth/password', data),
  listUsers: () => api.get('/auth/users'),
}

export const healthApi = {
  check: () => api.get('/health'),
}

export const traceApi = {
  upload: (data) => api.post('/trace/upload', data, {
    headers: { 'Content-Type': 'application/json' },
    transformRequest: [(d) => (typeof d === 'string' ? d : JSON.stringify(d))],
  }),
  validate: (data) => api.post('/trace/validate', data, {
    headers: { 'Content-Type': 'application/json' },
    transformRequest: [(d) => (typeof d === 'string' ? d : JSON.stringify(d))],
  }),
  generate: (source = 'test') => api.post(`/trace/generate?source=${source}`),
  sampleAiops: (source = 'test') => api.get(`/trace/sample-aiops?source=${source}`),
  detect: (id) => api.post(`/trace/${id}/detect`),
  batchDetect: (count = 5, source = 'test') =>
    api.post(`/trace/batch-detect?count=${count}&source=${source}`, null, { timeout: 120000 }),
  importAiops: (limit = 30, detect = true, source = 'test', offset = 0) =>
    api.post(`/trace/import-aiops?limit=${limit}&detect=${detect}&source=${source}&offset=${offset}`, null, {
      timeout: 120000,
    }),
  delete: (id) => api.delete(`/trace/${id}`),
  batchDelete: (ids) => api.post('/trace/batch-delete', { ids }),
  get: (id) => api.get(`/trace/${id}`),
  list: () => api.get('/trace/list'),
}

export const resultApi = {
  list: (params = {}) => api.get('/results', { params }),
  getByTrace: (traceRecordId) => api.get(`/results/${traceRecordId}`),
  compare: (id1, id2) => api.get('/compare', { params: { id1, id2 } }),
  modelInfo: () => api.get('/model/info'),
  logs: () => api.get('/logs'),
}

export const statsApi = {
  serviceAnomaly: () => api.get('/stats/service-anomaly'),
  daily: () => api.get('/stats/daily'),
  dashboard: () => api.get('/dashboard/summary'),
}

export default api
