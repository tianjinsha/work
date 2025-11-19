<template>
  <div class="login-wrap">
    <div class="login-box">
      <div class="left">
        <div class="main-title">数享·信鉴集</div>
        <div class="sub-title">可信数据空间里的企业征信数据产品集</div>
        <ul class="feature-list">
          <li>信鉴 · API集 - 接口服务</li>
          <li>信鉴 · 报告集 - 报告生成</li>
          <li>信鉴 · 智核 - 评分引擎</li>
          <li>信鉴 · 智察 - 风险监控</li>
          <li>信鉴 · 算域 - 隐私计算</li>
        </ul>
      </div>
      <div class="right">
        <div class="form-card">
          <div class="form-title">登录系统</div>
          <div class="form-desc">使用您的账号登录数享 · 信鉴集平台</div>
          <el-form @submit.prevent="onLogin">
            <el-form-item>
              <div>邮箱</div>
              <el-input v-model="email" placeholder="邮箱"></el-input>
            </el-form-item>
            <el-form-item>
              <div>密码</div>
              <el-input v-model="password" type="password" placeholder="请输入密码"></el-input>
            </el-form-item>
            <el-button type="primary" class="login-btn" @click="onLogin">登录</el-button>
          </el-form>
          <div class="demo-box">
            <div>演示账号：</div>
            <div>管理员: admin@shujing.com / demo123</div>
            <div>分析师: analyst@shujing.com / demo123</div>
            <div>查看者: viewer@shujing.com / demo123</div>
          </div>
          <div class="error" v-if="error">{{ error }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
const router = useRouter()
const email = ref('')
const password = ref('')
const error = ref('')
const users = {
  'admin@shujing.com': 'demo123',
  'analyst@shujing.com': 'demo123',
  'viewer@shujing.com': 'demo123'
}
function onLogin() {
  const ok = users[email.value] && users[email.value] === password.value
  if (!ok) { error.value = '账号或密码错误'; return }
  localStorage.setItem('xj_auth', email.value)
  router.push('/console')
}
</script>

<style scoped>
.login-wrap { 
  min-height: 100vh; 
  display: flex; 
  align-items: center; 
  justify-content: center; 
  background: linear-gradient(135deg, var(--deep-blue), var(--deep-blue-2)); 
}

.login-box { 
  width: 75vw; 
  height: 75vh; 
  display: flex; 
  border-radius: 12px; 
  overflow: hidden; 
}

.login-box .left { 
  flex: 1; 
  background: linear-gradient(180deg, var(--deep-blue), var(--deep-blue-2)); 
  color: #fff; 
  padding: 32px; 
}

.login-box .left .shield { 
  width: 48px; 
  height: 48px; 
  border-radius: 50%; 
  background: #fff; 
  opacity: 0.9; 
  margin-bottom: 16px; 
}

.login-box .left .main-title { 
  font-size: 32px; 
  font-weight: 600; 
}

.login-box .left .sub-title { 
  color: #bbdefb; 
  font-size: 20px; 
  margin-top: 20px; 
}

.login-box .left .feature-list { 
  margin-top: 50px; 
}

.login-box .left .feature-list li { 
  margin: 30px 0; 
  
  font-size: 26px;
}

.login-box .right { 
  flex: 1; 
  background: #f7f7fb; 
  display: flex; 
  align-items: center; 
  justify-content: center; 
}

.form-card { 
  background: #f7f7fb; 
  border-radius: 12px; 
  box-shadow: 0 1px 20px rgba(0, 0, 0, 0.08); 
  padding: 24px; 
  width: 450px; 
  height: 500px;
}

.form-title { 
  font-weight: 600; 
  font-size: 36px; 
}

.form-desc { 
  color: #666; 
  font-size: 20px; 
  padding: 15px;
  margin-bottom: 15px; 
}

.login-btn { 
  width: 100%; 
  margin-top: 20px;
}

.demo-box { 
  border: 1px solid #eee; 
  background: #fafafa; 
  border-radius: 6px; 
  padding: 30px; 
  margin-top: 30px; 
  font-size: 16px; 
}

.error { 
  color: red; 
  margin-top: 8px; 
}

/* 响应式设计 */
@media (max-width: 768px) {
  .login-box {
    width: 90vw;
    height: 90vh;
    flex-direction: column;
  }
  
  .form-card {
    width: 90%;
    max-width: 360px;
  }
}
</style>