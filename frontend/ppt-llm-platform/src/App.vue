<script setup lang="ts">
import { RouterLink, RouterView } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

const handleLogout = () => {
  authStore.logout()
}
</script>

<template>
  <div class="app-wrapper">
  <el-container class="app-container">
    <el-header class="app-header">
      <div class="header-content">
        <div class="logo-section">
          <img alt="PPT LLM Platform" class="logo" src="@/assets/logo.svg" width="40" height="40" />
          <h1 class="app-title">PPT LLM Platform</h1>
        </div>
        
        <nav class="nav-menu">
          <RouterLink to="/" class="nav-link">首页</RouterLink>
          <RouterLink to="/projects" class="nav-link">项目</RouterLink>
          <RouterLink to="/generate" class="nav-link">生成</RouterLink>
          <RouterLink to="/about" class="nav-link">关于</RouterLink>
          
        </nav>

        <div class="user-section">
          <template v-if="authStore.isAuthenticated">
            <el-dropdown>
              <span class="el-dropdown-link">
                <el-icon><User /></el-icon>
                {{ authStore.username }}
                <el-icon class="el-icon--right"><arrow-down /></el-icon>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item>个人中心</el-dropdown-item>
                  <el-dropdown-item>设置</el-dropdown-item>
                  <el-dropdown-item divided @click="handleLogout">退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
          <template v-else>
            <el-button type="primary" @click="$router.push('/login')">登录</el-button>
            <el-button @click="$router.push('/register')">注册</el-button>
          </template>
        </div>
      </div>
    </el-header>

    <el-main class="app-main">
      <RouterView />
    </el-main>

    <el-footer class="app-footer">
      <div class="footer-content">
        <p>&copy; 2026 PPT LLM Platform. All rights reserved.</p>
      </div>
    </el-footer>
  </el-container>
  </div>
</template>

<style scoped>
.app-wrapper {
  position: relative;
  width: 100% !important;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}
.app-container {
  width: 100% !important;
  max-width: 100% !important;
  min-width: 100% !important;
}
.el-container{
  box-sizing: border-box !important;
}

.el-header {
  background-color: #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  padding: 0;
  width: 100% !important;
}

.app-header {
  background-color: #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  padding: 0;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
  padding: 0 40px;
  width: 100%;
  box-sizing: border-box;
}

.logo-section {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.app-title {
  margin: 0;
  font-size: 20px;
  color: #303133;
  white-space: nowrap;
}

.nav-menu {
  display: flex;
  gap: 30px;
  justify-content: center;
}

.nav-link {
  text-decoration: none;
  color: #606266;
  font-weight: 500;
  transition: color 0.3s;
  white-space: nowrap;
}

.nav-link:hover {
  color: #409eff;
}

.nav-link.router-link-active {
  color: #409eff;
}

.user-section {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.el-dropdown-link {
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 5px;
   white-space: nowrap;
}

.app-main {
  background-color: #f5f7fa;
  padding: 20px;
  width: 100%;
  box-sizing: border-box;
  flex: 1;
  min-width: 0; 
  overflow-x: auto;
}

.app-footer {
  background-color: #fff;
  border-top: 1px solid #e4e7ed;
  text-align: center;
  width: 100% !important;
}

.footer-content {
  padding: 20px;
  color: #909399;
}
</style>
