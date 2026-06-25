import './assets/main.css'

import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

import App from './App.vue'
import router from './router'

// 添加请求捕获工具（仅在开发环境）
if (import.meta.env.DEV) {
  // 动态导入调试工具
  import('./debug-request-capture.js').then(() => {
    console.log('请求捕获工具已加载');
  }).catch(err => {
    console.warn('无法加载请求捕获工具:', err);
  });
}

const app = createApp(App)

// Register Element Plus icons
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

app.use(createPinia())
app.use(router)
app.use(ElementPlus)

app.mount('#app')
