<template>
  <div class="layout-main">
    <div class="sidebar-dark">
      <div class="brand">数享 · 信鉴集</div>
      <div class="menu">
        <div class="menu-title">主菜单</div>
        <div class="menu-item" :class="{active: active==='console'}" @click="go('/console')">主控台</div>
        <div class="menu-item" :class="{active: active==='search'}" @click="go('/console/search')">企业搜索</div>
        <div class="menu-title">产品集</div>
        <div class="menu-item" :class="{active: active==='reports'}" @click="go('/console/reports')">信鉴 · 报告集</div>
        <div class="menu-item" :class="{active: active==='insight'}" @click="go('/console/insight')">信鉴 · 智察</div>
        <div class="menu-item" :class="{active: active==='api'}" @click="go('/console/api')">信鉴 · API集</div>
        <div class="menu-item" :class="{active: active==='sandbox'}" @click="goSandbox()">信鉴 · 算域</div>
      </div>
      <div class="sidebar-user">
        <div class="avatar">{{ initial }}</div>
        <div class="email">{{ userEmail }}</div>
      </div>
    </div>
    <div class="main">
      <div class="topbar-light" style="height:57px">
        <div id="top-brand" class="top-brand">{{ title }}</div>
        <div class="top-actions">
          <div class="trace-box"><input :value="traceId" readonly style="border:none;outline:none" /><div>可信空间</div></div>
          <el-button type="primary" @click="logout">退出</el-button>
        </div>
      </div>
      <div class="main-content">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAppStore } from '../store/index.js'
import { storeToRefs } from 'pinia'
const route = useRoute()
const router = useRouter()
const store = useAppStore()
const { traceId } = storeToRefs(store)
const title = storeToRefs(store).currentTitle
const active = computed(() => {
  if (route.path.includes('/console/sandbox')) return 'sandbox'
  if (route.path.includes('/console/search')) return 'search'
  if (route.path.includes('/console/reports')) return 'reports'
  if (route.path.includes('/console/insight')) return 'insight'
  if (route.path.includes('/console/api')) return 'api'
  return 'console'
})
function go(path) { router.push(path) }
function goSandbox() { store.setTitle('信鉴-算域-隐私计算沙箱'); router.push('/console/sandbox') }
function logout() { localStorage.removeItem('xj_auth'); router.push('/login') }
const userEmail = computed(() => localStorage.getItem('xj_auth') || '')
const initial = computed(() => (userEmail.value ? userEmail.value[0].toUpperCase() : 'U'))
</script>


<style>
.layout-main {
  display: flex;
  height: 100vh;
  overflow: hidden; /* 防止外层容器滚动 */
}

.sidebar-dark {
  width: 240px;
  background: var(--deep-blue);
  color: #fff;
  display: flex;
  flex-direction: column;
  padding: 16px 0;
  position: fixed; /* 改为固定定位 */
  left: 0;
  top: 0;
  bottom: 0; /* 从顶部到底部 */
  z-index: 1000; /* 确保侧边栏在最上层 */
  overflow-y: auto; /* 如果侧边栏内容过多，允许内部滚动 */
}

.sidebar-dark .brand {
  font-weight: 700;
  font-size: 18px;
  padding: 0 16px 12px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  margin-bottom: 16px;
}

.sidebar-dark .menu {
  padding: 0 12px;
  flex: 1; /* 占据剩余空间 */
  overflow-y: auto; /* 允许菜单滚动 */
}

.sidebar-dark .menu-title {
  color: #bbdefb;
  font-size: 12px;
  margin: 12px 8px 8px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.sidebar-dark .menu-item {
  padding: 12px;
  border-radius: 8px;
  cursor: pointer;
  margin: 4px 8px;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  font-size: 14px;
}

.sidebar-dark .menu-item:hover {
  background: rgba(255, 255, 255, 0.1);
}

.sidebar-dark .menu-item.active {
  background: #3949ab;
  color: #fff;
  font-weight: 500;
}

.sidebar-user {
  padding: 16px;
  display: flex;
  align-items: center;
  gap: 12px;
  border-top: 1px solid rgba(255, 255, 255, 0.15);
  margin-top: auto; /* 确保用户信息在底部 */
  background: rgba(0, 0, 0, 0.1);
}

.sidebar-user .avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #3949ab;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 14px;
}

.sidebar-user .email {
  color: #fff;
  font-size: 12px;
  opacity: 0.9;
}

.main {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #fff;
  margin-left: 240px; /* 为固定侧边栏留出空间 */
  min-height: 100vh;
}

.topbar-light {
  height: 57px;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  border-bottom: 1px solid #eee;
  position: sticky; /* 顶部栏粘性定位 */
  top: 0;
  z-index: 999;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.top-brand {
  font-weight: 600;
  font-size: 16px;
  color: #1a237e;
}

.top-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.trace-box {
  display: flex;
  align-items: center;
  gap: 8px;
  border: 1px solid #ddd;
  border-radius: 6px;
  padding: 6px 12px;
  background: #f8f9fa;
  font-size: 12px;
}

.trace-box input {
  background: transparent;
  border: none;
  outline: none;
  width: 120px;
  color: #666;
}

.main-content {
  flex: 1;
  padding: 0;
  background: #f5f7fa;
  overflow-y: auto; /* 只有内容区域可以滚动 */
  height: calc(100vh - 57px); /* 减去顶部栏高度 */
}

/* 确保所有页面内容有合适的内边距 */
.main-content > * {
  min-height: 100%;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .sidebar-dark {
    transform: translateX(-100%);
    transition: transform 0.3s ease;
  }
  
  .sidebar-dark.mobile-open {
    transform: translateX(0);
  }
  
  .main {
    margin-left: 0;
  }
}

/* 滚动条样式 */
.sidebar-dark::-webkit-scrollbar {
  width: 4px;
}

.sidebar-dark::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.1);
}

.sidebar-dark::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.3);
  border-radius: 2px;
}

.sidebar-dark::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.5);
}

.main-content::-webkit-scrollbar {
  width: 6px;
}

.main-content::-webkit-scrollbar-track {
  background: #f1f1f1;
}

.main-content::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.main-content::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}
</style>
