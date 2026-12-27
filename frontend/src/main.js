import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import './styles/global.css'

const saved = localStorage.getItem('traceguard-theme')
if (saved === 'dark') {
  document.documentElement.setAttribute('data-theme', 'dark')
}
import App from './App.vue'
import router from './router'

const app = createApp(App)
app.use(ElementPlus)
app.use(router)
app.mount('#app')
