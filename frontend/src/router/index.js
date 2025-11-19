import { createRouter, createWebHistory } from 'vue-router'
import Login from '../pages/Login.vue'
import MainLayout from '../layouts/MainLayout.vue'
import SandboxWizard from '../pages/SandboxWizard.vue'
import UnderDevelopment from '../pages/UnderDevelopment.vue'
import { logEvent, fetchTrace } from '../api/index.js'
import { useAppStore } from '../store/index.js'

import RiskMonitor from '../pages/RiskMonitor.vue'
import Reports from '../pages/Reports.vue'
import CompanySearch from '../pages/CompanySearch.vue'
import Dashboard from '../pages/Dashboard.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/login' },
    { path: '/login', component: Login },
    {
      path: '/console',
      component: MainLayout,
      redirect: '/console/dashboard',
      children: [
        { path: 'dashboard', component: Dashboard },
        { path: 'search', component: CompanySearch },
        { path: 'reports', component: Reports },
        { path: 'insight', component: RiskMonitor  },
        { path: 'api', component: UnderDevelopment },
        { path: 'sandbox', component: SandboxWizard }
      ]
    }
  ]
})

router.beforeEach((to) => {
  const authed = !!localStorage.getItem('xj_auth')
  if (!authed && to.path !== '/login') return '/login'
  if (authed && to.path === '/login') return '/console/dashboard'
})

router.afterEach(async (to) => {
  const store = useAppStore()
  if (!store.traceId) { const r = await fetchTrace(); store.setTraceId(r.trace_id) }
  const titleMap = {
    '/console/dashboard': '主控台',
    '/console/search': '企业搜索',
    '/console/reports': '信鉴 · 报告集',
    '/console/insight': '信鉴 · 智察 - 风险监控预警中心',
    '/console/api': '信鉴 · API集 - 接口浏览与测试',
    '/console/sandbox': '信鉴 · 算域 - 隐私计算沙箱'
  }
  const title = titleMap[to.path] || '主控台'
  store.setTitle(title)
  const user = localStorage.getItem('xj_auth') || ''
  if (store.traceId) { await logEvent({ user_email: user, trace_id: store.traceId, path: to.path, title }) }
})

export default router


